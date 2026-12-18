"""主体外墙、门厅与东侧二层附楼。按外立面分组，单位米。"""
from model import Wall

DECK=4.65
EAST_GATE=17.0   # 对应校园北向 64 m。C7 标注，首层直通，二层接桥。
NORTH_GATE=-12.45
NORTH_WIDTH=7.2
WEST_GATE=-15.65
WEST_WIDTH=2.80
HALL_POST=.056
LEAF_HEIGHT=2.59
HINGE=.115
WING=29.85
# 东南入口占南起第 2 至 6 格，门北侧保留休息室 2 的完整墙角。
EAST_PITCH=(EAST_GATE-3.10+21.75)/30
SE_OPENING=(-21.75+EAST_PITCH,-21.75+6*EAST_PITCH)
SE_GATE=sum(SE_OPENING)/2

def upper(w,limit,a,b,bays,blind=(),openings=()):
    """上窗双侧遮阳板，短窗与上悬窗之间为金色腰带。"""
    r=w.rect
    w.group('外框石板')
    w.stone(-limit,limit,8.43,10.55)
    w.stone(-limit,limit,17.92,18.75)
    w.stone(-limit,a,10.55,17.92)
    w.stone(b,limit,10.55,17.92)
    r('stone',a,b,17.86,17.94,-2.22,.006)
    r('stone',a,b,10.52,10.59,-2.22,.014)
    for j in (a,b):
        r('stone',j-.025,j+.025,10.56,17.91,-2.12,-.01)
    r('stone',a,b,16.97,17.9,-2.26,-1.77)
    w.group('双层窗带')
    r('frame',a,b,10.55,17.0,-2.26,-1.88)
    count=bays+.5
    pitch=(b-a)/count
    half=pitch/2
    for i in range(bays):
        l=a+i*pitch+half
        h=l+half
        if i+1 in blind:
            continue
        r('glass',l,h,10.59,12.09,-1.91,-1.83)
        r('shadow',l,h,12.55,14.64,-1.94,-1.82)
        r('blue',l,h,15.79,16.93,-1.91,-1.82)
        r('frame',l,h,14.54,15.83,-1.92,-1.78)
        r('glass',l,h,14.62,15.75,-1.81,-1.76)
        if i+1 in openings:
            w.tilt('frame',l+.03,h-.03,14.65,15.8,-1.335,-1.76,.065)
            w.tilt('blue',l+.085,h-.085,14.71,15.74,-1.302,-1.686,.045)
            for u in (l+.075,h-.075):
                w.m.beam('rim',w.at(u,14.83,-1.76),w.at(u,14.69,-1.345),.024)
        for v in (10.62,12.05,12.56,14.60,15.79,16.95):
            r('frame',l,h,v-.03,v+.03,-1.86,-1.725)
    w.group('木色竖翼')
    for k in range(2*bays+1):
        if k%2 and (k+1)//2 not in blind:
            continue
        l=a+k*half
        h=l+half
        r('bronze',l,h,10.58,17.0,-1.93,-1.69)
        for i in range(6):
            z=10.6+i*1.06
            n=3 if i%2 else 2
            for j in range(n):
                x=l+j*half/n
                r('oak' if (i+j+k)%5==0 else 'wood',x+.005,x+half/n-.005,
                  z,z+1.051,-1.698,-1.661)
        for u in (l+.058,h-.058):
            for z,t in ((10.58,12.09),(12.53,16.99)):
                r('wood',u-.056,u+.056,z,t,-1.82,-.89)
                r('oak',u-.057,u+.057,z+.008,t-.008,-.90,-.857)
    w.group('深灰挑檐与金色腰线')
    r('frame',a,b,12.02,12.62,-1.96,-.76)
    r('gold',a,b,12.125,12.477,-.78,-.733)
    r('lead',a,b,12.498,12.65,-1.94,-.69)
    for j in range(1,bays):
        x=a+j*pitch
        r('bronze',x-.009,x+.009,12.125,12.477,-.74,-.73)


def spandrel(w,a,b,base,gap=None):
    r=w.rect
    for z,t in ((4.10,4.65),(8.00,8.44)):
        r('frame',a,b,z,t,base-.35,base+.47)
        r('wood',a,b,z+.1,t-.08,base+.46,base+.495)
        r('lead',a,b,t-.07,t,base+.415,base+.55)
    for lo,hi in ([(a,gap[0]),(gap[1],b)] if gap else [(a,b)]):
        r('edge',lo,hi,0,.24,base-.47,base+.10)


def screen(w,a,b,floor,depth,step=1.08,skip=0):
    """落地幕墙、竖梃及窗下通风百叶。"""
    r=w.rect
    low,high = ((.19,4.12),(4.63,8.01))[floor]
    n=max(1,round((b-a)/step))
    pitch=(b-a)/n
    r('ink',a,b,low,high,depth-.42,depth-.055)
    for i in range(n):
        x=a+i*pitch
        y=x+pitch
        color=('glass','glass','blue','glass','glass','shadow','glass')[(i+skip)%7]
        r(color,x+.026,y-.026,low+.04,high-.06,depth-.07,depth)
        if floor:
            r('frame',x,y,low,low+1.09,depth,depth+.043)
            for j in range(9):
                z=low+.068+j*.117
                r('rim' if w.side=='东' else 'lead',x+.028,y-.028,z,z+.056,depth+.02,depth+.178)
        else:
            r('frame',x,y,3.27,3.328,depth-.06,depth+.077)
        r('frame',x-.041,x+.041,low,high,depth-.115,depth+.376)
        r('lead',x-.045,x+.045,low+.03,high-.03,depth+.37,depth+.394)
    r('frame',b-.041,b+.041,low,high,depth-.115,depth+.378)
    r('frame',a,b,high-.061,high+.005,depth-.07,depth+.41)


def hall_door(w,c,z,d,width,shared=False):
    """看台白色双扇及北门。门沿两边铰轴向外转 90 度，门楣以下无背衬。"""
    r=w.rect
    a,b=c-width/2,c+width/2
    r('frame',a,b,z+2.60,z+3.425,d-.45,d-.12)
    r('glass',a+.09,b-.09,z+2.65,z+3.28,d-.13,d-.07)
    # 北侧两组门共用一根门柱。单组两扇之间的短梃只在上亮窗内。
    for x in ((b,) if shared else (a,b)):
        r('stone',x-HALL_POST,x+HALL_POST,z,z+3.36,d-.34,d+.073)
    r('stone',c-HALL_POST,c+HALL_POST,z+2.60,z+3.36,d-.14,d+.073)
    for t in (2.60,3.28):
        r('white',a,b,z+t,z+t+.092,d-.19,d+.076)
    span=width/2-HALL_POST
    for side in (-1,1):
        x=c+side*span
        def leaf(mat,u,v,p,q,t,h):
            l,k=sorted((x-side*u,x-side*v))
            r(mat,l,k,z+p,z+q,d+HINGE+t,d+HINGE+h)
        end=span-.007
        # 浅色金属门、北侧玻璃门均保留原边框、踢板和拉手。
        for t in (.007,end-.065):
            leaf('frame',-.032,.032,.016,LEAF_HEIGHT,t,t+.065)
        leaf('rim',-.034,.034,.016,.18,.072,end-.065)
        leaf('frame',-.032,.032,LEAF_HEIGHT-.073,LEAF_HEIGHT,.072,end-.065)
        leaf('stone' if w.side=='西' else 'clear',-.018,.018,.18,LEAF_HEIGHT-.073,.072,end-.065)
        for t in (.95,1.44):
            leaf('rim',.016,.108,t,t+.033,end-.173,end-.139)
        leaf('frame',.088,.118,.916,1.504,end-.174,end-.138)
        for t in (.25,1.26,2.29):
            leaf('rim',-.024,.024,t,t+.13,-.062,.016)


def east_portal(w,c,floor,half,porch=False):
    """门框内保留无门槛的净通道。东南门与东北门共用玻璃及门框节点。"""
    r=w.rect
    z=DECK if floor else 0
    d=-.72
    h=3.08 if floor else 3.36
    a,b=c-half,c+half
    w.group('东南一层入口' if porch else '二层连廊门' if floor else '一层入口')
    # 只在门框后保留短侧墙，不预设室内隔断。
    inner=-2.78
    r('concrete',a-.10,b+.10,z+h,z+(3.46 if floor else 4.14),inner-.05,d)
    r('stone',a+.02,b-.02,z+h-.045,z+h+.01,inner,d+.1)
    r('paver',a,b,z,z+.024,inner-.38,0)
    for j in range(1,3):
        v=-.05-j*1.03
        r('joint',a,b,z+.024,z+.026,v-.009,v+.009)
    for left,right in ((a-.16,a+.08),(b-.08,b+.16)):
        r('stone',left,right,z,z+h,inner-.36,d+.015)
    r('frame',a-.12,b+.12,z+h-.26,z+h+.08,d-.8,d+.23)
    r('gold',a-.12,b+.12,z+h-.245,z+h-.203,d+.225,d+.247)
    for x in (a+.04,b-.04):
        r('frame',x-.12,x+.12,z,z+h,d-.6,d+.225)
        r('rim',x-.05,x+.05,z+.03,z+h-.27,d+.21,d+.24)
    # 侧固定玻璃及开向内侧的双扇门，中部不设竖梃。
    for s in (-1,1):
        u=c+s*(half-.69)
        r('glass',u-.57,u+.57,z+.06,z+h-.34,d-.55,d-.47)
        for k in (-.55,.55):
            r('frame',u+k-.05,u+k+.05,z+.02,z+h-.22,d-.6,d-.37)
        for k in (.06,1.12,h-.35):
            r('rim',u-.57,u+.57,z+k,z+k+.055,d-.493,d-.405)
        x=c+s*(half-1.33)
        r('clear',x-.026,x+.026,z+.09,z+2.69,d-1.88,d-.515)
        for v in (d-1.88,d-.535):
            r('frame',x-.052,x+.052,z,z+2.72,v-.032,v+.032)
        for k in (.06,2.69):
            r('frame',x-.052,x+.052,z+k-.04,z+k+.04,d-1.91,d-.48)
        x-=s*.095
        r('rim',x-.025,x+.025,z+.68,z+1.58,d-1.78,d-1.73)
        for k in (.73,1.53):
            r('rim',x-.086,x+.086,z+k,z+k+.027,d-1.78,d-1.73)
    r('frame',a,b,z+2.72,z+2.802,d-.68,d-.395)
    if h>3.1:
        r('blue',a,b,z+2.80,z+h-.26,d-.612,d-.51)
    for u in (c-.95,c+.95):
        for v in (-2.52,-1.22):
            r('white',u-.32,u+.32,z+h-.065,z+h-.043,v-.112,v+.112)
    if floor:
        r('paver',a,b,z-.22,z,0,.68)
        for u in (a+.06,b-.06):
            r('frame',u-.04,u+.04,z,z+1.13,-.43,.68)
    elif not porch:
        r('paver',a-.46,b+.46,0,.026,0,1.03)
        for i in range(-3,4):
            u=c+i*.88
            r('joint',u-.008,u+.008,.026,.028,.005,1.03)


def lower(m):
    # 西、南、北三面用内收的两层幕墙。框边在转角相交。
    m.group('主馆 / 地坪及檐下封板')
    m.box('paver',-18.16,19.30,-27.40,27.40,0,.022)
    if not getattr(m,'inside',False):
        m.box('concrete',-18.18,-16.05,-17.13,-14.23,4.29,4.65)
        m.box('stone',-19.24,19.24,-28.49,28.49,8.41,8.57)
    else:
        m.box('concrete',-18.18,-17.86,-17.13,-14.23,4.29,4.65)
        m.box('stone',-19.24,19.24,-28.49,-14.17,8.41,8.57)
    for side in ('西','南','北'):
        s=side=='西'
        w=Wall(m,side,19.25 if s else 28.50)
        a,b={'西':(-27.45,27.45),'南':(-18.20,19.25),'北':(-19.25,18.20)}[side]
        w.group('层间线脚')
        c,width=(-WEST_GATE,WEST_WIDTH) if s else (-NORTH_GATE,NORTH_WIDTH)
        gap=(c-width/2,c+width/2) if side in ('西','北') else None
        spandrel(w,a,b,-1.05,gap)
        for i in (0,1):
            name=('首层','二层')[i]+'幕墙'
            w.group(name)
            if s or (side=='北' and not i):
                if s and not i:
                    # 只截断落在新门口的首层窗格，保持其余窗格原有节距及色序。
                    pitch=(b-a)/round((b-a)/1.29)
                    first=int((gap[0]-a)/pitch)
                    left=a+first*pitch
                    count=int((gap[1]-a)/pitch)+1
                    right=a+count*pitch
                    screen(w,a,left,i,-1.05,pitch)
                    if gap[0]>left+.06:
                        screen(w,left,gap[0],i,-1.05,pitch,first)
                    if right>gap[1]+.06:
                        screen(w,gap[1],right,i,-1.05,pitch,count-1)
                    screen(w,right,b,i,-1.05,pitch,count)
                else:
                    screen(w,a,gap[0],i,-1.05)
                    screen(w,gap[1],b,i,-1.05)
                z=DECK if i else .024
                if s:
                    w.group('看台入口' if i else '一层看台侧门')
                    hall_door(w,c,z,-1.05,width)
                    w.rect('paver',*gap,z-(.055 if i else .024),z,-1.47,-1.05)
                else:
                    w.group('首层北门')
                    for j,u in enumerate((c-width/4,c+width/4)):
                        hall_door(w,u,z,-1.05,width/2,shared=bool(j))
                    w.rect('paver',gap[0]-.23,gap[1]+.23,0,.024,-1.47,.90)
                if not i:
                    w.rect('frame',*gap,z+3.425,4.12,-1.47,-1.05)
            else:
                screen(w,a,b,i,-1.05,1.07 if i else 1.29)


def annex(m):
    """东侧两层体块和纵向平屋面，南端两扇通高窄窗。"""
    m.group('东侧附楼 / 屋面及女儿墙')
    m.box('stone',18.12,WING,-28.50,28.50,8.41,8.66)
    m.box('concrete',19.15,WING-.26,-28.22,28.22,8.66,8.76)
    for y in range(-27,28,3):
        m.box('edge',19.18,WING-.27,y-.011,y+.011,8.757,8.77)
    for x in (20.1,23.1,26.1,29.10):
        m.box('edge',x-.01,x+.01,-28.24,28.24,8.758,8.769)
    for side in ('北','南'):
        w=Wall(m,side,28.5)
        a,b=(19.25,WING) if side=='南' else (-WING,-19.25)
        w.group('附楼端墙与双竖窗')
        w.stone(a,b,8.44,9.98,-.31)
        w.rect('rim',a,b,9.98,10.08,-.348,.026)
        c=26.19 if side=='南' else -26.19
        w.stone(a,c-1.89,0,8.44,-1.32)
        w.stone(c+1.89,b,0,8.44,-1.32)
        w.stone(c-.135,c+.135,0,8.44,-1.32)
        for x in (c-1.0125,c+1.0125):
            w.rect('frame',x-.88,x+.88,.03,8.44,-1.32,-.195)
            for j,k in ((.20,4.04),(4.68,7.94)):
                w.rect('glass',x-.741,x+.741,j,k,-.21,-.147)
                w.rect('ink',x-.024,x+.024,j,k,-.16,-.068)
            w.rect('gold',x-.86,x+.86,4.23,4.36,-.23,-.10)
            w.rect('rim',x-.89,x+.89,.12,.2,-.26,.012)
    w=Wall(m,'东',WING)
    w.group('附楼石材边框')
    w.stone(-28.48,28.48,8.43,9.98,-.31)
    w.rect('rim',-28.48,28.48,9.98,10.08,-.36,.033)
    w.stone(-28.48,-21.75,0,8.43,-1.26)
    w.stone(22.25,28.48,0,8.43,-1.26)
    w.group('附楼基座及层间梁')
    if not getattr(m,'inside',False):
        m.box('concrete',18.15,WING-.71,-27.71,27.71,4.13,4.647)
    m.box('paver',19.29,WING-.71,-27.71,27.71,0,.022)
    for i in (0,1):
        w.group(('首层' if not i else '二层')+'幕墙')
        for a,b in ((-21.75,EAST_GATE-3.10),(EAST_GATE+3.10,22.25)):
            gap=SE_OPENING if i==0 and a<0 else None
            for l,h in ([(a,gap[0]),(gap[1],b)] if gap else [(a,b)]):
                screen(w,l,h,i,-.72,1.18,6 if gap and l>a else 0)
            if not i:
                spandrel(w,a,b,-.72,gap)
        east_portal(w,EAST_GATE,i,3.10)
    east_portal(w,SE_GATE,0,(SE_OPENING[1]-SE_OPENING[0])/2,porch=True)
    # 幕墙退进，端墙与玻璃转角的内侧封边。
    m.group('东侧附楼 / 端墙收口')
    for s in (-1,1):
        y=27.23*s
        m.box('stone',19.06,19.31,y-.44,y+.44,.02,8.43)


def build(m):
    lower(m)
    annex(m)
    if not getattr(m,'inside',False):
        m.group('主馆 / 三层围护')
        m.box('stone',-17.15,17.15,-26.42,26.42,8.51,18.71)
    # 西面从北起第九格实填。第 1–7 扇按操场近照外翻。
    upper(Wall(m,'西',19.25),28.5,-11.5,20.25,11,(9,),range(1,8))
    upper(Wall(m,'南',28.5),19.25,-7.52,17.55,8,(),(2,3,6))
    upper(Wall(m,'北',28.5),19.25,-14.95,16.95,11,(),(2,6,7,9,10,11))
    upper(Wall(m,'东',19.25),28.5,-26.53,19.55,16,(),(2,4,5,11,15))
