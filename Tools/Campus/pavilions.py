"""A1 书院红柱亭和 A2 贤竹雅苑西侧灰白亭，位置参数为地坪中心坐标。"""

from math import cos, pi, radians, sin


COLORS = {
    'PvVermilion': '#B8242D', 'PvLacquer': '#731B25', 'PvOchre': '#E9BA5C',
    'PvTile': '#454653', 'PvHip': '#686773', 'PvTimber': '#533331',
    'PvAsh': '#D8D8D2', 'PvSilver': '#C2C5CB', 'PvLead': '#737984',
    'PvBasalt': '#756E6E', 'PvStone': '#B1AAA5', 'PvFlagstone': '#958B89',
    'PvBrick': '#886E65', 'PvBrickLight': '#A58B7F', 'PvMortar': '#CDC0AE',
    'PvJuniper': '#3D7048', 'PvBoxwood': '#749742', 'PvTips': '#97AF57',
}

# 八角亭各开间的法线朝外，第一开间朝北。r 是顶点到中心的距离。
C, S = cos(pi/8), sin(pi/8)


def _point(origin, yaw, u, y, d):
    x, base, z = origin
    a = radians(yaw)
    return x + u*cos(a) + d*sin(a), base + y, z - u*sin(a) + d*cos(a)


def _loft(m, mat, rings):
    """连接连续截面，只封闭两端。"""
    m.face(mat, rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            m.face(mat, [a[i-1], a[i], b[i], b[i-1]])
    m.face(mat, rings[-1])


def _octagon(m, origin, mat, r, bottom, top, solid=False):
    def ring(y):
        return [_point(origin, i*45, -r*S, y, r*C) for i in range(8)]
    m.prism(mat, ring(bottom), ring(top))
    if solid:
        # 四个矩形的并集与台阶外缘完全重合，转角不留方形空气墙。
        x, y, z = origin
        for yaw in range(0, 180, 45):
            m.collider(x, y+(bottom+top)/2, z, 2*r*S, top-bottom, 2*r*C, yaw)


def _plaza(m, origin):
    x, y, z = origin
    m.cylinder('PvMortar', x, y-.035, z, 5.76, .15, 64)
    # 环铺砖缝错开半块，边缘留浅色收口。
    for j in range(5):
        inner = 3.56 + .42*j
        count = 32 + 4*j
        for i in range(count):
            a = (i + (j % 2)*.5)*2*pi/count
            b = a + 2*pi/count - .006
            m.face('PvBrickLight' if (i+j)%4 == 0 else 'PvBrick', [
                (x+r*sin(t), y+.046, z+r*cos(t)) for t, r in
                ((a, inner+.012), (a, inner+.41), (b, inner+.41), (b, inner+.012))])


def _floor(m, origin):
    _octagon(m, origin, 'PvStone', 3.75, -.1, .17, True)
    _octagon(m, origin, 'PvBasalt', 3.35, .17, .29)
    _octagon(m, origin, 'PvStone', 3.40, .29, .34)
    x, y, z = origin
    for yaw in range(0, 180, 45):
        m.collider(x, y+.255, z, 6.8*S, .17, 6.8*C, yaw)
    # 亭内用同心八角石板，中心不铺放射尖角的小碎片。
    _octagon(m, origin, 'PvFlagstone', .79, .34, .348)
    for yaw in range(0, 360, 45):
        for row in range(4):
            n = row + 2
            r = .8 + row*.59
            for j in range(n):
                a, b = 2*j/n-1, 2*(j+1)/n-1
                m.face('PvBasalt' if row == 3 else 'PvFlagstone', [
                    _point(origin, yaw, t*s*S + gap, .348, s*C)
                    for t, gap, s in ((a, .006, r), (a, .006, r+.58),
                                      (b, -.006, r+.58), (b, -.006, r))])


def _bay(m, origin, yaw, grey):
    post, wood, trim = (('PvAsh', 'PvSilver', 'PvLead') if grey else
                        ('PvVermilion', 'PvLacquer', 'PvOchre'))
    d, w = 3*C, 6*S

    def beam(mat, u, y, depth, length, height, thickness):
        m.box(mat, *_point(origin, yaw, u, y, depth), length, height, thickness, yaw)

    # 左端柱、柱础和出挑的斗拱。每个开间共用下一开间的左柱。
    x, base, z = _point(origin, yaw, -w/2, 0, d)
    for mat, r, lo, hi in (
        ('PvBasalt', .244, .348, .45), ('PvStone', .205, .45, .56),
        (post, .148, .56, 2.92), (trim, .156, .585, .617),
        (trim, .16, 2.68, 2.72), (wood, .19, 2.72, 2.84)):
        m.cylinder(mat, x, base+(lo+hi)/2, z, r, hi-lo, 12)
    m.collider(x, base+1.61, z, .34, 2.55, .34, yaw-22.5)
    for k in range(3):
        m.box(post, *_point(origin, yaw-22.5, 0, 2.88+k*.12, 3.02+.13*k),
              .42+.14*k, .12, .58+.32*k, yaw-22.5)
    m.box(wood, *_point(origin, yaw-22.5, 0, 3.31, 3.16), .19, .18, 1.06, yaw-22.5)
    m.box(post, *_point(origin, yaw-22.5, 0, 3.065, 1.30), .11, .08, 1.72, yaw-22.5)
    beam(wood, 0, 2.98, d, w, .24, .25)
    beam(trim, 0, 2.93, d, w+.02, .045, .27)
    beam(post, 0, 3.13, d, w+.07, .12, .32)

    # 雀替和额枋。浅色亭有花格，红亭保持开敞。
    for side in (-1, 1):
        for j in range(3):
            length = .25 + j*.16
            beam(post, side*(w-length)/2, 2.61+j*.1, d, length, .10, .15)
    if grey:
        beam('PvAsh', 0, 2.68, d, w, .055, .09)
        for j in range(-5, 6):
            beam('PvAsh', .13*j, 2.78, d, .033, .16, .082)
        if yaw % 180:
            # 低栏坐凳，南北开间留给行人。
            for j in range(-5, 6):
                beam('PvSilver', .18*j, .59, d, .06, .48, .11)
            beam('PvAsh', 0, .78, d-.11, w, .105, .44)
            beam('PvLead', 0, .708, d-.11, w, .04, .38)
            m.collider(*_point(origin, yaw, 0, .59, d-.11), w, .49, .44, yaw)

    # 上层：A1 可从朱红短柱之间透过天光，A2 是灰白封板。
    upper = 2.01
    m.cylinder(post, *_point(origin, yaw, -upper*S, 4.075, upper*C), .112, .91)
    if grey:
        beam(post, 0, 4.07, upper*C, upper*2*S, .80, .115)
    for h, mat, height in ((3.77, wood, .11), (4.34, trim, .062), (4.45, post, .16)):
        beam(mat, 0, h, upper*C, upper*2*S+.065, height, .22)


def _roof(m, origin, grey, upper):
    """半径、正中檐高和角部起翘量逐圈放样。瓦垄在攒尖处随屋面收窄。"""
    tile, hip, under = (('PvSilver', 'PvLead', 'PvAsh') if grey else
                        ('PvTile', 'PvHip', 'PvTimber'))
    if upper:
        profile = ((.11,5.99,0), (.54,5.63,.02), (1.18,5.19,.055),
                   (1.98,4.81,.12), (2.70,4.60,.22), (3.28,4.53,.36), (3.57,4.55,.51))
    else:
        profile = ((1.96,3.76,0), (2.41,3.55,.03), (3.06,3.35,.095),
                   (3.62,3.26,.17), (4.04,3.23,.26), (4.30,3.25,.38))
    n = 20 if grey else 28
    for yaw in range(0, 360, 45):
        rows = []
        for r, h, lift in profile:
            top, soffit = [], []
            for i in range(n+1):
                t = i*2/n-1
                y = h + lift*t**4
                roll = (i%2)*min(.035, .018*r)
                top.append(_point(origin, yaw, r*S*t, y+roll, r*C))
                soffit.append(_point(origin, yaw, r*S*t, y-.115, r*C))
            if rows:
                prev, bottom = rows[-1]
                for i in range(n):
                    m.face(tile, [top[i], top[i+1], prev[i+1], prev[i]])
                    m.face(under, [bottom[i], bottom[i+1], soffit[i+1], soffit[i]])
            rows.append((top, soffit))
        for i in range(n):
            m.face(hip, [soffit[i], soffit[i+1], top[i+1], top[i]])
            inside, lining = rows[0]
            m.face(under, [inside[i], inside[i+1], lining[i+1], lining[i]])

        # 八条戗脊独立起翘，末梢从檐角向外挑出。
        ridge = [(r, h+lift) for r, h, lift in profile]
        r, y = ridge[-1]
        ridge.extend(((r+.105, y+.105), (r+.18, y+.255)))
        sections = [[_point(origin, yaw-22.5, s*min(.08, .28*r), y+h, r)
                     for s, h in ((-1,-.046), (1,-.046), (1,.104), (-1,.104))]
                    for r, y in ridge]
        _loft(m, hip, sections)


def _shrubs(m, origin, grey):
    # 灰亭的灌木靠广场外缘，红亭的灌木更贴近台阶。
    for yaw in (56, 133, 243, 297):
        for u, r, mat in ((-.42,.36,'PvBoxwood'), (0,.49,'PvJuniper'), (.49,.29,'PvTips')):
            x, y, z = _point(origin, yaw, u, 0, 6.23 if grey else 4.65)
            def ring(height, scale):
                return [(x+scale*r*sin(i*pi/4), y+height*r, z+scale*r*cos(i*pi/4))
                        for i in range(8)]
            _loft(m, mat, [ring(-.12,.66), ring(.78,1), ring(1.47,.54)])


def build(m, red, grey):
    for name, hex_color in COLORS.items():
        m.color(name, hex_color)
    for key, origin, pale in (('RedPavilion', red, False), ('GreyPavilion', grey, True)):
        m.group(key)
        if pale:
            _plaza(m, origin)
        _floor(m, origin)
        for yaw in range(0, 360, 45):
            _bay(m, origin, yaw, pale)
        under = 'PvAsh' if pale else 'PvTimber'
        _octagon(m, origin, under, 3.09, 3.17, 3.25)
        _octagon(m, origin, 'PvLead' if pale else 'PvLacquer', 2.45, 3.12, 3.17)
        _octagon(m, origin, under, 2.27, 3.095, 3.12)
        _octagon(m, origin, 'PvSilver' if pale else 'PvOchre', .53, 3.01, 3.095)
        _octagon(m, origin, under, .45, 2.985, 3.01)
        _octagon(m, origin, under, 2.04, 4.50, 4.74)
        _roof(m, origin, pale, False)
        _roof(m, origin, pale, True)
        x, y, z = origin
        for r, h, height in ((.20,5.99,.12), (.12,6.10,.10), (.16,6.19,.08),
                             (.086,6.30,.14), (.055,6.445,.15)):
            m.cylinder('PvLead' if pale else 'PvHip', x, y+h, z, r, height)
        _shrubs(m, origin, pale)
