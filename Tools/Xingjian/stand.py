"""行健体艺馆西侧高看台。x 向东，y 向北，z 向上，单位米。

依据操场 _MG_0003、DSC_0007 和视频中的西南向俯视画面估放。
仅含高看台、侧梯与通往西门的上层平台。西门地坪取 4.65 米。
"""
from math import ceil


WEST, LANDING, WALL = -37., -24.8, -18.2
SOUTH, NORTH = -20.3, 27.35
CLOCK_X, CLOCK_S, CLOCK_N = -23.25, 11.5, 17.1
HEIGHT, AISLE = 4.65, 2.65
FLIGHTS, TREAD = (6, 4, 6), .56
RISE = HEIGHT / sum(FLIGHTS)
REST = (LANDING - WEST - TREAD * sum(FLIGHTS)) / (len(FLIGHTS) - 1)


def _top(m, mat, a, b, s, n, z):
    m.face(mat, [(a, s, z), (b, s, z), (b, n, z), (a, n, z)])


def _front(m, mat, x, s, n, lo, hi):
    m.face(mat, [(x, s, lo), (x, s, hi), (x, n, hi), (x, n, lo)])


def _cheek(m, mat, a, b, y, lo, hi, side):
    pts = [(a, y, lo), (b, y, lo), (b, y, hi), (a, y, hi)]
    m.face(mat, pts if side < 0 else pts[::-1])


def _terraces(m):
    """大级与两条小级共用一个实体，阶梯交界只封外露的半级高差。"""
    m.group('高看台 / 三段阶梯与两侧步道')
    l, r = SOUTH + AISLE, NORTH - AISLE
    strips = [(SOUTH, l), (l, r), (r, NORTH)]
    x, count = WEST, 0
    rail = [(x, 0.)]
    for flight, rows in enumerate(FLIGHTS):
        if flight:
            h = count * RISE
            for s, n in strips:
                _top(m, 'paver', x, x + REST, s, n, h)
            for side, y in ((-1, SOUTH), (1, NORTH)):
                _cheek(m, 'stone', x, x + REST, y, 0, h, side)
            _top(m, 'joint', x + REST/2 - .009, x + REST/2 + .009,
                 SOUTH, NORTH, h + .003)
            _joints(m, x, x + REST, SOUTH, NORTH, h, h)
            x += REST
            rail.append((x, h))
        for _ in range(rows):
            count += 1
            h = count * RISE
            half, end = x + TREAD / 2, x + TREAD
            _front(m, 'granite', x, l, r, h - RISE, h)
            _top(m, 'paver', x, end, l, r, h)
            _joints(m, x, end, l, r, h - RISE, h)
            m.box('stone', x - .012, x + .052, l+.004, r-.004, h - .024, h + .004)
            for side, s, n in ((-1, SOUTH, l), (1, r, NORTH)):
                outer = s if side < 0 else n
                inner = n if side < 0 else s
                _cheek(m, 'granite', x, half, inner, h - RISE/2, h, side)
                for a, b, level in ((x, half, h - RISE/2), (half, end, h)):
                    _front(m, 'granite', a, s, n, level - RISE/2, level)
                    _top(m, 'concrete', a, b, s, n, level)
                    _cheek(m, 'stone', a, b, outer, 0, level, side)
                    # 梯口银灰收边，两条内嵌防滑槽。
                    m.box('rim', a - .007, a + .033, s + .015, n - .015,
                          level - .018, level + .004)
                    for offset in (.055, .085):
                        _top(m, 'edge', a + offset, a + offset + .014,
                             s + .055, n - .055, level + .002)
            x = end
        rail.append((x, count * RISE))
    m.face('concrete', [(WEST, SOUTH, 0), (WEST, NORTH, 0),
                        (x, NORTH, 0), (x, SOUTH, 0)])
    m.face('concrete', [(x, SOUTH, 0), (x, NORTH, 0),
                        (x, NORTH, HEIGHT), (x, SOUTH, HEIGHT)])
    return rail


def _joints(m, x, end, s, n, lo, h):
    """跨平台、踏面、立面连续排列的石材分缝。"""
    count = 32
    pitch = (NORTH - SOUTH - 2 * AISLE) / count
    for i in range(-1, count + 2):
        y = SOUTH + AISLE + pitch * i
        if not s < y < n:
            continue
        w = .011 if i % 4 == 0 else .005
        _top(m, 'joint', x + .055, end - .006, y - w, y + w, h + .002)
        if h > lo:
            _front(m, 'joint', x - .002, y - w, y + w, lo, h - .025)


def _side_panels(m, profile):
    m.group('高看台 / 两侧石材收边')
    for side, y in ((-1, SOUTH), (1, NORTH)):
        for (a, za), (b, zb) in zip(profile, profile[1:]):
            # 踏步以下的分格线止于对应梯段的斜边。
            k = 1
            while k * .58 < zb - .02:
                h = k * .58
                start = a if h <= za else a + (h-za) * (b-a)/(zb-za)
                _cheek(m, 'joint', start, b, y + side * .003, h-.008, h+.008, side)
                k += 1
            pieces = round((b-a)/.55)
            for k in range(1, pieces+1):
                x = a + (b-a)*k/pieces - .015
                h = za + (zb-za)*(x-a)/(b-a)
                _cheek(m, 'joint', x-.008, x+.008, y+side*.002, 0, h, side)


def _deck(m):
    m.group('高看台 / 西门架空平台')
    # 后缘缺口包住钟楼。板下为可见的一层通道，南北两端均敞开。
    soffit = HEIGHT - .42
    for s, n, end in ((SOUTH, CLOCK_S-.01, WALL),
                      (CLOCK_S-.01, CLOCK_N+.01, CLOCK_X-.01),
                      (CLOCK_N+.01, NORTH, WALL)):
        m.box('stone', LANDING - .005, end, s, n, soffit, HEIGHT - .065)
        m.box('paver', LANDING, end, s, n, HEIGHT - .065, HEIGHT)
        _joints(m, LANDING, end, s, n, HEIGHT, HEIGHT)
        for k in range(1, round((end-LANDING)/1.32)):
            x = LANDING + k * 1.32
            _top(m, 'joint', x-.007, x+.007, s+.01, n-.01, HEIGHT+.003)
        if end == WALL:
            m.box('concrete', -23.35, -22.75, s, n, soffit-.32, soffit)
            m.box('concrete', WALL-.48, WALL, s, n, soffit-.25, soffit)
    for y in (SOUTH+.42, -13.55, -6.75, .05, 6.85, 18.25, NORTH-.42):
        m.box('stone', -23.32, -22.78, y-.27, y+.27, 0, soffit-.32)
        m.box('edge', -23.34, -22.76, y-.29, y+.29, 0, .17)
        m.box('concrete', -22.75, WALL-.48, y-.22, y+.22, soffit-.25, soffit)
    for side, y in ((-1, SOUTH), (1, NORTH)):
        _cheek(m, 'edge', LANDING + .01, WALL, y+side*.003, HEIGHT-.1, HEIGHT-.07, side)
        for k in range(1, 11):
            x = LANDING + k * .6
            _cheek(m, 'joint', x-.007, x+.007, y+side*.002, soffit, HEIGHT-.1, side)


def _rails(m, profile):
    m.group('高看台 / 黑色钢栏杆及扶手')
    path = profile + [(WALL-.10, HEIGHT)]
    for y in (SOUTH+.085, NORTH-.085):
        for i, ((a, za), (b, zb)) in enumerate(zip(path, path[1:])):
            for height, width in ((1.07, .077), (.225, .036)):
                m.beam('ink', (a, y, za+height), (b, y, zb+height), width)
            sections = ceil((b-a)/1.15)
            bars = ceil((b-a)/(sections*.165))
            total = sections * bars
            for k in range(total + (i == len(path)-2)):
                t = k / total
                x, z = a + t*(b-a), za + t*(zb-za)
                if k % bars == 0:
                    tread = za if za == zb else za + (int(t * round((zb-za)*2/RISE)) + 1)*RISE/2
                    m.box('frame', x-.034, x+.034, y-.034, y+.034, tread-.033, z+1.07)
                    m.box('ink', x-.058, x+.058, y-.058, y+.058, tread-.004, tread+.026)
                else:
                    m.box('frame', x-.017, x+.017, y-.017, y+.017, z+.218, z+1.053)


def build(m):
    profile = _terraces(m)
    _side_panels(m, profile)
    _deck(m)
    _rails(m, profile)
