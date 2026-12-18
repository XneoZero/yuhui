"""书院天井。总平图和航拍可见中央铺地、两侧绿化，树种和坐凳为示意。"""
from math import cos, sin, tau
from random import Random

PALETTE = {
    'GdnGrout':'#AAA9A1', 'GdnShell':'#E1DDD3', 'GdnSand':'#DED9CE',
    'GdnPearl':'#E5E1D8', 'GdnAsh':'#C5C5BC', 'GdnBand':'#A5A8A1',
    'GdnBasalt':'#4E5757', 'GdnCoping':'#AFB3AD', 'GdnIron':'#313C3C',
    'GdnSeat':'#BB8050', 'GdnSeatEnd':'#A06A43', 'GdnBark':'#6F5341',
    'GdnSoil':'#685C48', 'GdnIvy':'#375D48', 'GdnPine':'#497151',
    'GdnLeaf':'#648950', 'GdnTip':'#8CA75D', 'GdnLime':'#A6B865',
    'GdnFlower':'#F0DDA9',
}

_GREENS = (
    ('GdnIvy','GdnPine','GdnLeaf'),
    ('GdnPine','GdnLeaf','GdnTip'),
    ('GdnLeaf','GdnTip','GdnLime'),
)


def _paving(m):
    """横竖穿堂在院心交汇，灰石铺边与米色方砖同高。"""
    m.box('GdnGrout',-20.25,20.25,-16.5,16,-.12,-.008)
    rng = Random(412)
    for i in range(36):
        x = (i-18)*1.125
        for j in range(28):
            y = -16.5+j*32.5/28
            # 纵向中轴宽 9 米，两侧分带在横向通道处断开。
            cross = 4 <= j < 10 or 20 <= j < 25
            side = i < 14 or i >= 22
            if i in (0,35) or j in (0,27):
                mat = 'GdnAsh'
            elif (side and j in (3,10,19,25)) or (not cross and i in (13,22)):
                mat = 'GdnBand' if i in (13,22) and j in (3,10,19,25) else 'GdnAsh'
            else:
                mat = rng.choice(('GdnShell','GdnShell','GdnSand','GdnPearl'))
            a,b = x+.006,x+1.125-.006
            c,d = y+.006,y+32.5/28-.006
            m.face(mat,[(a,c,0),(b,c,0),(b,d,0),(a,d,0)])


def _crown(m,x,y,z,rx,ry,rz,rng,tones):
    """两圈交错的五边形，冠底深，向阳面浅。"""
    phase = rng.random()*tau
    def ring(offset,h):
        points = []
        for j in range(5):
            a = phase+(j+offset)*tau/5
            r = rng.uniform(.78,1.09)
            points.append((x+rx*r*cos(a),y+ry*r*sin(a),z+rz*(h+rng.uniform(-.12,.12))))
        return points
    low,high = ring(0,-.36),ring(.5,.42)
    for j in range(5):
        m.face(tones[0],[low[j],low[j-1],(x,y,z-rz)])
        m.face(tones[1],[low[j-1],low[j],high[j-1]])
        m.face(tones[1],[high[j-1],low[j],high[j]])
        m.face(tones[2],[high[j-1],high[j],(x,y,z+rz)])


def _branch(m,p,q,r,t):
    def loop(x,y,z,radius):
        return [(x+radius*cos(j*tau/6),y+radius*sin(j*tau/6),z) for j in range(6)]
    a,b = loop(*p,r),loop(*q,t)
    for i in range(6):
        m.face('GdnBark',[a[i-1],a[i],b[i],b[i-1]])


def tree(m,x,y,h,rng):
    """以地面为根部，树干在三分之一树高处分枝。外场绿化也可单独调用。"""
    phase = rng.random()*tau
    hue = rng.randrange(2)
    def point(a,r,z):
        return x+h*r*cos(a), y+h*r*sin(a), h*z
    root = point(phase,.009,.31)
    _branch(m,(x,y,0),root,.022*h,.014*h)
    for i in range(7):
        a = phase+i*tau/6+rng.uniform(-.18,.18)
        reach = rng.uniform(.145,.22) if i else .04
        ht = rng.uniform(.57,.79) if i else .86
        elbow = point(a,reach*.48,ht*.70)
        _branch(m,root,elbow,.009*h,.006*h)
        for side in (-1,1):
            angle = a+side*.32
            end = point(angle,reach,ht+.045*side)
            _branch(m,elbow,end,.006*h,.002*h)
            for j in range(3):
                u = angle+j*tau/3
                r = h*rng.uniform(.073,.126)
                pos = (end[0]+.055*h*cos(u),end[1]+.055*h*sin(u),end[2]+h*(j-1)*.035)
                tone = min(2,hue+rng.choice((-1,0,0,1)))
                _crown(m,*pos,r,r*.93,r*1.10,rng,_GREENS[max(0,tone)])


def _bench(m,x,y,length):
    """四条通长木坐板，端部石墩和深色横撑。"""
    a,b = x-length/2,x+length/2
    for u in (a+.29,b-.29):
        m.box('GdnCoping',u-.105,u+.105,y-.225,y+.225,0,.346)
        m.box('GdnIron',u-.125,u+.125,y-.24,y+.24,.346,.402)
    m.box('GdnBasalt',a+.39,b-.39,y-.053,y+.053,.265,.39)
    for i in range(4):
        v = y-.25+i*.129
        m.box('GdnSeatEnd' if i==1 else 'GdnSeat',a,b,v,v+.113,.402,.462)


def _grasses(m,x,y,rng):
    # 麦冬状窄叶，夹少量浅色花穗。叶片做双面，便于从楼上与廊下看。
    for i in range(7):
        a = i*tau/7+rng.uniform(-.26,.26)
        u,v = cos(a),sin(a)
        r = rng.uniform(.16,.3)
        h = .48+rng.uniform(.25,.64)
        leaf = [(x-.045*v,y+.045*u,.476),(x+.045*v,y-.045*u,.476),(x+r*u,y+r*v,h)]
        tone = rng.choice(('GdnLeaf','GdnTip','GdnLime'))
        m.face(tone,leaf)
        m.face(tone,leaf[::-1])
        if i==0:
            _crown(m,x+r*u,y+r*v,h,.048,.048,.115,rng,('GdnFlower',)*3)


def _bed(m,x,y,w,d,h,rng):
    """带压顶的深灰树池。乔木旁保留低矮灌木，避免封闭视线。"""
    a,b = x-w/2,x+w/2
    c,e = y-d/2,y+d/2
    m.box('GdnIron',a+.065,b-.065,c+.065,e-.065,0,.082)
    m.box('GdnBasalt',a,b,c,e,.082,.424)
    m.box('GdnSoil',a+.11,b-.11,c+.11,e-.11,.424,.493)
    for p,q in ((c-.028,c+.133),(e-.133,e+.028)):
        m.box('GdnCoping',a-.028,b+.028,p,q,.424,.524)
    for p,q in ((a-.028,a+.133),(b-.133,b+.028)):
        m.box('GdnCoping',p,q,c+.133,e-.133,.424,.524)
    tree(m,x,y,h,rng)
    # 三面斜撑在树池内落脚。
    for j in range(3):
        angle = j*tau/3
        m.beam('GdnSeatEnd',(x+.86*cos(angle),y+.86*sin(angle),.49),(x,y,h*.29),.066)
    m.disk('GdnIron',x,y,h*.279,h*.29,h*.022,10)
    nx,ny = round((w-.28)/.68),round((d-.28)/.66)
    for i in range(nx):
        for j in range(ny):
            px = a+.14+(w-.28)*(i+.5)/nx
            py = c+.14+(d-.28)*(j+.5)/ny
            if abs(px-x)<.4 and abs(py-y)<.4:
                continue
            if j in (0,ny-1) and (i%4==1 or i%4==2):
                _grasses(m,px,py,rng)
            else:
                k = rng.uniform(.20,.39)
                _crown(m,px,py,.44+k,.47,.46,k,rng,_GREENS[rng.randrange(3)])


def build(m,boya):
    m.group('中庭 · 石材铺地')
    _paving(m)
    # 大小树池错落布置，整体避开南北中轴与两条东西通道。
    for side in (-1,1):
        rng = Random(746+(10 if boya else 0)+side)
        m.group('中庭 · '+('东' if side>0 else '西')+'侧树池与坐凳')
        wide = boya == (side<0)
        x = side*(13.1 if wide else 12.1)
        _bed(m,x,3.14,7.12 if wide else 5.76,3.12,7.95 if wide else 7.12,rng)
        for v in (-1,1):
            _bench(m,x+v*1.55,1.19,2.72)
        x = side*(8.22 if wide else 9.57)
        _bed(m,x,-1.61,4.32,2.45,5.15 if wide else 5.92,rng)
        _bench(m,x,-3.25,3.37)
