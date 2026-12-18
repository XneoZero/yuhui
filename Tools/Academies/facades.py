"""外立面局部 X 沿墙，Y 向室外，Z 从各层楼面算起。"""
from pathlib import Path
import json
from math import ceil
from structure import panes,rail

GLYPHS=json.loads((Path(__file__).resolve().parents[1]/'Campus'/'signs.json').read_text(encoding='utf8'))

def stone(m,a,b,z0,z1,d=.16,back=-.2):
    m.box('Stone',a,b,back,d,z0,z1)
    nx=max(1,round((b-a)/.65))
    ny=max(1,round((z1-z0)/1.18))
    def line(u,v,p,q):
        m.face('Joint',[(u,d+.003,p),(u,d+.003,q),(v,d+.003,q),(v,d+.003,p)])
    for j in range(ny):
        lo=z0+j*(z1-z0)/ny
        hi=lo+(z1-z0)/ny
        line(a,b,lo,lo+.011)
        for i in range(1,nx+j%2):
            u=a+(i-.5*(j%2))*(b-a)/nx
            line(u-.005,u+.005,lo+.011,hi)


def plaque(m,f):
    # 书院竖匾上的字由校园已三角化的楷书字形挤出，镜像楼不镜像笔画。
    m.group('书院竖匾与铜格栅')
    u=25.93
    v=12.96
    r=m.local(u,0,v,ex=(f.sign,0))
    for mat,w,d in (('Frame',2.90,.34),('Brass',2.72,.395),('Steel',2.61,.437)):
        r.box(mat,-w,w,.16,d,-w,w)
    for j in range(17):
        x=f.sign*(-2.48+j*.173)
        r.box('Oak',x-.04,x+.04,.437,.57,-2.53,2.53)
    for x in (-2.59,.425*f.sign,2.59):
        r.box('Oak',x-.034,x+.034,.437,.585,-2.59,2.59)
    for j,ch in enumerate(f.title):
        coords,tris=GLYPHS[ch]
        xs,ys=zip(*coords)
        xc,yc=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        scale=1.00/max(max(xs)-min(xs),max(ys)-min(ys))
        def pt(k,d):
            x,y=coords[k]
            return (1.51*f.sign+(x-xc)*scale,d,1.76-1.175*j+(y-yc)*scale)
        edges=set()
        for a,b,c in tris:
            x0,_,y0=pt(a,0)
            x1,_,y1=pt(b,0)
            x2,_,y2=pt(c,0)
            if (x1-x0)*(y2-y0)>(x2-x0)*(y1-y0):
                b,c=c,b
            r.face('Gold',[pt(k,.582) for k in (a,b,c)])
            for p,q in ((a,b),(b,c),(c,a)):
                if (q,p) in edges:
                    edges.remove((q,p))
                else:
                    edges.add((p,q))
        for p,q in edges:
            r.face('Brass',[pt(p,.44),pt(q,.44),pt(q,.582),pt(p,.582)])


def louvers(m,a,b,h,i,cap=.91):
    """整带遮阳片。与内侧玻璃错开，桥口处按实际宽度断开。"""
    hi=h-(cap if i==4 else .055)
    m.box('White' if i==2 else 'Orange',a,b,-.19,.86,-.304,.05)
    m.box('Steel',a,b,.05,.87,.05,.151)
    m.box('Steel',a,b,.05,.87,hi-.095,hi)
    if i==4:
        stone(m,a,b,hi,h+.28,.87)
    n=round((b-a)/1.22)
    for j in range(n+1):
        u=a+.045+(b-a-.09)*j/n
        m.box('Steel',u-.053,u+.053,.04,.84,.15,hi)
        m.box('Screen',u-.04,u+.04,.84,.868,.15,hi)
    for j in range(8):
        z=.19+j*.146
        m.box('Screen',a,b,.6,.829,z,z+.071)


def ribbon(m,a,b,h,i,sill=.72):
    top=h-(.92 if i==4 else .27)
    m.box('Panel',a,b,-.20,.036,0,sill)
    m.box('White',a,b,-.20,.036,top,h)
    panes(m,a,b,-.075,sill,top,max(1,round((b-a)/1.255)))


def ground(m,a,b,h,openings=()):
    def bay(x,y):
        if y-x<.04:
            return
        panes(m,x,y,-.102,.104,h-.38,max(1,round((y-x)/1.63)))
        m.box('Steel',x,y,-.2,.02,-.24,.105)
        m.box('Steel',x,y,-.18,.24,h-.38,h)
        count=ceil((y-x)/5.7)
        for j in range(count+1):
            u=x+.215+(y-x-.43)*j/count
            m.box('Base',u-.215,u+.215,-.21,.28,-.26,h)
    for lo,hi in openings:
        bay(a,lo)
        a=hi
    bay(a,b)
    m.box('Stone',a if not openings else openings[0][0],b,-.18,.29,h,h+.25)


def vertical_windows(m,a,b,h,i):
    # 在梯间端墙留两道细长窗。
    k=(a+b)*.5
    for x,y in ((a,k-1.60),(k-.32,k+.32),(k+1.60,b)):
        stone(m,x,y,-.28,h)
    for x in (k-.96,k+.96):
        m.box('Frame',x-.64,x+.64,-.19,.02,-.28,.65)
        panes(m,x-.64,x+.64,-.06,.65,h-.49,2)
        m.box('Frame',x-.64,x+.64,-.19,.02,h-.49,h)


def classroom_blinds(m,a,b,i):
    """八道横百叶。首层叶片向外下斜，间距、窗间支撑和二层对齐。"""
    for k in range(8):
        z=.20+k*.137
        if i==1:
            # 叶片的前缘向下折边，背部略高，固定玻璃独立留在百叶内侧。
            m.prism('Steel',*[
                [(a,.36,z+rise+.071),(b,.36,z+rise+.071),
                 (b,.56,z+rise),(a,.56,z+rise)] for rise in (0,.029)])
            m.box('Screen',a,b,.535,.56,z-.025,z)
        else:
            m.box('Steel',a,b,.36,.56,z,z+.072)
    mid=(a+b)/2
    m.box('Frame',mid-.024,mid+.024,.30,.43,.12,1.26 if i==1 else 1.22)


def long_side(m,f,i,h,north):
    # 首层与二层共用分格和窗间墙。南面 13 格，北面按 IMG_0027 的 16 格。
    w=f.w
    m.group(('北' if north else '南')+'面 · 窗墙与遮阳片')
    a,b=(-w+2.2,w-6.08) if north else (-w+10.38,w-7.77)
    if north:
        stone(m,-w,a,-.28,h)
    elif i==1:
        # 南面上层端部的开口平台不延伸到首层。保留此处封闭的梯间窗。
        stone(m,-w,-w+1.33,-.28,h,.38)
        ground(m,-w+1.33,-w+7.36,h)
        stone(m,-w+7.36,a,-.28,h)
    else:
        stone(m,-w,-w+1.33,-.28,h,.38)
        stone(m,-w+7.36,a,-.28,h)
        m.box('Orange',-w+1.33,-w+7.36,-.83,-.16,-.48,.19)
        m.box('Orange',-w+1.33,-w+2.33,-.16,.20,0,h)
        rail(m,-w+2.33,-w+7.36,-.31)
        if i==4:
            m.box('Stone',-w+1.33,-w+7.36,-.32,.21,h-.72,h+.28)
    vertical_windows(m,b,w,h,i)
    n=16 if north else 13
    pitch=(b-a)/n
    hi=h-(.91 if i==4 else .14)
    m.box('Stone',a,b,-.21,.73,-.28,.115)
    m.box('Panel',a,b,.73,.85,-.207,-.067)
    m.box('White',a,b,-.20,.14,.115,.78)
    m.box('Stone',a,b,-.20,.65,hi,h)
    for j in range(n):
        x=a+j*pitch
        l,r=x+.30,x+pitch-.30
        panes(m,l,r,-.064,.78,hi,3)
        m.box('Stone',x,x+.30,-.20,.66,.115,hi)
        m.box('Stone',r,x+pitch,-.20,.66,.115,hi)
        if north:
            # 三楼的金色竖片与二、四楼错位。
            reverse=(i!=3) == f.boya
            u=l+(r-l)*(.73 if reverse else .27)
            m.box('Brass',u-.067,u+.067,.05,.666,.115,hi)
            m.box('Oak',u-.071,u+.071,.664,.697,.115,hi)
            start,end=(l,u-.07) if reverse else (u+.07,r)
        else:
            start,end=l,r
            u=(r+l)/2
            m.box('Chrome',u-.046,u+.046,.01,.53,.115,hi)
        classroom_blinds(m,start,end,i)


def office(m,a,b,h):
    """诚意二层沿跑道的窗列，浅色机箱和外翻窗。"""
    n=20
    pitch=(b-a)/n
    m.box('Stone',a,b,-.2,.80,-.3,.30)
    m.box('Stone',a,b,-.2,.71,h-.24,h)
    for j in range(n):
        x=a+j*pitch
        w=pitch*.47
        m.box('Clay',x,x+w,-.2,.45,.30,h-.24)
        m.box('Oak',x+w-.067,x+w,.43,.51,.30,h-.24)
        panes(m,x+w,x+pitch,-.057,.30,h-.24,1)
        if j in (2,5,7,14,15,18):
            l,r=x+w+.044,x+pitch-.044
            m.prism('Smoke',*[[ (l,.51+t,1.18),(r,.51+t,1.18),(r,t,2.5),(l,t,2.5)]
                              for t in (.014,0)])
            for u in (l,r):
                m.beam('Frame',(u,.53,1.17),(u,.02,2.51),.047)
        if j in (4,6,12,16):
            m.box('White',x+w,x+pitch,.03,.598,.32,1.00)
            for k in range(7):
                z=.438+k*.063
                m.box('Edge',x+w+.12,x+pitch-.12,.598,.63,z,z+.028)


def side(m,f,i,h,inner):
    if inner:
        m.group(('西' if f.boya else '东')+'面 · 双桥入口与百叶')
        if i==1:
            # 两个架空开口加一组通往室内的玻璃门，柱间没有隐形封墙。
            ground(m,-31.15,31.15,h,[(-22.11,-4.1),(-1.3,1.62)])
            for x in (-21.8,-16.1,-11.86,-4.38):
                m.box('Base',x-.29,x+.29,-.40,.43,0,h)
                m.box('Steel',x-.31,x+.31,-.42,.45,0,.34)
            m.box('Steel',-22.11,-4.1,-.19,.44,h-.31,h)
            m.box('White',-1.3,1.62,-.19,.19,h-1,h)
            for x in (-1.29,1.61):
                m.box('Steel',x-.056,x+.056,-1.39,.04,0,.08)
                m.box('Steel',x-.056,x+.056,-1.39,.04,h-1.10,h-1.01)
                m.box('Clear',x-.014,x+.014,-1.355,0,.08,h-1.09)
                m.box('Steel',x-.04,x+.04,-1.39,-1.32,0,h-1.01)
                m.box('Brass',x-.058,x+.058,-1.20,-1.14,.76,1.63)
            return
        stone(m,-31.15,-26.65,-.28,h,.24)
        stone(m,27.73,31.15,-.28,h,.24)
        a=-26.65
        if i==2:
            for axis in f.links:
                b=axis-2.12
                ribbon(m,a,b,h,i)
                louvers(m,a,b,h,i)
                for x in (b-.15,axis+2.27):
                    m.box('Steel',x-.14,x+.14,-.37,.85,-.25,h)
                m.box('White',b,axis+2.12,-.31,.77,h-.34,h)
                a=axis+2.12
        ribbon(m,a,27.73,h,i)
        louvers(m,a,27.73,h,i)
    else:
        m.group(('东' if f.boya else '西')+'面 · 竖匾石墙与退廊')
        stone(m,19.35,31.15,-.28,h,.23)
        stone(m,-31.15,-25.85,-.28,h,.23)
        if i==1:
            ground(m,-25.85,6.15,h)
            for x in (6.42,19.10):
                m.box('Stone',x-.24,x+.24,-.74,.035,0,h)
            return
        m.box('Stone',6.15,19.35,-.30,.07,-.34,.17)
        m.box('Orange',6.15,19.35,.07,.13,-.35,.17)
        rail(m,6.17,19.34,-.32)
        if i==4:
            stone(m,6.15,19.35,h-.96,h,.14)
        # 退廊与北角梯厅相通，内墙止于最后一间教室的北墙。
        ribbon(m.local(y=-3.20),6.15,16.08,h,i)
        m.box('White',16.08,19.35,-3.4,-3.15,h-.39,h)
        for x in (6.15,19.35):
            m.box('Stone',x-.1,x+.1,-3.22,.03,0,h)
        if i==2 and not f.boya:
            office(m,-25.85,6.15,h)
        else:
            ribbon(m,-25.85,6.15,h,i)
            louvers(m,-25.85,6.15,h,i)
            # 贴近退廊的一端也包一排百叶。
            r=m.local(6.15,ex=(0,1),ey=(1,0))
            louvers(r,-3.2,.04,h,i)

def build(f,i,m,h):
    for sign in (-1,1):
        long_side(m.local(0,31.15*sign,ex=(f.sign,0),ey=(0,sign)),f,i,h,sign>0)
        t=m.local(f.w*sign,ex=(0,1),ey=(sign,0))
        side(t,f,i,h,sign!=f.sign)
    if i==4:
        plaque(f.base.local(f.w*f.sign,ex=(0,1),ey=(f.sign,0),prefix='F4_'),f)
