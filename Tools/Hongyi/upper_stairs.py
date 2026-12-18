"""南北翼四处梯井的二至五层续梯，按到达层分组。"""
from itertools import accumulate
from math import ceil

import north_stairs as north
import stairs as south
from buildings import MAIN
from routes import bar, guard, stairs
from terrain import block


def _level_rail(m, x, edge, joint, y):
    # 斜扶手在交接处已有端柱，平扶手共用该柱。
    bar(m, "z", edge, joint, x, .108, y+1.05, y+1.14, "YhFascia")
    bar(m, "z", edge, joint, x, .09, y+.14, y+.19, "YhMetal")
    count = ceil(abs(joint-edge)/.32)
    for i in range(count):
        z = edge + (joint-edge)*i/count
        bar(m, "z", z-.024, z+.024, x, .055, y-.03, y+1.09, "YhFascia")


def _flight(m, x, width, edge, start, turn, floor, mid, rail_x):
    # 标准层比首层低。把多余进深留作进出梯平段，折返平台位置不动。
    a, b = sorted((edge, start))
    block(m, "HallFloor", x-width/2, x+width/2, a, b, floor, floor-.28)
    _level_rail(m, rail_x, edge, start, floor)
    (a, ha), (b, hb) = sorted(((start, floor), (turn, mid)))
    stairs(m, "z", x, a, b, ha, hb, width)
    half = width / 2 - .01
    base = [(x+dx, h-.33, z) for dx,h,z in (
        (-half,ha,a), (-half,hb,b), (half,hb,b), (half,ha,a))]
    m.prism("HallWhite", base, [(u,y+.21,z) for u,y,z in base])


def _pair(m, shaft, side, key, low, high, last):
    direction = 1 if shaft is north else -1
    edge, back = ((shaft.SOUTH, shaft.NORTH) if direction == 1
                  else (shaft.NORTH, shaft.SOUTH))
    turn, width = shaft.TURN, shaft.WIDTH
    inner, outer = shaft.INNER, shaft.OUTER
    inside, outside = inner+.06, outer-.06
    gap0, gap1 = inner+width-.06, outer-width+.06
    mid = (low+high)/2
    # 与 routes.stairs 使用同一阶数，踏面统一为 33 厘米。
    start = turn - direction * .33 * ceil((mid-low)/.165)

    def cross(x1, x2, z, y):
        a, b = sorted((side*x1, side*x2))
        guard(m, "x", a, b, z, y)

    m.group(key + "续梯")
    _flight(m, side*(inner+width/2), width, edge, start, turn, low, mid, side*gap0)
    _flight(m, side*(outer-width/2), width, edge, start, turn, high, mid, side*gap1)
    a, b = sorted((side*inner, side*outer))
    block(m, "Paving", a, b, min(turn, back), max(turn, back), mid, mid-.30)
    end = back - direction*.06
    cross(inside, outside, end, mid)
    for x in (inside, outside):
        _level_rail(m, side*x, end, turn, mid)
    cross(gap0, gap1, turn+direction*.06, mid)

    # 栏杆固定在楼板边。三、四层南北侧的出梯端仅封井缝，五层封至内侧。
    m.group(key + "梯井栏杆")
    for x in (inner-.06, outer+.06):
        guard(m, "z", shaft.SOUTH-.06, shaft.NORTH+.06, side*x, high)
    cross(inner-.06, outer+.06, back+direction*.06, high)
    cross(inner-.06 if last else gap0, gap1, edge-direction*.06, high)


def build(m):
    levels = tuple(accumulate(MAIN))
    for i, level in enumerate(("三层", "四层", "五层"), start=1):
        for shaft, wing in ((south, "南"), (north, "北")):
            for side, label in ((1, "东"), (-1, "西")):
                key = f"{level} / {label}{wing}"
                _pair(m, shaft, side, key, levels[i-1], levels[i], i == 3)
