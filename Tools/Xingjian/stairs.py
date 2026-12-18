"""体艺馆南端两座折返楼梯和东翼楼梯。按手绘图确定方向，梯级数与栏杆尺寸为估值。"""
from math import ceil, hypot


SOUTH, NORTH = -26.78, -19.96
GROUND, DECK = .022, 4.65
MID = (GROUND + DECK) / 2
STEPS, GOING = 15, .31
RISE = (MID - GROUND) / STEPS
TURN = NORTH - STEPS * GOING
EAST_OPENING = (23.10, 28.60, 11.07, 13.33)
EAST_STEPS, EAST_GOING = 14, .29
EAST_TURN = EAST_OPENING[0] + EAST_STEPS * EAST_GOING


def _flight(m, x0, x1, start, direction, level, steps=STEPS, going=GOING):
    """梯板底面沿踏步坡度上升，最下端与首层地坪齐平。"""
    rise = (MID - GROUND) / steps
    for i in range(steps):
        a = start + direction * going * i
        b = a + direction * going
        y0, y1 = sorted((a, b))
        top = level + rise * (i + 1)
        bottom_a = max(GROUND, top - rise - .16)
        bottom_b = max(GROUND, top - .16)
        section = [(a, bottom_a), (b, bottom_b), (b, top-.034), (a, top-.034)]
        if direction < 0:
            section.reverse()
        m.prism('stone', *[[(x, y, z) for y, z in section] for x in (x0, x1)])
        m.box('granite', x0-.004, x1+.004, y0, y1, top-.034, top)
        for u in (.032, .057):
            y = a + direction * u
            m.box('edge', x0+.045, x1-.045, y-.006, y+.006, top-.004, top+.002)


def _post(m, x, y, base, cap, main):
    w = .022 if main else .009
    if main:
        m.box('rim', x-.04, x+.04, y-.04, y+.04, base, base+.022)
    m.box('frame', x-w, x+w, y-w, y+w, base+.005, cap)


def _slope_rail(m, x, start, direction, level, steps=STEPS, going=GOING):
    # 栏杆以每级的中心线为定位基准。首末两根立柱均落在踏步上。
    rise = (MID - GROUND) / steps
    end = start + direction * steps * going
    high = level + rise * steps
    for offset, width in ((1.08, .052), (.25, .026)):
        m.beam('frame', (x, start, level+offset), (x, end, high+offset), width)
    for i in range(steps * 3):
        t = (i+.5)/3
        main = i % 9 == 1 or i == steps*3-2
        z = level + t * rise
        foot = level + (i//3+1) * rise if main else z+.24
        _post(m, x, start + direction*t*going, foot, z+1.08, main)


def _rail(m, path, floor):
    """折线护栏，转角共用一根立柱。"""
    for i, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
        length = hypot(u-x, v-y)
        for offset, width in ((1.08, .052), (.12, .026)):
            m.beam('frame', (x, y, floor+offset), (u, v, floor+offset), width)
        count = ceil(length/1.10)
        spacing = ceil(length/count/.115)
        n = count * spacing
        for k in range(n + (i == len(path)-2)):
            t = k/n
            main = k % spacing == 0
            _post(m, x+(u-x)*t, y+(v-y)*t, floor if main else floor+.11,
                  floor+1.08, main)


def _stair(m, name, left, right):
    mid = (left + right) / 2
    a, b, c, d = left+.018, mid-.052, mid+.052, right-.018
    m.group(name + '梯段与休息平台')
    _flight(m, a, b, NORTH, -1, GROUND)
    _flight(m, c, d, TURN, 1, MID)
    m.box('stone', a, d, SOUTH+.012, TURN, MID-.21, MID-.035)
    m.box('paver', a, d, SOUTH+.012, TURN, MID-.035, MID)
    for x in (mid-1, mid, mid+1):
        m.box('joint', x-.004, x+.004, SOUTH+.02, TURN-.01, MID-.005, MID+.002)

    m.group(name + '梯段扶手')
    x0, x1, x2, x3 = a+.073, b-.07, c+.07, d-.073
    for x in (x0, x1):
        _slope_rail(m, x, NORTH, -1, GROUND)
    for x in (x2, x3):
        _slope_rail(m, x, TURN, 1, MID)
    back = SOUTH+.095
    _rail(m, [(x0, TURN), (x0, back), (x3, back), (x3, TURN)], MID)
    _rail(m, [(x1, TURN), (x2, TURN)], MID)

    m.group(name + '二层洞口护栏')
    # 留出东半幅的二层出口，北侧的护栏只跨过下方的第一跑。
    w, e, s, n = left-.052, right+.052, SOUTH-.052, NORTH+.052
    _rail(m, [(x2, n), (w, n), (w, s), (e, s), (e, n), (x3, n)], DECK)
    for x in (x2, x3):
        m.beam('frame', (x, NORTH, DECK+1.08), (x, n, DECK+1.08), .052)


def _east_wing(m):
    """局部坐标 (北, 西, 高)。旋回校园坐标后，北跑向东上，南跑向西上。"""
    from model import Model
    local = Model()
    west, east, south, north = EAST_OPENING
    mid = (south+north)/2
    a,b,c,d = south+.018,mid-.046,mid+.046,north-.018
    turn = EAST_TURN
    name = '双跑楼梯 / 东翼'
    local.group(name+'梯段与休息平台')
    _flight(local, c, d, -west, -1, GROUND, EAST_STEPS, EAST_GOING)
    _flight(local, a, b, -turn, 1, MID, EAST_STEPS, EAST_GOING)
    local.box('stone', a, d, -east, -turn, MID-.21, MID-.035)
    local.box('paver', a, d, -east, -turn, MID-.035, MID)

    local.group(name+'梯段扶手')
    y0, y1, y2, y3 = a+.052, b-.052, c+.052, d-.052
    for y in (y2,y3):
        _slope_rail(local, y, -west, -1, GROUND, EAST_STEPS, EAST_GOING)
    for y in (y0,y1):
        _slope_rail(local, y, -turn, 1, MID, EAST_STEPS, EAST_GOING)
    back = -east+.08
    _rail(local, [(y0,-turn),(y0,back),(y3,back),(y3,-turn)], MID)
    _rail(local, [(y1,-turn),(y2,-turn)], MID)

    # 刚体旋转保持面绕序不变，剖切由外层模型在世界坐标中执行。
    for group,faces in local.groups.items():
        m.group(group)
        for mat,pts in faces:
            m.face(mat,[(-v,u,z) for u,v,z in pts])

    m.group(name+'二层洞口护栏')
    # 两侧紧邻实墙，二层只在西侧第一跑上方和东侧玻璃幕墙前补护栏。
    x = west-.055
    _rail(m, [(x,y1),(x,north)], DECK)
    _rail(m, [(east+.05,south),(east+.05,north)], DECK)
    m.beam('frame', (west,y1,DECK+1.08), (x,y1,DECK+1.08), .052)


def build(m,east_wing=True):
    _stair(m, '双跑楼梯 / 西侧', -17.62, -13.48)
    _stair(m, '双跑楼梯 / 东侧', 19.58, 23.66)
    if east_wing:
        _east_wing(m)
