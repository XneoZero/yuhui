"""南翼东西两端一至二层的折返梯。两侧从靠厅一跑起步，向南上行。"""
from routes import guard, stairs
from terrain import block


# X 为距楼中轴的绝对值，Z 由南向北。两条梯段净留 0.32 米梯井。
INNER, OUTER = 22.90, 28.30
SOUTH, TURN, NORTH = 53.90, 56.30, 64.50
LOW, MID, HIGH = .78, 4.14, 7.50
WIDTH = 2.54


def _flight(m, x, south_y, north_y):
    # 沿 Z 正向生成。靠厅段为南高北低，外侧段为南低北高。
    stairs(m, "z", x, TURN, NORTH, south_y, north_y, WIDTH)
    half = WIDTH / 2 - .01
    base = [(x+dx, y-.33, z) for dx,y,z in (
        (-half,south_y,TURN), (-half,north_y,NORTH),
        (half,north_y,NORTH), (half,south_y,TURN))]
    m.prism("HallWhite", base, [(u,y+.21,z) for u,y,z in base])


def build(m):
    for side, name in ((1, "东"), (-1, "西")):
        def cross(a, b, z, y):
            left, right = sorted((side*a, side*b))
            guard(m, "x", left, right, z, y)

        m.group(f"首层 / {name}侧折返梯")
        _flight(m, side*(INNER+WIDTH/2), MID, LOW)
        _flight(m, side*(OUTER-WIDTH/2), MID, HIGH)
        left, right = sorted((side*INNER, side*OUTER))
        block(m, "Paving", left, right, SOUTH, TURN, MID, MID-.30)
        cross(INNER+.06, OUTER-.06, SOUTH+.06, MID)
        for x in (INNER+.06, OUTER-.06):
            guard(m, "z", SOUTH+.06, TURN, side*x, MID)
        cross(INNER+WIDTH-.06, OUTER-WIDTH+.06, TURN-.06, MID)

        # 栏杆落在二层楼板上。北侧两跑分别接上行、下行平台。
        m.group(f"二层 / {name}侧梯口栏杆")
        cross(INNER-.06, OUTER+.06, SOUTH-.06, HIGH)
        for x in (INNER-.06, OUTER+.06):
            guard(m, "z", SOUTH-.06, NORTH+.06, side*x, HIGH)
        cross(INNER+WIDTH-.06, OUTER-WIDTH+.06, NORTH+.06, HIGH)
