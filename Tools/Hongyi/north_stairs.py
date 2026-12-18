"""北翼一至二层折返梯。内侧向北上行，平台折返后从外侧向南出梯。"""
from routes import guard, stairs
from terrain import block

INNER, OUTER, WIDTH = 22.05, 27.75, 2.69
SOUTH, TURN, NORTH = 113.25, 119.10, 120.90
LOW, HIGH = .018, 7.50
MID = (LOW + HIGH) / 2


def _flight(m, x, south_y, north_y):
    stairs(m, "z", x, SOUTH, TURN, south_y, north_y, WIDTH)
    half = WIDTH / 2 - .01
    base = [(x+dx, y-.33, z) for dx,y,z in (
        (-half,south_y,SOUTH), (-half,north_y,TURN),
        (half,north_y,TURN), (half,south_y,SOUTH))]
    m.prism("HallWhite", base, [(u,y+.21,z) for u,y,z in base])


def build(m):
    low,mid,high=LOW,MID,HIGH
    for side, name in ((1, "东北"), (-1, "西北")):
        def cross(a, b, z, y):
            left, right = sorted((side*a, side*b))
            guard(m, "x", left, right, z, y)

        m.group(f"首层 / {name}梯段与平台")
        _flight(m, side*(INNER+WIDTH/2), low, mid)
        _flight(m, side*(OUTER-WIDTH/2), high, mid)
        left, right = sorted((side*INNER, side*OUTER))
        block(m, "Paving", left, right, TURN, NORTH, mid, mid-.30)
        cross(INNER+.06, OUTER-.06, NORTH-.06, mid)
        for x in (INNER+.06, OUTER-.06):
            guard(m, "z", TURN, NORTH-.06, side*x, mid)
        cross(INNER+WIDTH-.06, OUTER-WIDTH+.06, TURN+.06, mid)

        # 沿洞边内侧设置栏杆与固定扁钢，南边只封两跑中间的井缝。
        m.group(f"二层 / {name}梯井栏杆")
        for x in (INNER+.06, OUTER-.06):
            m.box("YhMetal", side*x, high-.06, (SOUTH+NORTH)/2, .12,.12,NORTH-SOUTH)
            guard(m, "z", SOUTH+.06, NORTH-.06, side*x, high)
        start,end=INNER+WIDTH-.06,OUTER-WIDTH+.06
        m.box("YhMetal",side*(start+end)/2, high-.06,SOUTH+.06,end-start,.12,.12)
        cross(start,end,SOUTH+.06,high)
