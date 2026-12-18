"""弘毅楼中庭。D19、B3 可辨铺装、花台、坐凳和多枝乔木，株位和树高为估值。"""
from math import cos, hypot, pi, sin
from random import Random

def _paving(m):
    # 门厅和东西架空层另铺地砖。此处的浅色石材在北侧穿楼通道下连续铺设。
    m.color("CourtJoint", "#B5B7B6")
    for key, tone in enumerate(("#E1E0DB", "#DBDCD9", "#DFDEDA", "#E3E2DE")):
        m.color(f"CourtTile{key}", tone)
    m.box("CourtJoint", 0, -.066, 85.75, 75, .14, 73.5)
    rng = Random(3019)

    def slab(x0, x1, z0, z1, material):
        m.face(material, [(x0, .018, z0), (x0, .018, z1),
                          (x1, .018, z1), (x1, .018, z0)])

    # 中央 45 米分 36 列。花池间深色分带由 academy_access.garden 设置。
    for i in range(36):
        x = -22.5 + i * 1.25
        for j in range(43):
            z = 68 + j * 1.25
            slab(x + .005, x + 1.245, z + .005, z + 1.245,
                 f"CourtTile{rng.randrange(4)}")
    slab(-37.5, 37.5, 49, 68, "CourtTile0")
    slab(-37.5, -22.5, 68, 121.75, "CourtTile1")
    slab(22.5, 37.5, 68, 121.75, "CourtTile1")
    slab(-37.5, 37.5, 121.75, 122.5, "CourtTile0")


def _branch(m, start, end, r0, r1):
    # 每段枝干的两个端面与枝轴垂直，截面按由根到梢的方向收细。
    dx, dy, dz = (b - a for a, b in zip(start, end))
    length, xy = hypot(dx, dy, dz), hypot(dx, dy)
    u = (dy / xy, -dx / xy, 0)
    v = (dx * dz / (xy * length), dy * dz / (xy * length), -xy / length)

    def ring(center, r):
        return [tuple(p + r * (a * cos(t) + b * sin(t))
                      for p, a, b in zip(center, u, v))
                for t in (i * pi / 3 for i in range(6))]

    m.prism("Trunk", ring(start, r0), ring(end, r1))


def _leaves(m, rng, center, radius):
    """错开两圈叶簇，向阳的冠顶稍浅。"""
    x, y, z = center
    phase = rng.uniform(0, 2 * pi)
    h = radius * rng.uniform(.82, 1.3)
    dark, mid, light = rng.choice((("Forest", "CourtLeaf", "Leaf"),
                                   ("CourtLeaf", "Leaf", "Hedge"),
                                   ("Forest", "Hedge", "CourtTip")))

    def ring(shift, level):
        loop = []
        for i in range(5):
            a = phase + (i + shift) * 2 * pi / 5
            r = radius * rng.uniform(.72, 1.11)
            loop.append((x + r * sin(a), y + h * (level + rng.uniform(-.16, .16)),
                         z + r * cos(a)))
        return loop

    low, high = ring(0, -.39), ring(.5, .39)
    for i in range(5):
        m.face(dark, [low[i], low[i-1], (x, y-h, z)])
        m.face(mid, [low[i-1], low[i], high[i-1]])
        m.face(mid, [high[i-1], low[i], high[i]])
        m.face(light, [high[i-1], high[i], (x, y+h, z)])


def _tree(m, x, z, height, radius, seed):
    rng = Random(seed)
    root = (x, .58, z)
    fork = (x, height * .33, z)
    girth = height * .019
    _branch(m, root, fork, girth * 1.4, girth)
    for i in range(6):
        a = i * pi / 3 + rng.uniform(-.23, .23)
        reach = radius * (.15 if i == 0 else rng.uniform(.55, .82))
        top = height * (1 if i == 0 else rng.uniform(.69, .91))
        elbow = (x + reach * .48 * sin(a), top * .68, z + reach * .48 * cos(a))
        _branch(m, (x, fork[1] - .18, z), elbow, girth * .54, girth * .32)
        for side in (-1, 1):
            angle = a + side * .26
            tip = (x + reach * sin(angle), top + side * height * .05,
                   z + reach * cos(angle))
            _branch(m, elbow, tip, girth * .34, girth * .10)
            for j in range(4):
                b = j * pi / 2 + a
                p = (tip[0] + radius * .22 * sin(b), tip[1] + radius * rng.uniform(-.26, .21),
                     tip[2] + radius * .22 * cos(b))
                _leaves(m, rng, p, radius * rng.uniform(.29, .47))


def build(m):
    m.group("场地 / 庭院铺装")
    _paving(m)
    # 树池、坐凳和景石已在建筑主体的 academy_access.garden 中生成。
    m.color("CourtLeaf", "#406E40")
    m.color("CourtTip", "#749948")
    # 主干对准花台已有的三角斜撑，次树放在池内，留出中轴和廊下通道。
    m.group("场地 / 西庭乔木")
    _tree(m, -12, 86, 8.8, 2.75, 41)
    _tree(m, -16.1, 89, 6.3, 1.87, 42)
    _tree(m, -11.75, 99.8, 5.4, 1.52, 43)
    m.group("场地 / 东庭乔木")
    _tree(m, 14, 86, 8.3, 2.61, 44)
    _tree(m, 11.4, 89.4, 6.9, 1.82, 45)
    _tree(m, 13.25, 99.8, 5.9, 1.58, 46)
