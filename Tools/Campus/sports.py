"""育辉高中西侧运动区。坐标单位为米，+Z 朝北，地面碰撞由校园底板统一提供。"""

from math import acos, cos, pi, sin, sqrt


COLORS = {
    "TrackRed": "#B74B3F",
    "TrackApron": "#AA433A",
    "SportWhite": "#FFFAE9",
    "TrackPaint": "#F4D6C6",
    "FieldGrass": "#40834B",
    "FieldStripe": "#689943",
    "CourtBlue": "#69BBD4",
    "CourtAqua": "#41B6C2",
    "CourtNavy": "#4196B5",
    "CourtGold": "#F4BC58",
    "SportFrame": "#148F98",
    "SportNet": "#B5CBCB",
    "HoopRed": "#E25327",
}

CX, CZ = -174.0, 83.0
PAINT = "SportWhite"


def _rect(m, mat, x, y, z, w, d):
    a, b = w * 0.5, d * 0.5
    m.face(mat, [(x-a, y, z-b), (x-a, y, z+b), (x+a, y, z+b), (x+a, y, z-b)])


def _outline(m, x, y, z, w, d, line=0.1):
    for side in (-1, 1):
        _rect(m, PAINT, x + side*w/2, y, z, line, d-line)
        _rect(m, PAINT, x, y, z + side*d/2, w+line, line)


def _arc(m, mat, x, y, z, radius, width, start=0, end=2*pi, steps=32):
    """width 等于 0 时画实心扇形，否则以半径为中线画环形带。"""
    def point(r, a):
        return x + r*cos(a), y, z + r*sin(a)

    r0, r1 = radius - width/2, radius + width/2
    a = start
    for i in range(1, steps + 1):
        b = start + (end-start)*i/steps
        if width:
            m.face(mat, [point(r0, a), point(r0, b), point(r1, b), point(r1, a)])
        else:
            m.face(mat, [(x, y, z), point(radius, b), point(radius, a)])
        a = b


def _track(m):
    m.group("Track")
    inner, lane, count = 36.5, 1.22, 8
    # 第一道计量线距内沿 30 cm，两段直道和两个半圆合计 400 m。
    half = (400 - 2*pi*(inner + 0.30)) / 4
    outer = inner + count*lane
    _rect(m, "TrackRed", CX, .03, CZ, 2*outer, 2*half)
    for side, a in ((1, 0), (-1, pi)):
        z = CZ + side*half
        _arc(m, "TrackRed", CX, .03, z, outer, 0, a, a+pi, 64)
        _arc(m, "TrackApron", CX, .04, z, inner, 0, a, a+pi, 64)
        for i in range(count + 1):
            r = inner + i*lane
            _arc(m, "TrackPaint", CX, .054, z, r, .085, a, a+pi, 64)
            _rect(m, "TrackPaint", CX + side*r, .054, CZ, .085, 2*half)
        # 两侧直曲交界处的横线和接力区色标。
        x = CX + side*(inner + outer)/2
        _rect(m, PAINT, x, .059, z, count*lane, .15)
        for i in range(count):
            x = CX + side*(inner + (i + .5)*lane)
            _rect(m, "CourtGold", x, .059, z - side*20, .52, .15)


def _football(m):
    m.group("Football")
    # 105 × 68 m，白线外留窄草边，交替草纹横贯球场。
    for i in range(16):
        mat = "FieldGrass" if i % 2 == 0 else "FieldStripe"
        _rect(m, mat, CX, .05, CZ - 53 + (i+.5)*106/16, 68.8, 106/16)
    h = .063
    _outline(m, CX, h, CZ, 68, 105, .14)
    _rect(m, PAINT, CX, h, CZ, 68, .14)
    _arc(m, PAINT, CX, h, CZ, 9.15, .14, steps=56)
    _arc(m, PAINT, CX, h, CZ, .21, 0, steps=12)
    for s in (-1, 1):
        end = CZ + s*52.5
        for width, depth in ((40.32, 16.5), (18.32, 5.5)):
            for side in (-1, 1):
                _rect(m, PAINT, CX+side*width/2, h, end-s*depth/2, .14, depth)
            _rect(m, PAINT, CX, h, end-s*depth, width+.14, .14)
        spot = end - s*11
        _arc(m, PAINT, CX, h, spot, .18, 0, steps=12)
        angle, spread = -s*pi/2, acos(5.5/9.15)
        _arc(m, PAINT, CX, h, spot, 9.15, .14, angle-spread, angle+spread, 20)
        for side in (-1, 1):
            a = angle + side*pi/4
            _arc(m, PAINT, CX+side*34, h, end, 1, .12, a-pi/4, a+pi/4, 8)
        # 球门前框、后支撑、横网绳。
        for side in (-1, 1):
            x = CX + side*3.72
            m.box(PAINT, x, 1.28, end, .12, 2.56, .12, solid=True)
            m.box(PAINT, x, 1.28, end+s*1.8, .065, 2.56, .065)
            m.box(PAINT, x, 2.50, end+s*.9, .07, .07, 1.8)
        m.box(PAINT, CX, 2.50, end, 7.44, .12, .12)
        for i in range(7):
            m.box("SportNet", CX, .10 + .40*i, end+s*1.8, 7.44, .028, .028)
        for i in range(-8, 9):
            m.box("SportNet", CX + .42*i, 1.28, end+s*1.8, .028, 2.4, .028)


def _basket(m, x, z, s):
    pole = z + s*14.55
    board = z + s*12.8
    rim = z + s*12.4
    m.box("SportFrame", x, 1.7, pole, .22, 3.4, .22, solid=True)
    m.box("SportFrame", x, .51, pole, .48, .98, .56)
    m.box("SportFrame", x, 3.34, (board+pole)/2, .18, .18, 1.8)
    m.box(PAINT, x, 3.425, board, 1.8, 1.05, .08)
    for side in (-1, 1):
        m.box("HoopRed", x+side*.29, 3.27, board-s*.048, .04, .46, .02)
        m.box("HoopRed", x, 3.27+side*.21, board-s*.048, .56, .04, .02)
    m.box("HoopRed", x, 3.05, board-s*.10, .14, .05, .20)
    # 用切向短杆构成篮圈，从地面和空中都能看见。
    for i in range(12):
        a = i*pi/6
        m.box("HoopRed", x+.24*cos(a), 3.05, rim+.24*sin(a),
              .035, .035, .136, yaw=-i*30)
    for side in (-1, 1):
        m.box(PAINT, x+side*.18, 2.87, rim, .025, .36, .025)
        m.box(PAINT, x, 2.87, rim+side*.18, .025, .36, .025)


def _basketball(m):
    m.group("Basketball")
    _rect(m, "CourtBlue", -241.25, .03, 73.5, 34.5, 150)
    for x in (-249.875, -232.625):
        for row in range(5):
            z = 13.5 + row*30
            _rect(m, "CourtAqua", x, .037, z, 15, 28)
            _outline(m, x, .055, z, 15, 28)
            _rect(m, PAINT, x, .055, z, 15, .1)
            _arc(m, PAINT, x, .055, z, 1.8, .10, steps=24)
            for s in (-1, 1):
                _rect(m, "CourtGold", x, .045, z+s*11.1, 4.9, 5.8)
                _outline(m, x, .055, z+s*11.1, 4.9, 5.8)
                _arc(m, PAINT, x, .055, z+s*8.2, 1.8, .1, steps=20)
                arc = acos(6.6/6.75)
                angle = -s*pi/2
                _arc(m, PAINT, x, .055, z+s*12.4, 6.75, .1,
                     angle-pi/2+arc, angle+pi/2-arc, 24)
                length = 1.6 + sqrt(6.75**2 - 6.6**2)
                for side in (-1, 1):
                    _rect(m, PAINT, x+side*6.6, .055, z+s*(14-length/2), .1, length)
                _basket(m, x, z, s)


def _volleyball(m):
    m.group("Volleyball")
    _rect(m, "CourtBlue", -169.25, .03, 188.5, 92.5, 25)
    z = 188.5
    for n in range(6):
        x = -215.5 + (n+.5)*92.5/6
        _rect(m, "CourtNavy", x, .042, z, 9, 18)
        _outline(m, x, .055, z, 9, 18)
        for offset in (-3, 0, 3):
            _rect(m, PAINT, x, .055, z+offset, 9, .10)
        for side in (-1, 1):
            m.cylinder("SportFrame", x+side*5.25, 1.30, z, .075, 2.6, sides=8)
        m.box(PAINT, x, 2.43, z, 10.5, .085, .05)
        for i in range(4):
            m.box("SportNet", x, 1.43+i*.25, z, 10.5, .03, .03)
        for i in range(-9, 10):
            m.box("SportNet", x+i*.5, 1.93, z, .025, 1, .025)


def build(m):
    for name, color in COLORS.items():
        m.color(name, color)
    _track(m)
    _football(m)
    _basketball(m)
    _volleyball(m)
