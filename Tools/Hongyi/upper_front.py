"""弘毅楼三至五层南墙。按南门实景和南向航拍估放窗格、窗台及遮阳翼。"""

from terrain import block


SOUTH, INSIDE = 50.35, 50.60
AXES = (-18.6, -6.2, 6.2, 18.6)
LEVELS = (("三层", 11.50, 15.12), ("四层", 15.40, 19.02), ("五层", 19.30, 23.12))


def _storey(m, tag, floor, ceiling):
    h = ceiling - floor

    def panel(mat, a, b, bottom, top, south=SOUTH, north=INSIDE):
        block(m, mat, a, b, south, north, floor + top, floor + bottom, False)

    def window(a, b, count, corner=False):
        # 下部窗台与上部过梁之间只有玻璃和细框，平台及教室均可向外看。
        sill, head = (.72, h-.18) if corner else (.96, h-.31)
        panel("YhStone", a,b, 0,sill)
        panel("YhStone", a,b, head,h)
        panel("HySouthGlass", a,b, sill,head, 50.444,50.47)
        for i in range(count+1):
            x = a + i*(b-a)/count
            width = .046 if i % 2 == 0 else .033
            panel("Ink", x-width,x+width, sill,head, 50.28,50.547)
        for y in (sill, head-.51, head):
            panel("YhFascia", a,b, y-.041,y+.041, 50.25,50.55)
        panel("YhMetal", a,b, sill-.085,sill, 50.135,50.35)
        panel("Ink", a,b, head+.041,h, 49.48,50.35)
        if corner:
            panel("YhFascia", a,b, .08,sill-.085, 50.21,50.35)
            for i in range(5):
                y = .105 + .106*i
                panel("YhMetal", a,b, y,y+.052, 49.58,50.17)
            for i in range(count+1):
                x = a + i*(b-a)/count
                panel("YhFascia", x-.074,x+.074, .06,h, 49.07,50.25)
                panel("YhMetal", x-.048,x+.048, .06,h, 49.04,49.07)
        else:
            # 窗下浅石材横板，压顶和竖缝沿玻璃分格排列。
            panel("YhMetal", a,b, .19,sill-.085, 50.25,50.35)
            for i in range(1,count):
                x = a + i*(b-a)/count
                panel("YhFascia", x-.009,x+.009, .19,sill-.085, 50.237,50.25)

    m.group(tag + " / 南立面教室窗墙")
    for a,b in zip(AXES, AXES[1:]):
        window(a+1.79, b-1.79, 8)

    m.group(tag + " / 南立面立柱与橙色饰板")
    for x in AXES:
        panel("YhStone", x-1.79,x+1.79, 0,h)
        panel("YhFascia", x-.49,x+.49, 0,h, 49.01,50.35)
        panel("YhFrame", x-.245,x+.245, 0,h, 48.956,49.01)
        for sign in (-1,1):
            a,b = sorted((x+sign*.49,x+sign*1.79))
            panel("YhAmber", a,b, .22,h-.13, 49.54,50.35)
            for u in (a+.035,b-.035):
                panel("YhSoffit", u-.035,u+.035, .22,h-.13, 49.47,49.54)
            panel("YhFascia", a,b, h-.13,h, 49.47,50.35)
            panel("YhFascia", a,b, 0,.22, 49.47,50.35)

    for side, label in ((-1,"西"), (1,"东")):
        m.group(f"{tag} / 南立面{label}侧平台窗墙")

        def span(a,b):
            return (a,b) if side > 0 else (-b,-a)

        # 窄窗与角部高窗之间留出整片浅色墙垛。两端是窗墙，不设外廊护栏。
        window(*span(20.39,24.76), 4)
        panel("YhStone", *span(24.76,28.35), 0,h)
        panel("YhFascia", *span(24.76,25.12), 0,h, 49.13,50.35)
        panel("YhFrame", *span(25.12,28.24), 0,h, 49.06,50.35)
        panel("YhFascia", *span(28.24,28.35), 0,h, 49.18,50.35)
        for dx in (25.89,26.68,27.47):
            panel("YhStone", *span(dx-.015,dx+.015), 0,h, 49.05,49.06)
        window(*span(28.35,35.91), 8, corner=True)
        panel("YhStone", *span(35.91,36.15), 0,h)

    m.group(tag + " / 南立面层间收边")
    if tag == "三层":
        panel("YhFrame", -36.15,36.15, 0,.33, 49.08,50.35)
    else:
        panel("YhFrame", -36.15,36.15, -.28,0, 49.08,50.35)
        for a,b in zip((-24.76,*AXES), (*AXES,24.76)):
            panel("YhAmber", a+.48,b-.48, -.22,.015, 49.025,49.08)
    if tag == "五层":
        panel("YhFrame", -36.15,36.15, h-.165,h+.28, 49.02,50.35)


def build(m):
    m.color("HySouthGlass","#203454")
    for tag, floor, ceiling in LEVELS:
        _storey(m, tag, floor, ceiling)
