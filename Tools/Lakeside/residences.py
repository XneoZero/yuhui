"""蕙兰、劲松。平面图给出双回字形轮廓，短片 4–8 秒与航拍用于校对外檐和立面。"""
from math import ceil, sin, pi
from random import Random
import court
import plants

FLOORS = (0, 4.2, 7.85, 11.5, 15.15, 18.8, 22.45)
COLORS = {
    'amber':'#EB933B', 'stain':'#AF642E', 'cedar':'#B7784B', 'pinewood':'#E6AE76',
    'clad':'#E1E1DD', 'reveal':'#AAB0B2', 'jointFine':'#BCBFC0', 'balcony':'#434D55',
    'chalk':'#DBD8CF','indigo':'#394E74','teal':'#538583','sand':'#DCB690',
    'plum':'#885969','navy':'#303949','silver':'#A9BCCA', 'tile':'#C1C2BF',
}


def panel(m, mat, a,b, y, lo,hi):
    m.face(mat,[(a,y,lo),(b,y,lo),(b,y,hi),(a,y,hi)])


def slab(m,z):
    for a,b,c,d in [(9,85,0,15),(9,85,55,70),(9,24,15,55),(70,85,15,55)]:
        m.box('paver',a,b,c,d,z-.24,z)


def rooms(m,z,h):
    # 1.65 米深的外阳台与内侧三米回廊之间是封闭的房间体块。
    for a,b in ((10.65,21),(73,83.35)):
        m.box('white',a,b,12,58,z,h)
    m.box('white',10.65,83.35,58,68.35,z,h)
    if z:
        m.box('white',10.65,83.35,1.65,12,z,h)
    else:
        # 南面连续封闭。首层只有靠玻璃厅的山墙开口接入穿堂。
        m.box('white',10.65,83.35,1.65,5,0,h)
        m.box('white',32,83.35,5,12,0,h)
        m.box('white',10.65,28,9,12,0,h)
        m.box('white',9,10.65,0,5,0,h)
        m.box('white',9,10.65,9,70,0,h)
        m.box('white',83.35,85,0,70,0,h)
        m.box('white',10.65,83.35,0,1.65,0,h)
        m.box('white',10.65,83.35,68.35,70,0,h)


def corridor(m):
    # 穿堂向北折入院内，内侧开口特意与门窗模块错开。
    m.box('tile',9,32,5,9,.001,.009)
    m.box('tile',28,32,9,12,.001,.009)
    for y in (5.23,8.77):
        m.box('lead',9,27.99 if y>7 else 31.77,y-.038,y+.038,.009,.014)
    for x in (28.23,31.77):
        m.box('lead',x-.038,x+.038,9 if x<30 else 5.23,12,.009,.014)
    for j in range(1,23):
        m.box('joint',9+j-.005,9+j+.005,5,9,.009,.012)
    for j in range(6):
        x=10.7+3.63*j
        m.box('stone',x-.14,x+.14,5,9,3.57,3.96)
        m.disk('frame',x,7,3.51,3.575,.23,16)
        m.disk('Lamp',x,7,3.48,3.51,.19,16)
        m.box('zinc',x-1.37,x+1.37,5,5.08,.99,2.55)
        m.box('glass',x-1.31,x+1.31,5.08,5.10,1.05,2.49)
        m.box('frame',x-.025,x+.025,5.10,5.13,1.04,2.5)
        m.box('granite',x-1.4,x+1.4,5,5.16,.92,1)
        if j<5:
            m.box('bronze',x-.58,x+.58,8.96,9,0,2.45)
            m.box('courtOak',x-.53,x+.53,8.94,8.96,.02,2.39)
            m.box('frame',x+.39,x+.45,8.88,8.94,1,1.27)
    m.box('frame',9,28,8.96,9,0,.15)
    m.box('frame',9,32,5,5.04,0,.15)
    m.box('frame',31.96,32,5,12,0,.15)
    m.box('frame',27.99,28.04,9,12,0,.15)
    for a,b in ((9.02,9.18),(27.82,27.98)):
        m.box('lead',a,b,5,9,3.22,3.59)
        for y in (5,8.89):
            m.box('lead',a,b,y,y+.11,0,3.23)
    m.disk('Lamp',30,10.6,3.86,3.96,.22,18)


def washing(m,rng,x,z):
    # 短片里能看到晾衣杆，衣物分组可整层关闭。
    m.box('zinc',x-1.65,x+1.65,.504,.538,z+2.68,z+2.712)
    for d in (-1.39,1.39):
        m.box('joint',x+d-.013,x+d+.013,.50,.54,z+2.68,z+3.06)
    for j in range(rng.randint(1,4)):
        cx=x-.94+rng.uniform(-.25,.15)+j*.57
        lo=z+rng.uniform(1.43,1.9)
        mat=rng.choice(('chalk','chalk','plum','indigo','teal','navy','silver','sand'))
        m.beam('frame',(cx,.53,z+2.68),(cx,.53,z+2.5),.022)
        pts=[(-.19,lo),(.19,lo-.022),(.16,z+2.21),(.268,z+2.16),(.315,z+2.35),
             (.075,z+2.52),(0,z+2.455),(-.075,z+2.52),(-.316,z+2.35),(-.26,z+2.15),(-.155,z+2.21)]
        m.prism(mat,*[[(cx+a,y,c) for a,c in pts] for y in (.55,.48)])


def balcony(m,a,b,z,top,rng,detail,linen):
    # 双人开间分成两个凹入的阳台，推拉门及细框后退至实体墙外。
    w=b-a
    mid=(a+b)/2
    m.box('balcony',a,b,1.56,1.65,z,top)
    for j in range(4):
        x=a+j*w/4
        panel(m,rng.choice(('shadow','blue','glass','glass')),x+.035,x+w/4-.035,1.535,z+.13,z+2.19)
        panel(m,'blue',x+.03,x+w/4-.03,1.535,z+2.25,z+2.7)
    if w>3.3:
        m.box('reveal',a,a+.62,.23,1.59,z,top)
        m.box('frame',a+.017,a+.59,.18,.235,z+.07,top-.04)
        for j in range(12):
            h=z+.165+j*.224
            panel(m,'zinc',a+.023,a+.587,.168,h,h+.04)
        a+=.64
    m.box('frame',a,b,.085,.145,z+1.115,z+1.18)
    m.box('frame',a,b,.10,.14,z+.235,z+.272)
    count=ceil((b-a)/(.148 if detail else .205))
    for i in range(count+1):
        u=a+.02+(b-a-.04)*i/count
        r=.025 if i%8==0 else .012
        # 细竖杆的背面在门窗之前，临湖一侧保留方杆的转折面。
        if detail or i%8==0:
            m.box('frame',u-r,u+r,.112-r,.112+r,z+.11 if r>.02 else z+.25,z+1.12)
        else:
            panel(m,'frame',u-r,u+r,.105,z+.25,z+1.12)
    if detail and rng.random()<.58:
        washing(linen,rng,mid,z)


def facade(w,side,n,z,pitch,rng,laundry):
    # 局部坐标 u 自靠近玻璃厅的一角沿立面增加，v 正向退入建筑。
    length=76 if side in ('临湖','北') else 70
    h=z+pitch-.24
    if not n:
        for a,b in ([(0,5),(9,length)] if side=='内侧' else [(0,length)]):
            w.box('lead',a,b,-.065,.01,0,.42)
            w.box('clad',a,b,-.09,.01,3.32,3.96)
            k=max(1,round((b-a-3.6)/4.35))
            for i in range(k):
                u=a+1.8+(b-a-3.6)*(i+.5)/k
                r=min(1.68,(b-a-3.6)/k*.37)
                w.box('frame',u-r,u+r,-.105,0,.84,2.99)
                for j in (-1,1):
                    panel(w,'glass',min(u,u+j*r)+.044,max(u,u+j*r)-.044,-.113,.92,2.41)
                    panel(w,'blue',min(u,u+j*r)+.044,max(u,u+j*r)-.044,-.113,2.47,2.925)
                w.box('granite',u-r-.055,u+r+.055,-.18,0,.77,.85)
        return
    if side=='临湖':
        start,end,count=11.9,72.85,7
        w.box('stone',0,3.53,-.04,1.65,z-.24,h)
        balcony(w,3.53,7.62,z,h,rng,True,laundry)
        w.box('clad',7.62,8.08,-.04,1.65,z-.24,h)
        w.box('frame',8.08,9.04,.19,1.65,z-.24,h)
        for j in range(3):
            panel(w,'blue',8.13,8.99,.18,z+.035+j*1.12,z+1.095+j*1.12)
        w.box('amber',9.04,start,-.055,1.65,z-.24,h)
        for j in range(3):
            panel(w,'stain',9.04,start,-.059,z+.96+j*1.10,z+.974+j*1.10)
        for j in range(1,5):
            x=9.04+j*.57
            panel(w,'stain',x,x+.012,-.059,z-.24,h)
        w.box('white',7.73,7.99,-.48,-.035,z-.24,h)
        w.box('white',11.76,12.01,-.46,-.04,z-.24,h)
    else:
        start,end,count=(3.52,72.85,8) if side=='北' else (4.15,65.85,7)
        if side=='外侧':
            start,end,count=10.6,59.4,6
        w.box('clad',0,start,-.026,1.65,z-.24,h)
    w.box('clad',end,length,-.026,1.65,z-.24,h)
    for a,b in ([(3.49,7.65),(start,end)] if side=='临湖' else [(start,end)]):
        w.box('white',a,b,-.057,.19,z-.54,z+.125)
        if n==5:
            w.box('white',a,b,-.057,.19,h-.25,h)
        for j in range(1,round(b-a)):
            u=a+j*(b-a)/round(b-a)
            panel(w,'jointFine',u-.007,u+.007,-.062,z-.525,z+.115)
    span=(end-start)/count
    for i in range(count):
        a=start+i*span
        mid=a+span*.5
        w.box('stone',a,a+.61,-.043,1.65,z+.125,h)
        w.box('clad',mid+.12,mid+.36,.09,1.65,z+.125,h)
        for s,t in ((a+.61,mid+.12),(mid+.36,a+span)):
            balcony(w,s,t,z,h,rng,side=='临湖',laundry)
    if side in ('临湖','内侧'):
        width=3.48 if side=='临湖' else 4.12
        y=-.046 if side=='临湖' else -.033
        for j in range(4):
            panel(w,'jointFine',0,width,y,z+j*.91-.1,z+j*.91-.087)
        for j in range(1,6):
            panel(w,'jointFine',j*width/6,j*width/6+.011,y,z-.24,h)


def roof(m):
    def ring(d,z):
        return [(9+d,d,z),(85-d,d,z),(85-d,70-d,z),(9+d,70-d,z)]
    outer,inner=ring(-2.13,22.89),ring(15,24.67)
    for i in range(4):
        a,b,c,d=outer[i-1],outer[i],inner[i],inner[i-1]
        m.prism('roof',[(x,y,22.45) for x,y,z in (a,b,c,d)],(a,b,c,d))
        m.beam('zinc',a,d,.17,.15)
        m.beam('rim',d,c,.21,.15)
        for h,r,depth,mat in ((-.35,.32,.21,'lead'),(-.15,.25,.16,'ink'),
                               (-.045,.34,.095,'seam'),(.025,.37,.04,'zinc')):
            m.beam(mat,(*a[:2],22.89+h),(*b[:2],22.89+h),r,depth)
        axis=i%2
        t=1-axis
        count=ceil(abs(b[t]-a[t])/.52)
        def mix(u,v,f):
            return tuple(l+(r-l)*f for l,r in zip(u,v))
        for j in range(1,count):
            p=mix(a,b,j/count)
            frac=min(1,abs(p[t]-a[t])/17.13,abs(p[t]-b[t])/17.13)
            q=list(mix(a,d,frac))
            q[t]=p[t]
            m.beam('seam',p,q,.034,.063)
        # 外沿约两米的木色挑檐与外露的椽头。
        u,v=ring(0,22.45)[i-1],ring(0,22.45)[i]
        aa,bb=(*a[:2],22.45),(*b[:2],22.45)
        m.prism('cedar',[(x,y,22.26) for x,y,z in (aa,bb,v,u)],(aa,bb,v,u))
        for j in range(count):
            s=mix(aa,bb,(j+.5)/count)
            e=list(s)
            e[axis]=u[axis]
            m.beam('pinewood',(*s[:2],22.14),(*e[:2],22.14),.125,.27)
        m.beam('stone',(*c[:2],23.42),(*d[:2],23.42),.125,2.04)
        m.beam('edge',(*c[:2],22.61),(*d[:2],22.61),.22,.32)


def courtyard(m,rng,west):
    m.box('tile',24,70,15,55,-.245,-.008)
    for i in range(23):
        for j in range(20):
            x,y=24+i*2,15+j*2
            tone='concrete' if i in (1,21) or j in (1,18) else rng.choice(('stone','paver','clad','stone'))
            m.face(tone,[(x,y,0),(x+1.985,y,0),(x+1.985,y+1.985,0),(x,y+1.985,0)])
    beds=[(38,28,9,8),(56,43,10,6),(58,27,5,6),(38,42,7,5)] if west else [
          (36,42,6,7),(59,26,6,7),(59,44,4,4),(36,26,4,4)]
    for x,y,w,d in beds:
        a,b=x-w/2,x+w/2
        c,e=y-d/2,y+d/2
        m.box('lead',a,b,c,e,0,.36)
        m.box('granite',a-.07,b+.07,c-.07,e+.07,.36,.48)
        m.box('Lawn',a+.28,b-.28,c+.28,e-.28,.48,.495)
        plants.tree(m,rng,x,y,.49,rng.uniform(7.8,11.5))
        for _ in range(int((w+d)*1.15)):
            plants.bush(m,rng,rng.uniform(a+.72,b-.72),rng.uniform(c+.72,e-.72),
                        .49,.66,rng.uniform(.5,1.2),rng.choice(('green','lime')))
        for i in range(4):
            m.box('cedar',x-1.46,x+1.46,c-.42+i*.132,c-.31+i*.132,.421,.49)
        for k in (-1,1):
            m.box('lead',x+k-.1,x+k+.1,c-.38,c+.1,0,.42)


def build(space,sign,name):
    rng=Random(325+sign)
    m=space.local(ex=(sign,0),prefix=name+' / ')
    for i,(z,top) in enumerate(zip(FLOORS,FLOORS[1:])):
        m.group(f'{i+1}层 · 楼板与宿舍体块')
        slab(m,z)
        rooms(m,z,top-.24)
        if i==0:
            m.group('1层 · 分流穿堂')
            corridor(m)
        linen=m.local()
        if i:
            linen.group(f'{i+1}层 · 晾衣架')
        for side,x,y,ex,ey in [('临湖',9,0,(1,0),(0,1)),('外侧',85,0,(0,1),(-1,0)),
                               ('北',9,70,(1,0),(0,-1)),('内侧',9,0,(0,1),(1,0))]:
            w=m.local(x,y,ex=ex,ey=ey)
            w.group(f'{i+1}层 · '+side+'立面')
            facade(w,side,i,z,top-z,rng,linen.local(x,y,ex=ex,ey=ey))
    m.group('屋面 · 四坡金属顶与木椽')
    slab(m,22.45)
    roof(m)
    m.group('中庭 · 树池与坐凳')
    courtyard(m,rng,sign<0)
    court.build(space,sign,name)
