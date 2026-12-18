"""四坡金属屋面，围合有底的设备平台。"""
from math import pi,sin,cos,ceil

def ring(x0,x1,y0,y1,z):
    return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]

def pitched(m):
    m.group('屋顶 / 环形坡屋面')
    m.box('stone',-19.22,19.22,-28.48,28.48,18.68,18.83)
    out=ring(-19.34,19.34,-28.59,28.59,18.95)
    well=ring(-9.42,8.98,-13.05,17.45,20.39)
    m.box('concrete',-9.425,8.985,-13.055,17.455,18.82,18.92)
    for i in range(4):
        a,b,c,d=out[i-1],out[i],well[i],well[i-1]
        face=[a,b,c,d]
        m.prism('roof',[(x,y,18.78) for x,y,z in face],face)
        m.beam('zinc',a,d,.126,.101)
        m.beam('rim',d,c,.164,.134)
        m.beam('lead',(a[0],a[1],18.839),(b[0],b[1],18.839),.141,.263)
        m.beam('rim',a,b,.193,.056)
        # 沿最大坡降布置立边，接近斜脊的短肋逐根裁切。
        j=1-i%2
        u=(b[j]-a[j])
        t0=(d[j]-a[j])/u
        t1=(c[j]-a[j])/u
        rows=ceil(abs(u)/.44)
        def mix(a,b,t):
            return tuple(x+t*(y-x) for x,y in zip(a,b))
        for n in range(1,rows):
            t=n/rows
            if t<t0:
                peak=mix(a,d,t/t0)
            elif t>t1:
                peak=mix(b,c,(1-t)/(1-t1))
            else:
                peak=mix(d,c,(t-t0)/(t1-t0))
            m.beam('seam',mix(a,b,t),peak,.037,.077)
    m.group('屋顶 / 平台收边')
    for y in (-13.045,17.445):
        m.box('stone',-9.42,8.98,y-.046,y+.046,18.91,20.34)
        m.box('edge',-9.42,8.98,y-.10,y+.10,18.9,19.15)
    for x in (-9.405,8.965):
        m.box('stone',x-.046,x+.046,-13.045,17.445,18.91,20.34)
        m.box('edge',x-.10,x+.10,-13.045,17.445,18.9,19.15)
    for i in range(-4,5):
        m.box('edge',2*i-.23,2*i-.207,-13.01,17.41,18.916,18.929)
    for j in range(-6,9):
        m.box('edge',-9.4,8.91,j*2-.012,j*2+.012,18.914,18.928)

def plant(m):
    m.group('屋顶 / 设备与管线')
    # 设备规格、排布和管向仅为航拍可见的体量示意。
    for y in (-4.35,9.13):
        for x in (-1.35,1.35):
            for dx in (-.88,.88):
                m.box('edge',x+dx-.12,x+dx+.12,y-1.2,y+1.2,18.91,19.18)
            m.box('rim',x-1.15,x+1.15,y-1.02,y+1.02,19.17,20.09)
            for s in (-1,1):
                t=y+s*1.02
                m.box('lead',x-1.05,x+1.05,t-.012,t+.012,19.24,19.96)
                for j in range(7):
                    z=19.3+.09*j
                    m.box('rim',x-1.06,x+1.06,t-.023,t+.023,z,z+.024)
            m.disk('frame',x,y,20.08,20.135,.815)
            m.disk('ink',x,y,20.13,20.163,.704)
            for radius in (.23,.39,.54,.68):
                p=[(x+radius*sin(i*pi/12),y+radius*cos(i*pi/12),20.175) for i in range(24)]
                for j in range(24):
                    m.beam('rim',p[j-1],p[j],.018)
            for j in range(4):
                a=pi*j/4
                m.beam('rim',(x-.73*sin(a),y-.73*cos(a),20.184),
                       (x+.73*sin(a),y+.73*cos(a),20.184),.022)
            m.disk('rim',x,y,20.16,20.197,.142)
        m.box('zinc',-6.81,-2.49,y-.35,y+.35,19.21,19.62)
    for x in (-6.98,-6.56):
        m.box('rim',x-.15,x+.15,-9.3,16.01,19.2,19.56)
    for i in range(10):
        y=-9.07+i*2.7
        m.box('edge',-7.28,-6.26,y-.13,y+.13,18.91,19.2)
    for i in range(5):
        x=-6.21+3.12*i
        m.box('edge',x-.39,x+.39,14.81,15.91,18.92,19.31)
        m.box('paver',x-.40,x+.40,14.8,15.92,19.30,19.4)

def build(m):
    pitched(m)
    plant(m)
