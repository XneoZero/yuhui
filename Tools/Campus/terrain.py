"""地坪相对顺序由校友确认，米数为暂定值。建筑、地面和二层接口共用。"""
from math import ceil, sin, pi, exp

# 南门中心为原点，+Z 指向宿舍区。湖岸与台地共用同一开口。
AXIS_X = 0.
LAKE_WEST, LAKE_EAST = AXIS_X - 48.5, AXIS_X + 48.5
LAKE_PATHS = (AXIS_X - 55, AXIS_X + 55)

BASE = dict(Hongyi=0, Chengyi=0, Boya=0, Xingjian=0, Mingde=0, Library=0,
            Xingzhi=1.8, Huilan=3.6, Jinsong=3.6, Siyuan=3.6,
            Xingui=5.1, Xianzhu=6.6)
RED = (-68, 0, 182)
GREY = (-241, BASE['Xianzhu'], 275)


def back_hill(x,z):
    """03:57 从跑道向北望，西墙顺坡抬高，在贤竹左侧收成一道山脊。"""
    def ease(u):
        u=max(0.,min(1.,u))
        return u*u*(3-2*u)
    terrace=6.6-1.5*ease((x+164)/8)
    t=max(0.,min(1.,(z-205)/32))
    west=ease((-x-216)/23)
    along=max(0.,min(1.,(z-155)/82))
    base=terrace*(t+west*(along-t))
    ridge=13.1*west*along*sin(pi*along)
    shoulder=4.5*exp(-((x+225)/14)**2)*ease((z-202)/12)
    hillocks=1.72*exp(-((x+173)/10)**2)+1.1*exp(-((x+110)/11)**2)
    return base+ridge+(shoulder+hillocks)*sin(pi*t)


def grade(x,z):
    if -258 <= x < 184 and 237 <= z <= 316.5:
        return BASE['Xianzhu' if x < -160 else 'Xingui' if x < -90 else 'Huilan']
    if (-60 <= x <= 60 and 166 <= z < 237) or (-48 <= x <= 53 and 142 <= z < 166):
        return BASE['Xingzhi']
    if -260 <= x < -90 and 155 < z < 237:
        return back_hill(x,z)
    return 0


def block(m, mat, left, right, south, north, top, bottom=-.01, solid=True):
    m.box(mat,(left+right)/2,(top+bottom)/2,(south+north)/2,
          right-left,top-bottom,north-south,solid=solid)


def steps(m, axis, start, end, line, width, y0, y1):
    count = max(1,ceil(abs(y1-y0)/.17))
    length = (end-start)/count
    for i in range(count):
        l,r=sorted([start+length*i,start+length*(i+1)])
        a,b=line-width/2,line+width/2
        height=y0+(y1-y0)*(i+1)/count
        block(m,'Curb',*( (l,r,a,b) if axis=='x' else (a,b,l,r) ),height)


def create(m):
    m.group('Terraces')
    # 育心湖留出下沉水面，湖边地坪与行知书院衔接。
    for key,l,r,s,n in [('Xingzhi',-48,53,142,166),('Xingzhi',-60,60,166,211),
                        ('Xingzhi',-60,LAKE_WEST,211,233),('Xingzhi',LAKE_EAST,60,211,233),
                        ('Xingzhi',-60,60,233,237),
                        ('Huilan',-90,184,237,316.5),
                        ('Xingui',-160,-90,237,316.5),
                        ('Xianzhu',-258,-160,237,316.5)]:
        h=BASE[key]
        block(m,'Granite',l,r,s,n,h-.09)
        block(m,'Paving',l,r,s,n,h,h-.09)
    # 主轴、两侧绕行路线，以及宿舍间的横向联络阶。
    steps(m,'z',137,142,AXIS_X,11,0,1.8)
    for x in (-42,45):
        steps(m,'z',136,142,x,7,0,1.8)
    steps(m,'z',233.5,237,AXIS_X,6.8,1.8,3.6)
    for x in LAKE_PATHS:
        steps(m,'z',232.2,237,x,6.8,1.8,3.6)
    # 东西折廊先下台地，北转后经长阶上宿舍或食堂。博雅一端单独接上南廊。
    for side in (-1,1):
        steps(m,'x',65*side,60*side,222,4.2,0,BASE['Xingzhi'])
    steps(m,'z',161.3,166,LAKE_PATHS[1],4.2,0,BASE['Xingzhi'])
    for x in (-74,87,144):
        steps(m,'z',227,237,x,9,0,3.6)
    for z in (244,284):
        steps(m,'x',-85.75,-90,z,5,3.6,5.1)
        steps(m,'x',-154,-160,z,5,5.1,6.6)
    for x in (-45,50):
        block(m,'Moss',x-3,x+3,151,197,1.83,1.8,False)
    for x in (-128,-204,-46,46):
        h=grade(x,278)
        block(m,'Turf',x-8,x+7,271,287,h+.018,h,False)
    # 草坡与小道共用一张三角网，Unity 以同一网格作静态碰撞。
    m.group('Tongde')
    def point(x,z):
        return (x,back_hill(x,z)+.036,z)
    xs=sorted({*range(-260,-89,2),-201,-195,-130,-124})
    for l,r in zip(xs,xs[1:]):
        for z in range(155 if l<-216 else 205,237,2):
            mat='Verge' if r<=-218 else 'Turf'
            if z>=205 and (-201<=l<-195 or -130<=l<-124):
                mat='WarmPaving' if z%8!=3 else 'Paving'
            a,b,c,d=point(l,z),point(l,z+2),point(r,z+2),point(r,z)
            m.face(mat,[a,b,c])
            m.face(mat,[a,c,d])
    # 00:39 和 03:57 的白墙随山脊逐段升起，灰色压顶与短柱连续转折。
    m.group('Roads')
    for i in range(40):
        z=155+4.1*i
        a,b=back_hill(-260,z),back_hill(-260,z+4.1)
        h=max(a,b)+1.77
        m.box('YhFrame',-260,h/2,z+2.05,.51,h,4.10,solid=True)
        m.box('YhFascia',-260,h+.08,z+2.05,.76,.16,4.10)
        m.box('YhFrame',-260,h/2+.13,z,.74,h+.26,.44)
        m.box('YhFascia',-260,h+.32,z,.84,.12,.6)
