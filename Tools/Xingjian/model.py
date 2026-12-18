"""行健体艺馆外形。局部坐标以主馆地面中心为原点，向东、北、上为正，单位米。"""
from math import sqrt, cos, sin, pi

# 颜色采用 sRGB。透明玻璃只用于玻璃冠，深色外窗模拟从室外看到的反射。
PALETTE = {
    'stone':'#E4E3DF', 'white':'#F1EFE9', 'joint':'#969DA5', 'concrete':'#B6B4AE',
    'paver':'#D3D1CA', 'granite':'#C5CAD0', 'edge':'#828D98', 'rim':'#9DAAB2',
    'frame':'#39414C', 'ink':'#1C232C', 'glass':'#344758', 'clear':'#85AFC2',
    'blue':'#47647A', 'shadow':'#233546', 'clock':'#FFF2D6',
    'wood':'#D6924F', 'oak':'#DF9C5A', 'bronze':'#A06335', 'gold':'#E4AD60',
    'lead':'#475665', 'seam':'#57697D', 'roof':'#3D5066', 'zinc':'#758899',
}

class Model:
    """每个部件对应一个可编辑的网格。所有面均按右手法则绕序。"""
    def __init__(self,inside=False,cut=None):
        self.groups = {}
        self.inside=inside
        self.cut=cut

    def group(self, label):
        self.part = self.groups.setdefault(label, [])

    def face(self, mat, points):
        assert mat in PALETTE, mat
        if self.cut and any(v[2]>self.cut for v in points):
            result=[]
            for i,b in enumerate(points):
                a=points[i-1]
                if (a[2]-self.cut)*(b[2]-self.cut)<0:
                    t=(self.cut-a[2])/(b[2]-a[2])
                    result.append(tuple(p+t*(q-p) for p,q in zip(a,b)))
                if b[2]<=self.cut:
                    result.append(b)
            if len(result)<3:
                return
            points=result
        self.part.append((mat, tuple(points)))

    def prism(self, mat, base, top):
        # base 和 top 的正向法线都朝向 top
        self.face(mat, base[::-1])
        self.face(mat, top)
        for i in range(len(base)):
            self.face(mat, (base[i-1],base[i],top[i],top[i-1]))

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        assert x0<x1 and y0<y1 and z0<z1, (mat, x0,x1,y0,y1,z0,z1)
        if self.cut:
            if z0>=self.cut:
                return
            z1=min(self.cut,z1)
        self.prism(mat, *[[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in (z0,z1)])

    def beam(self,mat,a,b,width,depth=None):
        dx,dy,dz = (n-m for m,n in zip(a,b))
        l = sqrt(dx*dx+dy*dy+dz*dz)
        h = sqrt(dx*dx+dy*dy)
        cx,cy = (dx/h,dy/h) if h else (1.,0.)
        r, s = width/2, (depth or width)/2
        def cap(x,y,z):
            return [(x-i*cy-j*cx*dz/l,y+i*cx-j*cy*dz/l,z+j*h/l)
                    for i,j in ((-r,-s),(r,-s),(r,s),(-r,s))]
        self.prism(mat, cap(*a),cap(*b))

    def disk(self,mat,x,y,z0,z1,r,n=32):
        self.prism(mat,*[[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z)
                        for i in range(n)] for z in (z0,z1)])


class Wall:
    """各立面从室外看，u 向右、z 向上、d 朝向观察者。"""
    def __init__(self,m,side,plane):
        self.m, self.side, self.plane = m,side,plane
        self.name = side+'立面'
        self.dx,self.dy = {'东':(1,0),'西':(-1,0),'南':(0,-1),'北':(0,1)}[side]

    def group(self,name):
        self.m.group(self.name+' / '+name)

    def at(self,u,z,d):
        v = self.plane+d
        return (v*self.dx-u*self.dy, v*self.dy+u*self.dx,z)

    def rect(self,mat,a,b,z0,z1,d0,d1):
        assert a<b and d0<d1, (self.name,mat,a,b,z0,z1,d0,d1)
        x,y,_ = self.at(a,0,d0)
        X,Y,_ = self.at(b,0,d1)
        self.m.box(mat,min(x,X),max(x,X),min(y,Y),max(y,Y),z0,z1)

    def stone(self,a,b,z0,z1,back=-2.24,d=0):
        """板面略高于灰缝，错缝排布。"""
        def corner(u):
            if self.dx:
                return abs(u) >= 28.47
            return abs(u) >= 29.83 or (abs(u)==19.25 and z0>=8.43)
        self.rect('joint',a+.024*corner(a),b-.024*corner(b),z0,z1,back,d-.014)
        rows=max(1,round((z1-z0)/1.03))
        height=(z1-z0)/rows
        count=max(1,round((b-a)/.515))
        width=(b-a)/count
        for j in range(rows):
            low=z0+j*height
            for i in range(count+j%2):
                u=a+(i-.5*(j%2))*width
                self.rect('stone',max(a,u)+.006,min(u+width,b)-.006,
                          low+.007,low+height-.007,d-.016,d)

    def tilt(self,mat,a,b,zlo,zhi,dlo,dhi,t):
        # 沿上边悬挂、下端外翻。法线由 u × z 给出。
        self.m.prism(mat,*[[self.at(a,zlo,dlo+s),self.at(b,zlo,dlo+s),
                           self.at(b,zhi,dhi+s),self.at(a,zhi,dhi+s)] for s in (0,t)])


def assemble(inside=False,cut=None,reference=False):
    import facade, roof, tower, stand, arcade, bridge
    m=Model(inside,cut)
    facade.build(m)
    roof.build(m)
    tower.build(m)
    stand.build(m)
    if not reference:
        arcade.portico(m)
        arcade.covered(m)
        bridge.build(m)
    if inside:
        import layout, court
        PALETTE.update(court.COLORS)
        PALETTE['mirror']='#B8DCE9'
        layout.build(m,reference)
    return m
