"""D8、D16 书院首层横向通道和 D19 弘毅楼中庭。通道轴线和台阶数按画面估放。"""

from math import cos, pi, sin
from random import Random
from terrain import block


# 临弘毅楼的外墙法向、通道轴线、内院原有南北通道轴线。
CROSSINGS = {'Boya': (-1,121.0,90.75), 'Chengyi': (1,124.5,-84.5)}
HALF = 3.9
# 侧墙竖柱与外百叶在同一位置让出桥头。
BRIDGE_HALF = 2.24
# 低看台北端至挂匾的西北角墙。首层由此进内院，楼上是向操场敞开的廊。
CHENGYI_BAY = (138.65, 151.85)
GALLERY_DEPTH = 3.2


def west_bay(m, w, s, e, n, levels, courtyard):
    """诚意西翼与北翼共用一个退进开间，实体墙、楼板和碰撞同步分段。"""
    start, end = CHENGYI_BAY
    lo, hi = max(s,start), min(n,end)
    first, third = levels[0], sum(levels[:2])
    for a,b in ((s,lo),(hi,n)):
        if a < b:
            block(m,'YhStone',w,e,a,b,first-.3,0)
            block(m,'YhStone',w,e,a,b,sum(levels),third-.28)
    back = w+GALLERY_DEPTH
    if courtyard:
        # 门洞在看台以北，不让西侧窗墙或庭院内墙封住地面路线。
        glazing(m,e,1,s,lo,first-.3)
        block(m,'Paving',w-.64,e+.64,lo,hi,.095,0)
        for i in range(1,8):
            x=w+(e-w)*i/8
            m.box('Granite',x,.098,(lo+hi)/2,.019,.005,hi-lo)
        for z in (lo+.36,hi-.36):
            m.box('YhFascia',(w+e)/2,first-.48,z,e-w,.36,.24)
            m.box('YhFrame',(w+e)/2,first-.68,z,e-w-.5,.05,.10)
            for x in (w+.39,e-.39):
                m.box('YhStone',x,(first-.3)/2,z,.61,first-.3,.64,solid=True)
                m.box('YhFascia',x,.21,z,.67,.42,.70)
    else:
        block(m,'YhStone',back,e,lo,hi,first-.3,0)
        glazing(m,back,-1,lo,hi,first-.3)
    block(m,'YhStone',back,e,lo,hi,sum(levels),third-.28)
    for y in (third,sum(levels[:3]),sum(levels)):
        block(m,'YhFrame',w,back,lo,hi,y,y-.28)


def is_passage_side(key, side):
    return key in CROSSINGS and side == CROSSINGS[key][0]


def glazing(m, x, normal, a, b, ceiling):
    """首层玻璃分段，遇门即停。"""
    if b <= a:
        return
    mid = (a+b)/2
    m.box('YhPane',x+normal*.059,ceiling/2,mid,.118,ceiling-.30,b-a)
    m.box('YhReflect',x+normal*.131,ceiling-.61,mid,.033,.70,b-a)
    count = max(1, round((b-a)/1.56))
    for i in range(count+1):
        u = a+i*(b-a)/count
        m.box('YhFascia',x+normal*.105,ceiling/2,u,.21,ceiling,.102)
    for h in (.29,ceiling-.99):
        m.box('YhMetal',x+normal*.164,h,mid,.052,.075,b-a)


def passage(m, key, a, b, c, d, w, e, pitch):
    """仅替代临弘毅楼一翼的首层实体。其余楼层仍由 buildings.mass 构建。"""
    if key not in CROSSINGS:
        return False
    side, z, axis = CROSSINGS[key]
    if (a != w if side < 0 else c != e) or not b < z-HALF < z+HALF < d:
        return False
    ceiling = pitch-.3
    mid, width = (a+c)*.5, c-a
    outside, inside = (a,c) if side<0 else (c,a)
    for lo,hi in ((b,z-HALF),(z+HALF,d)):
        m.box('YhStone',mid,ceiling/2,(lo+hi)/2,width,ceiling,hi-lo,solid=True)
        glazing(m,inside,-side,lo,hi,ceiling)

    # 台阶实体与内外铺地衔接，保留横穿内院至原南北门洞的整条步行线。
    m.box('YhStone',mid,.12,z,width,.24,2*HALF,solid=True)
    for x,direction in ((a,-1),(c,1)):
        m.box('Granite',x+direction*.28,.06,z,.56,.12,2*HALF,solid=True)
        for dx,y in ((.02,.244),(.536,.124)):
            m.box('YhZinc',x+direction*dx,y,z,.05,.009,2*HALF)
    for p,q in ((outside+side*.56, outside+side*7.8), (inside-side*.56,axis)):
        m.box('WarmPaving',(p+q)/2,.027,z,abs(q-p),.026,5.80)
        for sign in (-1,1):
            m.box('Granite',(p+q)/2,.041,z+sign*2.76,abs(q-p),.012,.16)
    for i in range(1,9):
        m.box('Granite',a+width*i/9,.243,z,.015,.006,2*HALF-.04)

    # D8 低栏、方柱分成两列。中间保留净通道，顶梁和深色管线在头顶。
    for sign in (-1,1):
        line = z+sign*3.18
        m.box('YhFascia',mid,ceiling-.31,z+sign*1.87,width,.18,.22)
        m.box('YhFrame',mid,.39,line,width-.9,.3,.32,solid=True)
        m.box('YhStone',mid,1.23,line,width-.9,.16,.35)
        m.collider(mid,.90,line,width-.9,.82,.31)
        for i in range(9):
            m.box('YhFrame',a+.94+i*(width-1.88)/8,.846,line,.27,.62,.26)
        for x in (a+.51,mid,c-.51):
            m.box('YhStone',x,(ceiling+.24)/2,line,.68,ceiling-.24,.70,solid=True)
            m.box('YhFrame',x,.55,line,.75,.62,.77)
            for h in (1.51,2.67,3.83):
                m.box('YhMetal',x,h,line,.686,.025,.706)
    for x in (a+.51,mid,c-.51):
        m.box('YhFrame',x,ceiling-.19,z,.76,.38,2*HALF)
        m.box('YhZinc',x,ceiling-.40,z,.13,.06,2.40)
    return True


def _shrub(m, x, y, z, rx, h, rz, mat, rng):
    """树篱和景石共用略有错位的多边形截面。"""
    n = 8
    shift = rng.uniform(0,pi)
    angles = [shift+i*2*pi/n for i in range(n)]
    def ring(v,r,u):
        return [(x+rx*(u+r*sin(a)*rng.uniform(.88,1.1)), y+v*h,
                 z+rz*r*cos(a)*rng.uniform(.88,1.1)) for a in angles]
    rings = (ring(0,.75,0),ring(.39,1,-.05),ring(.78,.79,.08),ring(1,.31,.22))
    m.face(mat,rings[0][::-1])
    for lower,upper in zip(rings,rings[1:]):
        for i in range(n):
            m.face(mat,[lower[i-1],lower[i],upper[i],upper[i-1]])
    m.face(mat,rings[-1])


def garden(m):
    """在原树木周围建树池，南北中央及东西架空廊下保留通路。"""
    rng = Random(19)
    m.color('CourtSlate','#50595A')
    m.color('CourtRock','#9D8062')
    m.color('CourtSoil','#756145')
    for x,z,dx,dz in ((-14,86,8.8,11.8),(14,86,8.5,11.8),
                      (-12.1,99.8,11.6,2.3),(12.1,99.8,11.6,2.3)):
        m.box('CourtSlate',x,.26,z,dx,.52,dz,solid=True)
        m.box('YhFascia',x,.535,z,dx+.09,.085,dz+.09)
        m.box('CourtSoil',x,.584,z,dx-.27,.024,dz-.27)
        for i in range(12):
            for j in range(1 if dz<3 else 5):
                u = x+(dx-1)*(i/11-.5)
                v = z+(dz-1)*(j/4-.5) if dz>3 else z
                _shrub(m,u,.585,v,.60,rng.uniform(.32,.78),1.54 if dz>3 else .91,
                       rng.choice(('Forest','Leaf','Hedge','Spring')),rng)
        if dz>3:
            _shrub(m,x-1.15,.56,z-2.63,1.02,2.68,1.02,'CourtRock',rng)
            _shrub(m,x-.08,.56,z-2.48,.64,1.54,.81,'CourtRock',rng)
            # 两棵既有乔木的斜撑。
            trunk = -12 if x<0 else 14
            for i in range(3):
                a = i*2*pi/3
                def ring(y,r):
                    return [(trunk+r*sin(a)+u,y,z+r*cos(a)+v)
                            for u,v in ((-.06,-.06),(-.06,.06),(.06,.06),(.06,-.06))]
                m.prism('Trunk',ring(.59,1.18),ring(2.91,.20))
        else:
            # 紧靠花台的长凳和浅色墩脚。
            for k in range(-4,5):
                m.box('YhFrame',x+k*.96,.23,z-1.59,.57,.46,.57)
            m.box('YhSoffit',x,.49,z-1.59,9,.10,.74)
            m.collider(x,.27,z-1.59,9,.54,.74)
    for z in (75.2,78.1,94.6,96.3,102.7):
        m.box('Granite',0,.029,z,40,.013,.14)
    for x in (-7.7,7.7):
        m.box('Granite',x,.030,89, .14,.016,33.5)
