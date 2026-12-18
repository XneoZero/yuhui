"""二层环廊、跨楼平台和逐级衔接的室外步梯。"""
from math import ceil

from buildings import BUILDINGS, CROSS_LINKS, MAIN, rect, wall_bounds
from terrain import AXIS_X, BASE, block, grade
import rooms

LEVEL = {key:BASE[key]+floors[0] for key,_,_,floors,_ in BUILDINGS}
DINING_TOP = LEVEL['Siyuan']+next(f[1] for k,_,_,f,_ in BUILDINGS if k=='Siyuan')
WALLS = {key:wall_bounds(ext) for key,ext,*_ in BUILDINGS}
DECK = next(rect(ext) for key,ext,*_ in BUILDINGS if key=='Library')


def across(z, west, east):
    """从西边楼的东外廊接到东边楼的西外廊，随楼体移动。"""
    return ('x', z, WALLS[west][2], WALLS[east][0], west, east)


# 轴、另一轴坐标、两端、标高来源。连廊端点在二层外廊的栏杆开口处。
LINKS = [
    *(across(*edge) for edge in CROSS_LINKS),
    ('z',AXIS_X,WALLS['Hongyi'][3],DECK[1],'Hongyi','Library'),
    ('z',AXIS_X,DECK[3],WALLS['Xingzhi'][1],'Library','Xingzhi'),
]


def bar(m,axis,u0,u1,v,width,low,high,mat,solid=False):
    a,b=sorted((u0,u1))
    c,d=v-width/2,v+width/2
    block(m,mat,*((a,b,c,d) if axis=='x' else (c,d,a,b)),high,low,solid)


def guard(m,axis,start,end,v,y,holes=(),dy=0):
    """镂空栏杆；楼梯扶手随坡，长平段用一个碰撞盒。"""
    if end-start<.05:
        return
    if holes:
        prev=start
        for mid,half in sorted(holes):
            guard(m,axis,prev,min(end,mid-half),v,y)
            prev=max(prev,mid+half)
        guard(m,axis,prev,end,v,y)
        return
    along=end-start
    if dy:
        def point(u,s):
            h=y+1.05+dy*(u-start)/along
            return (u,h,v+s) if axis=='x' else (v+s,h,u)
        pts=[point(start,-.055),point(start,.055),point(end,.055),point(end,-.055)]
        if axis=='z':
            pts.reverse()
        m.prism('YhFascia',pts,[(x,h+.09,z) for x,h,z in pts])
    else:
        bar(m,axis,start,end,v,.11,y+1.05,y+1.14,'YhFascia')
        bar(m,axis,start,end,v,.09,y+.14,y+.19,'YhMetal')
    count=ceil(along/.32)
    for i in range(count+1):
        u=start+i*along/count
        base=y+dy*i/count
        bar(m,axis,u-.024,u+.024,v,.055,base-.03,base+1.09,'YhFascia')
    mid=(start+end)/2
    m.collider(mid if axis=='x' else v,y+dy/2+.56,v if axis=='x' else mid,
               along if axis=='x' else .11,1.18+abs(dy),.11 if axis=='x' else along)


def stairs(m,axis,v,a,b,y0,y1,width,handrails=True):
    count=ceil(abs(y1-y0)/.165)
    step=(b-a)/count
    for i in range(count):
        top=y0+(i+(y1>y0))*(y1-y0)/count
        u=a+i*step
        bar(m,axis,u,u+step,v,width,top-.31,top,'Paving',True)
        edge=u if y1>y0 else u+step
        bar(m,axis,edge,edge+(.035 if y1>y0 else -.035),v,width-.04,top-.024,top+.007,'YhSoffit')
    if handrails:
        for d in (-1,1):
            guard(m,axis,a,b,v+d*(width/2-.06),y0,dy=y1-y0)


def bridge(m,axis,v,a,b,left,right):
    # 跨楼二层桥面露天。梁和灯装在桥面以下，桥上只保留栏杆。
    y0,y1=LEVEL[left],LEVEL[right]
    run=min((b-a)*.61,ceil(abs(y1-y0)/.165)*.38)
    c=(a+b)/2-run/2
    d=c+run
    if y0==y1:
        c=d=b
    else:
        stairs(m,axis,v,c,d,y0,y1,3.6)
    for start,end,y in ((a,c,y0),(d,b,y1)):
        if end-start<.01:
            continue
        bar(m,axis,start,end,v,3.6,y-.31,y,'Paving',True)
        bar(m,axis,start,end,v,3.69,y-.50,y-.30,'YhFascia')
        bar(m,axis,start,end,v,3.57,y-.54,y-.50,'YhFrame')
        for i in range(1,ceil((end-start)/1.2)):
            u=start+1.2*i
            bar(m,axis,u-.009,u+.009,v,3.45,y,y+.004,'Tile')
        for sign in (-1,1):
            holes=[]
            if left=='Hongyi' and right=='Boya' and sign<0:
                holes=[(42,1.53)]
            guard(m,axis,start,end,v+sign*1.74,y,holes)
    for i in range(1,ceil((b-a)/7)):
        u=a+i*(b-a)/ceil((b-a)/7)
        y=y0 if u<=c else y1 if u>=d else y0+(u-c)*(y1-y0)/(d-c)
        x,z=(u,v) if axis=='x' else (v,u)
        h=grade(x,z)
        if left=='Hongyi' and right=='Boya' and u<45:
            continue
        for off in (-1.46,1.46):
            bar(m,axis,u-.205,u+.205,v+off,.41,h-.03,y-.33,'YhStone',True)
        bar(m,axis,u-.28,u+.28,v,3.4,y-.61,y-.26,'YhStone')
    # 下连廊的方砖、横梁和顶灯。
    if axis=='x' and v in (64,109,111):
        floor=grade((a+b)/2,v)
        bar(m,'x',a,b,v,3.39,floor+.024,floor+.046,'Terracotta')
        for j in range(1,ceil((b-a)/3)):
            x=a+3*j
            bar(m,'x',x-.02,x+.02,v,3.39,floor+.046,floor+.052,'Tile')
            if x<c or x>d:
                bottom=(y0 if x<c else y1)-.58
                m.cylinder('HallLight',x,bottom,v,.17,.08)


def balcony(m,key,kind):
    l,s,r,n=WALLS[key]
    y=LEVEL[key]
    for axis,v,a,b in [('x',s,l,r),('x',n,l,r),('z',l,s,n),('z',r,s,n)]:
        holes=[]
        for direction,line,start,end,src,dst in LINKS:
            if axis!=direction and key in (src,dst) and min(abs(start-v),abs(end-v))<.03:
                holes.append((line,1.91))
        if kind=='open' and v==l:
            holes.append(((s+n)*.5,16.1))
        if key=='Siyuan' and axis=='z' and v==l:
            holes.append((265,2.05))
        if (key=='Chengyi' and axis=='z' and v==l) or (key=='Hongyi' and axis=='x' and v==s):
            # 实墙立面后保留通行空间。
            mid=(a+b)/2
            m.collider(mid if axis=='x' else v,y+1.4,v if axis=='x' else mid,
                       b-a if axis=='x' else .13,2.8,.13 if axis=='x' else b-a)
        else:
            guard(m,axis,a,b,v,y,holes)


def fit_room(m,x,y,z,w,interior):
    """有净空的西侧入口。"""
    block(m,'YhStone',x-w/2,x+w/2,z-4.5,z+4.5,y+3.58,y+3.39)
    for d in (-1,1):
        m.collider(x,y+1.7,z+d*4.45,w,3.4,.1)
        m.collider(x-w/2,y+1.7,z+d*2.95,.1,3.4,3.1)
    m.collider(x+w/2,y+1.7,z,.1,3.4,9)
    interior(m,x,y,z)


def library(m):
    m.group('Library')
    h=LEVEL['Hongyi']
    assert LEVEL['Library']==h
    w,s,e,n=DECK
    block(m,'YhFrame',w,e,s,n,h-.09,h-.30)
    block(m,'Terracotta',w,e,s,n,h,h-.09)
    for z in (s+.08,n-.08):
        guard(m,'x',w+.04,e-.04,z,h,[(AXIS_X,1.90)])
        for a,b in [(w+1.15,AXIS_X-4),(AXIS_X+4,e-1.15)]:
            block(m,'YhPane',a,b,z-.09,z+.09,h-.3,0)
            for i in range(10):
                u=a+(b-a)*i/9
                block(m,'YhStone',u-.11,u+.11,z-.18,z+.18,h-.3,0,False)
            block(m,'YhStone',a,b,z-.17,z+.17,4.3,3.95,False)
    for x in (w+.1,e-.1):
        guard(m,'z',s,n,x,h)
        block(m,'YhStone',x-.12,x+.12,s,n,h-.3,0)
    for x in (-19,-16,-13,-10):
        for z in (128.5,134.5):
            m.box('YhSoffit',x,1.2,z,.66,2.4,4.05,solid=True)
            for j in range(5):
                m.box('YhAmber',x,.4+j*.45,z,.74,.06,4.1)
    fit_room(m,14,.035,131.5,13,rooms.meeting)


def access(m):
    m.group('Access')
    # 弘毅楼东侧上二层，从博雅方向的桥头落脚。
    for i in range(3):
        z=87+i*6.8
        stairs(m,'z',42,z,z+5.25,i*2.5,(i+1)*2.5,3)
        end=z+6.8 if i<2 else 107.20
        bar(m,'z',z+5.25,end,42,3,(i+1)*2.5-.31,(i+1)*2.5,'Paving',True)
        for x in (40.56,43.44):
            guard(m,'z',z+5.25,end,x,(i+1)*2.5)
            bar(m,'z',z+5.4,z+5.74,x,.31,0,(i+1)*2.5-.26,'YhStone',True)
    # 三层心理教室在北翼作示意。由二层北廊向东上行。
    stairs(m,'x',114.5,-8.8,4.95,MAIN[0],sum(MAIN[:2]),2.76)
    for z in (113,116):
        guard(m,'x',-9,5,z,sum(MAIN[:2]))
    guard(m,'z',113,116,-9,sum(MAIN[:2]))
    fit_room(m,15,sum(MAIN[:2]),114.5,14,rooms.psychology)
    # 食堂西面折返楼梯，二楼落台接通餐厅与宿舍，三楼另设走廊。
    base,mid,top=BASE['Siyuan'],LEVEL['Siyuan'],DINING_TOP
    stairs(m,'z',109.95,267,281,mid,base,3.15)
    stairs(m,'z',106.7,267,281,mid,top,3.15)
    block(m,'Paving',105.12,112.85,263,267,mid,mid-.32)
    block(m,'Paving',105.12,112.85,281,284.4,top,top-.32)
    for y,z0,z1 in ((mid,263,267),(top,281,284.4)):
        for x in (105.35,112.25):
            bar(m,'z',z0+.13,z0+.49,x,.34,base,y-.32,'YhStone',True)
        guard(m,'z',z0,z1,105.16,y)
    guard(m,'x',105.12,112.85,263,mid)
    guard(m,'x',105.12,112.85,284.35,top)
    guard(m,'z',241.35,288.65,112.85,top,[(282.7,1.84)])


def build(m):
    library(m)
    m.group('Walkways')
    for key,*_,kind in BUILDINGS:
        if key not in ('Library','Xingjian','Mingde'):
            balcony(m,key,kind)
    for edge in LINKS:
        bridge(m,*edge)
    access(m)
