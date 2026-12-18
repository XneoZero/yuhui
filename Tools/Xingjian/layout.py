"""按校友两张手绘图反算。图纸以左上角为原点，x=592+14.4*东，y=520-14.4*北。"""
from math import ceil
from facade import DECK
from stairs import EAST_OPENING

# x、y 为米。图中手绘的折线按墙面或扶手中心拉直。
ROOM_X=22.95
EAST_EDGE=19.25
SOUTH_EDGE=-14.17
SOUTH_ROOMS=-17.45
# 红框在东墙最北一跨，靠近尽端柱。门宽、净高由截图估算。
EAST_COURT_DOOR=(24.12,26.34)
TREAD_OPENINGS=((-17.62,-13.48),(19.58,23.66))
COLUMNS_Y=(-14.17,-7.28,-.39,6.5,13.39,20.28,26.92)
COLUMNS_X=(-17.44,-10.10,-2.76,4.58,11.92,19.25)

# 东翼红线在原图高约 757、814、907、1118 和 1489 像素处。
# 楼梯开向西廊，东西两跑共用东端的转折平台。
STORE_N=15.06
STAIR_N=13.49
STAIR_S=10.91
WC_S=5.06
LOUNGE_DIV=-5.25

def east_rooms(f):
    # 从北向南，依次给出北边、南边及西墙门洞，楼梯间西侧完全敞开。
    return (
        ('杂物间', STORE_N, STAIR_N, (13.76,14.79)),
        ('楼梯', STAIR_N, STAIR_S, None),
        ('厕所', STAIR_S, WC_S, (8.42,9.62)),
        ('美术教室' if f else '休息室1', WC_S, LOUNGE_DIV, (2.40,3.72)),
        ('音乐教室' if f else '休息室2', LOUNGE_DIV, SOUTH_EDGE, (-12.76,-11.43)),
    )

def walls(f,reference=False):
    # 名称，沿哪一轴展开，墙位，起止，门洞起止
    # 二层原有板边和舞蹈室北墙控制一层通道位置，南侧两层各自保留房间分隔。
    y=-19.14 if reference and not f else SOUTH_ROOMS
    left,middle,right=(-13.31,-.83,19.39) if f else (-12.47,1.90,18.67)
    yield ('小舞蹈教室' if f else '西会议室','x',y,left,middle,[(left+.83,left+2.25)])
    yield ('大舞蹈教室' if f else '东会议室','x',y,middle,right,[(right-2.27,right-.85)])
    for tag,u in (('西墙',left),('中隔墙',middle),('东墙',right)):
        yield ('南侧教室'+tag,'y',u,-27.10,y,[])
    rooms=east_rooms(f)
    if reference:
        # --court-only 的历史对照图保留原图中的一层隔墙。
        rooms=(('杂物间',15.06,9.92,(11.95,13.07)),
               ('北休息室',9.92,-3.03,(7.03,8.35)),
               ('南休息室',-3.03,-19.14,(-14.63,-13.30)))
    for name,north,south,door in rooms:
        yield ('东侧'+name+'北墙','x',north,ROOM_X,27.14 if name=='杂物间' else 28.85,[])
        if door:
            yield (name,'y',ROOM_X,south,north,[door])
    yield ('东侧南端','x',rooms[-1][2],ROOM_X,28.85,[])
    yield ('门垛转角','y',27.11,13.90,STORE_N,[])
    if not f and reference:
        yield ('东侧通道','y',EAST_EDGE,-16.04,27.08,[(-14.7,-12.1),(14.28,19.32)])
        yield ('南侧通道','x',-16.04,-17.87,EAST_EDGE,[(-15.9,-13.5),(14.6,17.0)])
    elif not f:
        # 东南转角两侧均为实墙。保留未改动的西南侧入口。
        yield ('东侧通道','y',EAST_EDGE,SOUTH_EDGE,27.08,[EAST_COURT_DOOR])
        yield ('南侧通道','x',SOUTH_EDGE,-17.87,EAST_EDGE,[(-15.9,-13.5)])

def slab(m):
    m.group('二层 / 南廊与教室楼板')
    def fill(a,b,c,d):
        m.box('stone',a,b,c,d,4.34,DECK-.035)
        m.box('paver',a,b,c,d,DECK-.035,DECK)
    fill(-17.86,18.15,-19.96,SOUTH_EDGE)
    fill(-17.86,18.15,-27.10,-26.78)
    fill(-17.86,-17.62,-26.78,-19.96)
    fill(-13.48,18.15,-26.78,-19.96)
    for a,b in ((-13.19,-.95),(-.71,19.28)):
        m.box('maple3',a,b,-27.05,-17.57,DECK-.01,DECK+.018)
    m.group('二层 / 东廊与东翼楼梯洞')
    # 只在新梯井内断开楼板，洞口以西保持连续，入口和南侧两梯不动。
    w,e,s,n=EAST_OPENING
    for a,b,c,d in ((18.15,29.14,-19.96,SOUTH_EDGE),(EAST_EDGE,29.14,SOUTH_EDGE,s),
                      (EAST_EDGE,w,s,n),(e,29.14,s,n),(EAST_EDGE,29.14,n,27.71),
                      (18.15,29.14,-27.71,-26.78),(18.15,19.58,-26.78,-19.96),
                      (23.66,29.14,-26.78,-19.96)):
        fill(a,b,c,d)

def partition(m,f,tag,axis,line,l,h,gaps):
    m.group(('二层 / ' if f else '一层 / ')+tag)
    floor=DECK if f else .022
    high=8.42 if f else 4.34
    def rect(mat,a,b,v,w,p,q):
        if axis=='x':
            m.box(mat,a,b,line+v,line+w,p,q)
        else:
            m.box(mat,line+v,line+w,a,b,p,q)
    def solid(a,b):
        rect('stone',a,b,-.11,.11,floor,high)
        rect('edge',a,b,-.119,.119,floor,floor+.135)
    for a,b in gaps:
        solid(l,a)
        head=floor+(2.95 if tag=='东侧通道' and (a,b)==EAST_COURT_DOOR else 2.30)
        rect('stone',a,b,-.11,.11,head+.08,high)
        rect('frame',a,b,-.124,.124,head,head+.08)
        for u in (a,b-.068):
            rect('frame',u,u+.068,-.121,.121,floor,head+.03)
        l=b
    solid(l,h)

def mirrors(m):
    for tag,a,b in (('小',-10.73,-1.33),('大',-.32,16.75)):
        m.group('二层 / '+tag+'舞蹈教室北墙镜面')
        m.box('rim',a-.05,b+.05,-17.647,-17.55,4.81,7.45)
        n=round((b-a)/1.38)
        for j in range(n):
            m.box('mirror',a+(b-a)*j/n+.006,a+(b-a)*(j+1)/n-.006,-17.667,-17.64,4.86,7.40)

def balustrade(m):
    m.group('二层 / 临场方柱')
    for x,y in ([(EAST_EDGE,t) for t in COLUMNS_Y]+[(t,SOUTH_EDGE) for t in COLUMNS_X[:-1]]):
        m.box('stone',x-.36,x+.36,y-.36,y+.36,DECK,8.54)
        m.box('stone',x-.35,x+.35,y-.35,y+.35,.022,DECK)
        m.box('hoopPad',x-.375,x+.375,y-.375,y+.375,.035,1.89)
    for label,coords,fn in [('东',COLUMNS_Y,lambda u,z:(EAST_EDGE,u,z)),
                            ('南',COLUMNS_X,lambda u,z:(u,SOUTH_EDGE,z))]:
        m.group('二层 / '+label+'廊临场栏杆')
        for a,b in zip(coords,coords[1:]):
            for z,w in ((4.8,.04),(5.82,.067)):
                m.beam('ink',fn(a+.34,z),fn(b-.34,z),w)
            n=ceil((b-a-.7)/.144)
            for i in range(1,n):
                u=a+.35+i*(b-a-.7)/n
                main=i%8==0
                m.beam('frame',fn(u,DECK if main else 4.8),fn(u,5.825),.048 if main else .024)
    m.group('二层 / 临场梁')
    m.box('stone',-17.82,19.55,SOUTH_EDGE-.32,SOUTH_EDGE+.32,7.87,8.51)
    m.box('stone',18.96,19.54,SOUTH_EDGE,27.04,7.87,8.51)

def washroom(m,f):
    """图中未指定洁具数量，隔间、台盆作独立可删的示意组。"""
    m.group(('二层' if f else '一层')+' / 厕所隔间与洗手台')
    z=DECK if f else .022
    # 走廊开口对着通道，洗手台靠北，隔间沿东侧。
    m.box('granite',23.07,28.70,WC_S+.12,STAIR_S-.12,z-.004,z+.012)
    m.box('stone',28.54,28.70,WC_S+.11,STAIR_S-.11,z,z+2.35)
    m.box('rim',23.50,26.24,10.19,10.79,z+.70,z+.80)
    m.box('mirror',23.54,26.20,10.74,10.78,z+1.04,z+1.97)
    for x in (24.27,25.47):
        m.disk('white',x,10.45,z+.80,z+.87,.212)
        m.disk('joint',x,10.45,z+.868,z+.874,.165)
        m.disk('frame',x,10.69,z+.80,z+1.0,.025,12)
        m.box('rim',x-.021,x+.021,10.52,10.71,z+.97,z+1.0)
    for j in range(3):
        y0=WC_S+.12+j*1.85
        y=y0+.925
        if j:
            m.box('rim',26.68,28.54,y0-.025,y0+.025,z+.10,z+2.05)
        for a,b in ((y0,y-.405),(y+.405,y0+1.85)):
            m.box('rim',26.67,26.73,a,b,z+.10,z+2.05)
        m.box('paver',26.70,26.74,y-.395,y+.395,z+.15,z+2.0)
        m.box('white',28.27,28.52,y-.24,y+.24,z+.03,z+.79)
        m.disk('white',28.08,y,z+.03,z+.43,.222)
        m.disk('joint',28.08,y,z+.429,z+.433,.152)

def build(m,reference=False):
    import stairs,court
    slab(m)
    for f in (0,1):
        for spec in walls(f,reference):
            partition(m,f,*spec)
        if not reference:
            washroom(m,f)
    mirrors(m)
    balustrade(m)
    court.build(m,south=-15.90 if reference else SOUTH_EDGE+.10)
    stairs.build(m,east_wing=not reference)
