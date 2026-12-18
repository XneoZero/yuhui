"""育心湖首层回廊。红线是屋盖轮廓，地面与台阶使用 terrain 的碰撞。"""
from math import ceil, cos, sin, pi
from random import Random
from lake import rock
from terrain import AXIS_X, BASE, LAKE_PATHS, block

SHORE = BASE['Xingzhi']
DORMS = BASE['Huilan']
SOUTH, NORTH = 205., 238.6
LOW, HIGH = SHORE + 4.05, DORMS + 3.68
ENTRY_Z = 247.
DOOR_WIDTH = 4.2


def column(m, x, z, base, top, width=.39):
    """方柱的浅色饰面、细分缝和柱脚。"""
    m.box('YhStone',x,(top+base)/2,z,width,top-base,width,solid=True)
    m.box('Curb',x,base+.12,z,width+.05,.24,width+.05)
    for i in range(1,ceil((top-base)/1.12)):
        m.box('YhMetal',x,base+i*1.12,z,width+.006,.014,width+.006)
    m.box('YhFrame',x,top-.17,z,width+.08,.32,width+.08)


def run(m, axis, line, start, end, top, rows, width=4.2):
    """rows 为每一榀横梁的里程与柱底标高。天花和压顶都不生成落脚面。"""
    def point(u, v):
        return (u,line+v) if axis=='x' else (line+v,u)

    def strip(mat, a, b, v, depth, y, height):
        x,z=point((a+b)/2,v)
        w,d=(b-a,depth) if axis=='x' else (depth,b-a)
        m.box(mat,x,y,z,w,height,d)

    strip('YhFrame',start,end,0,width,top-.18,.32)
    strip('Granite',start,end,0,width-.14,top,.05)
    for side in (-1,1):
        rim=side*(width/2-.035)
        strip('YhFascia',start,end,rim,.10,top-.15,.42)
        strip('YhZinc',start,end,rim,.15,top+.065,.055)
        strip('YhSoffit',start,end,rim,.105,top-.388,.055)
        strip('YhStone',start,end,side*(width/2-.55),.35,top-.44,.22)
    for u,base in rows:
        for side in (-1,1):
            x,z=point(u,side*(width/2-.55))
            column(m,x,z,base,top-.46)
        strip('YhStone',u-.17,u+.17,0,width-.70,top-.46,.26)
    count=max(1,round((end-start)/5.7))
    for j in range(count):
        x,z=point(start+(j+.5)*(end-start)/count,0)
        m.cylinder('HallMetal',x,top-.358,z,.19,.04)
        m.cylinder('HallLight',x,top-.386,z,.16,.028)


def clerestory(m,x,z):
    """高差处的采光带把两段屋盖接在一起，楼梯上方保持净空。"""
    h=HIGH-.34-LOW
    m.box('YhFascia',x,LOW+h/2,z,4.20,h+.10,.16)
    for i in range(5):
        m.box('YhPane',x+(i-2)*.818,LOW+h/2,z,.753,h-.18,.177)
    m.box('YhZinc',x,LOW+.06,z,4.24,.075,.23)


def paving(m, axis, line, a, b, floor, width=3.52):
    # 陶砖与浅色边条只画表面，保留既有台阶的踏步高度。
    def tile(mat, u0, u1, v0, v1, y):
        def p(u,v):
            return (u,floor+y,line+v) if axis=='x' else (line+v,floor+y,u)
        quad=[p(u0,v0),p(u0,v1),p(u1,v1),p(u1,v0)]
        m.face(mat,quad if axis=='x' else quad[::-1])
    r=width/2
    tile('Terracotta',a,b,-r,r,.044)
    for side in (-1,1):
        v=(r-.065)*side
        tile('YhStone',a,b,v-.065,v+.065,.049)
        tile('Tile',a,b,side*.56-.009,side*.56+.009,.047)
    count=round((b-a)/1.15)
    for i in range(1,count):
        u=a+(b-a)*i/count
        tile('Tile',u-.009,u+.009,-r+.13,r-.13,.048)


def dorm_passage(m, west, east, south, north, ceiling):
    """从门厅左右分流到宿舍穿堂。沿用该栋首层的局部标高。"""
    lo,hi=ENTRY_Z-DOOR_WIDTH/2,ENTRY_Z+DOOR_WIDTH/2
    block(m,'YhStone',west,east,south,lo,ceiling,0)
    block(m,'YhStone',west,east,hi,north,ceiling,0)
    mid=(west+east)/2
    span=east-west
    m.box('YhStone',mid,.028,ENTRY_Z,span,.05,DOOR_WIDTH)
    for z in (lo+.03,hi-.03):
        m.box('YhFascia',mid,.15,z,span,.30,.06)
        m.box('YhSoffit',mid,ceiling-.21,z,span,.42,.12)
    for i in range(6):
        x=west+span*(i+.5)/6
        m.box('YhFrame',x,ceiling-.11,ENTRY_Z,.28,.22,DOOR_WIDTH)
        m.cylinder('Clock',x,ceiling-.25,ENTRY_Z,.18,.065)
        m.box('YhPane',x,1.67,lo+.045,3.15,1.56,.09)
        m.box('YhSoffit',x,1.20,hi-.045,1.18,2.40,.09)
        m.box('YhMetal',x,1.77,hi-.10,.69,.67,.03)


def entrance(m):
    """桥北台阶前的共用门厅。两侧敞开，进门后能分别进入两栋宿舍。"""
    x=AXIS_X
    y=DORMS
    # 深色宽檐、白色门框和高窗。中间通道预留给南北步行线。
    m.box('YhFrame',x,HIGH+.055,238.4,19.4,.36,7.2)
    m.box('YhFascia',x,HIGH+.08,234.82,19.48,.51,.22)
    m.box('YhZinc',x,HIGH+.37,234.82,19.66,.09,.34)
    m.box('YhSoffit',x,HIGH-.19,235.79,19.27,.14,1.98)
    m.box('YhStone',x,HIGH+1.21,242.76,20.64,2.04,9.10)
    m.box('YhFascia',x,HIGH+2.27,242.76,20.74,.14,9.30)
    m.box('Ink',x,HIGH+1.09,238.15,15.5,1.09,.14)
    for i in range(16):
        m.box('YhPane',x+(i-7.5)*.96,HIGH+1.09,238.07,.863,.94,.05)
    m.box('YhFrame',x,HIGH+.02,245.16,20.7,.36,6.32)
    m.box('YhFascia',x,HIGH-.05,248.32,20.7,.42,.16)
    m.box('YhStone',x,y+.028,245.25,20.7,.05,9.94)
    for sign in (-1,1):
        for u in (4.25,8.66):
            column(m,x+sign*u,235.98,SHORE,HIGH-.2,.55)
            column(m,x+sign*u,240.96,y,HIGH-.05,.55)
        # 两侧玻璃固定扇，中间净开口 5.8 米，沿湖横廊在门前连续。
        u=x+sign*6.57
        m.box('Ink',u,y+1.7,241.68,7.34,3.40,.25,solid=True)
        for j in range(6):
            q=x+sign*(3.55+1.2*j)
            m.box('YhBlue',q,y+1.55,241.54,1.11,2.92,.06)
            m.box('YhReflect',q,y+2.53,241.50,1.11,.27,.025)
            m.box('YhMetal',q,y+1.08,241.50,1.13,.045,.033)
        m.box('Ink',x+sign*2.83,y+1.61,242.35,.15,3.22,1.51,solid=True)
        for z in (236.2,239.2,243.5,246.8):
            m.cylinder('HallLight',x+sign*2.1,HIGH-.41,z,.16,.06)
    m.box('YhFascia',x,y+3.23,241.58,6.1,.35,.28)
    for i in range(-9,10):
        m.box('YhMetal',x+i*1.10,y+.056,245.25,.014,.006,9.94)


def planting(m):
    """湖边花池、修剪树冠与南廊旁的落地灯。台阶及折廊转角留出通道。"""
    rng=Random(241)
    def tree(x,y,z,h,r):
        m.cylinder('Trunk',x,y+h*.37,z,.11,h*.74,8)
        m.collider(x,y+1.1,z,.25,2.2,.25)
        for j in range(6):
            a=j*2.4
            u,v=x+.49*r*cos(a),z+.49*r*sin(a)
            offset=.16*j
            rock(m,rng,u,y+h*.52+offset,v,.75*r,.47*r,.72*r,('Forest','Hedge','Jade'))
        rock(m,rng,x,y+h*.74,z,.86*r,.58*r,.80*r,('Hedge','Leaf','Spring'))
    for side in (-1,1):
        for u in (7,15,24,33,42):
            x=side*u
            for z in (209.14,234.74):
                m.box('Curb',x,SHORE+.085,z,7.16,.17,1.92,solid=True)
                m.box('Moss',x,SHORE+.18,z,6.94,.06,1.72)
                for j in range(-4,5):
                    rock(m,rng,x+.74*j,SHORE+.19,z+rng.uniform(-.26,.26),
                         .61,rng.uniform(.34,.74),.59,('Hedge','Jade','Spring'))
                if z>230 or u>=15:
                    tree(x,SHORE+.2,z,rng.uniform(3.35,5.65),rng.uniform(1.11,1.84))
                if z<230:
                    m.box('Ink',x+side*2.25,SHORE+.54,z-.54,.19,.82,.19)
                    m.box('Clock',x+side*2.25,SHORE+.98,z-.54,.16,.11,.16)
                    m.box('Ink',x+side*2.25,SHORE+1.06,z-.54,.29,.06,.29)
        for z in (213.5,218.2,226,230.6):
            tree(50.9*side,SHORE,z,5.1,1.65)
    # 广场与东折廊之间的几排行道树。
    for x in (64,71,79,88,98):
        for z in (178,187,202,216):
            if x==79 and z in (187,202):
                continue
            m.box('Granite',x,.064,z,2.6,.095,2.6)
            m.box('Moss',x,.12,z,2.26,.042,2.26)
            tree(x,.12,z,rng.uniform(5.8,8.3),2.28)


def build(m):
    m.group('LakeGallery')
    west,east=LAKE_PATHS
    run(m,'x',SOUTH,west-2.1,east+2.1,LOW,[(i*5.8,SHORE) for i in range(-9,10) if i])
    run(m,'z',AXIS_X,200.65,SOUTH-2.1,LOW,[])
    paving(m,'x',SOUTH,west-1.76,east+1.76,SHORE)
    paving(m,'z',AXIS_X,200.65,SOUTH-1.76,SHORE)
    # 北廊比南廊高 1.8 米。两端和门厅、宿舍穿堂处均不落柱。
    run(m,'x',NORTH,west-1.8,east+1.8,HIGH,
        [(s*u,DORMS) for s in (-1,1) for u in (13,19,25,31,37,43,51)],3.6)
    paving(m,'x',NORTH,west-1.6,east+1.6,DORMS,3.12)
    for sign,x,branch in ((-1,west,-74),(1,east,87)):
        run(m,'z',x,SOUTH+2.1,231,LOW,[(u,SHORE) for u in (208,214,219,225,230)])
        run(m,'z',x,231,NORTH-1.8,HIGH,[(231.7,SHORE)])
        clerestory(m,x,231)
        paving(m,'z',x,SOUTH+1.76,232.2,SHORE)
        # 东西两条折廊各经一段下行台阶，再沿外侧长阶上宿舍台地。
        a,b=sorted((x+sign*2.1,branch+sign*2.1))
        run(m,'x',222,a,b,LOW,[(sign*58.6,SHORE)]+[(sign*u,0) for u in range(66,abs(branch),5)])
        paving(m,'x',222,*sorted((x+sign*1.76,sign*60)),SHORE)
        paving(m,'x',222,*sorted((sign*65,branch+sign*1.76)),0)
        run(m,'z',branch,224.1,229,LOW,[(225.4,0)])
        run(m,'z',branch,229,236.8,HIGH,[(231,1.42),(236,3.18)])
        clerestory(m,branch,229)
        paving(m,'z',branch,223.76,227,0)
    run(m,'z',-74,236.8,241.85,HIGH,[(239.8,DORMS)])
    run(m,'x',NORTH,84.9,131.25,HIGH,[(u,DORMS) for u in (91,97,103,109,115,121,127)],3.6)
    paving(m,'x',NORTH,85.24,131.25,DORMS,3.12)
    # 博雅西北角至湖东南角。
    run(m,'z',east,161.3,SOUTH-2.1,LOW,[(162,0)]+[(u,SHORE) for u in range(168,203,6)])
    paving(m,'z',east,166,SOUTH-1.76,SHORE)
    # 向湖长凳，位于两列柱外，不占据通道。
    for x in (-38,-21,21,38):
        for u in (-1.25,1.25):
            m.box('Brick',x+u,SHORE+.20,207.2,.33,.4,.54)
        m.box('YhSoffit',x,SHORE+.46,207.2,3.2,.12,.58,solid=True)
        m.box('YhSoffit',x,SHORE+.8,206.95,3.2,.64,.09,solid=True)
    entrance(m)
    planting(m)
