"""南门、门卫及门前铺装。门卫合计 161.6 ㎡，暂按两翼等分，门楼另计。"""

from math import cos, pi, sin
from signs import label


BOOTH_WIDTH, BOOTH_DEPTH = 16.16, 5.0
SOFFIT = 9.36
COLORS = {
    'GateSlate': '#48494D', 'GateEdge': '#303035', 'GatePanel': '#BDA686',
    'GateGlass': '#344453', 'GateSign': '#29282A', 'GateStone': '#96A29F',
    'GateShadow': '#697776', 'GateSilk': '#BC1722',
}


def _forecourt(m):
    def slab(mat, x, z, width, depth, y):
        a, b = width/2, depth/2
        m.face(mat, [(x-a,y,z-b), (x-a,y,z+b), (x+a,y,z+b), (x+a,y,z-b)])

    slab('WarmPaving', 0, 28, 93, 31, .022)
    for i in range(-4, 16):
        slab('Tile', 0, i*3, 35, .045, .03)
    for i in range(-2, 3):
        slab('Tile', i*3, 15, .045, 57, .031)
    for s in (-1, 1):
        slab('Paving', s*27.90, 1, 19.8, 21, .024)
        for z in (15, 32):
            m.box('YhStone', s*26, .23, z, 21, .46, 4.6, solid=True)
            m.box('Hedge', s*26, .58, z, 20.4, .43, 4)
        for z in (9, 24, 39):
            x = s*13.9
            m.cylinder('Ink', x, 2.15, z, .082, 4.3)
            m.box('Ink', x, 4.25, z, .83, .14, .35)
            m.box('Clock', x, 4.13, z, .74, .115, .31)
            m.collider(x, 2.15, z, .2, 4.3, .2)
        for j in range(5):
            slab('Granite', s*(7+j*1.9), 24, .13, 37, .033)


def _pier(m, s):
    # 朝校外的一角削成斜面，深色石框内嵌分块浅色面板。
    base = [(s*x, 0, z) for x, z in
            ((9.15, -.38), (9.15, 4.65), (12.85, 4.65), (12.85, -2.88), (11.65, -2.88))]
    if s < 0:
        base.reverse()
    m.prism('GateSlate', base, [(x, SOFFIT, z) for x, _, z in base])
    m.collider(s*11, SOFFIT/2, 2.135, 3.7, SOFFIT, 5.03)
    m.collider(s*12.25, SOFFIT/2, -1.63, 1.2, SOFFIT, 2.5)
    m.collider(s*10.45, SOFFIT/2, -1.58, 3.55, SOFFIT, .25, yaw=s*45)
    for j in range(15):
        m.box('GatePanel', s*10.36, .43+j*.605, -1.67, 3.03, .578, .103, yaw=s*45)
    # 右柱竖匾的部分字被遮挡，预留版面。
    if s > 0:
        m.box('GateEdge', 12.23, 4.46, -2.912, .95, 7.65, .064)
        m.box('GateSlate', 12.23, 4.46, -2.955, .86, 7.55, .035)
    for j in range(6):
        m.box('GateEdge', s*11, .31+j*1.60, 4.66, 3.67, .021, .029)


def _folded(m, s, x, z, width):
    """门扇并排收在柱边，保持中间通道开放。"""
    for leaf in range(3):
        u = s*(x+width/2+.16*leaf)
        v = z+.17*leaf
        for y in (.20, 1.92):
            m.box('GateEdge', u, y, v, width, .105, .12)
        n = round(width/.16)
        for i in range(n+1):
            m.box('GateSlate', u+s*width*(i/n-.5), 1.06, v, .049, 1.68, .063)
        m.box('GateEdge', u-s*width/2, 1.02, v, .19, 1.99, .15)
    m.collider(s*(x+width/2+.16), 1, z+.17, width+.40, 2, .48)


def _booth(m, s):
    # 门卫是单层的小体量；上方细长的水平带越过侧门，连接到门柱。
    x, z = s*29.75, 2
    w, d = BOOTH_WIDTH, BOOTH_DEPTH
    m.box('GateGlass', x, 1.87, z, w, 3.74, d, solid=True)
    m.box('GateEdge', x, .15, z, w+.14, .30, d+.16)
    for side in (-1, 1):
        face = z+side*(d/2+.044)
        for i in range(9):
            u = s*(29.75-w/2+(i+.5)*w/9)
            if i == 1:
                # 近人行通道的一扇双开门，顶部留玻璃亮窗。
                m.box('GateEdge', u, 1.38, face, .06, 2.71, .12)
                for dx in (-.16, .16):
                    m.box('YhMetal', u+dx, 1.27, face+side*.11, .036, .61, .08)
            else:
                m.box('YhStone', u, .62, face, w/9-.035, .82, .18)
                m.box('GateSlate', u, 1.06, face, w/9, .092, .25)
                m.box('GateEdge', u, 1.85, face, .047, 1.51, .10)
            m.box('YhReflect', u, 3.09, face, w/9-.10, .65, .11)
            m.box('GateEdge', u, 2.67, face, w/9, .084, .14)
        for j in range(10):
            u = s*(29.75-w/2+j*w/9)
            m.box('GateSlate', u, 1.86, face, .13 if 0 < j < 9 else .40, 3.68, .28)
        for j in range(6):
            m.box('GateSlate', x+side*w/2, 1.95, z-2.5+j, .17, 3.50, .10)
        m.box('YhStone', x+side*w/2, .62, z, .19, .82, d-.04)
    m.box('GateSlate', x, 3.90, z, w+1.55, .54, d+1.46)
    m.box('YhMetal', x, 4.21, z, w+1.23, .09, d+1.09)
    m.box('GateEdge', x, 4.31, z, w+1.68, .13, d+1.58)
    for anchor in (22.15, 35.28):
        m.box('GateSlate', s*anchor, 5.0325, z, .74, 1.315, 4.36)
    for top, h, depth, material in ((5.74, .10, 5.05, 'YhFrame'),
                                   (6.14, .71, 5.24, 'GateSlate'),
                                   (6.54, .09, 5.27, 'YhMetal'),
                                   (6.81, .46, 5.20, 'GateSlate'),
                                   (7.13, .18, 5.52, 'GateEdge')):
        m.box(material, s*25.53, top, z, 25.36, h, depth)
    _folded(m, s, 13.10, .58, 2.50)


def _oval(m, material, x, y, z, rx, ry, rz, sides=10, ribs=False):
    """椭球分环。灯笼经线压出浅棱，石雕使用平滑轮廓。"""
    bottom = (x, y-ry, z)
    top = (x, y+ry, z)
    previous = None
    for angle in (-1.18, -.75, -.33, .33, .75, 1.18):
        ring = []
        for i in range(sides):
            a = i*2*pi/sides
            radius = cos(angle)*(.943 if ribs and i%2 else 1)
            ring.append((x+rx*radius*cos(a), y+ry*sin(angle), z-rz*radius*sin(a)))
        for i in range(sides):
            if previous:
                m.face(material, [previous[i-1], previous[i], ring[i], ring[i-1]])
            else:
                m.face(material, [bottom, ring[i], ring[i-1]])
        previous = ring
    for i in range(sides):
        m.face(material, [previous[i-1], previous[i], top])


def _lantern(m, x):
    z, y = .12, 5.12
    m.cylinder('GateEdge', x, 5.89, z, .023, .72, 8)
    _oval(m, 'FlagRed', x, y, z, .57, .442, .57, 32, True)
    for sign in (-1, 1):
        m.cylinder('GateSilk', x, y+sign*.438, z, .225, .125, 16)
        m.cylinder('Gold', x, y+sign*.473, z, .232, .034, 16)
    m.cylinder('GateSilk', x, 4.46, z, .14, .34, 12)
    m.cylinder('Gold', x, 4.32, z, .143, .055, 12)
    for i in range(10):
        a = i*pi/5
        length = .52+.06*sin(3*a)
        m.cylinder('GateSilk', x+.085*cos(a), 4.31-length/2, z+.085*sin(a), .023, length, 5)


def _lion(m, s):
    """石狮在视频中主要可见轮廓，按蹲姿、卷鬃和前爪概括。"""
    x, z = s*13.36, -4.35
    for h, y, w, d, mat in ((.18,.09,1.94,2.08,'GateShadow'),
                            (.15,.255,1.78,1.95,'GateStone'),
                            (.75,.705,1.57,1.78,'GateStone'),
                            (.15,1.155,1.79,1.96,'GateShadow'),
                            (.10,1.28,1.89,2.04,'GateStone')):
        m.box(mat, x, y, z, w, h, d)
    m.collider(x, 1.45, z, 1.91, 2.90, 2.05)
    m.box('GateShadow', x, .70, z-.903, 1.25, .52, .045)
    m.box('GateStone', x, .70, z-.93, 1.15, .43, .035)
    def stone(dx, h, dz, a, b, c, mat='GateStone'):
        _oval(m, mat, x+dx, h, z+dz, a, b, c, 8)
    stone(0, 2.02, .18, .62, .78, .72)
    stone(0, 2.64, -.13, .69, .72, .61, 'GateShadow')
    for i in range(9):
        a = (i-4)*pi/6
        stone(.56*sin(a), 2.74+.54*cos(a), -.42, .172, .18, .17)
    stone(0, 2.67, -.48, .57, .57, .46)
    for side in (-1, 1):
        stone(side*.46, 1.67, .39, .33, .38, .47)
        stone(side*.34, 1.86, -.43, .19, .54, .21)
        stone(side*.34, 1.47, -.60, .23, .15, .29)
        stone(side*.226, 2.75, -.86, .099, .076, .069, 'GateShadow')
        stone(side*.228, 2.84, -.86, .18, .065, .08)
    stone(0, 2.46, -.88, .33, .18, .20)
    stone(0, 2.60, -.99, .16, .092, .11, 'GateShadow')
    stone(s*.09, 1.58, -.73, .21, .23, .21, 'GateShadow')


def build(m):
    m.group('SouthGate')
    for name, color in COLORS.items():
        m.color(name, color)
    _forecourt(m)
    for s in (-1, 1):
        _pier(m, s)
        _booth(m, s)
        _folded(m, s, 5.90, .61, 2.90)
        _lion(m, s)
    # 顶部叠檐、浅色细缝与深灰梁带。校名横匾后退，格栅上接檐底。
    m.box('YhStone', 0, 9.43, .87, 32.95, .14, 9.10)
    m.box('GateSlate', 0, 9.91, .87, 33.25, .82, 9.33)
    m.box('YhMetal', 0, 9.61, .87, 33.31, .062, 9.39)
    m.box('GateEdge', 0, 10.41, .87, 33.53, .18, 9.60)
    m.box('GateSlate', 0, 10.75, .87, 32.34, .50, 8.63)
    m.box('GateEdge', 0, 11.04, .87, 32.46, .08, 8.70)
    m.box('GateSign', 0, 7.065, .15, 18.30, 1.81, .88)
    label(m, '玉林市育辉高级中学', 'Gold', 0, 7.07, -.336, 11.67, 1.27)
    for i in range(91):
        m.box('YhSoffit', (i-45)*.201, 8.665, .13, .093, 1.39, .51)
    for x in (-7.52, -4.62, -1.58, 1.58, 4.62, 7.52):
        _lantern(m, x)
