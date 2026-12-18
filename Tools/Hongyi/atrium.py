"""南翼中厅。楼层位置沿用校园，通高与二层视线按 DCS_4608 和 A3 校正。"""
from math import ceil, cos, pi, sin

import buildings
import hall
from signs import label
from terrain import block
import threshold as floor

SECOND = buildings.MAIN[0]
CEILING = sum(buildings.MAIN[:2]) - .28
HALF, FRONT, BACK = 16.6, 50.35, 65.50


def deck(m, mat, lo, hi):
    # 南面通高至玻璃幕墙。校徽背后的东西向廊板连通两处平台。
    block(m,mat,-36.15,36.15,BACK,72.,hi,lo,False)
    for sign in (-1,1):
        for l,r,a,b in ((HALF,22.90,50.35,BACK),(28.30,36.15,50.35,BACK),
                        (22.9,28.3,50.35,53.90),(22.9,28.3,64.50,BACK)):
            block(m,mat,*sorted((sign*l,sign*r)),a,b,hi,lo,False)


def guard(m, axis, plane, a, b, color="HallWhite"):
    def bar(u, y, width, height, depth, mat):
        if axis == "x":
            m.box(mat,u,y,plane,width,height,depth)
        else:
            m.box(mat,plane,y,u,depth,height,width)
    y = SECOND
    bar((a+b)/2,y+1.12,b-a,.082,.135,"HallTimber")
    bar((a+b)/2,y+.18,b-a,.074,.085,color)
    n = ceil((b-a)/.155)
    for i in range(n+1):
        w=.075 if i%10==0 else .037
        bar(a+(b-a)*i/n,y+.62,w,.96,.06,color)


def balcony(m):
    m.group("二层 / 两端平台与校徽墙后通道")
    deck(m,"YhFrame",SECOND-.30,SECOND)
    deck(m,"HallWhite",7.085,7.20)
    m.group("二层 / 中厅栏板与扶手")
    # 两端圆转的白色实心栏板，局部抬升至扶手，开敞处可俯看一层。
    for sign in (-1,1):
        left,right = sorted((sign*3.58,sign*HALF))
        block(m,"HallWhite",left,right,65.35,65.65,SECOND+.14,6.2)
        block(m,"HallTimber",left,right,65.32,65.69,6.23,6.16)
        guard(m,"x",BACK,left,right)
        guard(m,"z",sign*HALF,FRONT,BACK)
        for j in range(18):
            a, b = j/18, (j+1)/18
            def end(t):
                return sign*(12.35+3.08*t), SECOND+.16+.995*(.5-.5*cos(t*pi))
            x1,h1=end(a)
            x2,h2=end(b)
            if x1>x2:
                x1,x2,h1,h2=x2,x1,h2,h1
            top = [(x1,h1,65.35),(x1,h1,65.65),(x2,h2,65.65),(x2,h2,65.35)]
            m.prism("HallWhite",[(x,SECOND+.14,z) for x,_,z in top],top)
        block(m,"HallWhite",*sorted((sign*15.43,sign*(HALF+.12))),65.35,65.65,SECOND+1.155,SECOND+.14)
        for lo,hi in ((FRONT,FRONT+1.65),(BACK-1.45,BACK)):
            block(m,"HallWhite",sign*HALF-.12,sign*HALF+.12,lo,hi,SECOND+1.155,SECOND+.14)
        block(m,"HallWhite",sign*HALF-.12,sign*HALF+.12,FRONT,BACK,SECOND+.14,6.94)
        # 中庭一侧二层开敞，靠外栏杆与一楼玻璃门之间保留环廊。
        for u in (6.75,13.5,19.8):
            m.box("HallWhite",sign*u,(SECOND+CEILING)/2,71.62,.86,CEILING-SECOND,.76)
            m.box("YhAmber",sign*u,(SECOND+CEILING)/2,71.23,.71,CEILING-SECOND-.04,.06)
    # 正面保留幕墙与封边，不从正中央架走道。
    m.group("二层 / 南立面")
    block(m,"HallWhite",-HALF,HALF,50.28,50.36,7.87,7.18)
    m.group("首层 / 中厅通高柱")
    for x in (-14.9,-6.8,6.8,14.9):
        m.box("HallWhite",x,(CEILING+floor.LEVEL)/2,53.76,1.02,CEILING-floor.LEVEL,.94)
    for x in (-19.8,-6.8,6.8,19.8):
        m.box("HallWhite",x,(CEILING+SECOND)/2,66.6,1.02,CEILING-SECOND,1.02)


def emblem_wall(m):
    m.group("首层 / 校徽与木格栅")
    y,z = floor.LEVEL, BACK
    h = CEILING-y
    m.box("HallBronze",0,y+h/2,z,6.02,h,.46)
    for s in (-1,1):
        m.box("HallWhite",s*3.3,y+h/2,z,.64,h,.86)
    for j in range(66):
        u=(j-32.5)*.091
        end=y+1.10+.55*sin(u*2.65)+.30*cos(u*4.75)+.48*cos(u*1.96)
        end=max(y+.08,end)
        m.box("HallTimber",u,y+h*.5,z-.3,.068,h,.165)
        m.box("HallGold",u,(CEILING+end)/2,z-.4,.064,CEILING-end,.06)
    # 按照片中校徽与二层扶手的相对关系定位。文字和创校年份仍用项目既有字形。
    hall.emblem(m,0,7.96,z-.49,1.20)
    label(m,"玉林市育辉高级中学","HallBronze",0,5.06,z-.51,5.33,.60)
    for x in (-2.5,-1.25,1.25,2.5):
        m.cylinder("HallBronze",x,y+.15,z-.79,.16,.3,10)
        for offset in (-.13,0,.13):
            m.box("HallPlant",x+offset,y+.39,z-.79,.13,.3 if offset else .48,.17)


def build(m):
    balcony(m)
    emblem_wall(m)
    m.group("三层 / 中厅顶板与灯槽")
    m.box("HallWhite",0,CEILING-.04,59.6,43.5,.08,18.)
    for x in (-16.62,-6.8,6.8,16.62):
        m.box("HallWhite",x,CEILING-.19,59.60,.66,.22,12.9)
        for z in range(55,66,2):
            m.cylinder("HallMetal",x,CEILING-.31,z,.09,.024,16)
            m.cylinder("HallLight",x,CEILING-.325,z,.066,.012,16)
    for z in (53.52,65.64):
        m.box("HallWhite",0,CEILING-.19,z,34.0,.22,.85)
        m.box("HallLight",0,CEILING-.30,z,33.1,.024,.07)
    for x in (-16.15,16.15):
        m.box("HallLight",x,CEILING-.1,59.58,.075,.052,11.2)

