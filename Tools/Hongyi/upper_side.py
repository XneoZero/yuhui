"""弘毅楼三至五层东西外墙。D18 的连续遮阳片和 D16 的北端窄窗。"""
from buildings import MAIN
from east import FRONT, END, OUTER, ROOMS


SOUTH, RETURN, NORTH = 50.35, 113., 121.15
SILL, HEAD = .87, 2.84  # 与两翼教室已有外窗下沿和上沿对齐
SLAB = .28


def _windows(panel, a, b, top, divisions, narrow=False):
    """窗间无背墙。窗台、窗楣和竖框分别与玻璃共边。"""
    low, high = (.98, 2.85) if narrow else (SILL, HEAD)
    panel("YhStone", a, b, 0, low)
    panel("YhStone", a, b, high, top)
    panel("LobbyGlass", a, b, low, high, -.011, .011)
    jamb = .075 if narrow else .032
    for j in range(divisions + 1):
        z = a + (b-a) * j / divisions
        panel("YhFascia", z-jamb, z+jamb, low, high, -.09, .18)
    for y in (low+.03, high-.03):
        panel("YhFascia", a, b, y-.03, y+.03, -.09, .18)
    if not narrow:
        panel("YhFascia", a, b, 2.34, 2.40, -.07, .07)
    panel("YhMetal", a-.08, b+.08, low-.075, low, -.14, .25)


def _platforms(panel, top):
    # 南北端围合，中央 FRONT 至 END 的玻璃与实墙已随 east.upper_floors 生成。
    for a, b, count in ((SOUTH, FRONT, 18), (END, RETURN, 5)):
        panel("YhStone", a, a+.32, 0, top)
        panel("YhStone", b-.32, b, 0, top)
        _windows(panel, a+.32, b-.32, top, count)

    # 北端白墙，保留两个独立的深色窗洞。
    panel("YhStone", RETURN, NORTH, -SLAB, 0, 0, .10)
    z0 = RETURN
    for center in (NORTH-5.70, NORTH-2.33):
        a, b = center-.60, center+.60
        panel("YhStone", z0, a, 0, top)
        _windows(panel, a, b, top, 1, narrow=True)
        z0 = b
    panel("YhStone", z0, NORTH, 0, top)


def _shades(panel, top, index):
    # 仅覆盖板边、窗下墙、窗楣和窗间墙，玻璃前不放整面深色底板。
    panel("YhMetal" if index == 2 else "YhAmber", SOUTH, RETURN, -SLAB, .025, 0, 1.22)
    panel("Ink", SOUTH, RETURN, .025, .14, .10, 1.22)
    panel("YhFascia", SOUTH, RETURN, .14, SILL, .15, .26)
    panel("YhFascia", SOUTH, RETURN, HEAD, top, .10, .32)
    panel("YhFascia", SOUTH, RETURN, top-.075, top, .32, 1.22)
    for a, b in ((SOUTH, FRONT), (END, RETURN)):
        for l, r in ((a, a+.32), (b-.32, b)):
            panel("YhFascia", l, r, SILL, HEAD, .10, .22)
    # 教室段让翼片对准窗框和分户墙，其余段按约 1.2 米等分。
    fins = [SOUTH+.054 + (FRONT-SOUTH-.054)*j/18 for j in range(18)]
    span = (END-FRONT)/ROOMS
    for i in range(ROOMS):
        z = FRONT+i*span
        fins.append(z)
        fins.extend(z+1.04+(span-2.08)*j/5 for j in range(6))
        for l, r in ((z, z+1.04), (z+span-1.04, z+span)):
            panel("YhFascia", l, r, SILL, HEAD, .10, .22)
    fins.extend(END+(RETURN-END-.054)*j/5 for j in range(6))
    for z in fins:
        panel("YhFascia", z-.054, z+.054, .14, top-.075, .23, 1.23)
        panel("YhZinc", z-.036, z+.036, .14, top-.075, 1.23, 1.245)
    for i in range(7):
        y = .155 + i*.105
        panel("YhMetal", SOUTH, RETURN, y, y+.058, .93, 1.14)


def build(m):
    for index, tag in enumerate(("三层", "四层", "五层"), 2):
        floor = sum(MAIN[:index])
        top = MAIN[index] - SLAB
        for side, wing in ((1, "东"), (-1, "西")):
            m.group(f"{tag} / {wing}立面")

            def panel(mat, a, b, low, high, inside=-.10, outside=.10):
                m.box(mat, side*(OUTER+(inside+outside)/2), floor+(low+high)/2,
                      (a+b)/2, outside-inside, high-low, b-a)

            _platforms(panel, top)
            _shades(panel, top, index)
            if index == 4:
                panel("YhStone", SOUTH, NORTH, top, top+SLAB, 0, 1.25)
