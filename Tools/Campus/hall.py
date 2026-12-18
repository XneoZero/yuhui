"""弘毅楼首层。照片确定场景特征，局部尺寸、柱距和桌位为示意。"""
from math import cos, pi, sin
from signs import label
from terrain import AXIS_X


PALETTE = {
    'HallFloor': '#E1E4E8', 'HallGrout': '#BEC6CC', 'HallStone': '#939DA8',
    'HallWhite': '#FAF9F3', 'HallLight': '#FFF6CE', 'HallMetal': '#66727D',
    'HallRed': '#B6343B', 'HallGold': '#D5B476', 'HallTimber': '#B78D64',
    'HallBronze': '#583E2C', 'HallDark': '#232D39', 'HallBlue': '#10539D',
    'HallWater': '#179EBF', 'HallSky': '#87C9E4', 'HallYellow': '#CEC370',
    'HallTable': '#347ECE', 'HallStool': '#907DBF', 'HallPlant': '#528552',
}


def arcade(m):
    """浅色石材铺地与架空层。地面碰撞沿用全校公共地面。"""
    def tile(x, z, w, d, y, material):
        a, b = w / 2, d / 2
        m.face(material, [(x-a,y,z-b), (x-a,y,z+b), (x+a,y,z+b), (x+a,y,z-b)])

    for x, z, w, d in [(AXIS_X,59.18,72.2,17.64), (-28.925,87,14.35,38), (28.925,87,14.35,38)]:
        tile(x,z,w,d,.042,'HallFloor')
        for i in range(1,int(w/1.25)+1):
            tile(x-w/2+i*1.25,z,.012,d,.046,'HallGrout')
        for i in range(1,int(d/1.25)+1):
            tile(x,z-d/2+i*1.25,w,.012,.047,'HallGrout')
        m.box('HallWhite',x,7.14,z,w,.105,d)

    def column(x, z, stone='HallStone'):
        m.box(stone,x,3.59,z,1.02,7.16,1.02,solid=True)
        m.box('HallMetal',x,.12,z,1.04,.18,1.04)
        for i in range(1,6):
            m.box('HallMetal',x,i*1.2,z,1.035,.018,1.035)

    # 纵向两翼，留出两排方柱之间的社团活动空间。
    for x in (-28.925,28.925):
        for z in (67.2,76.6,86.9,96.2,105.25):
            for u in (x-6.2,x+6.2):
                column(u,z)
            m.box('HallWhite',x,6.83,z,13.88,.54,.84)
        for i in range(17):
            z=68.5+i*2.2
            m.box('HallMetal',x-2.8,6.24,z,.9,.06,.066)
            if i % 2 == 0:
                m.cylinder('HallLight',x,7.05,z,.17,.10)
        m.box('HallGrout',x-2.8,6.42,86.5,.81,.31,38.1)
        m.box('HallRed',x+2.8,6.47,86.5,.092,.092,38.1)

    for x in (-35.125,-22.725,-15.5,-7.5,7.5,15.5,22.725,35.125):
        column(x,51.05,'HallWhite' if abs(x)<18 else 'HallStone')
    for x in (-19.8,-6.8,6.8,19.8):
        column(x,66.6,'HallWhite')
    for z in (51.1,67.15):
        m.box('HallWhite',AXIS_X,6.8,z,71.3,.62,1.34)
    for x in (-19.8,-6.8,6.8,19.8,28.925):
        m.box('HallWhite',x,6.84,59.1,.96,.48,15.6)
    for x in (-13.3,AXIS_X,13.3,24.45):
        for u in (x-4,x+4):
            m.box('HallLight',u,7.035,59.1,.13,.13,11.64)
        for z in (53.35,64.85):
            m.box('HallLight',x,7.035,z,7.88,.13,.13)


def emblem(m, x, y, z, r):
    """简化的校徽，取蓝白色环、校门线稿、校名与创校年份。"""
    def disk(mat, radius, depth):
        m.face(mat, [(x+r*radius*cos(i*pi/24), y-r*radius*sin(i*pi/24), z-depth)
                     for i in range(48)])

    def stroke(u, v, w, h):
        m.box('HallWhite',x+u*r,y+v*r,z-.078,r*w,r*h,.018)

    disk('HallBlue',1,0)
    disk('HallWhite',.963,.012)
    disk('HallBlue',.772,.025)
    label(m,'育辉','HallWhite',x,y+.4*r,z-.055,.52*r,.24*r)
    for v, width in ((.15,1.15),(.08,1.02),(0,1.02),(-.08,1.02),(-.18,1.30)):
        stroke(0,v,width,.036)
    for sign in (-1,1):
        stroke(sign*.48,-.055,.05,.41)
        stroke(sign*.23,-.205,.035,.18)
        stroke(sign*.6,-.235,.03,.13)
    for j, segments in enumerate(('abged','abcdef','abged','bc')):
        for key,u,v,w,h in (('a',0,.07,.086,.015), ('b',.04,.035,.015,.07),
                            ('c',.04,-.035,.015,.07), ('d',0,-.07,.086,.015),
                            ('e',-.04,-.035,.015,.07), ('f',-.04,.035,.015,.07),
                            ('g',0,0,.086,.015)):
            if key in segments:
                stroke((j-1.5)*.14+u,-.51+v,w,h)


def foyer(m):
    # 校徽墙正对南入口，位于 x=-6.8 和 6.8 的两根柱子之间，左右绕行进中庭。
    x, z = AXIS_X,65.5
    m.box('HallBronze',x,3.54,z,6.02,7.04,.46,solid=True)
    for sign in (-1,1):
        m.box('HallWhite',x+sign*3.3,3.55,z,.64,7.1,.86,solid=True)
    for j in range(48):
        u=(j-23.5)*.125
        end=.78+.39*sin(u*2.65)+.25*cos(u*4.75)+.40*cos(u*1.96)
        end=max(.08,end)
        m.box('HallTimber',x+u,3.55,z-.3,.091,7.03,.165)
        m.box('HallGold',x+u,(7.04+end)/2,z-.4,.083,7.04-end,.06)
    emblem(m,x,5.08,z-.49,1.05)
    label(m,'玉林市育辉高级中学','HallBronze',x,2.68,z-.49,5.3,.56)
    for i in (-2,-1,1,2):
        u=x+1.25*i
        m.cylinder('HallBronze',u,.19,z-.79,.16,.3,10)
        for offset in (-.13,0,.13):
            m.box('HallPlant',u+offset,.43,z-.79,.13,.3 if offset else .48,.17)


def display(m, x, z):
    """B4 电子屏贴在西南角黄墙的东面，沿 +Z 横排，使用墙体本身的碰撞。"""
    m.box('HallWhite',x+.04,2.90,z,.08,5.72,8.19)
    m.box('HallTimber',x+.03,6.32,z,.06,1.12,8.19)
    for j in range(45):
        m.box('HallGold',x+.09,6.32,z+(j-22)*.18,.10,1.12,.078)
    m.box('HallDark',x+.15,3.30,z,.14,3.68,6.96)
    m.box('HallSky',x+.23,3.30,z,.035,3.38,6.64)
    for sign in (-1,1):
        m.box('HallDark',x+.175,4.36,z+sign*3.68,.18,1.52,.21)
    for j in range(28):
        a,b=j*6.64/28-3.32,(j+1)*6.64/28-3.32
        m.face('HallWater',[(x+.255,h,z+t) for t,h in
                           ((a,1.61),(a,1.88+.16*sin(a)),(b,1.88+.16*sin(b)),(b,1.61))])
    label(m,'玉林市育辉高级中学','HallBlue',x+.264,3.48,z,5.36,.56,east=True)


def table_tennis(m, x, z, across=False):
    """2.74 × 1.525 米蓝色球桌，红色斜撑和网架。"""
    def point(u,y,v):
        return (x+v,y,z-u) if across else (x+u,y,z+v)

    def box(mat,u,y,v,w,h,d):
        m.box(mat,*point(u,y,v),d if across else w,h,w if across else d)

    def brace(u,v,t,y):
        def section(dx,dy):
            return [point(dx+a,dy,v+b) for a,b in
                    ((-.047,-.035),(-.047,.035),(.047,.035),(.047,-.035))]
        m.prism('HallRed',section(u,.051),section(t,y))

    m.collider(x,.43,z,1.525 if across else 2.74,.82,2.74 if across else 1.525)
    box('HallDark',0,.754,0,2.74,.067,1.525)
    box('HallTable',0,.793,0,2.735,.015,1.52)
    box('HallWhite',0,.804,0,2.7,.006,.012)
    for sign in (-1,1):
        box('HallWhite',1.35*sign,.804,0,.022,.006,1.52)
        box('HallWhite',0,.804,.74*sign,2.67,.006,.021)
        box('HallRed',0,.858,.816*sign,.035,.21,.032)
        box('HallRed',0,.755,.785*sign,.051,.048,.13)
        box('HallRed',.91*sign,.135,0,.071,.069,1.20)
        for side in (-.56,.56):
            brace(sign*1.01,side,sign*.44,.73)
            brace(sign*.61,side,sign*1.05,.73)
    for i in range(5):
        box('HallRed',0,.822+i*.032,0,.012,.012,1.63)
    for i in range(-22,23):
        box('HallRed',0,.886,i*.036,.009,.147,.008)


def ping_pong(m):
    # 西南黄墙的开口与西侧视线分别对准通行轴和行健体艺馆。
    wall_x,wall_z,thickness=-21.92,56.17,.31
    display(m,wall_x+thickness/2,wall_z)
    for a,b in ((-35.55,-29.35),(-26.65,-21.9)):
        x=(a+b)/2
        m.box('HallYellow',x,3.47,52.1,b-a,6.94,.3,solid=True)
        m.box('HallTimber',x,3.5,52.28,b-a-.53,6.95,.09)
        for off in (-1,1):
            u=x+off*1.09
            m.box('HallGrout',u,1.46,52.36,1.49,2.91,.11)
            m.box('HallMetal',u+.55,1.23,52.44,.084,.24,.08)
            m.box('HallRed',u,2.12,52.43,.51,.24,.04)
    m.box('HallYellow',wall_x,3.45,wall_z,thickness,6.90,8.44,solid=True)
    for j in range(1,9):
        m.box('HallWhite',-22.09,j*.76,56.17,.018,.024,8.38)
    for j in range(9):
        for k in range(8):
            m.box('HallWhite',-22.09,.39+.76*j,52.4+k+.38*(j%2),.018,.74,.023)
    m.box('HallDark',-22.1,.12,56.17,.06,.17,8.43)
    for x in (-31.5,-25.0):
        m.cylinder('HallGold',x,6.95,56.68,1.84,.22,40)
        m.cylinder('HallLight',x,6.826,56.68,1.70,.05,40)
    table_tennis(m,-31.8,55.1)
    table_tennis(m,-31.8,59.0)
    table_tennis(m,-31.8,64.8,True)


def activities(m):
    for x,z,side in ((-24.5,78.8,-1),(-33.0,94.3,1),(24.8,91.6,1),(33.0,73.0,-1)):
        for i in (-1,0,1):
            u=z+i*1.03
            m.box('HallGold',x,.793,u,.54,.057,1.0)
            m.box('HallGrout',x,.686,u,.51,.16,.96)
            m.collider(x,.43,u,.54,.81,1.0)
            for dz in (-.41,.41):
                m.box('HallMetal',x,.36,u+dz,.047,.62,.049)
                m.box('HallMetal',x,.075,u+dz,.52,.061,.058)
            m.box('HallWhite',x,.83,u-.18,.30,.014,.22,yaw=i*7)
            m.box('HallBlue' if i else 'HallRed',x,.846,u+.19,.26,.042,.18)
        for off in (-.83,.83):
            u=x-side*.74
            m.box('HallStool',u,.42,z+off,.35,.055,.35)
            for dx in (-.127,.127):
                m.box('HallStool',u+dx,.22,z+off,.045,.36,.29)
            m.collider(u,.24,z+off,.35,.42,.35)


def build(m):
    m.group('Lobby')
    for key, value in PALETTE.items():
        m.color(key,value)
    arcade(m)
    foyer(m)
    ping_pong(m)
    activities(m)
