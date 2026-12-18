"""行健体艺馆。地上三层，球场通顶。4450.78 ㎡为地上建筑总面积。

已知最大跨度 32.2 m，暂按短向屋盖的柱轴间距布置。柱网纵距、梁柱截面、
三层环廊和楼梯位置为表现空间关系的估计值，层高沿用既有外立面。
D2 大屏在西侧，D27 舞蹈室、D28 合唱室在二层。两室暂放南、北两翼。
DSC_4579、_MG_4886/4887 确认篮球场两侧有羽毛球场和移动网架，顶下悬挂蓝色斜板。
"""

from math import acos, cos, pi, sin, sqrt
from random import Random

from signs import label
from sports import _arc, _outline, _rect


W, E, S, N = -102.65, -66.85, 19.85, 74.15
CX, CZ = -85, 46.5
FLOOR, DECK, UPPER, ROOF = .06, 4.65, 8.95, 18.75
SPAN = 32.2
AXIS = (W+E)/2
AXES = (AXIS-SPAN/2, AXIS+SPAN/2)
FRAMES = (22, 28, 34, 40.25, 48.15, 57.8, 70)
STUDIO_W, STUDIO_E = -96.8, -80.45
WEST_RAIL, EAST_RAIL = -99.4, -75.3
BRIDGE_DOOR = (61.9, 66.1)  # 正对弘毅楼 Z=64 的露天二层桥。
COLORS = {
    'GymPad': '#17669B', 'GymEdge': '#10466F', 'GymFrame': '#ECF0F0',
    'GymGlass': '#BADBE4', 'GymLight': '#FFFFEA', 'GymTimber': '#C39362',
    'GymOak': '#BA8455', 'GymMaple': '#D5A574', 'GymBeech': '#CE9865',
    'GymLine': '#F5EFD9', 'GymRed': '#EA5338', 'ArtBoard': '#304744',
    'ArtWood': '#DEB377', 'ArtPaper': '#FAF3DB', 'ArtTeal': '#247877',
    'MdLED': '#B72433', 'GymBlack': '#202029', 'GymCloth': '#663A7A',
    'GymRiser': '#776BA1', 'GymCurtain': '#F7F1E6', 'GymCurtainFold': '#E2DAD0',
    'GymBlond': '#E8C39E', 'GymAcoustic': '#726F71',
}


def _shell(m, plane, along_z, side, lo, hi, windows, bays, lower=None, upper=None):
    """各向外墙使用同一断面。门洞处一起断开内墙、幕墙和碰撞体。"""
    def span(mat, a, b, bottom, top, near, far, solid=False):
        center, depth = (a+b)/2, plane + side*(near+far)/2
        x, z = (depth, center) if along_z else (center, depth)
        w, d = (far-near, b-a) if along_z else (b-a, far-near)
        m.box(mat, x, (bottom+top)/2, z, w, top-bottom, d, solid=solid)

    for y, ceiling, door, pitch in ((0, DECK, lower, 1.55), (DECK, UPPER, upper, 1.18)):
        runs = [(lo, hi)] if not door else [(lo, door[0]), (door[1], hi)]
        for a, b in runs:
            span('YhStone', a, b, y, ceiling, -.3, 0, True)
            span('YhPane', a, b, y+.18, ceiling-.26, 0, .13)
            span('YhReflect', a, b, ceiling-.70, ceiling-.28, .13, .153)
            span('GymGlass', a+.14, b-.14, y+(2.30 if y == 0 else 1.05),
                 ceiling-.42, -.332, -.30)
            count = max(1, round((b-a)/pitch))
            for j in range(count+1):
                u = a + j*(b-a)/count
                span('YhFascia', u-.048, u+.048, y+.16, ceiling-.22, 0, .23)
                span('YhMetal', u-.04, u+.04, y+.15, ceiling-.29, -.39, -.30)
            if y == 0:
                span('GymEdge', a, b, .06, 2.18, -.45, -.30)
                n = round((b-a)/1.15)
                for j in range(n):
                    span('GymPad', a+j*(b-a)/n+.014, a+(j+1)*(b-a)/n-.014,
                         .12, 2.14, -.515, -.45)
                # 篮架后的连续窗和东侧的浅米色护墙。发光窗嵌在深色竖梃内侧，
                # 低窗与墙垫之间保留灰色压顶，不延伸至北门净宽内。
                if not along_z:
                    for j in range(count):
                        u,v = a+j*(b-a)/count,a+(j+1)*(b-a)/count
                        span('YhFascia',u+.008,v-.008,2.17,4.3,-.411,-.34)
                        span('GymLight',u+.068,v-.068,2.24,4.19,-.427,-.411)
                        span('GymGlass',u+.068,v-.068,2.24,2.65,-.443,-.427)
                        span('YhMetal',u+.053,v-.053,2.63,2.68,-.46,-.443)
                        span('YhFascia',v-.048,v+.048,2.17,4.30,-.50,-.41)
                    span('GymFrame',a,b,2.14,2.23,-.535,-.391)
                elif side > 0:
                    span('GymAcoustic',a,b,2.18,4.32,-.413,-.39)
                    for j in range(count):
                        u,v=a+j*(b-a)/count, a+(j+1)*(b-a)/count
                        for h in (2.18,3.25):
                            span('GymCurtainFold',u+.013,v-.013,h+.012,h+1.052,-.46,-.413)
                    span('YhMetal',a,b,2.14,2.22,-.535,-.444)
        if door:
            a, b = door
            span('YhStone', a, b, y+3.24, ceiling, -.30, 0, True)
            span('YhFascia', a, b, y+3.14, y+3.62, -.37, .25)
            span('ArtTeal', (a+b)/2-.39, (a+b)/2+.39, y+3.24, y+3.53, -.415, -.37)
            span('GymLight', (a+b)/2-.23, (a+b)/2+.23, y+3.36, y+3.41, -.434, -.415)
            for p, q in ((a-.19, a), (b, b+.19)):
                span('YhFrame', p, q, y+.02, y+3.69, -.42, .32)
            if door == BRIDGE_DOOR:
                # 入口两边的玻璃门收在门洞外，桥头无横梁落地、无雨棚。
                for edge, sign in ((a,-1), (b,1)):
                    u=edge+sign*.81
                    span('YhBlue',u-.63,u+.63,y+.04,y+3.1,.24,.34)
                    for t in (-.62,.62):
                        span('Ink',u+t-.04,u+t+.04,y+.04,y+3.1,.34,.4)
                    span('FlagRed',u-.61,u+.61,y+1.38,y+1.45,.34,.355)
                    t=u-sign*.45
                    span('YhMetal',t-.027,t+.027,y+.78,y+1.76,.355,.425)
    span('YhFascia', lo, hi, DECK-.32, DECK-.02, 0, .62)
    span('YhStone', lo, hi, UPPER, 9.67, -.30, 1.21, True)
    span('YhStone', lo, hi, ROOF-1.25, ROOF, -.30, 1.34)
    # 上层大窗在格栅之间真正留空，配合檐下高窗提供采光。
    a, b = windows
    for left, right in ((lo, a), (b, hi)):
        span('YhStone', left, right, 9.67, 17.5, -.3, 0, True)
    span('YhPane', a, b, 9.67, 12.19, -.18, .13, True)
    span('YhFascia', a, b, 12.19, 12.55, -.26, 1.02)
    span('YhAmber', a, b, 12.23, 12.37, 1.02, 1.08)
    step = (b-a)/bays
    # 操场照片 DSC_0007 中的西立面为嵌入白石框的赭色深翼片，窗扇位于翼片后。
    if along_z and side < 0:
        for edge in (a-.40,b+.40):
            span('YhStone',edge-.4,edge+.4,9.66,17.52,0,1.24)
        span('YhFascia',a,b,17.37,17.5,0,1.2)
        for j in range(1, 6):
            u=lo+(a-lo)*j/6
            span('Curb',u-.009,u+.009,9.68,17.48,0,.016)
        for j in range(1, 9):
            y=9.67+j*.88
            for p,q in ((lo,a-.8),(b+.8,hi)):
                span('Curb',p,q,y,y+.018,0,.016)
    for i in range(bays):
        u = a+i*step
        span('YhAmber', u, u+.52*step, 9.67, 17.5, .14, .69)
        for edge in (u, u+.52*step-.09):
            span('YhSoffit', edge, edge+.09, 9.67, 17.5, .69, .93)
        for edge in (u, u+step/2):
            span('YhFascia', edge, edge+.085, 9.67, 17.5, -.22, .14)
        if along_z and side < 0:
            span('YhBlue',u+.52*step,u+step,12.56,14.15,-.17,-.03)
            span('YhPane',u+.52*step,u+step,15.19,15.83,-.17,-.03)
            span('YhFascia',u+.52*step,u+step,14.13,14.23,-.04,.19)
            span('YhMetal',u+.52*step,u+step,15.8,15.88,-.04,.18)
            for j in range(1,5):
                span('YhSoffit',u+j*.10*step,u+j*.10*step+.015,9.7,17.43,.69,.712)
    span('YhMetal', a, b, 15.10, 15.2, -.26, .12)
    # 从场内看到的分格浅色护墙、高侧窗及深窗洞。
    # 将格栅后方的开口分成两层，顶排留通透的采光口。
    span('YhStone',lo,hi,14.45,15.70,-.50,-.30)
    span('YhStone',lo,hi,12.19,12.62,-.54,-.30)
    span('YhStone',a,b,9.67,12.19,-.38,-.18)
    for i in range(bays):
        u=a+i*step
        span('YhStone',u,u+step*.52,12.6,17.5,-.44,.10)
        span('Curb',u,u+.026,9.67,12.19,-.395,-.38)
        span('YhMetal',u+.52*step,u+.52*step+.04,12.56,17.5,-.46,.14)
    for y in (10.47,11.28):
        span('Curb',a,b,y,y+.018,-.395,-.38)


def _roof(m):
    # 航拍可见蓝灰色四面坡屋面围合浅色设备平台。采光来自檐下侧高窗。
    def ring(w,s,e,n,y):
        return ((w,y,s),(w,y,n),(e,y,n),(e,y,s))

    outer=ring(-104,18.5,-65.5,75.5,ROOF+.22)
    inner=ring(-96.25,34.5,-77.25,65,ROOF+1.65)
    tray=ring(-96.25,34.5,-77.25,65,ROOF+.36)
    m.box('YhStone',AXIS,ROOF+.10,47,38.5,.20,57)
    for i in range(4):
        m.face('YhRoof',[outer[i-1],outer[i],inner[i],inner[i-1]])
        m.face('YhZinc',[inner[i-1],inner[i],tray[i],tray[i-1]])
        # 斜向包脊，比同坡面抬高少许。
        x,y,z=outer[i]
        u,h,v=inner[i]
        dx,dz=(v-z)*.005,(x-u)*.005
        m.face('YhFascia',[(x-dx,y+.02,z-dz),(u-dx,h+.02,v-dz),
                           (u+dx,h+.02,v+dz),(x+dx,y+.02,z+dz)])
    for mat,offset,y,height in [('YhFascia',0,.03,.34),('YhZinc',.055,.20,.08)]:
        for z in (18.5-offset,75.5+offset):
            m.box(mat,AXIS,ROOF+y,z,38.68+2*offset,height,.18)
        for x in (-104-offset,-65.5+offset):
            m.box(mat,x,ROOF+y,47,.18,height,57+2*offset)
    m.box('YhFrame',-86.75,ROOF+.28,49.75,19,.16,30.5)
    for z in (39,48,57):
        m.box('YhMetal',-88.2,ROOF+.78,z,3.8,.84,2.4)
        for x in (-89.06,-87.34):
            m.cylinder('YhFascia',x,ROOF+1.22,z,.70,.06,16)
            m.cylinder('YhMetal',x,ROOF+1.26,z,.16,.05,10)
    # 钢筋混凝土框架。屋面横梁端点落在两侧柱轴线上，板边伸至现有外檐。
    for x in AXES:
        for level in (DECK, UPPER, ROOF):
            m.box('YhStone', x, level-.54, 47, .47, .42, N-S-.60)
    for z in FRAMES:
        for x in AXES:
            m.box('YhStone', x, (ROOF+FLOOR)/2, z, .62, ROOF-FLOOR, .50, solid=True)
            m.box('GymPad', x, 1.12, z, .70, 2.11, .58)
            m.box('GymFrame', x, ROOF-1.47, z, 1.16, .32, .77)
        m.box('YhStone', AXIS, ROOF-.69, z, SPAN, 1.38, .52)
        m.box('GymFrame', AXIS, ROOF-1.45, z, SPAN, .14, .70)
    _ceiling(m)


def _ceiling(m):
    """分排吊挂的蓝色斜板与黑色吊灯，均在场地净空之上。"""
    for j in range(9):
        z = CZ + (j-4)*3.78
        m.box('YhFascia', AXIS, 17.12, z, SPAN, .12, .07)
        for col in range(7):
            x = AXIS + (col-3)*3.9
            for u in (x-1.07,x+1.07):
                m.box('YhMetal',u,17.21,z,.027,3.1,.027)
            # 局部截面沿 Z 方向倾斜，细分边条及中部折缝随板面旋转。
            def board(mat, cx, width, t, depth, offset, thickness):
                def corner(dx,d):
                    return (cx+dx,15.73+.61*d+offset,z+.79*d)
                base = [corner(s*width/2,t+r*depth/2) for s,r in
                        ((-1,-1),(-1,1),(1,1),(1,-1))]
                m.prism(mat,base,[(a,h+thickness,b) for a,h,b in base])
            board('CourtNavy',x,2.67,0,1.42,0,.072)
            for t in (-.67,0,.67):
                board('GymEdge',x,2.68,t,.036,-.035,.035)
            for u in (x-1.28,x,x+1.28):
                board('GymEdge',u,.04,0,1.40,-.039,.039)
        for x in (AXIS-9.75, AXIS-1.95, AXIS+5.85):
            m.cylinder('Ink', x, 16.86, z, .028, 3.86, 8)
            m.cylinder('Ink', x, 14.94, z, .17, .27, 10)
            m.cylinder('YhFascia', x, 14.78, z, .31, .12, 12)
            m.cylinder('GymLight', x, 14.70, z, .27, .052, 12)


def _guard(m, x0, z0, x1, z1, level=DECK):
    """临空栏杆，单块碰撞面避免角色卡在细杆之间。"""
    x, z = (x0+x1)/2, (z0+z1)/2
    w, d = max(.10, x1-x0), max(.10, z1-z0)
    m.collider(x, level+.555, z, w, 1.11, d)
    for rise in (.12, .61, 1.10):
        m.box('YhFascia', x, level+rise, z, w, .065, d)
    steps = max(1, round(max(w, d)/.30))
    for j in range(steps+1):
        m.box('YhMetal', x0+(x1-x0)*j/steps, level+.55, z0+(z1-z0)*j/steps,
              .043, 1.10, .043)


def _upper_gallery(m):
    """三层四边贯通，球场上方的矩形空间留空，东南侧另留楼梯洞口。"""
    west, east, south, north = WEST_RAIL, EAST_RAIL, 28.75, 64.45
    left, right, start, end = -72.2, -69.8, 25.5, 35.5
    for x0, x1, z0, z1 in (
        (W+.30, west, S+.30, N-.30), (west, east, S+.30, south),
        (west, east, north, N-.30), (east, left, S+.30, N-.30),
        (right, E-.30, S+.30, N-.30), (left, right, S+.30, start),
        (left, right, end, N-.30),
    ):
        m.box('YhStone', (x0+x1)/2, UPPER-.17, (z0+z1)/2,
              x1-x0, .34, z1-z0, solid=True)
    for x in (west, east):
        if x == west:
            _guard(m, x, south, x, CZ-7.4, UPPER)
            _guard(m, x, CZ+7.4, x, north, UPPER)
        else:
            _guard(m, x, south, x, north, UPPER)
        m.box('GymFrame', x, UPPER-.36, (south+north)/2, .32, .74, north-south)
    for z in (south, north):
        _guard(m, west, z, east, z, UPPER)
        m.box('GymFrame', (west+east)/2, UPPER-.36, z, east-west, .74, .32)
    for x in (left, right):
        _guard(m, x, start, x, end, UPPER)
    _guard(m, left, start, right, start, UPPER)
    # 东南侧两段各 14 级，与二层美术室北门、东西连廊错开。
    steps = 28
    rise = (UPPER-DECK)/steps
    z = start
    for i in range(steps):
        depth = 1.36 if i == 13 else .32
        height = (i+1)*rise
        mid = z+depth/2
        m.box('Curb', (left+right)/2, DECK+height/2, mid,
              right-left, height, depth, solid=True)
        m.box('YhMetal', (left+right)/2, DECK+height-.026, z+.028,
              right-left, .047, .069)
        for x in (left+.065, right-.065):
            m.box('Ink', x, DECK+height+.50, z+.11, .055, 1, .055)
            m.box('YhFascia', x, DECK+height+1, mid, .09, .10, depth)
            m.collider(x, DECK+(height+1)/2, mid, .09, height+1, depth)
        z += depth


def _gallery(m):
    # 东侧楼梯贴墙布置，梯井避开美术室及桥头正面。首段位于楼板下。
    stair_x, width = -70.1, 2.1
    left, right = stair_x-width/2, stair_x+width/2
    start, end = 56.88, 62.
    for x0, x1, z0, z1 in (
        (W+.30, WEST_RAIL, S+.30, N-.30), (EAST_RAIL, left, S+.30, N-.30),
        (right, E-.30, S+.30, N-.30), (left,right,S+.30,start), (left,right,end,N-.30),
        (WEST_RAIL, EAST_RAIL, S+.30, 25.7), (WEST_RAIL, EAST_RAIL, 66, N-.30),
        (W, W+.30, 29.8, 32.9), (E-.30, E, *BRIDGE_DOOR)
    ):
        m.box('YhStone', (x0+x1)/2, DECK-.18, (z0+z1)/2, x1-x0, .36, z1-z0, solid=True)
    _guard(m, WEST_RAIL, 25.7, WEST_RAIL, CZ-7.4)
    _guard(m, WEST_RAIL, CZ+7.4, WEST_RAIL, 66)
    _guard(m, EAST_RAIL, 25.7, EAST_RAIL, 66)
    for z in (25.7, 66):
        _guard(m, WEST_RAIL, z, STUDIO_W, z)
        _guard(m, STUDIO_E, z, EAST_RAIL, z)
    for z in (25.4, 34, 58, 66.35):
        m.box('YhStone', -99.77, 2.17, z, .64, 4.3, .69, solid=True)
        m.box('GymPad', -99.77, 1.11, z, .74, 2.10, .79)
    for z in (25, 66.5):
        for x in (-94.5, -80):
            m.box('YhStone', x, 2.17, z, .60, 4.3, .58, solid=True)
            m.box('GymPad', x, 1.11, z, .68, 2.1, .66)
    # 楼梯从北侧球场的东边上行。拦住楼板侧缘，顶部可转向桥口和北廊。
    for u in (left,right):
        _guard(m, u, start, u, end)
    _guard(m, left, start, right, start)
    # 第十四级延伸为休息平台。平台至梁底 2.088 米，下一步退到洞口北 0.54 米。
    rise = (DECK-FLOOR)/30
    z = end-10.5
    for i in range(30):
        height = (i+1)*rise
        tread = .315 if i < 13 else 1.825 if i == 13 else .28625
        m.box('Curb', stair_x, FLOOR+height/2, z+tread/2, width, height, tread, solid=True)
        m.box('YhMetal', stair_x, FLOOR+height-.026, z+.028, width, .047, .069)
        for side in (left+.06, right-.06):
            m.box('Ink', side, FLOOR+height+.5, z+.11, .055, 1.0, .055)
            m.box('YhFascia', side, FLOOR+height+1, z+tread/2, .09, .10, tread)
            m.collider(side, FLOOR+(height+1)/2, z+tread/2, .09, height+1, tread)
        z += tread


def _east_bays(m):
    """沿东内廊分开柱跨和实墙，开口处保持可见的深色栏杆。"""
    x = EAST_RAIL
    for z in (26.1,33.7,40.25,48.15,55.0,62.5,65.65):
        m.box('YhStone',x+.13,6.60,z,.66,4.02,.61,solid=True)
        m.box('GymCurtainFold',x-.218,6.60,z,.05,3.99,.56)
        for y in (5.91,7.25):
            m.box('GymAcoustic',x-.25,y,z,.024,.02,.56)
        m.box('GymFrame',x+.05,8.36,z,.9,.46,.87)
    for y in (DECK,UPPER):
        m.box('GymAcoustic',x-.176,y-.21,45.85,.08,.56,40.3)
        for j in range(28):
            m.box('GymCurtainFold',x-.24,y-.21,25.7+(j+.5)*40.3/28,
                  .08,.527,40.3/28-.024)
    # 东侧美术室临球场的一面作竖向分格，教室西门敞开。
    for a,b in ((39,50),(52.5,56)):
        n=round((b-a)/1.17)
        for i in range(n):
            z=a+(b-a)*(i+.5)/n
            m.box('YhFascia',-72.64,6.65,z,.08,2.56,(b-a)/n-.03)
            m.box('GymGlass',-72.698,6.65,z,.04,2.41,(b-a)/n-.15)
            m.box('YhFascia',-72.73,7.27,z,.025,.063,(b-a)/n-.03)


def _basket(m, direction):
    def at(distance):
        return CZ+direction*distance

    m.box('GymEdge', CX, FLOOR+.41, at(16.3), 1.25, .82, 2.50, solid=True)
    m.box('GymPad', CX, FLOOR+1.1, at(15.15), 1.30, 2.2, .46, solid=True)
    for off in (-.45, .45):
        x = CX+off
        for z0, z1 in ((15.2, 14), (17.3, 15.7)):
            pts = [(x+dx, FLOOR+.75, at(z0)+dz) for dx, dz in
                   ((-.075,-.10),(-.075,.10),(.075,.10),(.075,-.10))]
            m.prism('GymPad', pts, [(u, FLOOR+3.4, v+direction*(z1-z0)) for u, _, v in pts])
        m.box('GymEdge', x, FLOOR+3.37, at(14.33), .15, .22, 3.05)
    for w, h, y in ((1.8, 1.05, 3.425), (.59, .45, 3.275)):
        for sign in (-1, 1):
            m.box('GymFrame', CX+sign*w/2, FLOOR+y, at(12.8), .05, h, .05)
            m.box('GymFrame', CX, FLOOR+y+sign*h/2, at(12.8), w, .05, .05)
    # 篮板下沿深蓝包边，斜撑接到上框两端。
    m.box('GymEdge', CX, FLOOR+2.92, at(12.8), 1.88, .12, .11)
    for side in (-1,1):
        pts=[(CX+side*.45+dx,FLOOR+3.45,at(14.85)+dz)
             for dx,dz in ((-.031,-.031),(-.031,.031),(.031,.031),(.031,-.031))]
        m.prism('GymFrame',pts,[(x+side*.34,FLOOR+3.88,z-direction*2.03) for x,_,z in pts])
    m.box('GymRed', CX, FLOOR+3.05, at(12.69), .15, .067, .22)
    for j in range(16):
        a = j*pi/8
        m.box('GymRed', CX+.235*cos(a), FLOOR+3.05, at(12.4)+.235*sin(a),
              .031, .031, .098, yaw=-j*22.5)
        p = [(CX+.145*cos(a)+dx, FLOOR+2.64, at(12.4)+.145*sin(a)+dz)
             for dx, dz in ((-.006,-.006),(-.006,.006),(.006,.006),(.006,-.006))]
        m.prism('GymFrame', p, [(x+.09*cos(a), FLOOR+3.05, z+.09*sin(a)) for x, _, z in p])


def _badminton(m, x, z):
    """场地长边与篮球场平行。双打边线、单打边线、前后发球线及中线。"""
    for sign in (-1,1):
        for half in (3.05,2.59):
            _rect(m,'GymLine',x+sign*half,.073,z,.04,13.4)
        for end in (6.7,5.94,1.98):
            _rect(m,'GymLine',x,.074,z+sign*end,6.1,.04)
        _rect(m,'GymLine',x,.073,z+sign*4.34,.04,4.72)
    for side in (-1,1):
        u=x+side*3.05
        m.box('CourtGold',u,FLOOR+.052,z,.24,.104,.46)
        m.cylinder('CourtGold',u,FLOOR+.79,z,.031,1.54,8)
        m.cylinder('GymRed',u,FLOOR+1.55,z,.037,.06,8)
    # 细网、白色顶带，网中部比端点稍低。只用一个薄碰撞体。
    def top(t):
        return FLOOR+1.524+.026*(t/3.05)**2
    for i in range(75):
        u=i*6.1/74-3.05
        m.box('YhFascia',x+u,top(u)-.38,z,.008,.76,.008)
    for j in range(11):
        mat, h = ('GymLine',.044) if j==0 else ('YhFascia',.008)
        for i in range(6):
            a,b=6.1*i/6-3.05,6.1*(i+1)/6-3.05
            side=[(x+t,top(t)-j*.076,z+d) for t,d in ((a,-.008),(a,.008),(b,.008),(b,-.008))]
            m.prism(mat,side,[(u,y+h,v) for u,y,v in side])
    m.collider(x,FLOOR+.8,z,6.20,1.60,.11)


def _court(m):
    m.box('GymOak', -84.75, .03, 47, E-W-.6, FLOOR, N-S-.6, solid=True)
    rng = Random(47)
    for i in range(128):
        x = W+.30+(E-W-.60)*(i+.5)/128
        z = S+.30
        while z < N-.30:
            end = min(N-.30, z+rng.uniform(4.5, 8.4))
            if N-.30-end < .5:
                end = N-.30
            _rect(m, rng.choice(('GymBeech', 'GymTimber', 'GymMaple', 'GymTimber')),
                  x, .064, (z+end)/2, (E-W-.6)/128-.007, end-z-.012)
            z = end
    y = .077
    _outline(m, CX, y, CZ, 15, 28, .067)
    _rect(m, 'SportWhite', CX, y, CZ, 15, .067)
    _arc(m, 'SportWhite', CX, y, CZ, 1.8, .067, steps=48)
    for sign in (-1, 1):
        _outline(m, CX, y, CZ+sign*11.1, 4.9, 5.8, .067)
        _arc(m, 'SportWhite', CX, y, CZ+sign*8.2, 1.8, .067, steps=48)
        a = acos(6.6/6.75)
        center = -sign*pi/2
        _arc(m, 'SportWhite', CX, y, CZ+sign*12.4, 6.75, .067,
             center-pi/2+a, center+pi/2-a, 56)
        d = 1.6 + sqrt(6.75**2 - 6.6**2)
        for side in (-1, 1):
            _rect(m, 'SportWhite', CX+side*6.6, y, CZ+sign*(14-d/2), .067, d)
            for off in (1.75,2.6,3.45,4.3):
                _rect(m,'SportWhite',CX+side*2.55,y,CZ+sign*(14-off),.19,.05)
        _arc(m,'SportWhite',CX,y,CZ+sign*12.4,1.25,.05,center-pi/2,center+pi/2)
        _basket(m, sign)
        for side in (-1, 1):
            _badminton(m,CX+side*10.65,CZ+sign*7.85)


def _art_room(m):
    # 教室位置为示意。北面和西面均留入口，木柜和画框参照春风美术社照片。
    for x0, x1, z0, z1 in ((-72.6, -67.15, 39, 39.16), (-72.6, -71, 55.84, 56),
                           (-68.8, -67.15, 55.84, 56), (-72.6, -72.44, 39.16, 50),
                           (-72.6, -72.44, 52.5, 55.84)):
        m.box('GymFrame', (x0+x1)/2, 6.63, (z0+z1)/2, x1-x0, 3.96, z1-z0, solid=True)
    m.box('GymFrame', -69.875, 8.72, 47.5, 5.45, .22, 17)
    m.box('ArtBoard', -69.85, 6.30, 39.21, 3.8, 1.68, .10)
    m.box('ArtWood', -69.85, 5.43, 39.3, 3.95, .09, .22)
    for z in (41, 45, 49, 53):
        m.box('GymLight', -69.8, 8.56, z, 2.6, .10, .29)
    for i in range(11):
        z = 40.6+1.30*i
        m.box('ArtWood', -67.62, 5.14, z, .63, .98, 1.28, solid=True)
        for side in (-1, 1):
            m.box('YhSoffit', -67.95, 5.40, z+side*.075, .045, .16, .025)
        if i % 2 == 0:
            m.box('Ink', -67.59, 6.03, z, .07, .80, .92)
            m.box('ArtPaper', -67.635, 6.03, z, .024, .70, .82)
            for j, mat in enumerate(('ArtTeal', 'YhAmber', 'GymPad')):
                m.box(mat, -67.66-j*.008, 5.92+.08*j, z-.212+.21*j,
                      .012, .28+.11*j, .20)
    for z in (41.8, 44.3, 46.8, 49.3):
        for x in (-71.55, -68.78):
            m.box('ArtWood', x, 5.39, z, 1.36, .11, 1.08)
            for dx in (-.60, .60):
                m.box('YhSoffit', x+dx, 5, z, .09, .70, .91)
            m.collider(x, 5.05, z, 1.36, .80, 1.08)
            m.box('ArtPaper', x, 5.455, z+.12, .46, .015, .34, yaw=8)
            m.box('YhSoffit', x+.34, 5.46, z+.16, .013, .013, .22, yaw=-12)
            m.box('ArtWood', x, 5.10, z+.91, .41, .08, .41)
            m.box('YhSoffit', x, 4.87, z+.91, .28, .44, .28, solid=True)


def _screen(m):
    """西侧内屏朝东。参考 D2 的开学典礼画面，使用校名和简化的校园剪影。"""
    x,z = WEST_RAIL, CZ
    m.box('YhMetal', x, 6.2, z, .24, 12.4, 14.8, solid=True)
    for j in range(12):
        u = z+(j-5.5)*14.8/12
        m.box('GymEdge', x+.19, 1.13, u, .16, 2.14, 1.215)
        for k in range(5):
            m.box('YhStone', x+.15, 3.22+k*2.04, u, .088, 2.01, 1.215)
    for side in (-1, 1):
        m.box('GymFrame', x+.23, 6.19, z+side*7.12, .36, 12.38, .57, solid=True)
        m.box('GymEdge', x+.31, 1.13, z+side*7.12, .31, 2.14, .63)
    m.box('GymBlack', x+.34, 8.15, z, .31, 5.72, 9.94)
    m.box('MdLED', x+.525, 8.15, z, .065, 5.40, 9.60)
    label(m, '玉林市育辉高级中学', 'GymLight', x+.59, 8.55, z, 6.17, .63, east=True)
    for offset, width, levels in ((-2.56, 3.70, 4), (.38, 1.99, 2), (2.83, 2.62, 3)):
        height = .37*levels
        m.box('ArtTeal', x+.583, 5.66+height/2, z+offset, .06, height, width)
        for floor in range(levels):
            m.box('GymGlass', x+.623, 5.84+floor*.37, z+offset, .026, .12, width-.19)
        m.box('ArtPaper', x+.634, 5.66+height, z+offset, .06, .096, width+.15)
    m.box('ArtBoard', x+.625, 5.58, z, .11, .25, 9.56)
    # 讲台收进两场间的空当，供日常体育课使用的场地上不留典礼用长台。
    m.box('YhSoffit', x+1.32, .59, z, .56, 1.06, .91, solid=True)
    m.box('GymBlack', x+1.32, 1.17, z, .69, .14, 1.09)
    for s in (-1, 1):
        m.cylinder('GymBlack', x+1.17, 1.36, z+s*.24, .018, .25, 8)


def _studio(m, dance):
    """门在靠外廊一侧，净宽 2.4 米，原一层楼梯和上三层的梯段均在房间外。"""
    west, east = STUDIO_W, STUDIO_E
    mid, width = (west+east)/2, east-west
    front, back, direction = (24.9, 30.7, 1) if dance else (68.1, 62.3, -1)
    center, depth = (front+back)/2, abs(back-front)
    edge = 25.7 if dance else 66
    m.box('YhStone', mid, DECK-.18, (back+edge)/2, width, .36, abs(back-edge), solid=True)
    m.box('GymFrame', mid, DECK-.52, back-.25*direction, width, .32, .44)
    # 内外墙与顶棚，门楣下留足净空。墙在梁板内侧，通道不设门槛。
    for a, b in ((west, -87.2), (-84.8, east)):
        m.box('GymFrame', (a+b)/2, 6.63, front, b-a, 3.96, .15, solid=True)
    m.box('YhStone', -86, 8.07, front, 2.40, 1.08, .15, solid=True)
    for x in (-87.23, -84.77):
        m.box('YhSoffit', x, 6.09, front, .10, 2.88, .24)
    m.box('YhSoffit', -86, 7.53, front, 2.56, .10, .24)
    m.box('GymFrame', mid, 6.63, back, width, 3.96, .15, solid=True)
    # 教室背墙与场内高窗。保留原教室侧的白帘和吸声板。
    def facing(mat,x,y,w,h,offset,depth):
        m.box(mat,x,y,back+direction*(.075+offset+depth/2),w,h,depth)
    for y,h in ((DECK+.46,.92),(8.19,.84)):
        facing('GymAcoustic',mid,y,width,h,0,.051)
        for j in range(14):
            facing('GymCurtainFold',mid+(j-6.5)*width/14,y,width/14-.021,h-.03,.051,.045)
    for j in range(2):
        center_x=mid+(j-.5)*width*.5
        pitch=(width*.5-.69)/7
        for k in range(7):
            x=center_x+(k-3)*pitch
            facing('YhFascia',x,6.67,pitch,2.2,0,.046)
            facing('GymLight',x,6.67,pitch-.102,2.04,.046,.025)
            facing('GymGlass',x,5.93,pitch-.10,.56,.071,.012)
            facing('YhMetal',x,6.21,pitch,.052,.083,.035)
            facing('YhFascia',x-pitch/2,6.67,.075,2.20,.046,.095)
        facing('YhStone',center_x,5.58,width*.5-.61,.13,.070,.17)
    for x in (west+.17,mid,east-.17):
        facing('YhStone',x,6.63,.53,3.96,0,.29)
    # 两块顶紧梁底的壁柱分格，避开篮架、教室及临场环廊。
    for x in (west+.17,east-.17):
        facing('YhStone',x,2.19,.53,4.23,0,.29)
        facing('GymEdge',x,1.10,.61,2.08,.29,.08)
        m.collider(x,2.19,back+direction*.25,.61,4.23,.44)
    for x in (west, east):
        m.box('GymFrame', x, 6.63, center, .15, 3.96, depth, solid=True)
        m.box('GymBlack', x, 4.74, center, .20, .18, depth)
    m.box('GymFrame', mid, 8.63, center, width, .18, depth)
    # 顶面的筒灯和合唱室深色吸音板。
    for j in range(6):
        x = mid+(j-2.5)*2.62
        for offset in (-1.24, 1.24):
            if not dance:
                m.box('GymAcoustic', x, 8.48, center+offset, 2.10, .13, 1.68)
            m.cylinder('GymLight', x, 8.52 if dance else 8.396, center+offset, .122, .056, 12)
    if dance:
        _dance(m)
    else:
        _choir(m)


def _dance(m):
    # D27 浅木地面、整面白纱帘、浅色窗柱及角落的柜式空调。
    for j in range(32):
        _rect(m, 'ArtWood' if j%4 == 0 else 'GymBlond',
              -88.625, 4.664, 25.0+j*.18, 16.22, .177)
    for z in (26.45, 29.1):
        m.box('YhStone', -88.625, 8.46, z, 16.22, .29, .30)
    for x in (-94.06, -88.62, -83.18):
        m.box('GymGlass', x, 6.72, 30.60, 4.94, 2.84, .07)
        m.box('GymCurtain', x, 6.60, 30.50, 4.97, 3.44, .11)
        m.box('GymBlack', x, 4.78, 30.49, 5.11, .12, .13)
        for j in range(23):
            m.box('GymCurtainFold', x+(j-11)*.216, 6.61, 30.424, .066, 3.39, .069)
    for x in (-91.34, -85.90):
        m.box('YhStone', x, 6.63, 30.39, .45, 3.96, .47, solid=True)
    m.box('GymFrame', -95.74, 5.69, 29.96, .86, 2.08, .57, solid=True)
    for j in range(8):
        m.box('YhFascia', -95.74, 6.25+j*.047, 29.663, .72, .023, .03)
    m.box('GymBlack', -95.74, 6.09, 29.663, .19, .092, .03)


def _choir(m):
    # D28 彩色合唱阶梯及带紫色罩布的立式钢琴。全部为静态模型。
    for j in range(3):
        z, height = 64.48-j*.82, .18*(j+1)
        m.box('ArtTeal' if j%2 else 'GymRiser', -87.67, DECK+height/2, z,
              11.84, height, .82, solid=True)
        m.box('YhFrame', -87.67, DECK+height-.017, z+.413, 11.84, .034, .036)
        for offset in (-4.44, -1.48, 1.48, 4.44):
            m.box('YhMetal', -87.67+offset, DECK+height-.09, z+.414, .045, .16, .03)
    x, z = -94.56, 65.06
    m.box('GymBlack', x, 5.28, z, .44, 1.26, 1.56, solid=True)
    m.box('GymBlack', x+.32, 5.32, z, .43, .12, 1.56)
    m.box('GymCloth', x, 5.94, z, .54, .075, 1.66)
    for i in range(38):
        h = .13+.19*abs(sin((i+.5)*pi/19))
        u = z+(i-18.5)*.043
        m.box('GymCloth', x+.245, 5.92-h/2, u, .04, h, .043)
        m.box('ArtPaper', x+.253, 5.90-h, u, .05, .068, .04)
    for i in range(52):
        u = z+(i-25.5)*.024
        m.box('GymFrame', x+.409, 5.400, u, .225, .04, .0225)
        if i < 51 and i%7 not in (1, 4):
            m.box('GymBlack', x+.365, 5.44, u+.012, .136, .05, .012)
    for s in (-1, 1):
        m.box('ArtPaper', x+.30, 5.61, z+.16*s, .024, .36, .31)
    m.box('GymBlack', x+.94, 5.11, z, .46, .12, .79, solid=True)
    for dx in (.78, 1.10):
        m.box('YhSoffit', x+dx, 4.85, z, .072, .40, .61)


def build(m):
    m.group('Xingjian')
    for name, color in COLORS.items():
        m.color(name, color)
    m.color('SportWhite', '#FFFAE9')
    _shell(m, W, True, -1, S, N, (27.55, 57.7), 12, upper=(29.8, 32.9))
    _shell(m, E, True, 1, S, N, (25, 69), 21, upper=BRIDGE_DOOR)
    _shell(m, S, False, -1, W+.3, E-.3, (-98.85, -70.65), 14)
    _shell(m, N, False, 1, W+.3, E-.3, (-98.85, -70.65), 14, lower=(-88, -82))
    _roof(m)
    _court(m)
    _gallery(m)
    _upper_gallery(m)
    _east_bays(m)
    _art_room(m)
    _screen(m)
    _studio(m, True)
    _studio(m, False)
