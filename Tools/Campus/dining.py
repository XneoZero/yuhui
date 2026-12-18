"""思源食堂一楼。取餐窗、木桌椅、圆柱与回收带据实景，南翼分区和席位为示意。"""
from rooms import _COLORS


def _tray(m, x, y, z, filled=False):
    # 不锈钢分格餐盘。
    m.box('RmChrome',x,y+.015,z,.36,.03,.274)
    m.box('RmTrim',x,y+.034,z,.377,.018,.29)
    for dx,dz,w,d,food in ((-.082,0,.18,.255,'RmLight'),
                           (.097,-.066,.144,.115,'RmLeaf'),
                           (.097,.066,.144,.115,'RmOak')):
        m.box(food if filled else 'RmChrome',x+dx,y+.046,z+dz,w,.011,d)


def _table(m, x, z):
    """拼接长桌，双侧固定座椅。每组只用一个碰撞盒。"""
    m.box('RmOak',x,.783,z,6.12,.075,.88)
    m.box('RmChrome',x,.26,z,5.95,.08,.115)
    for dx in (-2.36,0,2.36):
        m.box('RmChrome',x+dx,.39,z,.12,.74,.13)
        m.box('RmCharcoal',x+dx,.062,z,.15,.063,1.69)
    for dx in (-1.53,0,1.53):
        m.box('RmWalnut',x+dx,.821,z,.012,.005,.872)
    for side in (-1,1):
        m.box('RmChrome',x,.32,z+.69*side,5.95,.107,.08)
        for i in range(8):
            u=x+(i-3.5)*.765
            m.box('RmChrome',u,.343,z+.35*side,.072,.13,.77)
            m.box('RmOak',u,.437,z+.677*side,.398,.064,.42)
            m.box('RmOak',u,.656,z+.86*side,.397,.42,.051)
    m.collider(x,.45,z,6.12,.87,1.79)
    _tray(m,x+.43,.822,z+.21,True)


def _counter(m, left, right, back, count):
    """不锈钢售餐台。通透的下部递餐口，上方为玻璃横窗。"""
    w=right-left
    x=(left+right)/2
    m.box('RmTrim',x,.487,back-.8,w,.967,1.02,solid=True)
    m.box('RmChrome',x,.989,back-.88,w+.04,.084,1.14)
    m.box('YhMetal',x,2.58,back-.70,w,1.39,.092)
    m.box('RmChrome',x,1.859,back-.77,w,.097,.195)
    m.box('RmOak',x,3.54,back-.75,w+.055,.65,.86)
    m.box('RmLight',x,3.276,back-1.19,w,.062,.04)
    cell=w/count
    for i in range(count+1):
        u=left+i*cell
        m.box('RmChrome',u,2.134,back-.77,.073,2.242,.16)
        if i==count:
            continue
        u+=cell/2
        m.box('RmGlass',u,2.385,back-.77,cell-.09,.912,.062)
        m.box('YhBlue',u,2.967,back-.794,cell-.12,.236,.06)
        m.box('RmTrim',u,1.19,back-.382,cell-.15,.286,.385)
        m.box('RmCharcoal',u,1.336,back-.382,cell-.19,.029,.345)
        _tray(m,u+.17,1.032,back-1.171,True)


def _returns(m, x, back):
    """蓝色回收输送带。托盘与碗只作静态摆设。"""
    z=back-.79
    m.box('RmChrome',x,.436,z,9.4,.842,1.073,solid=True)
    m.box('RmTrim',x,.875,z,9.47,.068,1.16)
    m.box('RmSea',x,.916,z+.042,9.41,.02,.518)
    for i in range(81):
        m.box('YhReflect',x+(i-40)*.115,.927,z+.042,.011,.004,.505)
    for side in (-1,1):
        m.box('YhMetal',x,.95,z+.042+side*.279,9.4,.078,.047)
    for i in range(10):
        u=x+.223+(i-4.5)*.842
        m.box('YhBlue',u,.915,z-.402,.475,.021,.193)
        _tray(m,u,.931,z+.042)
        if i%2==0:
            m.cylinder('YhMetal',u+.34,.977,z+.042,.097,.10,10)
            m.cylinder('RmChrome',u+.34,1.027,z+.042,.082,.011,10)
    m.box('RmCharcoal',x-4.40,1.23,z,.48,.60,.73)
    m.box('YhMetal',x-4.4,1.60,z,.52,.17,.83)


def build(m, left, south, right, north, opening, ceiling):
    """沿用 Siyuan 组与食堂地坪偏移。南北穿堂两侧不设隔墙。"""
    for name in ('RmOak','RmChrome','RmCharcoal','RmTrim','RmLight','RmWalnut',
                 'RmSea','RmGlass','RmLeaf'):
        m.color(name,_COLORS[name])
    cx,cz=(left+right)/2,(south+north)/2
    width,depth=right-left,north-south
    m.box('YhStone',cx,.019,cz,width,.036,depth)
    for i in range(1,int(width/1.2)):
        m.box('RmTrim',left+1.2*i,.038,cz,.014,.003,depth)
    for i in range(1,int(depth/1.2)):
        m.box('RmTrim',cx,.039,south+1.2*i,width,.004,.014)

    # 南立面用真实开窗，保留连续窗台碰撞，入口正中对准天井。
    for x in (left+.112,right-.112):
        m.box('YhFrame',x,ceiling/2,cz,.224,ceiling,depth,solid=True)
    for a,b in ((left,cx-opening/2),(cx+opening/2,right)):
        x=(a+b)/2
        m.box('YhFrame',x,ceiling/2,north-.118,b-a,ceiling,.224,solid=True)
        m.box('YhStone',x,.384,south+.104,b-a,.768,.208)
        m.box('YhFrame',x,ceiling-.31,south+.104,b-a,.62,.208)
        m.collider(x,ceiling/2,south+.104,b-a,ceiling,.218)
        m.box('YhFascia',x,3.046,south+.103,b-a,.075,.169)
        m.box('YhFascia',x,.777,south+.103,b-a,.086,.264)
        for i in range(19):
            u=a+.22+(b-a-.44)*i/18
            m.box('YhFrame' if i%6==0 else 'YhFascia',u,2.42,south+.105,
                  .42 if i%6==0 else .069,3.35,.285 if i%6==0 else .132)

    # 深色木条吊顶与白色灯带。靠近取餐窗一侧改成白色平顶和圆灯。
    m.box('RmCharcoal',cx,ceiling-.06,south+4.17,width,.105,8.34)
    m.box('YhFrame',cx,ceiling-.212,north-1.655,width,.421,3.31)
    for j in range(158):
        m.box('YhSoffit',left+(j+.5)*width/158,ceiling-.179,south+4.17,.105,.175,8.32)
    for j in range(20):
        x=left+(j+.5)*width/20
        for dz in (1.24,4.125,7.01):
            m.box('RmLight',x,ceiling-.274,south+dz,.143,.071,1.61)
        m.cylinder('RmLight',x,ceiling-.445,north-2.02,.272,.079,12)

    for side in (-1,1):
        for z in (south+2.2,south+6.0):
            for dx in (9.1,17.7,26.3):
                _table(m,cx+side*dx,z)
            for dx in (13.4,22.0):
                x=cx+side*dx
                m.cylinder('YhFrame',x,ceiling/2,z,.58,ceiling,16)
                m.cylinder('YhMetal',x,.105,z,.59,.155,16)
                m.collider(x,ceiling/2,z,1.13,ceiling,1.13)
    _counter(m,left+1.5,cx-15,north,6)
    _returns(m,cx-9.1,north)
    _counter(m,cx+4.5,right-1.5,north,10)
