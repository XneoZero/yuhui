"""弘毅楼独立校对版。所有标高以校园地坪为零，+Z 从广场指向天井。"""
from math import ceil

# 室外前阶为原模型六级，每级 .13。门内不降板。DCS_4608 与 B3 仅给出坡向。
LEVEL, YARD = 6 * .13, .018
SOUTH, DOOR, TOE = 50.35, 68., 79.8
HALF = 21.75  # 西侧黄墙内皮至东侧架空区边界
EDGE = 29.50  # 两翼架空铺地保留原标高


def height(z):
    return LEVEL - (LEVEL - YARD) * min(1., max(0., (z-DOOR)/(TOE-DOOR)))


def floor(m):
    m.group("首层 / 门厅平地")
    m.box("HallFloor", 0, LEVEL/2, (SOUTH+DOOR)/2, 2*HALF, LEVEL, DOOR-SOUTH)
    # 单一平面，坡顶与平地共边。铺地分缝只画在表面，不做凸起的踏步。
    m.group("首层 / 门外缓坡")
    top = [(-HALF, LEVEL, DOOR), (-HALF, YARD, TOE),
           (HALF, YARD, TOE), (HALF, LEVEL, DOOR)]
    m.prism("CourtTile0", [(x, 0., z) for x, _, z in top], top)
    for a,b,key,mat in ((SOUTH, DOOR, "门厅平地", "HallGrout"),
                        (DOOR, TOE, "门外缓坡", "CourtJoint")):
        m.group("首层 / " + key)

        def joint(l,r,p,q,offset):
            m.face(mat, [(x, height(z)+offset, z) for x,z in
                         ((l,p),(l,q),(r,q),(r,p))])

        for i in range(-15,16):
            x = 1.25*i
            joint(x-.006, x+.006, a, b, .001)
        for i in range(1,ceil((b-a)/1.25)):
            z = a + 1.25*i
            joint(-HALF, HALF, z-.006, z+.006, .0015)

    # 原架空层、球桌与活动区沿用校园标高。两侧铺地收坡，不在通道中留下断崖。
    for sign, wing in ((-1, "西"),(1, "东")):
        m.group("首层 / " + wing + "侧地面收口")
        # 梯前平台与门厅齐平，梯井外缘退向架空层。
        a,b = sign*28.30, sign*30.2
        m.box("HallFloor",sign*(HALF+28.3)/2,LEVEL/2,(64.50+DOOR)/2,
              28.3-HALF,LEVEL,DOOR-64.50)
        panels = [[(sign*HALF,LEVEL,DOOR),(sign*HALF,YARD,TOE),
                   (a,.042,77.2),(a,LEVEL,DOOR)],
                  [(a,LEVEL,64.5),(a,LEVEL,DOOR),(b,.042,DOOR),(b,.042,64.5)],
                  [(a,LEVEL,DOOR),(a,.042,77.2),(b,.042,DOOR)]]
        for panel in panels:
            if sign < 0:
                panel.reverse()
            m.prism("HallFloor", [(x,0,z) for x,_,z in panel], panel)


def doors(m):
    """B3 中庭侧深色分框。从校徽墙两侧出门，坡面从玻璃外皮开始。"""
    m.color("LobbyGlass", "#A5C2CE")
    m.color("LobbyFrame", "#24323A")
    m.group("首层 / 中庭玻璃门")
    plane = DOOR-.065

    def bar(x,y,w,h,mat="LobbyFrame",d=.12):
        m.box(mat,x,y,plane,w,h,d)

    sill, lintel, ceiling = LEVEL, LEVEL+3.08, 6.50
    for sign in (-1,1):
        # 两个常开门洞，横梁和上部亮窗不断。
        cuts = (0, 1.81, 3.62, 6.22, 8.09, 9.96, 11.83, 14.43, 16.65, 18.86, 20.21, HALF)
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            x = sign*(a+b)/2
            bar(x,(lintel+ceiling)/2,b-a-.07,ceiling-lintel-.08,"LobbyGlass",.022)
            if i in (2,6):
                continue
            bar(x,(sill+lintel)/2,b-a-.07,lintel-sill-.08,"LobbyGlass",.022)
            bar(x,sill+.05,b-a,.10)
            for side in (-1,1):
                m.box("HallRed",x,sill+1.16,plane+side*.016,b-a-.08,.054,.008)
            if i in (1,3,5,7):
                u=sign*(b-.16 if i in (1,5) else a+.16)
                for side in (-1,1):
                    m.box("YhMetal",u,sill+1.3,plane+side*.085,.04,1.12,.045)
                    for y in (.84,1.76):
                        m.box("YhMetal",u,sill+y,plane+side*.052,.045,.045,.10)
        for x in cuts[1:]:
            bar(sign*x,(sill+ceiling)/2,.092,ceiling-sill)
    bar(0,(sill+ceiling)/2,.092,ceiling-sill)
    bar(0,lintel,HALF*2,.12)
    bar(0,ceiling,HALF*2,.19)

