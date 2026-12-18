"""Site between the buildings. Coordinates are in metres from the south gate."""
from math import sin, cos, pi, atan2, degrees, hypot
from random import Random
import buildings
import stands
import portal
import lake
import plaza
import terrain
from signs import label

COLORS = {
    'Turf':'#90AF63', 'Verge':'#709557', 'Hedge':'#547D43', 'Forest':'#365F42',
    'Leaf':'#558447', 'Spring':'#8EA944', 'Jade':'#448768', 'Lime':'#ACBA59',
    'Trunk':'#695746', 'Paving':'#DDD6C5', 'WarmPaving':'#EDE2CD',
    'Granite':'#A8AEAB', 'Road':'#606B72', 'Curb':'#CECCC3', 'Lake':'#429EA4',
    'Ripple':'#83C5C0', 'Ink':'#203142', 'Gold':'#FFD172', 'Clock':'#F4E8BF',
    'Brick':'#AC7660', 'Tile':'#C6BEAE', 'Moss':'#86A956',
    'FlagRed':'#DD182D', 'Star':'#FFDC36', 'Terracotta':'#CD9273',
}


def slab(m, mat, x, z, w, d, y=.015):
    a, b = w/2, d/2
    m.face(mat, [(x-a,y,z-b), (x-a,y,z+b), (x+a,y,z+b), (x+a,y,z-b)])


def strip(m, mat, p, q, width, height, y, solid=False):
    dx, dz = q[0]-p[0], q[1]-p[1]
    m.box(mat, (p[0]+q[0])/2, y, (p[1]+q[1])/2, width, height,
          hypot(dx,dz), degrees(atan2(dx,dz)), solid)


def site(m):
    m.group('Site')
    # One continuous floor. Flat paving, paint and turf share this collision plane.
    m.box('Verge', -35,-.6,147, 1360,1.15,1100)
    m.collider(-35,-.5,147, 1360,1,1100)
    m.face('Turf', [(x,0,z) for x,z in
        [(-261,-10),(-261,321),(225,321),(152,163),(98,-10)]])
    slab(m,'Granite',-180,97,160,211,.006)
    slab(m,'CourtBlue',-173,188,104,32,.01)
    for key, ext, *_ in buildings.BUILDINGS:
        w,s,e,n = buildings.rect(ext)
        if not terrain.BASE[key]:
            slab(m,'Paving',(w+e)/2,(n+s)/2,e-w+4,n-s+4,.018)
    # Pavements and walkable spines between the four academies.
    for index,(a,b,c,d) in enumerate([
        (-114,9,101,156), (-124,94,133,155), (-45,156,55,212),
        (-231,241,178,316), (-49,204,57,247), (59,165,149,238),
        (-126,161,-79,202), (-121,-7,-109,108), (-105,214,136,222),
        (-247,235,-55,240), (-247,233,-242,314), (-126,205,-120,275)]):
        slab(m,'Paving',(a+c)/2,(b+d)/2,c-a,d-b,.012+index*.0004)
    for x,z,w,d in [
        (-72,81,60,11), (73,80,54,13), (-81,10,53,9), (61.5,7,21,8), (89.5,7,11,8),
        (-48,209,22,6), (-44,174,9,44), (49,174,8,48),
        (73,231,35,14), (-67,233,37,9), (-155,279,17,61),
        (-97,282,9,64), (147,313,54,5), (-228,284,6,49),
        (-52,64,11,17), (47,65,11,15), (-14,86,9,12),
        (14,86,9,12), (-11.75,173,12,10), (13.25,173,9,11),
        (-91,132,7,21), (-76,132,7,21), (77,129,8,20), (101,129,9,20),
        (52,276,15,22), (6,273,6,24), (-58.5,274,10,20)]:
        slab(m,'Moss',x,z,w,d,.025)
    # South boulevard with median, crossing and dashed white paint.
    m.group('Roads')
    slab(m,'Road',-46,-23,1050,20,.001)
    slab(m,'Granite',-60,-11.6,410,3,.008)
    for x in range(-420,410,11):
        if abs(x)>16:
            slab(m,'Curb',x,-23,5,.18,.013)
    for x in range(-9,10,2):
        slab(m,'YhFrame',x,-23,1.02,18,.02)
    for z in (-32.3,-13.7):
        slab(m,'Curb',-46,z,1050,.2,.014)
    for p,q in [((105,-21),(161,161)),((161,161),(246,347))]:
        strip(m,'Road',p,q,12,.08,-.035)
        strip(m,'Curb',p,q,.18,.03,.002)
    for a,b in [((-254,-8),(-128,-8)),((-108,-8),(-16,-8)),
                ((16,-8),(96,-8)),((96,-8),(149,163)),((149,163),(222,319)),
                ((222,319),(-260,319)),((-260,155),(-260,-8))]:
        strip(m,'YhStone',a,b,.42,1.75,.875,True)
        strip(m,'YhFascia',a,b,.55,.13,1.78)
    slab(m,'WarmPaving',0,15,36,58,.027)
    slab(m,'WarmPaving',-118,-5,16,21,.021)
    for i in range(-24,10):
        x=i*10
        if abs(x)>22 and abs(x+118)>12:
            slab(m,'Hedge',x,-10,9,1.7,.035)


def flag(m, x, z):
    m.cylinder('YhFrame',x,7.45,z,.105,14.9)
    m.cylinder('Gold',x,14.96,z,.17,.2)
    m.collider(x,7.45,z,.22,14.9,.22)

    def cloth(u,v,offset=0):
        return (x+offset+.09*u,14.74-.15*v-.014*u,z+.123*u)

    pts=[cloth(0,0),cloth(30,0),cloth(30,20),cloth(0,20)]
    for side in (-1,1):
        m.face('FlagRed',pts[::side])
        for u,v,r in ((5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)):
            angle = atan2(5-v,5-u) if r==1 else -pi/2
            center=cloth(u,v,.015*side)
            ring=[]
            for k in range(10):
                a=angle+k*pi/5
                size=r if k%2==0 else r*.382
                ring.append(cloth(u+size*cos(a),v+size*sin(a),.015*side))
            for k in range(10):
                m.face('Star',[center,ring[k-1],ring[k]][::side])


def garden(m):
    lake.build(m)
    plaza.garden(m)


def planting(m, rng):
    def tree(x,z,h,near=True):
        if near:
            if any(hypot(x-p[0],z-p[2])<8 for p in (terrain.RED,terrain.GREY)):
                return
            if (abs(z-109)<3 or abs(z-64)<3 or abs(z-111)<3) and abs(x)<70:
                return
            if z>203 and (min(abs(x-u) for u in (-198,-127,*terrain.LAKE_PATHS))<4 or
                          abs(z-258)<3 or abs(z-244)<3 or abs(z-250)<3):
                return
            if 39<x<50 and 84<z<110:
                return
        m.datum=terrain.grade(x,z) if near else 0
        r=h*rng.uniform(.29,.42)
        mat=rng.choice(['Hedge','Forest','Leaf','Jade','Spring','Leaf','Lime'] if near
                       else ['Forest','Leaf','Jade','Hedge','Forest'])
        if near:
            m.cylinder('Trunk',x,h*.24,z,.035*h,h*.53,6)
            m.collider(x,h*.19,z,.052*h,h*.38,.052*h)
        n=7 if near else 6
        angle=rng.random()*pi
        def ring(y,radius):
            return [(x+radius*cos(angle-2*pi*i/n), y*h, z+radius*sin(angle-2*pi*i/n))
                    for i in range(n)]
        bottom=ring(.38 if near else -.07, r*.6)
        mid=ring(.63 if near else .33,r)
        high=ring(.88 if near else .79,r*.7)
        if near:
            m.face(mat,bottom[::-1])
        for i in range(n):
            for a,b in ((bottom,mid),(mid,high)):
                m.face(mat,[a[i-1],a[i],b[i],b[i-1]])
            m.face(mat,[high[i-1],high[i],(x,h,z)])
        m.datum=0

    m.group('Avenue')
    for x in range(-249,96,8):
        if abs(x)>19 and abs(x+118)>10:
            tree(x,-9.6,rng.uniform(5,8))
        if abs(x)>14:
            tree(x,-36,rng.uniform(6,9),False)
    for j in (-1,1):
        for z in (15,32):
            for x in (18,26,34):
                tree(j*x,z,rng.uniform(5.5,7.2))
        for z in range(39,138,10):
            tree(j*42,z,6.3)
    m.group('Gardens')
    for x,z,w,d in [(-84,81,43,2),(87,80,39,2),(-82,9,39,1),
                    (73,7,36,1),(-87,233,42,4),(79,230,20,4),
                    (-161,280,1,43),(-95,280,1,49),(-244,279,1,58),
                    (1,316,380,1),(137,185,2,46),(-257,234,1,118)]:
        count=round(max(w,d)/8.6)
        for i in range(count):
            t = (i+.5)/count-.5
            u=x+w*t
            if z==7 and 72<u<84:
                u=92  # 留出演艺厅入口正前方的铺装通道。
            tree(u, z+d*t,rng.uniform(5.2,8.2))
    for i in range(2):
        for j in range(6):
            tree(120+i*7,171+j*8,rng.uniform(5,7))
    for x,z in [(-12,86),(14,86),(-11.75,173),(13.25,173),(-91,132),(-76,132),
                (77,129),(101,129),(52,276),(6,273),(-58.5,274),(-36,273)]:
        tree(x,z,6.7)
    for j in range(10):
        tree(104+5*j,23+15*j,rng.uniform(5,7))
        tree(151+6.4*j,172+14*j,rng.uniform(6,8))
    for _ in range(69):
        x=rng.uniform(-250,-73)
        z=rng.uniform(205,236)
        if abs(z-222)>5 and min(abs(x-u) for u in (-210,-130,-95))>3:
            tree(x,z,rng.uniform(5,8))
    for x,z,h in [(-254,177,3.5),(-251,188,4),(-239,195,4.5),(-245,206,4.5),
                  (-230,206,4),(-228,212,3.2),(-235,219,4),(-220,211,4.4)]:
        tree(x,z,h)
    # Forest backdrop is kept separate for easy replacement with measured terrain.
    m.group('Hills')
    for i in range(95):
        for j in range(2):
            tree(-290+5.8*i+rng.uniform(-2,2),327+8*j+rng.uniform(-3,2),
                 rng.uniform(7.5,18),False)
    for i in range(62):
        tree(-270+rng.uniform(-4,2),2+5.2*i,rng.uniform(6,14),False)
    for i in range(3):
        points=[]
        for j in range(44):
            x=-660+j*31
            h=15+11*i+15*sin(j*.63+i)+rng.uniform(12,27)
            points.append((x,h,405+67*i+rng.uniform(0,36)))
        for a,b in zip(points,points[1:]):
            p=(a[0],-.2,327+i*21)
            q=(b[0],-.2,327+i*21)
            m.face('Forest' if i==1 else 'Leaf',[p,a,b])
            m.face('Hedge',[p,b,q])
    for _ in range(720):
        x,z=rng.uniform(-435,330),rng.uniform(-96,440)
        if z>329 or (z>-7 and (x<-268 or x > 133+max(0,z)*.381)) or z < -44:
            tree(x,z,rng.uniform(8,22),False)


def build(m):
    rng=Random(2021)
    site(m)
    portal.build(m)
    stands.build(m, flag, label)
    garden(m)
    # 保持随机植被与上一版一致，旧湖面曾消耗 75 × 3 次随机数。
    for _ in range(225):
        rng.random()
    planting(m,rng)
