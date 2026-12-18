"""二层南翼样间。D21 的六人上床下桌、D23 的普通教室。房号和位置未经测绘。"""
from math import cos, pi, sin

from rooms import _COLORS
from terrain import block


# 左端 X、室宽、进深、大门相对左端 X。南墙邻二层外廊。
SPECS = {
    'Xianzhu': (-195.9, 4.8, 9.1, 2.4),
    'Xingzhi': (-25.75, 12.0, 10.0, 10.9),
}


class _Interior:
    def __init__(self, model, x, y, z, height):
        self.m = model
        self.x, self.y, self.z, self.h = x, y, z, height

    def box(self, mat, x, y, z, w, h, d, solid=False, yaw=0):
        self.m.box(mat,self.x+x,self.y+y,self.z+z,w,h,d,yaw,solid)

    def obstacle(self, x,y,z,w,h,d):
        self.m.collider(self.x+x,self.y+y,self.z+z,w,h,d)

    def light(self, x, z, width):
        drop=self.h-.41
        for side in (-1,1):
            self.box('RmChrome',x+side*width*.36,self.h-.19,z,.016,.37,.016)
        self.box('RmTrim',x,drop,z,width,.082,.31)
        self.box('RmLight',x,drop-.048,z,width-.06,.034,.26)

    def fan(self, x, z):
        y=self.h-.46
        self.m.cylinder('RmChrome',self.x+x,self.y+self.h-.22,self.z+z,.024,.44,8)
        self.m.cylinder('RmTrim',self.x+x,self.y+y,self.z+z,.12,.13,12)
        for i in range(3):
            a=i*2*pi/3
            self.box('RmChrome',x+.294*sin(a),y,z+.294*cos(a),.105,.038,.426,yaw=120*i)

    def front(self, width, door):
        # 南窗保留真实空隙，窗台上方加碰撞，门洞净宽 1.6 米。
        for a,b in ((0,door-.80),(door+.80,width)):
            span=b-a
            x=(a+b)/2
            self.obstacle(x,self.h/2,.074,span,self.h,.148)
            self.box('RmWall',x,.43,.075,span,.86,.15)
            self.box('RmWall',x,self.h-.32,.075,span,.64,.15)
            bands=max(1,round(span/2.45))
            for i in range(bands+1):
                u=a+.063+(span-.126)*i/bands
                self.box('RmCharcoal',u,self.h/2+.11,.079,.116,self.h-1.48,.132)
                if i<bands:
                    self.box('RmCharcoal',u+(span-.126)/bands/2,self.h/2+.11,
                             .079,.049,self.h-1.47,.131)
                if span>3:
                    self.box('RmChrome',u,self.h/2+.03,.265,.267,self.h-1.02,.172)
            if span>3:
                self.box('RmCharcoal',x,self.h-1.13,.077,span,.062,.129)
                self.box('RmTrim',x,.835,.073,span,.12,.218)
        self.box('RmWall',door,(self.h+2.52)/2,.072,1.60,self.h-2.52,.145)
        self.box('RmOak',door,2.49,.074,1.71,.104,.224)
        for side in (-1,1):
            self.box('RmOak',door+side*.828,1.25,.074,.066,2.5,.217)
        # 开门后靠墙的门扇。
        self.box('RmOak',door+.848,1.213,.84,.065,2.425,1.428)
        self.box('RmWalnut',door+.806,1.03,1.39,.04,.19,.052)


def _loft(r, x, z, side, row):
    """白色金属床架、浅木书桌衣柜、薄荷色脚踏。"""
    box=r.box
    r.obstacle(x+side*.14,1.19,z,1.44,2.35,2.10)
    for dx in (-.49,.49):
        for dz in (-.988,.988):
            box('YhFrame',x+dx,1.154,z+dz,.051,2.29,.051)
    box('YhFrame',x,1.832,z,1.04,.094,2.03)
    box('RmOak',x,1.929,z,1.01,.10,2.016)
    box(('RmMint','RmSky','RmTrim')[row],x,2.015,z,.957,.098,1.96)
    box('RmWall',x,2.128,z+.76,.723,.137,.353)
    box('YhFrame',x+side*.499,2.25,z+.14,.04,.038,1.69)
    for dz in (-.696,.10,.78):
        box('YhFrame',x+side*.499,2.08,z+dz,.042,.362,.044)
    # 床下写字台、书架与柜门。
    box('RmOak',x-.123*side,.761,z-.245,.708,.068,1.383)
    box('RmOak',x-.437*side,1.019,z-.24,.059,1.399,1.358)
    for h in (1.101,1.496):
        box('RmOak',x-side*.313,h,z-.243,.256,.047,1.34)
    box('RmOak',x,.896,z+.704,.906,1.77,.456)
    box('RmWalnut',x+.459*side,.934,z+.58,.032,.171,.031)
    for i in range(4):
        box(('RmBlue','RmWall','RmMint','RmTrim')[i],x-side*.334,1.228,
            z+.083*i,.151,.21,.068)
    # 梯子和木椅。中线保持通畅。
    for dz in (-.899,-.51):
        box('YhFrame',x+side*.583,.95,z+dz,.052,1.87,.044)
    for i in range(5):
        box('RmMint',x+side*.588,.261+i*.338,z-.704,.104,.039,.393)
    u=x+side*.473
    box('RmOak',u,.448,z-.063,.402,.045,.421)
    box('RmOak',u+side*.181,.701,z-.063,.04,.465,.38)
    for dz in (-.225,.094):
        box('RmWalnut',u,.22,z+dz,.342,.431,.035)


def _dorm(r):
    for row in range(3):
        for x,sign in ((.613,1),(4.187,-1)):
            _loft(r,x,1.966+row*2.264,sign,row)
    for i in range(1,11):
        r.box('RmTrim',2.4,.026,.824*i,4.77,.005,.014)
    for i in range(1,6):
        r.box('RmTrim',i*.8,.028,4.553,.014,.006,8.798)
    r.box('RmOak',2.4,1.162,9.021,1.19,2.312,.091)
    r.box('RmWalnut',1.901,1.034,8.954,.071,.165,.06)
    for x in (2.222,2.578):
        for h in (1.32,1.65):
            r.box('RmWall',x,h,8.957,.214,.266,.019)
    for x in (1.1,3.7):
        r.box('RmCharcoal',x,1.668,9.055,.953,1.932,.064)
        r.box('RmGlass',x,1.668,9.008,.862,1.824,.05)
        r.box('RmChrome',x,1.472,8.977,.889,.052,.024)
    r.light(2.4,2.04,1.03)
    r.light(2.4,6.78,1.03)
    r.fan(2.4,4.42)


def _desk(r, x, z, variant):
    box=r.box
    box('RmTrim',x,.784,z,.454,.052,.702)
    box('RmChrome',x,.664,z,.42,.166,.609)
    for s in (-1,1):
        box('RmTrim',x,.304,z+s*.27,.045,.607,.046)
        box('RmChrome',x,.034,z+s*.27,.425,.044,.052)
    box('RmChrome',x+.419,.437,z,.396,.05,.434)
    box('RmChrome',x+.598,.641,z,.051,.391,.434)
    box('RmTrim',x+.419,.215,z,.068,.438,.343)
    box('RmWall',x+.023,.818,z-.068,.273,.016,.34)
    for i in range(4):
        box(('RmMint','RmBlue','RmWall','RmTrim','RmOak')[(variant+i)%5],
            x-.063,.944,z+.132+i*.047,.188,.262-.021*((variant+i)%3),.041)


def _classroom(r):
    # 座位面向西墙，左手是外廊侧大窗。后排留空连通门口及两条纵向走道。
    box=r.box
    for group,mid in enumerate((2.0,5.0,8.0)):
        for row in range(7):
            x=2.205+row*1.125
            for index in (-1,1):
                _desk(r,x,mid+index*.378,group+row+index)
        r.obstacle(5.78,.541,mid,7.737,1.06,1.476)
    box('RmChrome',.056,1.685,5.0,.097,1.55,5.48)
    box('RmChalkboard',.123,1.685,5.0,.052,1.455,5.36)
    box('RmCharcoal',.188,1.685,5.0,.078,1.411,2.52)
    box('RmGlass',.24,1.685,5.0,.044,1.332,2.401)
    box('RmTrim',.19,.918,5.0,.215,.072,5.31)
    # 圆钟与国旗。
    for radius,x,mat in ((.229,.125,'RmCharcoal'),(.196,.144,'RmWall')):
        r.m.face(mat,[(r.x+x,r.y+2.745+radius*cos(i*pi/16),r.z+5+radius*sin(i*pi/16))
                      for i in range(32)])
    box('RmCharcoal',.157,2.82,5,.012,.144,.017)
    box('RmCharcoal',.158,2.745,5.047,.012,.015,.108)
    box('FlagRed',.058,3.342,5,.063,.631,.947)
    for dz,dy,size in ((-.306,.15,.099),(-.163,.254,.032),(-.103,.183,.032),
                       (-.106,.093,.032),(-.163,.017,.032)):
        center=(r.x+.102,r.y+3.342+dy,r.z+5+dz)
        ring=[]
        for i in range(10):
            rad=size*(.39 if i%2 else 1)
            ring.append((center[0],center[1]+rad*cos(i*pi/5),center[2]+rad*sin(i*pi/5)))
        for i in range(10):
            r.m.face('Star',[center,ring[i-1],ring[i]])
    for v in (1.315,8.685):
        box('RmOak',.067,1.69,v,.063,1.534,1.49)
        box('RmCrimson' if v<5 else 'RmMint',.112,1.69,v,.037,1.427,1.401)
        box('RmTrim',.113,2.719,v,.167,.247,.217)
    box('RmTrim',.395,1.04,.734,.554,2.07,.673,True)
    for i in range(5):
        box('RmCharcoal',.679,1.58+i*.07,.734,.021,.04,.524)
    # 窗下开放格书架。
    box('RmOak',6,.509,9.747,8.5,1.0,.442,True)
    for i in range(12):
        u=2.132+i*.70
        box('RmWalnut',u,.57,9.507,.657,.744,.041)
        for j in range(5):
            box(('RmSky','RmWall','RmMint','RmTrim','RmOak')[(i+j)%5],
                u-.191+j*.081,.414,9.476,.063,.41,.13)
    for u in (3.25,6,8.75):
        box('RmCharcoal',u,1.965,9.939,2.738,1.826,.093)
        box('RmGlass',u,1.965,9.872,2.63,1.719,.065)
        box('RmChrome',u,1.965,9.826,.057,1.766,.031)
    for x in (2,5.73,9.35):
        for z in (1.5,5.0,8.5):
            r.light(x,z,1.322)
    for x in (3.83,7.55):
        for z in (3.33,6.67):
            r.fan(x,z)


def build(m, key, west, east, south, north, floor, ceiling, facade):
    """在原二层实体中给样间留洞，复用原楼板、上层板底及外廊。"""
    for name, value in _COLORS.items():
        m.color(name,value)
    left,width,depth,door=SPECS[key]
    right=left+width
    assert west<left<right<east and south+depth<north
    for a,b in ((west,left),(right,east)):
        block(m,'YhStone',a,b,south,north,ceiling,floor)
        facade(m,a,b,south,-1,floor,False)
    block(m,'YhStone',left,right,south+depth,north,ceiling,floor)
    room=_Interior(m,left,floor,south,ceiling-floor)
    room.box('RmWall',width/2,.012,depth/2,width,.024,depth)
    room.front(width,door)
    if key=='Xianzhu':
        _dorm(room)
    else:
        _classroom(room)
