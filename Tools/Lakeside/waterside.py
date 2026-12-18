"""育心湖。桥、驳岸和叠石参照雨景短片与工程视频 01:59–02:05。"""
from math import cos,sin,tau,pi,sqrt
from random import Random
import plants

SHORE=-1.8
WATER=-2.15
CROWN=1.08
COLORS={
    'Pond':'#446E59','Lawn':'#77884B','Limestone':'#E1E3DF','Marble':'#F0F1ED',
    'Carving':'#C3CBD0','Rimstone':'#BBC2C2','Ash':'#70716B','Graphite':'#494949',
    'Wet':'#3F4341','Crag':'#54564F','Basalt':'#65655D','Ochre':'#9C8B76',
}


def rail(m,a,b,h,k,n,first=True):
    """局部 x 沿栏杆前进，z 为桥面标高，分段制作斜栏板及端柱。"""
    def height(x):
        return h+(x-a)/(b-a)*(k-h)
    def strip(mat,x0,x1,r,lo,hi):
        m.prism(mat,*[[(x,y,height(x)+z) for x,y in ((x0,-r),(x1,-r),(x1,r),(x0,r))]
                      for z in (lo,hi)])
    for j in range(n+1):
        x=a+j*(b-a)/n
        z=height(x)
        if j or first:
            for w,lo,hi,col in ((.18,-.07,.17,'Rimstone'),(.137,.17,1.17,'Marble'),
                                 (.163,1.14,1.21,'Carving'),(.155,1.21,1.37,'Limestone'),
                                 (.131,1.37,1.415,'Marble')):
                m.box(col,x-w,x+w,-w,w,z+lo,z+hi)
        if j:
            p=x-(b-a)/n+.135
            q=x-.135
            strip('Marble',p,q,.116,0,.17)
            strip('Limestone',p,q,.069,.17,.74)
            strip('Carving',p,q,.077,.205,.231)
            strip('Marble',p,q,.091,.718,.788)
            strip('Marble',p,q,.092,.995,1.099)
            for t in (p+.15,q-.15):
                strip('Limestone',t-.046,t+.046,.057,.78,1.0)
            for y in (-.071,.071):
                for z in (.296,.638):
                    m.beam('Carving',(p+.105,y,height(p+.105)+z),(q-.105,y,height(q-.105)+z),.018)
                for t in (p+.105,q-.105):
                    m.beam('Carving',(t,y,height(t)+.296),(t,y,height(t)+.638),.018)


def bridge(m):
    m=m.local(0,-19,0)
    m.group('育心湖 / 白石拱桥 · 拱券与踏步')
    # 拱洞采用椭圆断面，外缘另做放射状券石。侧立面与拱腹在每个断面共边。
    def intrados(t):
        return -2.47+2.76*sqrt(max(0,1-(t/4.16)**2))
    def top(t):
        return CROWN-.13-max(0,abs(t)-1.4)*.45
    ts=sorted(set([-7.8,-5.5,-1.4,1.4,5.5,7.8]+[4.16*cos(i*pi/60) for i in range(61)]))
    for j,(a,b) in enumerate(zip(ts,ts[1:])):
        za,zb=intrados(a),intrados(b)
        m.face('Carving',[(-1.94,a,za),(-1.94,b,zb),(1.94,b,zb),(1.94,a,za)])
        for s in (-1,1):
            f=m.local(ex=(s,0))
            f.face('Limestone',[(1.94,a,za),(1.94,b,zb),(1.94,b,top(b)),(1.94,a,top(a))])
            if a>=-4.16 and b<=4.16:
                f.face('Marble' if j%5 else 'Limestone',[(1.949,a,za),(1.949,b,zb),
                       (1.949,b,zb+.216),(1.949,a,za+.216)])
    m.box('Marble',-1.94,1.94,-1.4,1.4,CROWN-.14,CROWN)
    for s in (-1,1):
        f=m.local(ey=(0,s))
        for i in range(16):
            z=CROWN-i*.18
            v=1.4+i*.4
            f.box('Limestone',-1.94,1.94,v,v+.4,z-.305,z)
            f.box('Marble',-1.963,1.963,v+.342,v+.416,z-.047,z+.001)
        for x in (-1.81,1.81):
            f.beam('Rimstone',(x,1.4,CROWN-.129),(x,7.8,SHORE-.129),.342,.24)
        f.box('Limestone',-2.15,2.15,7.8,11.06,-2.61,SHORE)
        f.box('Rimstone',-2.15,2.15,7.39,7.8,-2.56,SHORE-.02)
    m.group('育心湖 / 白石拱桥 · 栏板与望柱')
    for x in (-1.81,1.81):
        f=m.local(x,0,ex=(0,1),ey=(-1,0))
        rail(f,-7.8,-1.4,SHORE,CROWN,3)
        rail(f,-1.4,1.4,CROWN,CROWN,1,False)
        rail(f,1.4,7.8,CROWN,SHORE,3,False)


def rock(m,rng,x,y,z,w,d,h):
    n=rng.choice((7,8,9))
    phase=rng.random()*tau
    profile=[(cos(phase+j*tau/n)*rng.uniform(.77,1.16),sin(phase+j*tau/n)*rng.uniform(.76,1.09)) for j in range(n)]
    mat=rng.choice(('Crag','Basalt','Graphite','Wet'))
    rings=[]
    dx,dy=rng.uniform(-.26,.25),rng.uniform(-.22,.22)
    for t,r,o in ((-.36,.66,-.23),(.14,1,0),(.54,.91,.02),(.77,.81,-.06),(.96,.48,.14)):
        ring=[(x+w*(u*r*rng.uniform(.9,1.1)+o+t*dx),y+d*(v*r+t*dy),
               z+h*(t+rng.uniform(-.115,.114))) for u,v in profile]
        if rings:
            last=rings[-1]
            for j in range(n):
                col=rng.choice((mat,mat,'Wet' if t<.5 else 'Ash',mat))
                m.face(col,[last[j-1],last[j],ring[j]])
                m.face(col,[last[j-1],ring[j],ring[j-1]])
        rings.append(ring)
    for j in range(n):
        m.face('Ash' if mat=='Basalt' else mat,[ring[j-1],ring[j],(x+.17*w,y,z+h)])
    m.face('Wet',rings[0][::-1])


def shoreline(m,rng):
    m.group('育心湖 / 自然石岸')
    for side in (-1,1):
        # 近宿舍的一岸有较大的台地高差，桥头铺平、两边错落成坡。
        f=m.local(0,-19,ey=(0,side))
        f.box('Crag',-49.11,49.11,10.93,11.32,-2.95,-1.97)
        f.box('Lawn',-49.11,49.11,11.02,14 if side<0 else 13.8,-2.18,SHORE-.018)
        if side>0:
            for a,b in ((-49.12,-4.22),(4.22,49.12)):
                f.box('stone',a,b,13.83,19,-2.2,-.11)
                f.box('Lawn',a,b,11.49,13.8,-1.92,-.43)
            f.box('paver',-4.2,4.2,10.4,11.29,-2.51,-1.803)
        else:
            f.box('paver',-2.2,2.2,11,14,-2.1,-1.8)
        for s in (-1,1):
            g=f.local(ex=(s,0))
            for j in range(44):
                x=j+3.62
                d=1.13+.62*sin(j*.46+s+side)+.31*cos(j*.72)
                y=10.66+.40*sin(j*.52)
                h=rng.uniform(.38,.94)
                if side>0 and j>=2:
                    rock(g,rng,x,11.83,WATER,1.39,1.16,1.82+rng.uniform(-.1,.43))
                    if j%3:
                        plants.bush(g,rng,x,10.95,.01,.72,rng.uniform(.46,.93))
                rock(g,rng,x,y,WATER,1.25,d,h)
                if j%2==0:
                    rock(g,rng,x+.22,y-d,WATER,1.054,.68,h*.43)
            # 桥前的石景避开中线，保留通往玻璃房的石阶。
            if side>0:
                for j in range(4):
                    for k in range(5-j):
                        rock(g,rng,5.74+k*1.32+.25*j,9.42+.772*j,WATER+j*.61,
                             rng.uniform(.95,1.48),1.09,rng.uniform(.88,1.42))
                for j in range(18):
                    a=rng.uniform(5.6,10.49)
                    b=rng.uniform(8.06,10.28)
                    rock(g,rng,a,b,WATER,rng.uniform(.48,1.21),.73,rng.uniform(.42,.98))
                    plants.grass(g,rng,a,b,WATER+.53,.61)
                plants.banana(g,rng,10.27,11.9,-.36,4.48)
                plants.tree(g,rng,7.53,12.64,-.43,6.83,'pine')
            for j in range(53):
                x=4.05+.81*j
                if side>0 and x<7:
                    continue
                y=12.36+sin(j*.55)*.42
                z=-.45 if side>0 else SHORE-.04
                plants.bush(g,rng,x,y,z,.78,rng.uniform(.55,1.34),
                            'lime' if (j//7+side)%3==0 else 'green')
                if j%2==0:
                    plants.grass(g,rng,x+.22,y-.61,z,.72)
            for k,x in enumerate((14.58,21.5,28.4,35,42.15,46.5)):
                z=-.49 if side>0 else SHORE-.075
                kind=('broad','pine','broad','flower','broad','pine')[(k+s)%6]
                plants.tree(g,rng,x+1.16*s,12.12,z,rng.uniform(5,9.43),kind)
                if k%2:
                    plants.banana(g,rng,x-1.54,11.96,z,rng.uniform(2,4.7))
            if side<0:
                for x in (6.2,10.45):
                    plants.tree(g,rng,x,12.43,SHORE-.07,rng.uniform(3.53,5.22),'flower' if s>0 else 'pine')
                for x in (12,34):
                    g.box('Slate',x,x+.21,13.43,13.64,-1.8,-.96)
                    g.box('Lamp',x+.013,x+.197,13.45,13.63,-.96,-.83)
                    g.box('Rail',x-.06,x+.27,13.39,13.69,-.83,-.77)
    m.group('育心湖 / 石栏与临水平台')
    for s in (-1,1):
        f=m.local(ex=(s,0))
        f.box('Rimstone',46.2,49.12,-30.3,-8.2,-2.91,SHORE)
        wall=f.local(46.36,0,ex=(0,1),ey=(1,0))
        for a,b,n in ((-29.98,-28.07,1),(-25.11,-13.2,6),(-10.24,-8.44,1)):
            rail(wall,a,b,SHORE,SHORE,n)
        for y in (-26.59,-11.72):
            f.box('Limestone',40.56,46.35,y-1.61,y+1.61,-2.76,SHORE)
            for k in (-1,1):
                rail(f.local(0,y+k*1.48),40.74,46.23,SHORE,SHORE,3,False)
            rail(f.local(40.74,y,ex=(0,1),ey=(1,0)),-1.48,1.48,SHORE,SHORE,1)
        for j in range(13):
            rock(f,rng,45.92,-25+j,WATER,1.35,1.08,rng.uniform(.45,1.16))
        for x,y in ((12.4,-15),(13.8,-15.33),(11.27,-14.81),(30,-24),(31,-24.15),(3.8,-11.28)):
            rock(f,rng,x,y+rng.uniform(-1,1),WATER,1.02,.625,rng.uniform(.24,.66))


def build(m):
    m.group('育心湖 / 水面')
    # 平缓的水纹保留桥拱倒影，渲染时另叠加更细的法线。
    def wave(i,j):
        x,y=-48+i*.60,-30.22+j*.35
        z=.0045*sin(.77*x+6*y)+.003*cos(2.63*x-3.4*y)+.0052*sin(.8*x+2*y)
        return x,y,WATER+z
    for j in range(65):
        for i in range(160):
            m.face('Pond',[wave(i,j),wave(i+1,j),wave(i+1,j+1),wave(i,j+1)])
    m.group('育心湖 / 池底与台基')
    m.box('Crag',-48.8,48.8,-30.1,-8,-3.11,-2.77)
    m.box('granite',-53.5,53.5,-37.4,-33,-3.11,-2.07)
    m.box('granite',-53.5,53.5,-5.2,-.19,-3.11,-.27)
    rng=Random(802)
    for s in (-1,1):
        f=m.local(ex=(s,0))
        f.box('granite',48.1,53.5,-33,-5.2,-3.11,-2.07)
        # 各栋保留自己的地基和庭院植栽。单独导出湖体时只带四周回廊。
        f.group(('蕙兰雅苑' if s<0 else '劲松雅苑')+' / 地基与侧园')
        f.box('granite',9,85,0,70,-3.11,-.24)
        f.box('granite',53.5,85,-5.2,0,-3.11,-.21)
        f.box('Lawn',53.5,85,-5.2,0,-.21,-.09)
        f.box('paver',53.49,85,-3.84,-1.13,-.1,-.02)
        f.box('Lawn',8.98,53.5,-.2,0,-3.11,-.08)
        f.box('granite',0,9,11.08,70,-3.11,-.21)
        f.box('Lawn',0,9,11.08,70,-.21,-.075)
        f.box('granite',0,9,-.19,11.08,-3.11,-.31)
        for y in (18,29,42,56,65):
            plants.tree(f,rng,4.3,y,-.091,rng.uniform(7.26,10.54))
        for x in (57,67,78):
            plants.tree(f,rng,x,-4.45,-.1,rng.uniform(5.2,8.7),'pine' if x==67 else 'broad')
    shoreline(m,rng)
    bridge(m)
