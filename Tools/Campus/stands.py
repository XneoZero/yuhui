"""行健体艺馆西立面附属物。跑道面为零标高，台阶自西向东上升。"""

from math import cos, hypot, pi, sin


GYM, STAGE = 4.65, 2.10
WALL = -102.65
TOWER_X, TOWER_Z = -110.25, 61.0


def _dial(m):
    """钟面朝操场。局部横轴向南，12 点在正上方。"""
    def face(mat, offset, uv):
        m.face(mat, [(TOWER_X-offset, 22.6+v, TOWER_Z-u) for u, v in uv])

    def disk(mat, offset, radius, sides=64):
        face(mat, offset, [(radius*sin(2*pi*i/sides), radius*cos(2*pi*i/sides))
                           for i in range(sides)])

    def stroke(offset, a, b, width, mat='Ink'):
        dx, dy = b[0]-a[0], b[1]-a[1]
        f = width / (2*hypot(dx, dy))
        face(mat, offset, [(x-s*dy*f, y+s*dx*f)
                           for (x, y), s in ((a, 1), (b, 1), (b, -1), (a, -1))])

    disk('Ink', .060, 1.69)
    disk('Clock', .075, 1.53)
    disk('Ink', .09, 1.14)
    disk('Clock', .105, 1.07)
    letters = {
        'I': [(0, 1, 0, -1)],
        'V': [(-1, 1, 0, -1), (0, -1, 1, 1)],
        'X': [(-1, 1, 1, -1), (-1, -1, 1, 1)],
    }
    numerals = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')
    for i, text in enumerate(numerals):
        a = i*pi/6
        def at(u, v):
            return u*cos(a) + v*sin(a), v*cos(a) - u*sin(a)
        for j, ch in enumerate(text):
            mid = (j - (len(text)-1)/2)*.16
            for x1, y1, x2, y2 in letters[ch]:
                stroke(.12, at(mid+x1*.062, 1.335+y1*.165),
                       at(mid+x2*.062, 1.335+y2*.165), .045)
    for a, length, width, depth in ((-pi/4, .78, .105, .145), (7*pi/6, 1.24, .075, .16)):
        stroke(depth, (-.22*sin(a), -.22*cos(a)), (length*sin(a), length*cos(a)), width)
    disk('Ink', .175, .15, 24)
    disk('Gold', .19, .055, 16)


def _tower(m, label):
    m.group('ClockTower')
    x, z = TOWER_X, TOWER_Z
    m.box('YhStone', (WALL+x)/2, (GYM+28.15)/2, z, WALL-x, 28.15-GYM, 5.6, solid=True)
    # 钟面下方通长的深色竖窗，钟面上方的玻璃连续越过塔身檐口。
    m.box('YhFascia', x-.046, 12.82, z, .092, 15.30, 1.11)
    m.box('Ink', x-.11, 12.82, z, .045, 15.06, .78)
    for y in (10.1, 15.0):
        m.box('YhMetal', x-.15, y, z, .05, .50, .74)
    _dial(m)
    m.box('YhReflect', x-.045, 27.48, z, .09, 5.68, 3.78)
    m.box('YhReflect', x+3.6, 29.23, z, 7.2, 2.16, 3.78)
    for i in range(7):
        m.box('Ink', x-.114, 27.47, z-1.89+i*.63, .075, 5.72, .072)
        for side in (-1, 1):
            m.box('Ink', x+i*1.2, 29.23, z+side*1.90, .085, 2.16, .07)
    for y in (24.64, 26.4, 28.15):
        m.box('YhFascia', x-.106, y, z, .043, .076, 3.84)
    m.box('Ink', x+3.54, 30.35, z, 7.4, .1, 3.99)

    # 馆名在钟楼以北，左侧金字，右侧木色竖条。
    y, z = 13.65, 69.5
    m.box('Ink', WALL-.115, y, z, .23, 5.6, 5.1)
    m.box('YhSoffit', WALL-.26, y, z, .065, 5.25, 4.70)
    m.box('YhFascia', WALL-.31, y, z+1.49, .05, 5.13, 1.55)
    for i in range(15):
        m.box('YhAmber', WALL-.32, y, z-2.21+i*.195, .08, 5.11, .099)
    label(m, '行健体艺馆', 'Gold', WALL-.37, y, z+1.49, .88, 4.64, west=True)


def _beam(m, mat, a, b, z, width, height):
    """在 X-Y 平面沿两端点架设有厚度的扶手或屋面支撑。"""
    (x0, y0), (x1, y1) = a, b
    base = [(x, y-height/2, z+s*width/2)
            for x, y, s in ((x0,y0,-1), (x0,y0,1), (x1,y1,1), (x1,y1,-1))]
    m.prism(mat, base, [(x, y+height, u) for x, y, u in base])


def _rail(m, z, profile):
    for (x0, y0), (x1, y1) in zip(profile, profile[1:]):
        _beam(m, 'Ink', (x0, y0+1), (x1, y1+1), z, .089, .088)
        count = max(1, round((x1-x0)/.22))
        for i in range(count):
            t = i/count
            m.box('YhFascia', x0+t*(x1-x0), y0+t*(y1-y0)+.48, z, .045, 1.04, .045)
        m.collider((x0+x1)/2, (y1+1)/2, z, x1-x0, y1+1, .09)
    x, y = profile[-1]
    m.box('Ink', x, y+.50, z, .09, 1, .09)


def _step(m, west, east, south, north, top, mat='Granite'):
    m.box(mat, (west+east)/2, top/2, (south+north)/2, east-west, top, north-south, solid=True)


def _stands(m, south, north, start, end, height, flights, tread, aisle):
    # 中间为可坐的宽级，两端的步行梯将一级分成两阶。最高一级不到 0.31 m。
    count = sum(flights)
    rise = height/count
    x, n = start, 0
    rail = [(x, 0)]
    gap = (end-start-count*tread)/max(1, len(flights)-1)
    for flight in flights:
        if n:
            _step(m, x, x+gap, south, north, n*rise, 'Curb')
            x += gap
            rail.append((x, n*rise))
        for i in range(flight):
            y = (n+1)*rise
            _step(m, x, x+tread, south+aisle, north-aisle, y)
            m.box('Curb', x+.04, y-.024, (south+north)/2, .091, .045, north-south-2*aisle)
            for z in (south, north-aisle):
                _step(m, x, x+tread/2, z, z+aisle, y-rise/2, 'Curb')
                _step(m, x+tread/2, x+tread, z, z+aisle, y, 'Curb')
            x += tread
            n += 1
        rail.append((x, n*rise))
    for z in (south+.05, north-.05):
        _rail(m, z, rail)


def _stage(m):
    # 低台北侧与诚意书院看台相通，南侧由折返处侧梯上到体艺馆。
    m.box('YhStone', -116.9, (STAGE-.09)/2, 86.50, 10.2, STAGE-.09, 21)
    m.box('Paving', -116.90, STAGE-.045, 86.50, 10.32, .09, 21.08)
    m.collider(-116.9, STAGE/2, 86.50, 10.2, STAGE, 21)
    for z in (78, 95):
        m.box('YhFascia', -122.04, .79, z, .08, 1.56, 2.25)
        for i in range(9):
            m.box('Ink', -122.09, .78, z-.97+i*.243, .027, 1.49, .051)
    # 细阶从台面到高台，每步上升 15 cm。
    for i in range(17):
        x = -116.2 + .35*i
        _step(m, x, x+.35, 76, 78.1, STAGE+.15*(i+1))
    _rail(m, 78.04, [(-116.2, STAGE), (TOWER_X, GYM)])
    _step(m, TOWER_X, -107.75, 76, 78.1, GYM)
    # 书院一侧留出从校内登台的后梯。
    for i in range(13):
        x = -111.8 + .36*i
        _step(m, x, x+.36, 94.55, 97, STAGE-.15*(i+1))
    # 背墙和后置钢柱支撑悬挑雨棚，正面不设落柱。
    m.box('YhFrame', -113.4, 4.42, 86.5, .28, 4.64, 15.8, solid=True)
    m.box('Brick', -113.57, 5.83, 86.5, .075, .81, 15.72)
    m.box('YhFascia', -116.9, 7.76, 86.5, 11.7, .20, 22.1)
    m.box('YhZinc', -116.9, 7.91, 86.5, 11.85, .10, 22.22)
    for z in (78.45, 86.50, 94.55):
        m.box('YhMetal', -112.1, 5.65, z, .25, 7.1, .25, solid=True)
        _beam(m, 'YhMetal', (-122.5, 8.0), (-112.1, 9.15), z, .115, .115)
        m.box('YhMetal', -116.9, 7.53, z, 11.61, .26, .16)
    m.box('YhMetal', -112.1, 9.2, 86.5, .16, .14, 16.4)


def build(m, flag, label):
    _tower(m, label)
    m.group('Grandstand')
    _stands(m, 26, 76, -122.2, TOWER_X, GYM, (6, 4, 6), .55, 2.6)
    _step(m, TOWER_X, WALL, 26, 76, GYM)
    _stands(m, 97, 137, -122.8, -118.04, STAGE, (7,), .68, 2.4)
    _step(m, -118.04, -117.45, 97, 137, STAGE)
    _stage(m)
    for z in (31, 54, 71, 101, 120, 136):
        m.cylinder('Ink', -124, 1.55, z, .066, 3.1, 8)
        m.collider(-124, 1.55, z, .15, 3.1, .15)
        m.box('Ink', -124, 3.12, z, .34, .11, .34)
        m.box('Clock', -124, 3.37, z, .3, .39, .3)
        m.box('Ink', -124, 3.59, z, .49, .08, .49)
        m.cylinder('Ink', -124, 3.71, z, .063, .2, 8)
    flag(m, -111.6, 23.3)
