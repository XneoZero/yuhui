"""A3 与 DCS_4608 的白栏板装饰。几何笔画可随整个模型导出，无需安装字体。"""
from math import hypot


# 手绘单线字。每两个十六进制数为一个点的横、纵坐标，左上角为 00。
# 连续的点构成一笔，空格为抬笔。小字只保留正面，避免侧壁遮住细小的字腔。
STROKES = {
    "社": "2042 1363452719 363e 4568 75e5 a0ad 5ded",
    "会": "70623517 7093b5e7 45b5 18e8 685b2dcd aacced",
    "主": "6082 14e4 747d 38c8 1ded",
    "义": "6083 2225497bbdee c2a7885b1e",
    "核": "0454 303f 341709 3457 90b2 63f3 9377b7 c5986b e8ac6e bbee",
    "心": "260b 454c5dbdccc9 6194 c5ea",
    "价": "501707 343e a08468 a0b4f6 787b6e c7ce",
    "值": "501707 343e 53e3 a0a5 6d65d5dd 67d7 69d9 6bdb 4eee",
    "观": "1262593b1d 146c 7a72d2da a5a88c6e b9bdceeeeb",
    "富": "6082 1412d2d4 34b4 3638b8b636 2a2ececa2a 2ccc 7a7e",
    "强": "1151541418585d4e3e 7174d4d171 777adad777 a4ad 6ded cbee",
    "民": "2e21c1c525 28e8 75899bbcdeeeeb 2e7c",
    "文": "7083 14e4 446879aced a4896b3d1e",
    "明": "1c12525b1b 1656 7e8b82d2ddceae 85d5 89d9",
    "和": "6113 0575 323f 351808 4569 8c83e3ec8c",
    "谐": "2143 06464d6b 606695 63a3 b0b5c6f6f4 b4e2 a678 787eeee878 7beb",
    "自": "8053 232eded323 26d6 2ada",
    "由": "242eded424 707d 29d9",
    "平": "12e2 727e 2447 c4a7 09f9",
    "等": "3013 1272 4264 9074 92e2 b2c4 25d5 7477 17e7 1aea a7ad9e7e 3b5d",
    "公": "603517 9194c6e8 765a3dcd abee",
    "正": "12e2 727d 363d 78d8 1ded",
    "法": "1133 0527 1d4a 63d3 a0a7 47e7 977b6dcd abee",
    "治": "1133 0527 1d4a a07556d5 b3e7 686eddd868",
    "爱": "d122 3345 7385 c3b5 1816d6d8 28c8 655a2e 5aba9c6e 5a9dee",
    "国": "111eded111 34b4 747b 37b7 3bbb 98aa",
    "敬": "0272 2023 5053 2407 26666d5e4e 181c4c4818 a08677 94f4 d4ab7e 879bde",
    "业": "505d 909d 143a d4ba 0ded",
    "诚": "1133 06464d6b 5d6a63e3 67979b8c7c a0b9cdddfeeb e7bc8e c1d2",
    "信": "501707 343e 90a2 53f3 66d6 68d8 6a6ededa6a",
    "友": "13e3 60583b1e 57c7996c4e 579bee",
    "善": "4152 a192 23d3 7379 35c5 27d7 3859 b8a9 1aea 3c3ebebc3c",
}


def _stroke(m, mat, x1, y1, x2, y2, width, z):
    length = hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    dx, dy = (x2 - x1) * width / length / 2, (y2 - y1) * width / length / 2
    m.face(mat, [(x1-dx-dy,y1-dy+dx,z), (x2+dx-dy,y2+dy+dx,z),
                 (x2+dx+dy,y2+dy-dx,z), (x1-dx+dy,y1-dy-dx,z)])


def _line(m, words, x, y, size, pitch, mat, z):
    unit = size / 16
    for i, char in enumerate(words):
        cx = x + (i - (len(words) - 1) * .5) * pitch
        for stroke in STROKES[char].split():
            points = [(cx + (int(a, 16)-7.5) * unit, y + (7.5-int(b, 16)) * unit)
                      for a, b in zip(stroke[::2], stroke[1::2])]
            for p, q in zip(points, points[1:]):
                _stroke(m, mat, *p, *q, unit * 1.13, z)


def build(m):
    m.group("二层 / 中厅栏板题字")
    red = m.color("BalconyRed", "#9C1A2B")
    white = m.color("BalconyIvory", "#FFF8ED")
    _line(m, "社会主义核心价值观", -9.05, 6.92, .83, 1.01, red, 65.32)
    # A3 正面可辨前三组，后半按通常顺序补齐。每块两行，各二字。
    for i, words in enumerate(("富强民主", "文明和谐", "自由平等",
                               "公正法治", "爱国敬业", "诚信友善")):
        x, y = 4.54 + i * 1.79, 6.92
        corners = [(-.25,.65), (.25,.65), (.615,.285), (.615,-.285),
                   (.25,-.65), (-.25,-.65), (-.615,-.285), (-.615,.285)]
        m.face(red, [(x+u, y+v, 65.32) for u,v in corners])
        for j, (u,v) in enumerate(corners):
            a,b = corners[j-1]
            spans = ((.1,.46),(.54,.9)) if j % 2 else ((.12,.2),(.35,.44),(.56,.65),(.8,.88))
            for t, s in spans:
                _stroke(m, white, x+.87*(a+t*(u-a)), y+.87*(b+t*(v-b)),
                        x+.87*(a+s*(u-a)), y+.87*(b+s*(v-b)), .022, 65.309)
        _line(m, words[:2], x, y+.17, .30, .34, white, 65.309)
        _line(m, words[2:], x, y-.17, .30, .34, white, 65.309)
