"""东北二层露天连桥。沿用校园东西连廊的标高和宽度，东端止于弘毅楼桥头。"""
from math import ceil

from facade import DECK, EAST_GATE, WING

# 弘毅楼西外廊在校园 X=-36.15，单体自带 5.20 米水平桥头。
WEST = WING + .68
HONGYI = 84.75 - 36.15
EAST = HONGYI - 5.20
HEIGHT = 7.50
STEPS, GOING = 18, .38
RISE = (HEIGHT - DECK) / STEPS
START = (WEST + EAST - STEPS * GOING) / 2
END = START + STEPS * GOING
S, N = EAST_GATE - 1.80, EAST_GATE + 1.80


def _strip(m, mat, x0, x1, y0, y1, z0, z1, depth):
    """上缘从 z0 到 z1 的顺坡构件，端截面铅垂，平台和梯段对缝。"""
    if z0 == z1:
        m.box(mat,x0,x1,y0,y1,z0-depth,z0)
        return
    m.prism(mat, *[[(x0,y,z0-depth),(x0,y,z0),(x1,y,z1),(x1,y,z1-depth)]
                   for y in (y0,y1)])


def _deck(m):
    m.group('连廊 / 东北两端平台与梯板')
    for a,b,h in ((WEST,START,DECK),(END,EAST,HEIGHT)):
        m.box('concrete',a,b,S,N,h-.31,h-.038)
        m.box('paver',a,b,S,N,h-.038,h)
        for i in (1,2):
            x=a+(b-a)*i/3
            m.box('joint',x-.007,x+.007,S+.012,N-.012,h,h+.002)
    for a,b,h,k in ((WEST,START,DECK,DECK),(START,END,DECK,HEIGHT),
                    (END,EAST,HEIGHT,HEIGHT)):
        _strip(m,'frame',a,b,S-.045,N+.045,h-.31,k-.31,.19)
        _strip(m,'stone',a,b,S+.015,N-.015,h-.50,k-.50,.04)

    # 梯板底随坡抬升，顶面每级铺石材并设双道防滑条。
    for i in range(STEPS):
        a,b=START+GOING*i,START+GOING*(i+1)
        z=DECK+RISE*(i+1)
        m.prism('concrete', *[[(a,y,z-RISE-.31),(a,y,z-.034),
                               (b,y,z-.034),(b,y,z-.31)] for y in (S,N)])
        m.box('granite',a,b,S,N,z-.034,z)
        for u in (.033,.059):
            m.box('edge',a+u-.006,a+u+.006,S+.08,N-.08,z,z+.002)


def _rails(m):
    m.group('连廊 / 东北桥头与梯段栏杆')
    for side in (-1,1):
        y=EAST_GATE+side*1.74
        outer=EAST_GATE+side*3.04
        # 原门前台宽 6.2 米，横栏只封住两肩，通往弘毅楼的两端敞开。
        x0=WEST-.055
        lo,hi=sorted((outer,y))
        for mat,w,t,d in (('frame',.11,1.14,.09),('rim',.09,.19,.05)):
            m.box(mat,x0-w/2,x0+w/2,lo,hi,DECK+t-d,DECK+t)
            for a,b,h,k in ((x0,START,DECK,DECK),(START,END,DECK,HEIGHT),
                            (END,EAST,HEIGHT,HEIGHT)):
                _strip(m,mat,a,b,y-w/2,y+w/2,h+t,k+t,d)
        def post(x,u,z,foot=None):
            w=.025 if foot is not None else .011
            if foot is not None:
                m.box('rim',x-.043,x+.043,u-.043,u+.043,foot,foot+.022)
            m.box('frame',x-w,x+w,u-w,u+w,z+.16 if foot is None else foot,z+1.075)
        for i in range(10):
            post(x0,y+(outer-y)*i/10,DECK,DECK if i==0 else None)
        # 东端留出弘毅楼桥头已有的首根立柱。
        for a,b,z in ((x0,START,DECK),(END,EAST,HEIGHT)):
            count=ceil((b-a)/.13)
            for i in range(1,count):
                post(a+(b-a)*i/count,y,z,z if i%8==0 or i==count-1 else None)
        for i in range(STEPS*3):
            t=(i+.5)/3
            foot=DECK+(i//3+1)*RISE if i%9==1 or i==STEPS*3-2 else None
            post(START+t*GOING,y,DECK+t*RISE,foot)


def _below(m):
    m.group('连廊 / 东北一层下廊铺装')
    # 下廊穿过弘毅楼自带的悬挑桥头，直抵西外廊。南侧中段供盖廊平接。
    a,b=WING+1.03,HONGYI
    m.box('paver',a,b,S,N,0,.026)
    for i in range(1,15):
        x=a+i*(b-a)/15
        m.box('joint',x-.006,x+.006,S,N,.026,.028)
    for y in (S+1.20,N-1.20):
        m.box('joint',a,b,y-.006,y+.006,.026,.027)

    m.group('连廊 / 东北桥墩与梁底照明')
    for x,h in ((START-.42,DECK),(END+.42,HEIGHT)):
        m.box('stone',x-.28,x+.28,S+.10,N-.10,h-.79,h-.54)
        for y in (S+.34,N-.34):
            m.box('granite',x-.23,x+.23,y-.23,y+.23,.026,.18)
            m.box('stone',x-.205,x+.205,y-.205,y+.205,.18,h-.79)
            m.box('joint',x-.209,x+.209,y-.209,y+.209,h-.88,h-.85)
    for x,h in ((WEST+1.18,DECK),(EAST-1.18,HEIGHT)):
        m.disk('rim',x,EAST_GATE,h-.595,h-.54,.178,24)
        m.disk('white',x,EAST_GATE,h-.605,h-.595,.149,24)
    for i in (4.5,13.5):
        x=START+GOING*i
        z=DECK+RISE*i-.54
        dz=.09*RISE/GOING
        _strip(m,'rim',x-.09,x+.09,EAST_GATE-.44,EAST_GATE+.44,z-dz,z+dz,.05)
        _strip(m,'white',x-.09,x+.09,EAST_GATE-.40,EAST_GATE+.40,
               z-dz-.05,z+dz-.05,.012)


def build(m):
    _deck(m)
    _rails(m)
    _below(m)
