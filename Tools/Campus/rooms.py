"""室内陈设。朝西入口留空，坐标原点为各房间地面中心。"""
from math import cos, radians, sin


_COLORS = {
    'RmWall':'#F3EFE8', 'RmLight':'#FFFDEB', 'RmTrim':'#D6D8D5',
    'RmChrome':'#808F95', 'RmCharcoal':'#26353A', 'RmGlass':'#B8DAE6',
    'RmOak':'#D4A36C', 'RmWalnut':'#88563B', 'RmCurtain':'#80994C',
    'RmLeaf':'#8AC842', 'RmLemon':'#F8D049', 'RmBlue':'#4886D1',
    'RmSea':'#69C4D9', 'RmMint':'#B6E6C4', 'RmSky':'#ACDEF3',
    'RmChalkboard':'#345953', 'RmCrimson':'#C82030', 'RmScarlet':'#EC4439',
}


class _Room:
    def __init__(self, model, x, y, z, half_width):
        self.model, self.x, self.y, self.z = model, x, y, z
        for key, color in _COLORS.items():
            model.color(key, color)
        w = half_width
        for sign in (-1, 1):
            self.box('RmWall', 0, 1.695, sign*4.45, 2*w-.04, 3.39, .08)
            self.box('RmChrome', 0, .065, sign*4.395, 2*w-.2, .13, .04)
            self.box('RmWall', .05-w, 1.695, sign*2.93, .08, 3.39, 2.96)
            self.box('RmOak', .11-w, 1.25, sign*1.455, .10, 2.5, .095)
        self.box('RmWall', .05-w, 2.965, 0, .08, .85, 2.9)
        self.box('RmOak', .11-w, 2.52, 0, .10, .10, 3)
        self.box('RmWall', w-.05, 1.695, 0, .08, 3.39, 8.82)

    def box(self, material, x, y, z, w, h, d, yaw=0, solid=False):
        self.model.box(material, self.x+x, self.y+y, self.z+z, w, h, d, yaw, solid)

    def collider(self, x, y, z, w, h, d):
        self.model.collider(self.x+x, self.y+y, self.z+z, w, h, d)


def meeting(m, x, y, z):
    """B1 小报告厅，13 × 9 米。东端讲台，七排座椅分列中央过道两侧。"""
    room = _Room(m,x,y,z,6.5)
    box = room.box
    # 木条吊顶、灯列和嵌入式风口。
    box('RmWalnut',0,3.32,0,12.7,.12,6.0)
    for i in range(39):
        box('RmOak',(i-19)*.32,3.238,0,.115,.052,5.98)
    for u in (-5.2,-2.6,0,2.6,5.2):
        for v in (-2.33,-.78,.78,2.33):
            box('RmLight',u,3.195,v,.14,.044,.20)
    for u in (-3.22,2.75):
        box('RmTrim',u,3.177,0,.84,.09,.84)
        box('RmChrome',u,3.115,0,.65,.04,.65)
        box('RmWall',u,3.09,0,.54,.036,.54)
    for i in range(4):
        u=-4.8+i*2.73
        box('RmChrome',u,1.64,4.37,2.16,2.49,.095)
        box('RmGlass',u,1.64,4.30,1.99,2.32,.062)
        box('RmCharcoal',u,2.19,4.25,2.06,.045,.05)
        box('RmCharcoal',u,1.64,4.25,.044,2.4,.05)
    for i in range(12):
        box('RmTrim',i-5.5,1.74,-4.387,.024,3.29,.033)

    # 低讲台、双侧音箱。屏幕只保留红底与金色弧线，不固定临时活动标题。
    box('RmOak',5.51,.106,0,1.74,.21,8.48,solid=True)
    box('RmWalnut',4.63,.114,0,.035,.17,8.46)
    box('RmCharcoal',6.337,1.75,0,.15,2.68,5.51)
    box('RmCrimson',6.236,1.75,0,.079,2.53,5.36)
    for i in range(22):
        a,b=-2.68+5.36*i/22,-2.68+5.36*(i+1)/22
        for j,(mat,h) in enumerate((('RmScarlet',.24),('RmLemon',.042),('RmLight',.018))):
            def curve(t):
                return .70+.24*sin(t*1.75)*cos(t*.82)+.034*t*t+.091*j
            # 朝西，从室内看时，屏幕的右侧是 -Z。
            m.face(mat,[(x+6.184-.009*j,y+curve(t)+dy,z+t)
                        for t,dy in ((b,0),(b,h),(a,h),(a,0))])
    for side in (-1,1):
        box('RmCharcoal',6.18,2.57,side*3.63,.36,.65,.38)
        box('RmChrome',5.987,2.55,side*3.63,.036,.46,.26)
    box('RmWalnut',5.13,.741,-2.56,.51,1.06,.76,solid=True)
    box('RmOak',5.13,1.31,-2.56,.62,.083,.94)
    box('RmCharcoal',4.91,1.49,-2.35,.023,.30,.023)
    box('RmCharcoal',4.96,1.65,-2.35,.136,.052,.052)
    colors=('RmBlue','RmLeaf','RmLemon')
    for side in (-1,1):
        for row in range(7):
            u=-3.84+row*1.14
            for seat in range(4):
                v=side*(1.14+seat*.68)
                color=colors[(2*row+seat+side)%3]
                box(color,u,.452,v,.456,.065,.484)
                box(color,u-.225,.672,v,.065,.415,.482)
                for offset in (-.196,.196):
                    box('RmChrome',u,.245,v+offset,.04,.48,.036)
                    box('RmChrome',u,.034,v+offset,.46,.05,.041)
            room.collider(u,.44,side*2.16,.52,.88,2.53)


def _study_table(room, cx, cz):
    """六块梯形桌拼成一组，带金属脚架和不同颜色的塑料靠背椅。"""
    for index in range(6):
        angle=index*60
        s,c=sin(radians(angle)),cos(radians(angle))

        def at(u, v):
            return cx+u*c+v*s, cz-u*s+v*c

        def part(mat,u,h,v,w,t,d):
            a,b=at(u,v)
            room.box(mat,a,h,b,w,t,d,yaw=angle)

        def rim(height):
            points=[]
            for u,v in ((-.186,.35),(-.466,.83),(.466,.83),(.186,.35)):
                a,b=at(u,v)
                points.append((room.x+a, room.y+height, room.z+b))
            return points

        room.model.prism(('RmMint','RmSky','RmTrim')[index%3],rim(.742),rim(.785))
        part('RmChrome',0,.79,.78,.25,.014,.024)
        part('RmTrim',0,.668,.58,.52,.14,.37)
        for sign in (-1,1):
            part('RmChrome',.249*sign,.32,.63,.041,.63,.041)
            part('RmChrome',.249*sign,.033,.63,.049,.054,.41)
        chair=('RmBlue','RmSea','RmLeaf')[index%3]
        part(chair,0,.45,1.188,.444,.055,.432)
        part(chair,0,.676,1.388,.45,.398,.054)
        for sign in (-1,1):
            part('RmChrome',.184*sign,.236,1.192,.04,.459,.049)
            part('RmChrome',.184*sign,.025,1.192,.049,.045,.42)
    room.collider(cx,.45,cz,2.84,.9,2.87)


def psychology(m, x, y, z):
    """C8 心理教室，14 × 9 米。北侧书写面，中央保留十字通道。"""
    room = _Room(m,x,y,z,7)
    box = room.box
    box('RmChrome',0,1.63,4.34,5.12,1.55,.12)
    box('RmChalkboard',0,1.63,4.26,4.98,1.44,.06)
    box('RmTrim',0,.866,4.21,5.16,.07,.18)
    for sign in (-1,1):
        for i,color in enumerate(('RmMint','RmSky','RmTrim')):
            u=sign*(3.2+i*.93)
            box(color,u,1.93,4.373,.81,.98,.06)
            box('RmLight',u,2.18,4.332,.48,.068,.024)
        v=2.05*sign
        box('RmCharcoal',6.864,1.86,v,.096,1.96,3.91)
        box('RmGlass',6.796,1.86,v,.066,1.84,3.80)
        for off in (-1,0,1):
            box('RmCharcoal',6.74,1.86,v+off,.044,1.92,.05)
        for i in range(8):
            box('RmCurtain',6.61+i%2*.07,1.83,sign*(2.92+.15*i),.17,2.26,.156)
        box('RmOak',-6.875,1.40,sign*3.21,.099,2.78,1.29)
        box('RmGlass',-6.816,2.57,sign*3.21,.043,.32,1.15)
        for cz in (-2.37,2.37):
            _study_table(room,sign*3.44,cz)

    for u in (-4.65,0,4.65):
        for v in (-2.92,0,2.92):
            box('RmChrome',u,2.96,v,1.34,.072,.36)
            box('RmLight',u,2.91,v,1.27,.04,.302)
            for offset in (-.46,.46):
                box('RmChrome',u+offset,3.18,v,.019,.42,.019)
    for u in (-2.34,2.34):
        m.cylinder('RmChrome',x+u,y+3.17,z,.028,.44,8)
        m.cylinder('RmTrim',x+u,y+2.89,z,.152,.155,12)
        for angle in (0,120,240):
            box('RmChrome',u+.401*sin(radians(angle)),2.90,.401*cos(radians(angle)),
                .147,.04,.55,angle)
