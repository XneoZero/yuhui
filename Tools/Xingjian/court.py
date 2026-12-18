"""首层球场。中心点与木地板边界取自一层标注，器材造型参考 DSC_4579。"""
from math import acos, cos, pi, sin, sqrt
from random import Random


CX,CY=1.40,6.40
# 保持原球场尺寸和两排间的空隙，以篮球中线为南北对称轴。
BAD_X=(CX-12.90,CX+12.90)
BAD_Y=(CY+8.95,CY-8.95)
FLOOR=.036
LINE=.041
COLORS={
    'floorEdge':'#AC8258', 'maple0':'#C99765', 'maple1':'#CD9C69',
    'maple2':'#D1A06C', 'maple3':'#CF9C6A', 'maple4':'#D4A46F',
    'paint':'#FFFCF3', 'hoopPad':'#1C2947', 'hoopBase':'#101B34',
    'hoop':'#EA4426', 'hoopSteel':'#C6D5E0', 'hoopNet':'#235997',
    'netCord':'#4D555E','netBase':'#E9B337',
}


def _rect(m,mat,x0,x1,y0,y1,z):
    m.face(mat,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])


def _floor(m,south):
    m.group('篮球场 / 通铺木地板')
    west,east,north=-17.74,19.15,26.98
    m.box('floorEdge',west,east,south,north,.021,FLOOR-.003)
    rng=Random(4579)
    pitch=(east-west)/238
    for i in range(238):
        x=west+i*pitch
        # 只裁去越过新墙线的板段，保留原有木纹排布。
        y=-15.90
        while y<north:
            t=min(north,y+rng.uniform(.45 if y==-15.90 else 1.65,3.32))
            if north-t<.50:
                t=north
            mat='maple'+str(rng.randrange(5))
            if t>south+.004:
                _rect(m,mat,x+.001,x+pitch-.001,max(y,south)+.002,t-.002,FLOOR)
            y=t


def _mark(m,x,y,w,h,z=LINE):
    _rect(m,'paint',x-w/2,x+w/2,y-h/2,y+h/2,z)


def _arc(m,x,y,r,start=0,end=2*pi,steps=72):
    def point(a,radius):
        return (x+radius*cos(a),y+radius*sin(a),LINE+.0005)
    for i in range(steps):
        a=start+(end-start)*i/steps
        b=start+(end-start)*(i+1)/steps
        m.face('paint',[point(a,r-.025),point(a,r+.025),point(b,r+.025),point(b,r-.025)])


def _basket_lines(m):
    m.group('篮球场 / 边线与投篮区')
    for s in (-1,1):
        _mark(m,CX+s*7.5,CY,.05,27.95)
        _mark(m,CX,CY+s*14,15.05,.05)
    _mark(m,CX,CY,15.30,.05,LINE+.0007)
    _arc(m,CX,CY,1.8)
    for s in (-1,1):
        end=CY+s*14
        hoop=CY+s*12.425
        foul=CY+s*8.20
        center=-s*pi/2
        _mark(m,CX,foul,4.95,.05)
        _arc(m,CX,foul,1.8,center-pi/2,center+pi/2,42)
        # 罚球区内半圆虚线。
        for i in range(12):
            a=center+pi/2+(i+.25)*pi/12
            _arc(m,CX,foul,1.8,a,a+pi/24,4)
        corner=acos(6.60/6.75)
        _arc(m,CX,hoop,6.75,center-pi/2+corner,center+pi/2-corner,96)
        length=1.575+sqrt(6.75**2-6.60**2)
        _arc(m,CX,hoop,1.275,center-pi/2,center+pi/2,40)
        for side in (-1,1):
            _mark(m,CX+side*6.60,end-s*(length+.025)/2,.05,length-.025)
            _mark(m,CX+side*2.45,CY+s*11.1,.05,5.75)
            _mark(m,CX+side*1.275,hoop+s*.1875,.05,.375)
            for t in (1.75,2.60,3.45,4.30):
                _mark(m,CX+side*2.55,end-s*t,.15,.05)


def _hoop(m,s):
    m.group('篮球场 / '+('北' if s>0 else '南')+'端移动篮架')

    def p(x,y,z):
        return (CX+x,CY+s*y,FLOOR+z)

    def box(mat,a,b,y0,y1,z0,z1):
        l,h=sorted([CY+s*y0,CY+s*y1])
        m.box(mat,CX+a,CX+b,l,h,FLOOR+z0,FLOOR+z1)

    def bar(mat,a,b,w):
        m.beam(mat,p(*a),p(*b),w)

    # 移动式配重座、护垫与两侧铰接支架。
    box('hoopBase',-.60,.60,15.10,17.23,0,.49)
    box('hoopPad',-.63,.63,15.04,17.08,.14,.54)
    box('hoopBase',-.64,.64,14.94,15.33,.045,.71)
    box('hoopPad',-.29,.29,14.95,15.33,.71,2.63)
    box('hoopBase',-.30,.30,14.92,15.345,2.55,2.68)
    for side in (-1,1):
        x=side*.226
        box('hoopSteel',x-.039,x+.039,15.34,15.445,.48,2.70)
        bar('hoopSteel',(x,15.38,2.65),(x,12.82,3.04),.103)
        bar('hoopSteel',(x,15.37,1.37),(x,16.73,.49),.068)
        bar('hoopSteel',(x,15.38,2.65),(x,14.62,3.17),.068)
        bar('hoopSteel',(x,14.62,3.17),(x,13.36,3.08),.065)
        bar('hoopSteel',(x,14.62,3.17),(x,14.05,2.855),.05)
        bar('hoopSteel',(x,14.20,3.14),(side*.78,12.83,3.86),.039)
        bar('hoopPad',(x,14.23,2.813),(x,12.82,3.03),.126)
    for y,z in ((15.36,1.45),(15.36,2.64),(14.62,3.17),(12.84,3.04)):
        bar('hoopSteel',(-.25,y,z),(.25,y,z),.071)
    # 篮板朝向球场。透明单面板，外框和瞄准框独立。
    panel=[p(-.89,12.8,2.92),p(.89,12.8,2.92),p(.89,12.8,3.94),p(-.89,12.8,3.94)]
    m.face('clear',panel if s>0 else panel[::-1])
    for side in (-1,1):
        x=side*.88
        box('hoopSteel',x-.021,x+.021,12.78,12.85,2.91,3.95)
        box('hoopPad',x-.04,x+.04,12.75,12.88,2.865,3.32)
        x=side*.272
        box('paint',x-.023,x+.023,12.785,12.796,3.05,3.50)
    box('hoopSteel',-.86,.86,12.78,12.85,3.91,3.95)
    box('hoopPad',-.93,.93,12.748,12.886,2.85,2.955)
    for z in (3.05,3.454):
        box('paint',-.249,.249,12.785,12.796,z,z+.046)
    box('hoop',-.085,.085,12.638,12.84,2.997,3.045)
    box('hoop',-.088,.088,12.752,12.79,2.91,3.055)

    # 红色圆管和收底的三色菱形篮网。
    x,y,z=p(0,12.425,3.039)
    def ring(i,j):
        a,b=2*pi*i/36,2*pi*j/8
        r=.236+.011*cos(b)
        return (x+r*cos(a),y+r*sin(a),z+.011*sin(b))
    for i in range(36):
        for j in range(8):
            m.face('hoop',[ring(i,j),ring(i+1,j),ring(i+1,j+1),ring(i,j+1)])
    def knot(i,j):
        a=(i+(j%2)*.5)*pi/6
        r=(.233,.203,.176,.149,.135,.145)[j]
        return (x+r*cos(a),y+r*sin(a),z-j*.083)
    for j,mat in enumerate(('paint','paint','hoop','hoop','hoopNet')):
        for i in range(12):
            for k in (i,i+2*(j%2)-1):
                m.beam(mat,knot(i,j),knot(k,j+1),.006)


def _badminton(m,location,x,y):
    m.group('羽毛球场 / '+location)
    # 柱间净宽有限，按标注缩到 5.70 米，保留双打和单打边界。
    for s in (-1,1):
        for off in (2.85,2.39):
            _mark(m,x+s*off,y,.04,13.36)
        _mark(m,x,y+s*6.70,5.74,.04,LINE+.0007)
        for off in (1.98,5.94):
            _mark(m,x,y+s*off,5.66,.04,LINE+.0007)
        _mark(m,x,y+s*4.34,.04,4.68)
        px=x+s*2.85
        m.box('netBase',px-.093,px+.093,y-.224,y+.224,FLOOR,FLOOR+.069)
        m.disk('netBase',px,y,FLOOR+.064,FLOOR+1.55,.026,12)
        m.disk('hoop',px,y,FLOOR+1.53,FLOOR+1.57,.032,12)
        for d in (-1,1):
            m.beam('netBase',(px,y+d*.20,FLOOR+.062),(px,y,FLOOR+.41),.018)

    def point(i,drop):
        t=2*i/80-1
        return x+2.85*t,y,FLOOR+1.524+.026*t*t-drop
    for i in range(1,80):
        m.beam('netCord',point(i,.01),point(i,.76),.004)
    for j in range(11):
        for i in range(0,80,10):
            drop=j*.076
            m.beam('netCord' if j else 'paint',point(i,drop),point(i+10,drop),
                   .004 if j else .012,.004 if j else .045)


def build(m,south):
    _floor(m,south)
    _basket_lines(m)
    for side in (-1,1):
        _hoop(m,side)
    for ew,x in zip(('西','东'),BAD_X):
        for ns,y in zip(('北','南'),BAD_Y):
            _badminton(m,ew+ns,x,y)
