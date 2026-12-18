"""二层南翼普通教室。参照 D23、_MG_0014 和 _MG_0018，课桌数量及间距为估值。

局部坐标以西南内墙角为原点，X 东、Y 北、Z 上。面向西侧黑板时，
左边为南向窗，右边是通往内廊的两扇门。房间外壳、门窗由楼层模块构建。
"""

from math import atan2, cos, pi, sin, tau
from random import Random


PALETTE = {
    'RoomSteel': '#9EADB5', 'RoomWhite': '#E6E5DD', 'RoomGraphite': '#303943',
    'RoomOak': '#D2B288', 'RoomMaple': '#E7D7B8', 'RoomTimber': '#886A50',
    'RoomBoard': '#203735', 'RoomScreen': '#344752', 'RoomPaper': '#F9F4E8',
    'RoomMint': '#79A79E', 'RoomBlue': '#497AA3', 'RoomRose': '#C67061',
    'RoomCloth': '#B1A593', 'RoomLamp': '#F7FCFF', 'RoomRed': '#CD3026',
    'RoomGold': '#FFDC52',
}

MID = 5.575
DESK_LINES = (1.75, 4.30, 6.85, 9.40)
BOOKS = ('RoomMint', 'RoomBlue', 'RoomRose', 'RoomPaper', 'RoomMaple', 'RoomWhite')


def _desk(m, x, y, side, rng):
    # 浅木桌板、包边、开口书斗和两侧钢脚。座椅向后略有错位。
    def part(mat, a, b, c, d, bottom, top):
        m.box(mat, x+a, x+b, y+c, y+d, bottom, top)

    part('RoomSteel', -.25,.25,-.34,.34,.745,.786)
    part('RoomMaple', -.233,.233,-.324,.324,.786,.792)
    part('RoomSteel', -.204,.19,-.289,.289,.562,.585)
    part('RoomWhite', -.204,-.179,-.284,.284,.585,.745)
    part(rng.choice(BOOKS), -.151,.155,-.214,.183,.585,rng.uniform(.615,.70))
    chair = rng.uniform(.377,.435)
    for sign in (-1,1):
        u = sign*.272
        part('RoomWhite', -.05,.055,u-.021,u+.021,.038,.59)
        part('RoomSteel', -.207,.202,u-.023,u+.023,0,.042)
        part('RoomWhite', -.19,.174,u-.018,u+.018,.585,.745)
        v = sign*.163
        part('RoomSteel', chair-.029,chair+.029,v-.018,v+.018,.036,.438)
        part('RoomGraphite', chair-.18,chair+.18,v-.018,v+.018,0,.037)
        part('RoomSteel', chair+.15,chair+.18,v-.014,v+.014,.444,.762)
    part('RoomWhite', chair-.203,chair+.204,-.213,.213,.431,.47)
    part('RoomSteel', chair+.174,chair+.202,-.219,.219,.652,.842)

    # 每对同桌外侧靠书，中间放练习本。颜色及收纳方式有少量差别。
    u = -.089*side
    part(rng.choice(BOOKS), -.128,.186,u-.176,u+.176,.792,.804)
    part('RoomPaper', -.124,.18,u-.17,u-.005,.804,.819)
    part('RoomPaper', -.124,.18,u+.005,u+.17,.804,.819)
    if rng.random() < .76:
        for i in range(4 if side > 0 else 3):
            v = side*(.126+i*.052)
            part(rng.choice(BOOKS), -.191,.016,v-.025,v+.025,.792,rng.uniform(1.01,1.109))
    else:
        for i in range(3):
            v = side*.211
            z = .792+i*.037
            part(rng.choice(BOOKS), -.197,.056,v-.096,v+.096,z,z+.037)
    if rng.random() < .13:
        m.disk(rng.choice(BOOKS), x+.135,y+.221*side,.792,1.00,.046,8)
        m.disk('RoomGraphite', x+.135,y+.221*side,1.00,1.037,.041,8)


def middle(m,depth):
    # 首层正中一跨较窄。四列双人桌、五排朝西，内廊一侧空出两扇门。
    rng=Random(18)
    for line in DESK_LINES:
        y=line+(depth-11.15)*.5
        for row in range(5):
            for side in (-1,1):
                _desk(m,-1.89+row*1.01,y+side*.35,side,rng)


def _dial(m, x, y, z, radius, mat, n=24):
    # 西墙上朝 +X 的圆盘，三角扇兼容仅支持三、四边面的导出器。
    points = [(x, y+radius*cos(tau*i/n), z+radius*sin(tau*i/n)) for i in range(n)]
    for i in range(n):
        m.face(mat, [(x,y,z),points[i-1],points[i]])


def _flag_clock(m):
    # 旗面 30 × 20 格。四颗小星各有一角指向大星中心。
    m.box('RoomRed', .002,.017,MID-.60,MID+.60,2.89,3.69)
    for a,b,r in ((5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)):
        y, z = MID+(a-15)*.04, 3.69-b*.04
        angle = pi/2 if r==3 else atan2(b-5,5-a)
        points = []
        for i in range(10):
            rad = .04*r*(1 if i%2==0 else .381966)
            t = angle+i*pi/5
            points.append((.021,y+rad*cos(t),z+rad*sin(t)))
        for i in range(10):
            m.face('RoomGold', [(.021,y,z),points[i-1],points[i]])

    z = 2.615
    _dial(m,.045,MID,z,.212,'RoomGraphite')
    _dial(m,.051,MID,z,.191,'RoomPaper')
    for i in range(12):
        a = tau*i/12
        m.beam('RoomGraphite',(.057,MID+.153*cos(a),z+.153*sin(a)),
               (.057,MID+.179*cos(a),z+.179*sin(a)),.009)
    for a,r in ((2.12,.107),(.524,.145)):
        m.beam('RoomGraphite',(.063,MID,z),(.063,MID+r*cos(a),z+r*sin(a)),.012)


def _teaching(m):
    b = m.box
    # 推拉黑板、中央一体机和粉笔槽。保留熄屏状态。
    b('RoomSteel',0,.105,MID-2.79,MID+2.79,.86,2.37)
    b('RoomBoard',.105,.131,MID-2.75,MID+2.75,.9,2.33)
    b('RoomGraphite',.131,.152,MID-1.23,MID+1.23,.91,2.32)
    b('RoomScreen',.152,.157,MID-1.18,MID+1.18,.95,2.28)
    b('RoomWhite',.09,.235,MID-2.77,MID+2.77,.848,.88)
    for i,mat in enumerate(('RoomPaper','RoomRose','RoomMint')):
        y = MID-.46+i*.139
        b(mat,.176,.20,y,y+.098,.88,.902)
    b('RoomGraphite',.138,.211,MID+.76,MID+.958,.88,.933)
    for y in (MID-2.58,MID+2.58):
        b('RoomWhite',0,.138,y-.133,y+.133,2.415,2.79)
        _dial(m,.141,y,2.64,.089,'RoomSteel',16)
    _flag_clock(m)

    # 左红右绿的宣传栏和白色通知单，避免臆造墙上内容。
    for y,frame,inside in ((1.805,'RoomRose','RoomOak'),(9.345,'RoomMint','RoomMaple')):
        b(frame,0,.036,y-.795,y+.795,.87,2.36)
        b(inside,.036,.041,y-.742,y+.742,.922,2.306)
        b(frame,.041,.046,y-.56,y+.56,2.128,2.221)
        for i in range(3):
            u = y-.479+.48*i
            if y < MID:
                for j in range(4):
                    h = 1.16+j*.23
                    b(frame,.041,.049,u-.134,u+.134,h,h+.074)
            else:
                for j in range(2):
                    h = 1.01+j*.54
                    b('RoomPaper',.041,.048,u-.185,u+.185,h,h+.492)
                    b('RoomBlue',.048,.052,u-.13,u+.13,h+.41,h+.436)

    # 靠窗的柜机与教师电脑讲台。中间保留贯穿教室前沿的走道。
    b('RoomWhite',.04,.55,.46,1.15,0,1.97)
    b('RoomGraphite',.55,.566,.50,1.11,1.57,1.91)
    for i in range(5):
        z = 1.6+i*.061
        b('RoomSteel',.566,.578,.50,1.11,z,z+.018)
    b('RoomSteel',.55,.56,.72,.89,1.41,1.49)
    b('RoomSteel',.742,1.21,2.63,3.82,0,.105)
    b('RoomMaple',.755,1.196,2.65,3.80,.105,.945)
    b('RoomTimber',.68,1.28,2.55,3.90,.945,1.003)
    b('RoomMaple',.68,1.28,2.55,3.90,1.003,1.03)
    b('RoomGraphite',.811,1.103,2.99,3.55,1.03,1.055)
    b('RoomScreen',.835,1.078,3.016,3.523,1.055,1.06)
    m.disk('RoomSteel',.91,2.762,1.03,1.242,.046)
    m.disk('RoomGraphite',.91,2.762,1.242,1.27,.049)


def _shelves(m):
    # 北侧走廊窗台下的开放书架，两端避让前后门。
    b = m.box
    b('RoomTimber',2.18,7.94,11.102,11.15,.026,.92)
    for h in (0,.428,.891):
        b('RoomMaple',2.18,7.94,10.74,11.106,h,h+.039)
    for i in range(9):
        u = 2.20+i*.715
        b('RoomOak',u-.02,u+.02,10.75,11.089,.039,.891)
        if i<8:
            for j in range(4):
                x = u+.069+j*.063
                z = .039 if i%2 else .467
                b(BOOKS[(i+j)%6],x,x+.061,10.79,11.066,z,z+.31-(i+j)%3*.029)


def _curtains(m, x0, x1, y, normal):
    # 布帘的上下沿宽于束带。折痕沿高度连续，内外两侧均可见。
    m.box('RoomSteel',x0,x1,y-.033,y+.033,3.50,3.566)
    for x,side in ((x0,1),(x1,-1)):
        rows = []
        for z,w,depth in ((.715,.491,.059),(1.63,.266,.031),(3.51,.595,.083)):
            rows.append([(x+side*w*i/12, y+normal*depth*(-1 if i%2 else 1), z)
                         for i in range(13)])
        for low,high in zip(rows,rows[1:]):
            for i in range(12):
                panel = [low[i],low[i+1],high[i+1],high[i]]
                m.face('RoomCloth',panel)
                m.face('RoomCloth',[(u,v+.003*normal,z) for u,v,z in panel[::-1]])
        a,c = sorted((x-.012*side,x+.282*side))
        m.box('RoomOak',a,c,y-.06,y+.06,1.59,1.678)


def _fan(m, x, y):
    # 吸顶扇的电机、三片扇叶及环形护罩。
    m.disk('RoomWhite',x,y,3.47,3.61,.115,12)
    m.disk('RoomSteel',x,y,3.225,3.47,.067,12)
    m.disk('RoomWhite',x,y,3.17,3.238,.092,12)
    for i in range(3):
        t = tau*i/3
        m.beam('RoomGraphite',(x,y,3.29),(x+.28*cos(t),y+.28*sin(t),3.275),.109,.022)
    rim = [(x+.315*cos(tau*i/16),y+.315*sin(tau*i/16),3.266) for i in range(16)]
    for i in range(16):
        m.beam('RoomSteel',rim[i-1],rim[i],.014)
        m.beam('RoomSteel',(x,y,3.184),rim[i],.007)
        if i%4==0:
            m.beam('RoomSteel',(x,y,3.414),rim[i],.011)


def _ceiling(m):
    for x in (3.25,6.65):
        m.box('RoomWhite',x-.165,x+.165,.018,11.132,3.61,3.82)
        for y in (3.81,7.34):
            _fan(m,x,y)
    # 三排条形护眼灯，讲台另设一排窄灯。
    for x in (1.06,1.57,4.95,8.34):
        board = x==1.06
        w,d,z = (.076,.89,2.97) if board else (.822,.166,3.136)
        for y in ((3.16,7.99) if board else (1.75,5.975,9.40)):
            m.box('RoomSteel',x-w,x+w,y-d,y+d,z,z+.046)
            m.box('RoomLamp',x-w+.021,x+w-.021,y-d+.021,y+d-.021,z-.014,z)
            for sign in (-1,1):
                u = x if board else x+sign*.55
                v = y+sign*.574 if board else y
                m.box('RoomSteel',u-.009,u+.009,v-.009,v+.009,z+.046,3.82)


def build(m):
    m.group('讲台与黑板')
    _teaching(m)
    m.group('书架与窗帘')
    _shelves(m)
    for a,b in ((.22,4.98),(5.145,9.905)):
        _curtains(m,a,b,.167,1)
    _curtains(m,2.18,7.94,10.992,-1)
    m.group('吊灯与吸顶扇')
    _ceiling(m)
    m.group('学生课桌椅')
    rng = Random(23)
    for y in DESK_LINES:
        for row in range(6):
            for side in (-1,1):
                _desk(m,2.49+row,y+side*.35,side,rng)
