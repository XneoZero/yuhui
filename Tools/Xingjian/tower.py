"""操场侧钟楼及竖匾。按 DSC_0007、_MG_0003、DCS_4582 的可见细部建模。"""
import json
from math import cos, pi, sin
from pathlib import Path


WEST, EAST = -23.25, -15.65
CY, HALF = 14.30, 2.80
DIAL = 22.60
GLASS_BASE, CAP, TOP = 24.62, 28.10, 30.40


def _masonry(m):
    m.group('钟楼 / 错缝石板与塔身')
    s, n = CY-HALF, CY+HALF
    x, e = WEST, EAST
    # 钟面下方的槽在实体中留出凹口，塔顶两侧的翼墙夹住玻璃冠。
    m.box('joint', x+.45, e-.014, s+.014, n-.014, 0, GLASS_BASE)
    for a,b in ((s+.014,CY-.55),(CY+.55,n-.014)):
        m.box('joint', x+.014,x+.46,a,b,0,GLASS_BASE)
    for a,b in ((0,5.15),(20.51,GLASS_BASE)):
        m.box('joint', x+.014,x+.46,CY-.55,CY+.55,a,b)
    for a,b in ((s+.014,CY-1.93),(CY+1.93,n-.014)):
        m.box('joint',x+.014,e-.014,a,b,GLASS_BASE,CAP)
    m.box('joint', e-.36,e-.014,CY-1.93,CY+1.93,GLASS_BASE,CAP)
    m.box('frame', x+.05,e-.24,CY-1.925,CY+1.925,GLASS_BASE-.025,GLASS_BASE+.045)
    for a,b in ((s,CY-1.93),(CY+1.93,n)):
        m.box('rim',x,e,a,b,CAP-.024,CAP+.018)
    m.box('rim',e-.36,e,CY-1.93,CY+1.93,CAP-.024,CAP+.018)

    def panels(lo,hi,count,row):
        pitch=(hi-lo)/count
        for i in range(count+row%2):
            a=lo+(i-.5*(row%2))*pitch
            yield max(a,lo),min(a+pitch,hi)

    # 四面水平缝对齐，沿竖槽边界切板。
    levels=[0,5.15,20.51,GLASS_BASE,CAP]
    row=0
    for j,rows in enumerate((5,15,4,4)):
        h=(levels[j+1]-levels[j])/rows
        gap=(0,.55,0,1.93)[j]
        for i in range(rows):
            z=levels[j]+i*h+.007
            t=z+h-.014
            for a,b in panels(s,n,11,row):
                spans=((a,b),) if not gap else ((a,min(b,CY-gap)),(max(a,CY+gap),b))
                for left,right in spans:
                    if right-left>.02:
                        m.box('stone',x,x+.016,left+.007,right-.007,z,t)
                if t>18.72:
                    m.box('stone',e-.016,e,a+.007,b-.007,z,t)
            for a,b in panels(x,e,15,row):
                if t<18.72 and a>=-19.22:
                    continue
                m.box('stone',a+.007,b-.007,s,s+.016,z,t)
                m.box('stone',a+.007,b-.007,n-.016,n,z,t)
            row+=1

    m.group('钟楼 / 通高窄窗')
    m.box('glass',x+.285,x+.39,CY-.54,CY+.54,5.16,20.50)
    for a,b in ((-.56,-.41),(.41,.56)):
        m.box('frame',x-.017,x+.39,CY+a,CY+b,5.15,20.51)
    for z in (5.15,20.38):
        m.box('frame',x-.017,x+.39,CY-.41,CY+.41,z,z+.13)
    m.box('ink',x+.19,x+.30,CY-.038,CY+.038,5.27,20.39)
    for z in (10.08,15.18):
        m.box('rim',x+.025,x+.29,CY-.41,CY+.41,z-.26,z+.26)


def _crown(m):
    m.group('钟楼 / 玻璃冠与钢肋')
    x,e = WEST+.035,EAST-.40
    s,n = CY-1.9,CY+1.9
    # 西面六跨，顶部透过玻璃能看见另一侧的钢肋。
    for i in range(7):
        y=s+i*(n-s)/6
        m.box('frame',x-.065,x+.105,y-.045,y+.045,GLASS_BASE,TOP)
        m.box('frame',e-.055,e+.055,y-.04,y+.04,CAP,TOP)
        m.box('frame',x+.10,e-.043,y-.043,y+.043,TOP-.132,TOP)
    for z in (GLASS_BASE+.05,26.38,CAP,TOP-.055):
        m.box('frame',x-.046,x+.095,s,n,z-.045,z+.045)
    # 玻璃单层铺设，避免透明面重叠。
    m.face('clear',[(x,s,GLASS_BASE),(x,s,TOP-.05),(x,n,TOP-.05),(x,n,GLASS_BASE)])
    m.face('clear',[(e,s,CAP),(e,n,CAP),(e,n,TOP-.05),(e,s,TOP-.05)])
    m.face('clear',[(x,s,TOP-.02),(e,s,TOP-.02),(e,n,TOP-.02),(x,n,TOP-.02)])
    for y in (s,n):
        glass=[(x,y,CAP),(e,y,CAP),(e,y,TOP-.05),(x,y,TOP-.05)]
        m.face('clear',glass if y==s else glass[::-1])
        for i in range(1,6):
            u=x+i*(e-x)/6
            m.box('frame',u-.045,u+.045,y-.055,y+.055,CAP,TOP)
        m.box('frame',x,e,y-.06,y+.06,CAP-.018,CAP+.086)
        m.box('frame',x,e,y-.06,y+.06,TOP-.11,TOP)
    for z in (CAP+.04,TOP-.055):
        m.box('frame',e-.062,e+.062,s,n,z-.05,z+.05)


def _clock(m):
    m.group('钟楼 / 罗马数字钟盘')

    def point(u,v,d):
        return (WEST-d,CY-u,DIAL+v)

    def disk(mat,r,back,front):
        # 由圆周按逆时针生成钟壳和表盘，两个端盖用三角扇。
        p,q=point(0,0,back),point(0,0,front)
        for i in range(96):
            a,b=i*pi/48,(i+1)*pi/48
            va,vb=(r*cos(a),r*sin(a)),(r*cos(b),r*sin(b))
            a0,a1=point(*va,back),point(*va,front)
            b0,b1=point(*vb,back),point(*vb,front)
            m.face(mat,[a0,b0,b1,a1])
            m.face(mat,[q,a1,b1])
            m.face(mat,[p,b0,a0])

    def line(a,b,w,d,mat='ink',thickness=.024):
        # 宽度沿表盘平面，厚度沿东西方向。
        dx,dy=b[0]-a[0],b[1]-a[1]
        r=w*.5/(dx*dx+dy*dy)**.5
        corners=[(u-sign*dy*r,v+sign*dx*r)
                 for (u,v),sign in ((a,-1),(b,-1),(b,1),(a,1))]
        m.prism(mat,*[[point(u,v,z) for u,v in corners] for z in (d,d+thickness)])

    def turn(angle,u,v):
        return u*cos(angle)+v*sin(angle),v*cos(angle)-u*sin(angle)

    disk('frame',1.69,-.026,.116)
    disk('ink',1.655,.11,.163)
    disk('clock',1.536,.159,.177)
    disk('ink',1.121,.176,.194)
    disk('clock',1.086,.193,.201)
    strokes={'I':[(0,-1,0,1)],'X':[(-1,-1,1,1),(1,-1,-1,1)],
             'V':[(-1,1,0,-1),(0,-1,1,1)]}
    for i,text in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        for j,ch in enumerate(text):
            offset=(j-(len(text)-1)*.5)*.163
            for k,(u,v,a,b) in enumerate(strokes[ch]):
                line(turn(i*pi/6,offset+u*.066,1.32+v*.207),
                     turn(i*pi/6,offset+a*.066,1.32+b*.207),.039,.175+k*.004)

    m.group('钟楼 / 八瓣花纹与镂空指针')
    for i in range(8):
        for side in (-1,1):
            path=[turn(i*pi/4,side*.19*sin(pi*t/12),.085+t/12) for t in range(13)]
            for a,b in zip(path,path[1:]):
                line(a,b,.015,.20,'rim',.012)
    # 两根指针的尖角、菱形镂空及尾部按操场照片取形。
    for angle,h,d in ((-pi/4,.96,.225),(7*pi/6,1.48,.287)):
        def p(a,b):
            return turn(angle,a,b*h)
        line(p(0,-.25),p(0,.35),.092,d,thickness=.045)
        for k in (-1,1):
            u=.127*k if h<1 else .070*k
            line(p(0,.29),p(u,.48),.044,d)
            line(p(u,.48),p(0,.68),.044,d+.001)
        line(p(0,.64),p(0,1),.053,d)
        disk('ink',.115,d-.025,d+.048)
    disk('frame',.070,.334,.351)


def _letters(m,x,cy,cz,w,h):
    """牌匾金字沿已有楷体网格的外边和内孔封边，保留笔画起伏。"""
    data=Path(__file__).resolve().parents[1]/'Campus'/'signs.json'
    glyphs=json.loads(data.read_text(encoding='utf-8'))
    vertices,triangles=[],[]
    for i,ch in enumerate('行健体艺馆'):
        points,faces=glyphs[ch]
        first=len(vertices)
        vertices.extend((u,v-i*1080) for u,v in points)
        # 源文件三角面为顺时针，西向正面逆序。
        triangles.extend((a+first,c+first,b+first) for a,b,c in faces)
    us,vs=zip(*vertices)
    u0,u1,v0,v1=min(us),max(us),min(vs),max(vs)
    def mesh(depth):
        return [(x-depth,cy-w*((u-u0)/(u1-u0)-.5),cz+h*((v-v0)/(v1-v0)-.5))
                for u,v in vertices]
    back,front=mesh(0),mesh(.063)
    edges=set()
    for a,b,c in triangles:
        m.face('gold',[front[a],front[b],front[c]])
        m.face('gold',[back[c],back[b],back[a]])
        for p,q in ((a,b),(b,c),(c,a)):
            if (q,p) in edges:
                edges.remove((q,p))
            else:
                edges.add((p,q))
    for p,q in sorted(edges):
        m.face('gold',[back[p],back[q],front[q],front[p]])


def _plaque(m):
    m.group('西立面 / 馆名竖匾')
    x,y,z=-19.25,24.45,14.25
    def panel(mat,left,right,lo,hi,back,front):
        m.box(mat,x-front,x-back,y-right,y-left,z+lo,z+hi)
    def border(mat,w,h,t,back,front):
        for a,b in ((-w,-w+t),(w-t,w)):
            panel(mat,a,b,-h,h,back,front)
        for a,b in ((-h,-h+t),(h-t,h)):
            panel(mat,-w+t,w-t,a,b,back,front)
    panel('frame',-2.65,2.65,-2.825,2.825,-.035,.18)
    border('ink',2.615,2.79,.185,.17,.25)
    border('wood',2.415,2.59,.073,.172,.258)
    panel('bronze',-2.35,2.35,-2.52,2.52,.175,.211)
    panel('frame',-2.33,-.24,-2.50,2.50,.21,.234)
    for i in range(15):
        u=-.185+i*.168
        panel('wood',u,u+.086,-2.51,2.51,.208,.295)
    _letters(m,x-.232,y+1.285,z,.95,4.61)


def build(m):
    _masonry(m)
    _crown(m)
    _clock(m)
    _plaque(m)
