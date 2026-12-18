"""明德演艺厅，视频 173 秒入口题字及字幕对应地上三层钢筋混凝土报告厅。

资料给出的 3781.72 m² 为总建筑面积，未据此缩放占地。横向最大轴距取
33.8 m，楼面标高、纵向柱位、构件尺寸、观察间与交通组织均为场景推定。
"""

from math import cos, pi, sin

from elevations import Wall
from signs import label


X, W, E, S, N = 77.5, 59.35, 95.65, 14.85, 72.65
FLOOR, DECK, THIRD, STAGE = .06, 4.65, 8.95, 1.26
SPAN = 33.80
FRAME_Z = (16.10, 22.5, 29.0, 35.8, 43.7, 51.6, 59.5, 67.4, 71.4)
COLORS = {
    'MdMaple': '#DDB68E', 'MdBeech': '#EED0AC', 'MdWalnut': '#895E45',
    'MdHoney': '#C18C63', 'MdFloor': '#D7B18B', 'MdApron': '#CA7949',
    'MdShadow': '#533930', 'MdLight': '#FFF5DA', 'MdVelvet': '#8B1426',
    'MdDrape': '#4C1021', 'MdWing': '#102929', 'MdBlack': '#191923',
    'MdLED': '#B72433', 'MdRibbon': '#ED5944', 'MdIvory': '#FFF0D1',
    'MdChair': '#9EB0C5', 'MdSeat': '#7F93AD', 'MdShell': '#D6AE88',
    'MdExit': '#44886B',
}


def _block(m, mat, left, right, south, north, low, high, solid=True):
    """X 向以中轴为零，Z 和标高沿用校园坐标。"""
    m.box(mat, X+(left+right)/2, (low+high)/2, (south+north)/2,
          right-left, high-low, north-south, solid=solid)


def _entrance(m):
    """南门金属雨篷。以入口居中，深灰分缝包边、浅色底板和白字参照 173 秒画面。"""
    front, half = S-4.90, 8.64
    _block(m,'YhStone',-half+.10,half-.10,front+.08,S,3.89,4.08,False)
    _block(m,'MdBlack',-half,half,front,S,4.05,5.54,False)
    _block(m,'YhZinc',-half-.04,half+.04,front-.06,S,5.54,5.60,False)
    # 大面金属板从中轴向两侧对称分格，板缝露出暗色衬底。
    for j in range(9):
        a = X-half+j*1.92
        m.face('YhFascia',[(x,y,front-.014) for x,y in (
            (a+.009,4.12),(a+.009,5.526),(a+1.911,5.526),(a+1.911,4.12))])
    label(m,'明德演艺厅','YhFrame',X,4.81,front-.075,5.72,.89)
    for side in (-1,1):
        x = X+side*(half+.012)
        for a,b in ((front,S-2.45),(S-2.43,S)):
            for low,high in ((4.12,4.80),(4.82,5.525)):
                m.face('YhFascia',[(x,low,a),(x,high,a),(x,high,b),(x,low,b)][::side])
        # 细方柱和玻璃门两边的深色边框，中央净宽保留 7.20 米。
        u = X+side*7.26
        m.box('YhMetal',u,1.95,front+1.08,.46,3.90,.54,solid=True)
        for y in (.38,1.55,2.72):
            m.box('YhFascia',u,y,front+1.08,.468,.017,.548)
        m.box('YhFascia',X+side*3.73,1.97,S,.26,3.94,.57)
        m.box('YhFrame',X+side*9.48,4.05,S-.52,.74,8.1,1.07)
    m.box('YhFascia',X,3.78,S,7.2,.25,.56)
    m.box('YhStone',X,8.16,S-.57,19.76,1.92,1.14)
    for i in range(-2,3):
        m.box('MdLight',X+i*3.23,3.873,12.25,1.94,.042,.14)


def _shell(m):
    _block(m, 'MdFloor', -18.15, 18.15, S, N, 0, FLOOR)
    # 二层西门的墙体、卡口与幕墙同步断开。首层从雨棚下走进主门。
    _block(m, 'YhStone', -18.15, -17.85, S, 62, 0, 18.75)
    _block(m, 'YhStone', -18.15, -17.85, 66, N, 0, 18.75)
    _block(m, 'YhStone', -18.15, -17.85, 62, 66, 0, DECK)
    _block(m, 'YhStone', -18.15, -17.85, 62, 66, 8.22, 18.75)
    _block(m, 'YhStone', 17.85, 18.15, S, N, 0, 18.75)
    _block(m, 'YhStone', -17.85, 17.85, N-.3, N, 0, 18.75)
    for a,b in ((-17.85,-3.6), (3.6,17.85)):
        _block(m, 'YhStone', a,b, S,S+.3, 0,18.75)
    _block(m, 'YhStone', -3.6,3.6, S,S+.3, 3.67,18.75)

    south = Wall(m, S)
    west = Wall(m, W, True)
    for a,b in ((W+.45,X-3.65), (X+3.65,E-.45)):
        south.glass(a,b,.16,4.36,1.52)
    south.glass(W+.45,E-.45,4.85,8.56)
    south.fins(W+3.8,E-3.8,9.32,17.76,14)
    south.rect('YhFascia',W+3.8,E-3.8,12.51,12.84,1.04)
    west.glass(S+.4,N-.4,.18,4.35,1.55)
    for a,b in ((S+.32,61.92), (66.08,N-.32)):
        west.glass(a,b,4.73,8.8,1.24)
    west.rect('YhFascia',S,N,4.3,4.6,.62)
    west.rect('YhStone',S,N,8.8,9.68,1.21)
    west.fins(S+6,N-5.6,9.68,17.5,20)
    west.rect('YhFascia',S+6,N-5.6,12.19,12.55,1.02)
    west.rect('YhStone',S,N,17.8,18.75,1.34)
    for z in (61.88, 66.12):
        m.box('YhFascia', W,6.42,z,.85,3.54,.22)
    m.box('YhFascia', W,8.42,64,.85,.40,4.46)

    # 东墙与北墙的深色窗带及木色竖向遮阳板。
    for east, span, middle in ((True, N-S-6, (N+S)/2), (False,E-W-6,X)):
        def trim(mat, u, y, width, h, depth):
            if east:
                m.box(mat,E+depth/2,y,u,depth,h,width)
            else:
                m.box(mat,u,y,N+depth/2,width,h,depth)
        for low,high in ((.35,4.36),(4.92,8.54),(9.45,17.62)):
            trim('YhPane',middle,(high+low)/2,span,high-low,.09)
            trim('YhReflect',middle,high-.41,span,.56,.11)
            count = round(span/1.9)
            for i in range(count+1):
                u = middle+span*(i/count-.5)
                trim('YhAmber' if low>9 else 'YhMetal',u,(high+low)/2,
                     .68 if low>9 else .12,high-low,.68 if low>9 else .2)
        trim('YhFascia',middle,12.64,span+.73,.32,.79)
    _entrance(m)
    m.box('YhFascia',X,18.90,43.75,39,.30,60.5,solid=True)
    m.box('YhMetal',X,19.07,43.75,38.65,.06,60.15)
    m.box('YhFrame',79.5,19.135,44,22,.07,39)
    for j in range(3):
        m.box('YhMetal',72,19.57,28.5+j*4,3,.8,2.4)


def _frame(m):
    # 两列柱中心 x=60.60 / 94.40，避开西连廊及台前侧门。梁端延伸到柱外缘。
    for z in FRAME_Z:
        for side in (-1,1):
            x = X + side*SPAN/2
            m.box('YhStone',x,9.375,z,.40,18.75,.92,solid=True)
            for y in (DECK,THIRD):
                m.box('YhStone',X+side*16.48,y-.49,z,2.74,.45,.56)
        m.box('YhStone',X,14.30,z,SPAN+.40,2.24,.69)
        if 26.7 < z < 60:
            m.box('MdHoney',X,13.13,z,29.7,.10,.75)
            for dz in (-.325,.325):
                m.box('MdLight',X,13.066,z+dz,28.85,.03,.045)
    for side in (-1,1):
        m.box('YhStone',X+side*SPAN/2,18.23,43.75,.40,1.04,56.22)


def _flight(m, start, end, side):
    # 一升二走西梯，二升三走东梯。楼板和楼梯井随上行方向镜像。
    # 给上行角色留出头部净空，护墙与洞口一起退让。
    opening=7.0
    for a,b,s,n in ((-17.85,17.85,15.15,18.1), (-17.85,opening,18.1,20.9),
                    (13.5,17.85,18.1,20.9), (-17.85,17.85,20.9,22.5)):
        left,right = (a,b) if side>0 else (-b,-a)
        _block(m,'YhStone',left,right,s,n,end-.32,end)
    for i in range(30):
        x = X+side*(4.06+.32*i)
        high = start+(end-start)*(i+1)/30
        m.box('YhStone',x,(high+start)/2,19.5,.32,high-start,2.8,solid=True)
        m.box('YhMetal',x-side*.122,high,19.5,.066,.011,2.8)
        for z in (18.14,20.86):
            m.box('YhFascia',x,high+.5,z,.044,1,.05)
            m.box('MdWalnut',x,high+1,z,.32,.10,.086)
            m.collider(x,high+.5,z,.32,1,.086)
    for z in (18.04,20.96):
        m.box('YhStone',X+side*(opening+13.5)/2,end+.5,z,13.5-opening,1,.11,solid=True)
    m.box('YhStone',X+side*(opening-.06),end+.5,19.5,.115,1,2.89,solid=True)


def _observation(m):
    # 原挑台后墙的深色窗带改为可从三楼进入的观察间，窗台保留碰撞。
    _block(m,'MdBeech',-5.82,5.82,22.5,26.7,DECK,THIRD)
    for side in (-1,1):
        x = X+side*4.69
        m.box('MdBeech',x,11.395,24.6,2.26,4.89,4.20,solid=True)
        m.box('MdBeech',X+side*2.45,10.40,22.63,2.22,2.90,.26,solid=True)
    _block(m,'MdBeech',-3.56,3.56,22.5,26.7,11.85,13.84)
    _block(m,'MdMaple',-3.56,3.56,26.41,26.7,THIRD,9.99)
    m.box('MdWalnut',X,10.02,26.56,7.12,.06,.47)
    for i in range(-3,4):
        m.box('MdBlack',X+i*1.16,10.95,26.56,.071,1.80,.12)
    m.box('MdLight',X,11.815,24.42,3.5,.075,.34)


def _foyer(m):
    _flight(m,FLOOR,DECK,-1)
    _flight(m,DECK,THIRD,1)
    _observation(m)
    # 两层前厅及西侧通道保留楼板，大厅中央挑空到横梁下。
    for y in (DECK,THIRD):
        _block(m,'YhStone',-17.85,-14.85,22.5,72.35,y-.32,y)
    _block(m,'MdBeech',14.85,17.85,22.5,57,4.33,DECK)
    _block(m,'MdBeech',-17.85,-14.85,22.5,72.35,13.65,13.84,False)
    _block(m,'MdBeech',-17.85,17.85,15.15,22.5,13.65,13.84,False)
    _block(m,'MdBeech',14.85,17.85,22.5,22.8,DECK,13.84)
    for j in range(12):
        for y in (8.61,13.62):
            m.box('MdLight',X-16.2,y,23.8+4.18*j,.3,.06,2.1)
        m.box('MdHoney',X-15.16,6.64,23.8+4.18*j,.09,3.98,.17)
    for side in (-1,1):
        m.box('MdMaple',X+side*16.4,2.19,56.92,2.9,4.28,.16,solid=True)
        for j in range(8):
            m.box('MdLight',X+side*16.4,4.30,24.6+4.18*j,.3,.06,2.1)
    for y in (4.295,8.595,13.615):
        for x in (-15,-6,0,6,12):
            m.box('MdLight',X+x,y,17,2.35,.07,.23)
    # 从首层正门直行至池座后排，另有一对楼座入口。
    for a,b in ((-14.85,-3.33),(3.33,14.85)):
        _block(m,'MdBeech',a,b,22.5,28.58,FLOOR,4.65)
        for i in range(12):
            m.box('MdHoney',X+a+(b-a)*(i+.5)/12,2.18,22.465,.084,4.24,.07)
    for i in range(19):
        z = 22.5+i*.32
        _block(m,'MdMaple',-3.33,3.33,z,z+.32,FLOOR,FLOOR+.125*(i+1))
    for a,b in ((-14.85,-8.54),(8.54,14.85)):
        _block(m,'MdBeech',a,b,22.5,26.7,4.65,13.84)
    for side in (-1,1):
        for j in range(12):
            z = 22.5+j*.35
            _block(m,'MdMaple',side*7.18-1.36,side*7.18+1.36,z,z+.35,
                   4.33,DECK+.19*(j+1))
        m.box('MdExit',X+side*7.18,9.87,26.76,.86,.29,.12)
        a,b = side*7.18-1.36,side*7.18+1.36
        _block(m,'MdBeech',a,b,22.5,22.78,THIRD,9.56)
        _block(m,'MdBeech',a,b,22.5,26.7,9.56,13.84)


def _chairs(m, x, z, y, count=9):
    """九席一组，共用横梁、座脚和碰撞盒。椅背后面有木质护板。"""
    pitch = .59
    width = count*pitch
    m.collider(x,y+.53,z,width,1.06,.70)
    m.box('MdShadow',x,y+.25,z,width-.08,.50,.36)
    m.box('MdSeat',x,y+.45,z+.09,width-.05,.13,.49)
    for j in range(count):
        u = x+(j-(count-1)/2)*pitch
        def ring(h, depth, w):
            return [(u+dx*w,y+h,z+depth+dz)
                    for dx,dz in ((-1,-.085),(-1,.085),(1,.085),(1,-.085))]
        m.prism('MdChair',ring(.415,-.135,.26),ring(1.07,-.245,.257))
        m.face('MdShell',[(u+a,y+h,z+d) for a,h,d in
                          ((-.231,.29,-.206),(-.231,.979,-.323),
                           (.231,.979,-.323),(.231,.29,-.206))])
        m.face('MdChair',[(u+a,y+.52,z+d) for a,d in
                          ((-.254,-.12),(-.254,.33),(.254,.33),(.254,-.12))])
    for j in range(count+1):
        u = x+(j-count/2)*pitch
        m.face('MdWalnut',[(u+a,y+.65,z+d) for a,d in
                           ((-.037,-.23),(-.037,.30),(.037,.30),(.037,-.23))])
        m.face('MdShadow',[(u+a,y+b,z+.30)
                           for a,b in ((-.037,.24),(.037,.24),(.037,.65),(-.037,.65))])
        if j in (0,count):
            m.box('MdShell',u,y+.4,z+.04,.06,.47,.49)


def _seating(m):
    # 上层前排挑出，池座中央和两条侧走道均从后排通往台前。
    _block(m,'MdMaple',-14.85,14.85,35.82,36.02,5.39,6.82)
    m.box('MdWalnut',X,6.835,35.92,29.7,.075,.25)
    for rear, first, front, count, pitch, bottom, high, rise in (
        (28.58,31.40,52.40,20,1.05,FLOOR,2.435,.125),
        (26.70,28.50,35.82,6,1.0,5.39,6.93,.22)):
        for i in range(count):
            z, y = first+pitch*i, high-rise*i
            if y > bottom+.001:
                _block(m,'MdHoney',-14.85,14.85,rear if i==0 else z,
                       front if i==count-1 else z+pitch,bottom,y)
            for x in (-10.825,-3.555,3.555,10.825):
                _chairs(m,X+x,z+pitch*.48,y)
            for x in (-7.18,0,7.18):
                m.box('MdMaple',X+x,y+.004,z+pitch/2,1.75,.008,pitch-.018)
    for side in (-1,1):
        for z in (29,32,35):
            m.box('MdBeech',X+side*14.58,2.73,z,.52,5.34,.54,solid=True)
    for x in (-11.5,-7.18,-3.7,0,3.7,7.18,11.5):
        for z in (29.9,34.3):
            m.box('MdLight',X+x,5.36,z,.24,.073,.24)


def _screen(m):
    # 参考 C4 红色校景背景，只保留校名和教学楼线稿，不绑定具体活动日期。
    m.box('MdBlack',X,5.47,70.52,14.29,7.58,.27,solid=True)
    m.box('MdLED',X,5.47,70.37,13.6,7.03,.06)
    label(m,'玉林市育辉高级中学','MdIvory',X,6.35,70.30,10.63,1.04)
    for i in range(36):
        a,b = -6.8+i*13.6/36,-6.8+(i+1)*13.6/36
        m.face('MdRibbon',[(X+u,h,70.32) for u,h in (
            (a,2.04),(a,2.58+.33*sin(.6*a)),(b,2.58+.33*sin(.6*b)),(b,2.04))])
    for cx,width,h in ((-4.21,2.98,.68),(0,5.37,1.31),(4.21,2.98,.68)):
        for j in range(4):
            m.box('MdIvory',X+cx,3.38+h*j/3,70.285,width,.032,.017)
        for j in range(13):
            m.box('MdIvory',X+cx+width*(j/12-.5),3.38+h/2,70.267,.029,h,.018)
        m.box('MdIvory',X+cx,h+3.48,70.285,width+.25,.06,.024)


def _stage(m):
    _block(m,'MdHoney',-12.17,12.17,57.45,72.35,FLOOR,STAGE-.07)
    _block(m,'MdApron',-12.17,12.17,57.41,72.35,STAGE-.07,STAGE)
    for side in (-1,1):
        m.box('MdApron',X+side*13.51,.66,66.35,2.68,1.20,12.0,solid=True)
        # 舞台左右各六个踏步，台口两侧挂副屏。
        for j in range(6):
            cx = side*(12.17+(5.5-j)*.33)
            _block(m,'MdMaple',cx-.165,cx+.165,57.5,60.35,FLOOR,FLOOR+.2*(j+1))
        m.box('MdBeech',X+side*12.97,6.13,60.60,3.76,12.14,.5,solid=True)
        m.box('MdBlack',X+side*12.91,6.26,60.26,3.60,2.10,.19)
        m.box('MdLED',X+side*12.91,6.26,60.14,3.35,1.87,.071)
        m.box('MdIvory',X+side*12.91,6.43,60.085,2.54,.061,.04)
        for off in (-.15,-.32):
            m.box('MdIvory',X+side*12.91,6.26+off,60.085,1.57,.042,.04)
        for dx in (1.18,4.98,8.97,10.52):
            m.box('MdBlack',X+side*dx,.67,57.417,.37,.52,.086)
        for dx in (2.72,7.03):
            m.box('MdBlack',X+side*dx,.59,57.413,1.78,.61,.091)
        for dx in (1.63,5.05,8.92):
            m.box('MdBlack',X+side*dx,STAGE+.166,58.52,.76,.332,.51,solid=True)
        for j in range(8):
            x = X+side*(7.61+j*.287)
            m.box('MdWing' if j%2 else 'MdBlack',x,5.83,64.51+j%2*.16,.30,9.14,.30)
        m.box('YhAmber',X+side*7.41,5.83,64.81,.36,9.14,.31)
        m.collider(X+side*8.49,5.83,64.6,2.62,9.14,.46)
        m.box('MdVelvet',X+side*10.88,5.5,60.7,.55,8.5,1.1,solid=True)
        m.box('MdDrape',X+side*10.71,5.5,60.28,.19,8.5,.43)
    _block(m,'MdVelvet',-11.18,11.18,60.23,61.23,9.13,11.31,False)
    for j in range(61):
        m.box('MdDrape',X+(j-30)*.36,10.19,60.206,.052,2.13,.062)
    m.box('MdBlack',X,11.43,60.13,22.38,.75,.33)
    for z in (63.3,68.2):
        m.box('MdBlack',X,10.85,z,23,.24,.22)
        for x in range(-10,11,2):
            m.box('MdBlack',X+x,10.52,z,.31,.45,.45)
            m.box('MdLight',X+x,10.44,z-.229,.22,.23,.029)
    _screen(m)


def _interior(m):
    for side in (-1,1):
        # 门厅两侧平层通道绕过池座，从侧屏前方进入厅内。
        for a,b,low in ((22.5,53.50,0), (53.50,56.80,3.32), (56.80,72.35,0)):
            m.box('MdMaple',X+side*14.99,(13.88+low)/2,(a+b)/2,
                  .28,13.88-low,b-a,solid=True)
        for z in (53.38,56.92):
            m.box('MdWalnut',X+side*14.99,1.84,z,.43,3.62,.22)
        m.box('MdWalnut',X+side*14.99,3.49,55.15,.43,.34,3.35)
        m.box('MdExit',X+side*14.99,3.97,55.15,.45,.33,.82)
        for z in (31.7,39.2,46.7,54.2):
            m.box('MdBeech',X+side*14.79,6.93,z,.14,13.75,.63)
            m.box('MdLight',X+side*14.69,7.23,z-.34,.08,12.93,.076)
            m.box('MdBlack',X+side*14.74,5.01,z+2.02,.29,.73,.51)
        m.box('MdLight',X+side*14.76,13.54,41.35,.18,.094,37.6)
    m.box('MdMaple',X,13.92,47.425,29.7,.26,49.85)
    m.box('MdBeech',X,12.88,26.71,29.7,2.04,.03)
    for j in range(10):
        z = 28.15+j*2.87
        m.box('MdHoney',X,13.65,z,29.66,.31,.44)
        for x in range(-12,13,3):
            m.box('MdLight',X+x,13.46,z,.24,.085,.23)
    # 台口上方的弧形声反射板，嵌入三条深色设备带。
    for left,right in zip((-14.85,-10.4,-9.72,-.37,.37,9.72,10.4),
                          (-10.4,-9.72,-.37,.37,9.72,10.4,14.85)):
        mat = 'MdBlack' if right-left<1 else 'MdBeech'
        for j in range(8):
            m.face(mat,[(X+x,13.79-2.05*sin(t*pi/16),59.95-4.32*cos(t*pi/16))
                        for x,t in ((left,j),(right,j),(right,j+1),(left,j+1))])


def build(m):
    m.group('Mingde')
    for mat,color in COLORS.items():
        m.color(mat,color)
    _shell(m)
    _frame(m)
    _foyer(m)
    _seating(m)
    _interior(m)
    _stage(m)
