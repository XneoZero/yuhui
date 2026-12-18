"""育心湖。视频 01:59–02:05 可见白石拱桥、栏杆和叠石。桥位和尺寸按轴线估放。"""
from math import cos, sin, pi, ceil
from random import Random
from terrain import AXIS_X, BASE, LAKE_WEST, LAKE_EAST, block

CX, CZ = AXIS_X, 222.
GROUND = BASE['Xingzhi']
WATER = GROUND - .31
WIDTH, CROWN = 3.8, 2.88


def railing(m, x, start, end, y0, y1, count, along_x=False):
    """石栏的扶手和栏板沿台阶斜率连续，柱头高出扶手。"""
    def pt(u,y,v=0):
        return (u,y,x+v) if along_x else (x+v,y,u)

    for i in range(count+1):
        u = start + i*(end-start)/count
        y = y0 + i*(y1-y0)/count
        for mat,w,h,b in [('YhStone',.24,1.19,.57),('YhFrame',.3,.09,1.14),
                          ('YhFrame',.261,.085,1.22),('Curb',.32,.21,.08)]:
            m.box(mat,*pt(u,y+b),w,h,w)
    for height,thickness,width in ((.47,.53,.13),(1.0,.115,.176),(.76,.066,.16)):
        low = [pt(t, y+height-thickness/2, v*width/2)
               for t,y,v in ((start,y0,-1),(start,y0,1),(end,y1,1),(end,y1,-1))]
        if not along_x:
            low.reverse()
        m.prism('YhFrame',low,[(a,b+thickness,c) for a,b,c in low])
    w,d = (end-start,.25) if along_x else (.25,end-start)
    m.collider(*pt((start+end)/2,(y0+y1)/2+.55),w,abs(y1-y0)+1.14,d)


def arch(m):
    # 两端踏步与平台由实体碰撞支撑，桥底留出一个弧形水洞。
    a,b = CX-WIDTH/2,CX+WIDTH/2
    y = GROUND+CROWN
    block(m,'YhFrame',a,b,CZ-1.4,CZ+1.4,y,y-.28)
    for sign in (-1,1):
        for i in range(16):
            z = CZ+sign*(1.6+.4*i)
            top = y-i*.18
            block(m,'YhStone',a,b,z-.2,z+.2,top,top-.24)
            m.box('YhFrame',CX,top-.014,z+sign*.18,WIDTH+.034,.038,.06)
        for f in (a+.105,b-.105):
            start,end = sorted((CZ+sign*7.8,CZ+sign*1.4))
            lo,hi = (GROUND,y) if sign<0 else (y,GROUND)
            railing(m,f,start,end,lo,hi,4)
    for f in (a+.105,b-.105):
        # 桥顶共用两坡的端柱。
        for h,depth in ((.47,.53),(.76,.066),(1,.115)):
            m.box('YhFrame',f,y+h,CZ,.165,depth,2.8)
        m.collider(f,y+.55,CZ,.25,1.14,2.8)

    def profile(d):
        top = y-.08-max(0,abs(d)-1.4)*.45
        bottom = WATER-.34+2.47*max(0,1-(d/5.55)**2)**.5
        return [(a,bottom,CZ+d),(a,top,CZ+d),(b,top,CZ+d),(b,bottom,CZ+d)]
    # 分段构造弧拱，避免在桥下留下密集的截面。
    for i in range(78):
        p,q = profile(-7.8+i*.2),profile(-7.6+i*.2)
        for j in range(4):
            m.face('YhStone' if j==0 else 'YhFrame',[p[j-1],q[j-1],q[j],p[j]])
        for x in (a-.012,b+.012):
            points = [(x,v[0][1]+h,v[0][2]) for v,h in ((p,0),(p,.195),(q,.195),(q,0))]
            m.face('YhStone' if i%4 else 'Curb',points if x>b else points[::-1])


def rock(m,rng,x,y,z,w,h,d,materials):
    """偏心的岩块与小灌木，保留水平分层的断面。"""
    n = 8
    offset = rng.uniform(0,pi)
    points = [(cos(offset-2*pi*j/n)*rng.uniform(.77,1),
               sin(offset-2*pi*j/n)*rng.uniform(.76,1)) for j in range(n)]
    rings = [[(x+dx*w*k+shift*w,y+h*(t+rng.uniform(-.058,.058)),z+dz*d*k)
              for dx,dz in points] for t,k,shift in ((-.3,.72,0),(.34,1,.05),(.85,.68,-.07))]
    for bottom,top in zip(rings,rings[1:]):
        for j in range(n):
            mat=rng.choice(materials)
            m.face(mat,[bottom[j-1],bottom[j],top[j]])
            m.face(mat,[bottom[j-1],top[j],top[j-1]])
    for j in range(n):
        m.face(materials[-1],[rings[-1][j-1],rings[-1][j],(x,y+h,z)])


def build(m):
    m.group('YuxinLake')
    for name,color in [('LakeJade','#597D70'),('LakeGleam','#88A79A'),
                       ('LakeSlate','#62665E'),('LakeRock','#958D7D'),('LakeSand','#B6AC99')]:
        m.color(name,color)
    rng=Random(125)
    m.box('LakeJade',CX,WATER-.08,CZ,LAKE_EAST-LAKE_WEST,.16,22)
    # 保留一条从南岸通到宿舍台阶的水上通路，移除旧整湖碰撞体。
    for left,right in ((LAKE_WEST,CX-WIDTH/2),(CX+WIDTH/2,LAKE_EAST)):
        m.collider((left+right)/2,GROUND+.42,CZ,right-left,1.24,22)
        for z in (210.83,233.17):
            m.box('Curb',(left+right)/2,GROUND-.08,z,right-left,.24,.4)
    for z in (212.6,231.4):
        block(m,'Paving',CX-2.02,CX+2.02,z-1.62,z+1.62,GROUND,GROUND-.62)
    for x in (LAKE_WEST-.19,LAKE_EAST+.19):
        railing(m,x,210.8,233.2,GROUND,GROUND,11)
    for z in (210.8,233.2):
        for l,r in ((LAKE_WEST,CX-37),(CX+37,LAKE_EAST)):
            railing(m,z,l,r,GROUND,GROUND,ceil((r-l)/2),True)
    arch(m)
    for i in range(124):
        x=rng.uniform(LAKE_WEST+1.5,LAKE_EAST-1.5)
        z=rng.uniform(212.2,231.8)
        m.box('LakeGleam',x,WATER+.006,z,rng.uniform(.25,1.8),.008,rng.uniform(.018,.06),rng.uniform(-9,9))
    for side in (-1,1):
        for i in range(72):
            x=CX+i-35.5+rng.uniform(-.32,.32)
            if abs(x-CX)<3.34:
                continue
            depth = 1.3+.74*cos(.42*x+side)+.32*sin(.85*x)
            z = CZ+side*(11-.52*depth)
            h = rng.uniform(.42,1.13)
            rock(m,rng,x,WATER,z,1.24,h,depth,('LakeSlate','LakeRock','LakeSand'))
            if i%3==0:
                rock(m,rng,x,GROUND+.09,z+side*.45,1.12,rng.uniform(.62,1.32),1,
                     ('Hedge','Leaf','Spring'))
            if i%5==0:
                rock(m,rng,x+.34,WATER,z-side*depth,.87,.38,.7,('LakeSlate','LakeRock'))
