"""米制参数与构件。世界坐标为东、北、高，局部坐标可以换轴或镜像。"""
from math import ceil, hypot, cos, sin, tau

PALETTE = {
    'Stone':'#E8E5DE', 'White':'#F6F4EA', 'Panel':'#DCDDD8', 'Joint':'#A7AAA8',
    'Warm':'#E3D9C8', 'Walk':'#D9CFC0', 'Tread':'#C6C8C6', 'Edge':'#979D9F',
    'Steel':'#465361', 'Rail':'#333D48', 'Frame':'#25313A', 'Dark':'#1E262E',
    'Screen':'#5D6976', 'Glass':'#658497', 'Clear':'#91BAC9', 'Smoke':'#3D5360',
    'Base':'#434750', 'Orange':'#EDA940', 'Brass':'#C18546', 'Oak':'#D6A477',
    'Timber':'#AA7045', 'Wood':'#875035', 'Clay':'#B87948', 'Gold':'#FFE3A0',
    'Red':'#B83D35', 'Violet':'#583557', 'Chrome':'#BAC4CF', 'Board':'#314747',
    'Roof':'#425975', 'Seam':'#607895', 'Eave':'#354455', 'Lamp':'#FEF8E6'
}

class Space:
    def __init__(self, groups, offset=(0,0,0), ex=(1,0), ey=(0,1), prefix=''):
        self.groups,self.o,self.ex,self.ey,self.prefix = groups,offset,ex,ey,prefix
        self.reverse = ex[0]*ey[1] < ex[1]*ey[0]
        self.active = None

    def group(self, name):
        self.active = self.groups.setdefault(self.prefix+name, [])

    def vector(self,x,y):
        return x*self.ex[0]+y*self.ey[0], x*self.ex[1]+y*self.ey[1]

    def at(self,x,y,z):
        dx,dy = self.vector(x,y)
        return self.o[0]+dx, self.o[1]+dy, self.o[2]+z

    def local(self,x=0,y=0,z=0,ex=(1,0),ey=(0,1),prefix=''):
        s = Space(self.groups,self.at(x,y,z),self.vector(*ex),self.vector(*ey),self.prefix+prefix)
        s.active = self.active
        return s

    def face(self,mat,ps):
        vertices = tuple(self.at(*p) for p in ps)
        self.active.append((mat,vertices[::-1] if self.reverse else vertices))

    def prism(self,mat,base,top):
        self.face(mat,base[::-1])
        self.face(mat,top)
        for i in range(len(base)):
            self.face(mat,[base[i-1],base[i],top[i],top[i-1]])

    def box(self,mat,a,b,c,d,lo,hi):
        assert a < b and c < d and lo < hi,(mat,a,b,c,d,lo,hi)
        self.prism(mat,*[[(a,c,h),(b,c,h),(b,d,h),(a,d,h)] for h in (lo,hi)])

    def disk(self,mat,x,y,z0,z1,r,n=16):
        self.prism(mat,*[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)]
                       for z in (z0,z1)])

    def beam(self,mat,a,b,width,depth=None):
        dx,dy,dz = (v-u for u,v in zip(a,b))
        h,l = hypot(dx,dy),hypot(dx,dy,dz)
        u,v = (dx/h,dy/h) if h else (1.,0.)
        r,t = width/2,(depth or width)/2
        def cap(x,y,z):
            return [(x-i*v-j*u*dz/l,y+i*u-j*v*dz/l,z+j*h/l)
                    for i,j in ((-r,-t),(r,-t),(r,t),(-r,t))]
        self.prism(mat,cap(*a),cap(*b))


# 书院地面至檐口。仅在博雅引入 D16 入口层高差，桥面标高仍取校园二层。
class Academy:
    def __init__(self, boya):
        self.boya = boya
        self.key = 'Boya' if boya else 'Chengyi'
        self.title = '博雅书院' if boya else '诚意书院'
        self.center = (90.75,129.) if boya else (-84.5,132.5)
        self.sign = 1 if boya else -1   # 远离校园中轴线
        self.w = 32.40 if boya else 32.15
        self.floors = (1.20 if boya else .24,5.05,9.15,13.25,17.80)
        self.links = (-20.,18.) if boya else (-21.5,15.5)
        self.groups = {}
        self.base = Space(self.groups, (*self.center,0))
        self.palette = PALETTE.copy()

    def floor(self,i):
        return self.base.local(z=self.floors[i-1] if i else 0,prefix=f'F{i}_')


def rail(m,a,b,y=0,z=0,kerb=True,step=.146):
    """灰钢密杆、压顶与底槛。端柱单独加粗。"""
    if kerb:
        m.box('Stone',a,b,y-.122,y+.122,z,z+.17)
    h = z+(.17 if kerb else 0)
    m.box('Rail',a,b,y-.048,y+.048,z+1.122,z+1.196)
    m.box('Steel',a,b,y-.026,y+.026,h+.069,h+.112)
    n=ceil((b-a)/step)
    for j in range(n+1):
        u=a+.035+(b-a-.07)*j/n
        r=.029 if j%10==0 or j==n else .013
        m.box('Rail',u-r,u+r,y-.021,y+.021,h if r>.02 else h+.11,z+1.126)


def panes(m,a,b,y,lo,hi,n,mat='Glass',bar=.063):
    """窗扇分格，玻璃是有厚度的透光实体，腰梃与上亮分开。"""
    m.box(mat,a,b,y-.012,y+.012,lo,hi)
    for i in range(n+1):
        u=a+bar/2+(b-a-bar)*i/n
        m.box('Frame',u-bar/2,u+bar/2,y-.048,y+.048,lo,hi)
    for h in (lo+bar*.5,hi-bar*.5,hi-min(.58,(hi-lo)*.23)):
        m.box('Frame',a,b,y-.054,y+.054,h-bar/2,h+bar/2)


def grid(m,a,b,c,d,step=1.2,z=.002):
    # 平面灰缝，不为地砖生成大量看不到的侧面。
    nx,ny = max(1,round((b-a)/step)),max(1,round((d-c)/step))
    for j in range(1,nx):
        x=a+j*(b-a)/nx
        m.face('Joint',[(x-.007,c,z),(x+.007,c,z),(x+.007,d,z),(x-.007,d,z)])
    for j in range(1,ny):
        y=c+j*(d-c)/ny
        m.face('Joint',[(a,y-.007,z),(b,y-.007,z),(b,y+.007,z),(a,y+.007,z)])


# 首层靠中轴的北梯移到开敞梯厅，南排起步，北排向中庭返回。
X0,Y0,W=23.55,12.18,3.82
WELL=(24.10,29.20,23.94,30.76)
def slabs(m,f):
    m.group('楼板及梯井')
    w=f.w
    for s in (-1,1):
        y=16.5 if s<0 else 16.
        r=m.local(ey=(0,s))
        r.box('Warm',-w,w,y,23.94,-.28,0)
        r.box('Warm',-w,w,30.76,31.15,-.28,0)
        for a,b in ((-w,-29.2),(-24.1,24.1),(29.2,w)):
            r.box('Warm',a,b,23.94,30.76,-.28,0)
        t=m.local(ex=(s,0))
        t.box('Warm',20.25,w,-16.5,16.,-.28,0)


def double_stair(m,rise):
    # 斜板和踏步独立。两跑间 26 cm 梯缝，转身平台约 2.1 m。
    count=ceil(rise/.33)
    run=4.68
    delta=rise/2
    m.box('Tread',0,5.10,run,6.82,delta-.24,delta)
    for side in (0,1):
        a,b=side*2.68,side*2.68+2.42
        start,end=(0,delta) if not side else (rise,delta)
        def h(y):
            return start+(end-start)*y/run
        m.prism('White',*[[ (a,0,start+t),(b,0,start+t),(b,run,end+t),(a,run,end+t)]
                           for t in (-.24,0)])
        for i in range(count):
            y0,y1=i*run/count,(i+1)*run/count
            z=max(h(y0),h(y1))
            m.box('Tread',a,b,y0,y1,z-delta/count-.025,z)
            y=y1-.045 if side else y0
            m.box('Edge',a+.045,b-.045,y,y+.045,z,z+.005)
        for x in (a+.05,b-.05):
            for z,mat in ((.16,'Rail'),(1.1,'Timber')):
                m.beam(mat,(x,0,start+z),(x,run,end+z),.066)
            for i in range(count*2+1):
                y=run*i/(count*2)
                m.box('Steel',x-.019,x+.019,y-.019,y+.019,h(y),h(y)+1.10)
    for x in (0,5.10):
        rail(m.local(x,ex=(0,1),ey=(1,0)),run,6.82,0,delta,False)
    rail(m,0,5.10,6.75,delta,False)


def staircases(m,i,f):
    for sx in (-1,1):
        for sy in (-1,1):
            moved=sx==-f.sign and sy==1
            if moved and i==1:
                m.group(('西' if sx<0 else '东')+'翼横向折返梯')
                t=m.local(sx*X0,Y0,ex=(0,W/5.10),ey=(sx*(f.w-.39-X0)/6.82,0))
                double_stair(t,f.floors[1]-f.floors[0])
                continue
            name=('西' if sx<0 else '东')+('南' if sy<0 else '北')
            m.group(name+'折返梯')
            r=m.local(24.10*sx,23.94*sy,ex=(sx,0),ey=(0,sy))
            if i<4:
                double_stair(r,f.floors[i]-f.floors[i-1])
            if i>1 and not (moved and i==2):
                rail(r,-.05,5.15,6.79)
                for x in (-.035,5.135):
                    rail(r.local(x,ex=(0,1),ey=(1,0)),0,6.8)
                if i==4:
                    rail(r,0,2.62,-.045)


def subtract(rects, hole):
    """水平楼板按矩形空洞分块，边界与梯段顶端平齐。"""
    for a,b,c,d in rects:
        p,q,r,s=hole
        p,q,r,s=max(a,p),min(b,q),max(c,r),min(d,s)
        if q<=p or s<=r:
            yield (a,b,c,d)
            continue
        for rect in [(a,b,c,r),(a,b,s,d),(a,p,r,s),(q,b,r,s)]:
            if rect[1]-rect[0]>.0001 and rect[3]-rect[2]>.0001:
                yield rect


def first_ceiling(f):
    d=-f.sign
    a,b,c,e=WELL
    holes=[(-20.25,20.25,-16.5,16.)]
    for sx in (-1,1):
        for sy in (-1,1):
            if sx==d and sy==1:
                continue
            holes.append((*sorted((sx*a,sx*b)),*sorted((sy*c,sy*e))))
    holes.append((*sorted((d*X0,d*(f.w-.35))),Y0-.04,Y0+W+.04))
    # 把回廊柱顶至第二跑出口的那一块板单独留在楼梯组，俯视也能看到上端接合。
    end=Y0+W*2.68/5.10
    landing=(*sorted((d*20.25,d*X0)),end-.07,16.44)
    holes.append(landing)
    rects=[(-f.w,f.w,-31.15,31.15)]
    for hole in holes:
        rects=list(subtract(rects,hole))
    m=f.floor(2)
    m.group('楼板及梯井')
    for rect in rects:
        m.box('White',*rect,-.28,0)
    edges=m.local(ex=(d,0))
    rail(edges,X0-.03,f.w-.35,Y0-.075,kerb=False)
    rail(edges,X0-.03,f.w-.35,Y0+W+.08,kerb=False)
    rail(edges.local(X0-.046,ex=(0,1),ey=(1,0)),Y0-.075,end-.02,kerb=False)
    m.group('折返梯上平台')
    m.box('White',*landing,-.28,0)
