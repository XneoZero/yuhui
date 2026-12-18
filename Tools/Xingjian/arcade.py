"""东南门廊、广场西侧盖廊和可独立移动的对接段。坐标均相对主馆。"""
from math import ceil
from facade import WING

# 南门视频 e5bc 1.8–5.5 秒可见雨棚靠南端石材转角收边。平面取自校园总图。
SOUTH,NORTH=-21.75,-7.75
INNER,OUTER=WING-.72,WING+10.5
PORCH_Z, COPING = 4.04,5.23
PAVING=.026
# 校园坐标向东、向北偏移。总图左上角为原点，每像素约 0.5 m。
ORIGIN=(-84.75,47.)
AXIS,HALF=37.25,1.8
LEFT,RIGHT=AXIS-HALF,AXIS+HALF
TURN=-30.5
GUARD=57.25
LOBBY,LANDING=.55,65.89
T_JOINT=15.20
POST_X=(29.99,39.04)
POST_Y=(SOUTH+1.14,NORTH-1.14)

def stone_post(m,x,y,w,top):
    r=w/2
    m.box('edge',x-r-.02,x+r+.02,y-r-.02,y+r+.02,PAVING,.165)
    m.box('stone',x-r,x+r,y-r,y+r,.165,top)
    for z in (1.13,2.17,3.21):
        m.box('joint',x-r-.003,x+r+.003,y-r-.003,y+r+.003,z,z+.014)

def light(m,x,y,h):
    m.disk('rim',x,y,h-.034,h,.165,24)
    m.disk('white',x,y,h-.042,h-.034,.139,24)

def tiles(m,a,b,s,n,top=PAVING):
    m.box('granite',a,b,s,n,0,top-.009)
    m.box('paver',a,b,s,n,top-.009,top)
    # 一体铺地，细灰缝在交点处错开高度。
    for k in (0,1):
        l,r=(a,b) if not k else (s,n)
        bays=round((r-l)/1.2)
        for i in range(1,bays):
            u=l+(r-l)*i/bays
            if k:
                m.box('joint',a,b,u-.006,u+.006,top,top+.0016)
            else:
                m.box('joint',u-.006,u+.006,s,n,top,top+.0012)

def portico(m):
    a,b,s,n=INNER,OUTER,SOUTH,NORTH
    m.group('东南门廊 / 门前石材平台')
    tiles(m,a,b,s,n)
    # 东、南、北三侧都可进入。南北廊的地坪与门前平台齐平。
    for x in (a+1.16,a+1.30,LEFT-.33,LEFT-.19,b-.38,b-.22):
        m.box('edge',x-.032,x+.032,s,n,.028,.031)
    m.group('东南门廊 / 广场侧宽阶')
    # 只在外侧下落，南北通道与门槛处不设台阶。踏步级数按航拍浅色条带估放。
    for i in range(3):
        x,h=b+.39*i,PAVING-i*.12
        m.box('granite',x,x+.39,s+.08,n-.08,-.36,h-.032)
        m.box('stone',x,x+.39,s+.08,n-.08,h-.032,h)
        for dx in (.315,.345):
            m.box('edge',x+dx,x+dx+.011,s+.16,n-.16,h,h+.002)
    m.box('granite',b+1.17,b+1.60,s+.08,n-.08,-.36,PAVING-.36)
    m.box('concrete',b-.16,b,s+.08,n-.08,-.36,0)
    m.group('东南门廊 / 石材方柱')
    for x in POST_X:
        for y in POST_Y:
            stone_post(m,x,y,.57,PORCH_Z)
            m.box('stone',x-.33,x+.33,y-.33,y+.33,PORCH_Z-.095,PORCH_Z+.02)
    m.group('东南门廊 / 平顶与檐下灯')
    # 门廊高于两边的窄廊。吊顶为整片浅色分格板，雨棚上方保留凹下的平屋面。
    m.box('stone',a,b,s,n,PORCH_Z,4.28)
    m.box('concrete',a+.04,b-.04,s+.04,n-.04,4.28,4.76)
    for i in range(1,8):
        x=a+i*(b-a)/8
        m.box('joint',x-.006,x+.006,s+.18,n-.18,PORCH_Z-.002,PORCH_Z)
    for i in range(1,11):
        y=s+i*(n-s)/11
        m.box('joint',a+.18,b-.18,y-.006,y+.006,PORCH_Z-.003,PORCH_Z)
    for x in (a+2.12,a+4.91,a+7.70):
        for j in (1.5,4,7,9.5):
            light(m,x,s+j*(n-s)/11,PORCH_Z)
    m.box('joint',a+.13,b-.13,s+.13,n-.13,4.76,4.775)
    for i in range(5):
        x=a+.20+i*(b-a-.40)/5
        for j in range(6):
            y=s+.20+j*(n-s-.4)/6
            m.box('concrete',x+.008,x+(b-a-.4)/5-.008,y+.008,y+(n-s-.4)/6-.008,4.774,4.792)
    for x in (a+.53,b-.53):
        for y in (s+.50,n-.50):
            m.box('lead',x-.12,x+.12,y-.12,y+.12,4.792,4.799)
            for j in range(-2,3):
                u=x+.045*j
                m.box('rim',u-.009,u+.009,y-.11,y+.11,4.799,4.806)
    m.group('东南门廊 / 深灰金属包边与压顶')
    # 三道金属板的横缝连续绕过两个外角。靠幕墙一面单独封水。
    m.box('frame',a,a+.20,s,n,4.75,COPING-.18)
    for lo,hi,d,axis,sign in ((a,b,s,0,-1),(a,b,n,0,1),(s,n,b,1,1)):
        def strip(mat,l,h,z,t,v,w):
            p,q=sorted((d+sign*v,d+sign*w))
            m.box(mat,*((p,q,l,h) if axis else (l,h,p,q)),z,t)
        strip('ink',lo,hi,PORCH_Z-.018,COPING,-.18,0)
        strip('rim',lo-.018,hi+.018,COPING,COPING+.05,-.20,.038)
        strip('lead',lo,hi,PORCH_Z-.034,PORCH_Z,-.21,.031)
        bays=round((hi-lo)/1.75)
        for i in range(bays):
            l=lo+(hi-lo)*i/bays
            for j in range(3):
                z=PORCH_Z+j*(COPING-PORCH_Z)/3
                strip('frame',l+.006,l+(hi-lo)/bays-.006,z+.008,z+(COPING-PORCH_Z)/3-.008,-.01,.025)

def span(m,a,b,s,n,along_x,stations,omit=()):
    """矩形净段。平台与相邻段各自只做到分界线，端口无横向封板、栏杆。"""
    lo,hi=(a,b) if along_x else (s,n)
    l,r=(s,n) if along_x else (a,b)
    def rect(mat,p,q,u,v,z,h):
        m.box(mat,*((p,q,u,v) if along_x else (u,v,p,q)),z,h)
    rect('white',lo,hi,l,r,3.49,3.70)
    rect('frame',lo,hi,l,r,3.70,3.92)
    rect('joint',lo,hi,l+.09,r-.09,3.92,3.96)
    for side,mid in enumerate((l+.09,r-.09)):
        rect('lead',lo,hi,mid-.09,mid+.09,3.92,4.03)
        rect('rim',lo,hi,mid-.09,mid+.09,4.03,4.05)
        mid+=.19 if side==0 else -.19
        rect('stone',lo,hi,mid-.17,mid+.17,3.23,3.49)
        for u in stations:
            if (u,side) not in omit:
                x,y=(u,mid) if along_x else (mid,u)
                stone_post(m,x,y,.405,3.27)
    for u in stations:
        rect('stone',u-.16,u+.16,l+.11,r-.11,3.23,3.49)
    pts=[lo]+list(stations)+[hi]
    for p,q in zip(pts,pts[1:]):
        if q-p>1.5:
            x,y=((p+q)/2,(l+r)/2) if along_x else ((l+r)/2,(p+q)/2)
            light(m,x,y,3.49)
    for i in range(1,ceil((hi-lo)/2)):
        x=lo+i*(hi-lo)/ceil((hi-lo)/2)
        rect('edge',x-.009,x+.009,l+.18,r-.18,3.96,3.965)

def covered(m):
    a,b=LEFT,RIGHT
    m.group('连廊 / 门廊往北接桥下')
    tiles(m,a,b,NORTH,T_JOINT)
    span(m,a,b,NORTH,T_JOINT,False,(-6.12,-1.55,2.65,8.53,14.38))
    m.group('连廊 / 门廊往南接校门')
    tiles(m,a,b,TURN-HALF,SOUTH)
    span(m,a,b,TURN-HALF,SOUTH,False,(TURN-HALF+.28,TURN+HALF-.28,-23.26))
    m.group('连廊 / 南折段预留门卫接口')
    tiles(m,b,GUARD,TURN-HALF,TURN+HALF)
    span(m,b,GUARD,TURN-HALF,TURN+HALF,True,(44.6,50.60,56.59))
    m.group('连廊 / 横廊接弘毅楼南门厅')
    # 挑高门厅平台比体艺馆门外高 0.754 m。六步在弘毅楼一端收高。
    s,n=LOBBY-HALF,LOBBY+HALF
    start=LANDING-3.8
    span(m,b,LANDING,s,n,True,(44.25,50.05,55.80,61.55))
    tiles(m,b,start,s,n)
    for i in range(6):
        x=start+i*.4
        z=PAVING+(.78-PAVING)*(i+1)/6
        m.box('granite',x,x+.4,s,n,0,z-.034)
        m.box('stone',x,x+.4,s,n,z-.034,z)
        for dx in (.035,.062):
            m.box('edge',x+dx,x+dx+.012,s+.05,n-.05,z,z+.002)
    tiles(m,start+2.4,LANDING,s,n,.78)

def sockets():
    # 各断面的中心设在完成面。所有坐标保留同一个主馆原点，便于逐段替换。
    from bridge import EAST,HEIGHT,HONGYI
    from facade import EAST_GATE
    for name,x,y,z in (('弘毅楼西侧二层桥头',EAST,EAST_GATE,HEIGHT),
                       ('弘毅楼西侧架空层',HONGYI,EAST_GATE,PAVING),
                       ('弘毅楼南门厅平台',LANDING,LOBBY,.78),
                       ('南校门方向预留',GUARD,TURN,PAVING)):
        yield dict(name=name,local_ENU=[round(v,4) for v in (x,y,z)],
                   campus_ENU=[round(v,4) for v in (x+ORIGIN[0],y+ORIGIN[1],z)],
                   width=2*HALF,outward='+E')
