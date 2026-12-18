"""在导出前检查两个独立模型的步行路线与首层窗。直接从项目根目录运行本文件。

从 assemble 返回的全部可见面检查铺地、台阶和净空，不依赖相机隐藏列表。
坐标以书院中心为原点，向东、向北、向上。检查宽高仅为漫游测试值。
"""
from collections import Counter, defaultdict
from math import ceil, floor

import academies
from structure import X0, Y0, W
from wings import SLIDE


RADIUS, HEIGHT = .32, 2.10
EPS = .0001


def _clip(points, axis, bound, sign):
    """裁掉通行带之外的部分，使斜梁、斜板只按相交位置的实际高度判断。"""
    result = []
    a = points[-1]
    for b in points:
        da, db = (a[axis]-bound)*sign, (b[axis]-bound)*sign
        if (da >= 0) != (db >= 0):
            t = da/(da-db)
            result.append(tuple(u+t*(v-u) for u,v in zip(a,b)))
        if db >= 0:
            result.append(b)
        a = b
    return result


def _cells(a,b,c,d):
    for i in range(floor(a/2),floor(b/2)+1):
        for j in range(floor(c/2),floor(d/2)+1):
            yield i,j


def _covered(a,b,c,d,rectangles):
    """对踏面或窗墙的矩形并集扫线。必须覆盖整段宽度，容许毫米级拼缝。"""
    cuts = sorted({a,b} | {x for l,r,_,_ in rectangles for x in (l,r) if a<x<b})
    for u,v in zip(cuts,cuts[1:]):
        if v-u < .001:
            continue
        edge = c
        for s,n in sorted((s,n) for l,r,s,n in rectangles if l<=(u+v)/2<=r):
            if s>edge+.001:
                break
            edge = max(edge,n)
        if edge<d-.001:
            return u,edge
    return None


class Paths:
    def __init__(self,f):
        self.f = f
        self.count = Counter()
        self.cells = defaultdict(list)
        self.errors = []
        cx,cy = f.center
        for key,faces in f.groups.items():
            for mat,points in faces:
                xs,ys,zs = zip(*points)
                lo,hi = min(zs),max(zs)
                if lo>f.floors[3]+HEIGHT or hi<-.02:
                    continue
                a,b,c,d = min(xs)-cx,max(xs)-cx,min(ys)-cy,max(ys)-cy
                item = a,b,c,d,lo,hi,key,mat,points
                for cell in _cells(a,b,c,d):
                    self.cells[cell].append(item)

    def _query(self,a,b,c,d,z):
        seen = set()
        for cell in _cells(a,b,c,d):
            for item in self.cells[cell]:
                l,r,s,n,lo,hi = item[:6]
                if (l>b or r<a or s>d or n<c or lo>z+HEIGHT or hi<z-.012
                        or id(item) in seen):
                    continue
                seen.add(id(item))
                yield item

    def walk(self,name,z,*path):
        for p,q in zip(path,path[1:]):
            self.count[name] += 1
            try:
                self._segment(z,p,q)
            except ValueError as err:
                self.errors.append(f'{name} {p} → {q} 标高 {z:.3f}，{err}')

    def _segment(self,z,p,q):
        x,y = p
        u,v = q
        assert (x==u) != (y==v), (p,q)
        a,b = (x-RADIUS,x+RADIUS) if x==u else sorted((x,u))
        c,d = (y-RADIUS,y+RADIUS) if y==v else sorted((y,v))
        # 端点处相邻踏步的立面恰在边界上。
        a,b,c,d = a+EPS,b-EPS,c+EPS,d-EPS
        cx,cy = self.f.center
        support = []
        for l,r,s,n,lo,hi,key,mat,points in self._query(a,b,c,d,z):
            if (lo==hi and abs(z-lo)<.012 and len(points)==4 and r>l and n>s):
                p0,p1,p2,_ = points
                cross = ((p1[0]-p0[0])*(p2[1]-p0[1]) -
                         (p1[1]-p0[1])*(p2[0]-p0[0]))
                if cross>0 and abs(cross-(r-l)*(n-s))<1e-7:
                    support.append((l,r,s,n))
            if hi<=z+.012:
                continue
            for axis,bound,sign in ((0,a+cx,1),(0,b+cx,-1),(1,c+cy,1),(1,d+cy,-1)):
                points = _clip(points,axis,bound,sign)
                if not points:
                    break
            if points and max(t[2] for t in points)>z+.012 and min(t[2] for t in points)<z+HEIGHT:
                hit = min(points,key=lambda t:t[2])
                raise ValueError(f'净空与 {key}/{mat} 相交，世界坐标 {tuple(round(t,3) for t in hit)}')
        hole = _covered(a,b,c,d,support)
        if hole:
            raise ValueError(f'缺少踏面，世界坐标 ({cx+hole[0]:.3f}, {cy+hole[1]:.3f})')

    def flight(self,name,p,q,z0,z1,steps):
        # 比较每一级的设计标高与实际踏面，不以斜板替代缺失的踏步。
        assert abs(z1-z0)/steps<.17
        def at(j):
            return tuple(a+(b-a)*j/steps for a,b in zip(p,q))
        for i in range(steps):
            self.walk(name,z0+(z1-z0)*(i+int(z1>z0))/steps,at(i),at(i+1))


def galleries(paths):
    f = paths.f
    for i,z in enumerate(f.floors[:4],1):
        paths.walk('环廊',z,(-21.85,-18.1),(21.85,-18.1),(21.85,17.6),
                   (-21.85,17.6),(-21.85,-18.1))
        if i>1:
            x = f.sign*(f.w-1.64)
            paths.walk('退廊',z,(f.sign*21.85,17.6),(x,17.6),(x,7.24))
        # 两侧门扇均开启，沿门洞中心验证所有教室的入口。
        spans = [(-20.25,-12.125),(-12.125,-4),(-4,4),(4,12.125),(12.125,20.25)] if i==1 else [
                 (10.125*j,10.125*(j+1)) for j in range(-2,2)]
        for a,b in spans:
            for x in (a+1.375,b-1.375):
                paths.walk('教室门洞',z,(x,-18.1),(x,-20.45))
                paths.walk('教室门洞',z,(x,17.6),(x,19.95))
        for side in (-1,1):
            if side==f.sign:
                edges = (-16.5,-5.175,6.15,16.) if i>1 else (-16.5,-5.175,6.15)
            elif i==1:
                # 首层临中轴的两间房已打通，跨过原门窗及隔墙所在位置。
                paths.walk('开敞梯厅',z,(side*21.85,1.),(side*27,1.),
                           (side*27,10.),(side*21.85,10.))
                continue
            else:
                edges = (-16.50,-5.77,4.90,12.0 if i==2 else 16.)
            for a,b in zip(edges,edges[1:]):
                for y in (a+1.375,b-1.375):
                    paths.walk('教室门洞',z,(side*21.85,y),(side*24.20,y))
    # 实景教室的前后门、讲台前、后排和三条通道。
    z = f.floors[1]
    for x,t in ((1.375,1.80),(8.75,8.75)):
        paths.walk('教室样间',z,(x,-18.1),(x,-20.64))
        if x!=t:
            paths.walk('教室样间',z,(x,-20.64),(t,-20.64))
        paths.walk('教室样间',z,(t,-20.64),(t,-29.8))
    for y in (-22.96,-25.49,-28.02):
        paths.walk('教室样间',z,(1.80,y),(8.75,y))


def first_classrooms(paths):
    """新教室的内廊门能进入。南北正中整跨外墙从地面连续封到视线以上。"""
    f = paths.f
    z = f.floors[0]
    for s,label,door in ((1,'北',19.20),(-1,'南',19.70)):
        # 深入前后门，沿黑板、末排及窗下各走一段，验证教室净空。
        y = s*(door+.75)
        paths.walk('首层中间教室',z,(-2.625,y),(-3.,y),(-3.,s*30.45),
                   (3.35,s*30.45),(3.35,y),(2.625,y))
        # 在 XZ 平面检查外窗整跨及两扇内廊门之间的实物覆盖，不让桌椅掩盖穿堂回归。
        for name,depth,width in (('外墙',31.15,4.),('内廊窗墙',door,2.05)):
            wall = []
            for a,b,c,d,lo,hi,key,mat,points in paths._query(-width,width,s*depth-.25,s*depth+.25,z):
                if (key.startswith('F1_') and mat in ('Panel','Steel','Glass','Base','Frame','White','Stone','Clear')
                        and c==d and len(points)==4 and a<b and lo<hi):
                    wall.append((a,b,lo,hi))
            hole = _covered(-width,width,z,z+HEIGHT,wall)
            if hole:
                paths.errors.append(f'{label}翼首层教室{name}有缺口，局部 X、标高 {hole}')
        room = paths._query(-4,4,*sorted((s*door,s*30.95)),z)
        if not any(mat=='Board' and a==b and abs(a)>3.5 and d-c>3. and hi-lo>1.
                   for a,b,c,d,lo,hi,key,mat,ps in room):
            paths.errors.append(f'{label}翼中间教室缺少朝东或朝西的黑板')
        outside = paths._query(-4,4,*sorted((s*31.16,s*35.05)),0)
        if any(k.startswith('F0_') and mat=='Tread' for *bounds,k,mat,points in outside):
            paths.errors.append(f'{label}翼正中仍有室外台阶')


def sliding_windows(paths):
    """在每个教室的局部 XZ 平面核对闭合窗墙，沿世界 X 检查活动扇的整段行程。"""
    z = paths.f.floors[0]
    for wing,side,depth in (('南',-1,19.70),('北',1,19.20)):
        y = side*depth
        groups = {f'F1_{wing}翼推拉窗左扇':-1, f'F1_{wing}翼推拉窗右扇':1}
        for x in (-16.1875,-8.0625,0.,8.0625,16.1875):
            name = f'{wing}翼 X={x} 推拉窗'
            faces = []
            for a,b,c,d,lo,hi,key,mat,_ in paths._query(x-1.90,x+1.90,y-.21,y+.21,z+1.06):
                if c==d and a<b and lo<hi and key.startswith('F1_'):
                    faces.append((a-x,b-x,lo-z,hi-z,side*(c-y),groups.get(key,0),mat))
            hole = _covered(-1.90,1.90,1.06,2.83,[p[:4] for p in faces])
            if hole:
                paths.errors.append(f'{name} 关窗后仍有缺口 {hole}')
            # 上下轨与扇框接触，检查轨间净空。把手也要能随窗扇通过固定侧扇。
            body = [p for p in faces if p[2]<2.27 and p[3]>1.13]
            for sign,label in ((-1,'左'),(1,'右')):
                leaf = [p for p in body if p[5]==sign]
                if not any(p[6]=='Clear' and p[1]-p[0]>.8 for p in leaf):
                    paths.errors.append(f'{name} 缺少{label}侧活动玻璃')
                    continue
                # 左右扇都以窗心为零点，正向指向各自的侧框。
                start = min(sign*u for p in leaf for u in p[:2])
                reach = max(sign*u for p in leaf for u in p[:2])+SLIDE
                front,back = min(p[4] for p in leaf),max(p[4] for p in leaf)
                if reach>1.85+EPS or start<-EPS:
                    paths.errors.append(f'{name} {label}扇越过边框或压住另一扇')
                    continue
                if start+SLIDE<.898-EPS:
                    paths.errors.append(f'{name} {label}扇未能滑至固定侧扇')
                if not any(k==0 and mat=='Clear' and v>back and a<sign*1.4<b
                           for a,b,_,_,v,k,mat in body):
                    paths.errors.append(f'{name} {label}侧后轨缺少固定玻璃')
                for a,b,_,_,v,k,mat in body:
                    near,far = sorted((a*sign,b*sign))
                    if k or far<=0 or near>=reach:
                        continue
                    # 两侧固定扇各压合 2 mm，打开后净空 1.796 m。
                    if near<.898-EPS or front<=v<=back:
                        paths.errors.append(f'{name} {label}扇打开时有 {mat} 遮挡或干涉')
                        break


def outer_blinds(paths):
    """按每片钢百叶的朝上面统计，比较首层、二层实际窗间位置与叶片间距。"""
    f = paths.f
    cx,cy = f.center
    for wing,side,n in (('南',-1,13),('北',1,16)):
        rows = [defaultdict(list),defaultdict(list)]
        glass = []
        for level,bays in enumerate(rows,1):
            for mat,points in f.groups.get(f'F{level}_{wing}面 · 窗墙与遮阳片',[]):
                if mat not in ('Steel','Glass'):
                    continue
                xs,ys,zs = zip(*points)
                a,b = round(min(xs)-cx,5),round(max(xs)-cx,5)
                if level==1 and mat=='Glass' and min(ys)==max(ys) and side*(ys[0]-cy)<31.15:
                    glass.append((a,b,min(zs)-f.floors[0],max(zs)-f.floors[0]))
                if mat!='Steel' or b-a<1 or min(side*(y-cy) for y in ys)<31.4:
                    continue
                p,q,r = points[:3]
                if (q[0]-p[0])*(r[1]-p[1]) <= (r[0]-p[0])*(q[1]-p[1]):
                    continue
                inner,*_,outer = sorted(points,key=lambda pt:side*pt[1])
                if level==1 and inner[2]<=outer[2]:
                    paths.errors.append(f'{wing}面 {a} 至 {b} 百叶未向外下倾')
                bays[a,b].append(min(zs)-f.floors[level-1])
        if len(rows[0])!=n or rows[0].keys()!=rows[1].keys():
            paths.errors.append(f'{wing}面首层和二层百叶应上下对齐，共 {n} 格')
        for (a,b),heights in rows[0].items():
            for line in (heights,rows[1].get((a,b),[])):
                zs = sorted(line)
                if len(zs)!=8 or any(abs(q-p-.137)>EPS for p,q in zip(zs,zs[1:])):
                    paths.errors.append(f'{wing}面 {a} 至 {b} 百叶数量或间距异常')
                    break
            if _covered(a,b,.78,2.83,glass):
                paths.errors.append(f'{wing}面 {a} 至 {b} 百叶内侧缺少固定玻璃')


def transverse_stair(paths):
    f = paths.f
    sx = -f.sign
    lo,hi = f.floors[:2]
    half = (lo+hi)/2
    count = ceil((hi-lo)/.33)
    a,b = (Y0+W*x/5.10 for x in (1.21,3.89))
    edge = sx*X0
    turn = edge+sx*(f.w-.39-X0)*4.68/6.82
    mid = (turn+sx*(f.w-.39))/2
    # 入口经原房间直达梯口，南排向外上行，转身后从北排上二层内廊。
    paths.walk('玻璃门至梯口',lo,(sx*f.w,0),(sx*21.85,0),(sx*21.85,a),(edge,a))
    paths.flight('横向折返梯',(edge,a),(turn,a),lo,half,count)
    paths.walk('横梯平台',half,(turn,a),(mid,a),(mid,b),(turn,b))
    paths.flight('横向折返梯',(turn,b),(edge,b),half,hi,count)
    paths.walk('横梯出口',hi,(edge,b),(sx*21.85,b),(sx*21.85,17.6))
    # 首层原角梯位置已空出，二层的旧洞口已补板，往上仍可进原角梯。
    paths.walk('原角梯位置',lo,(sx*25.31,17.6),(sx*25.31,29.48),(sx*27.99,29.48))
    paths.walk('原梯洞补板',hi,(sx*27.99,23.94),(sx*27.99,27.45))


def stairs(paths):
    transverse_stair(paths)
    for sx in (-1,1):
        for sy in (-1,1):
            a,b = sx*25.31,sx*27.99
            corridor = 17.6 if sy>0 else -18.1
            edge,turn,mid = sy*23.94,sy*28.62,sy*29.48
            for lo,hi in zip(paths.f.floors[:3],paths.f.floors[1:4]):
                if sx==-paths.f.sign and sy==1 and lo==paths.f.floors[0]:
                    continue
                half = (lo+hi)/2
                count = ceil((hi-lo)/.33)
                for x,height in ((a,lo),(b,hi)):
                    paths.walk('梯厅',height,(sx*21.85,corridor),(x,corridor),(x,edge))
                    paths.flight('折返梯', (x,edge),(x,turn),height,half,count)
                paths.walk('折返平台',half,(a,turn),(a,mid),(b,mid),(b,turn))


def bridges(paths):
    f = paths.f
    side = -f.sign
    x = side*f.w
    for y,end,z in zip(f.links,(36.15,36.90),(7.50,6.85)):
        n = ceil((z-5.05)/.165)
        limit = side*(abs(f.center[0])-end)
        start = (x+limit-side*n*.38)/2
        finish = start+side*n*.38
        cy = 17.6 if y>0 else -18.1
        if not f.boya and y>0:
            # 诚意北桥前半段从横梯洞口北侧通过，出墙后再转至桥中。
            paths.walk('桥头',5.05,(21.85,cy),(21.85,16.65),(x+.75,16.65),(x+.75,y),(start,y))
        else:
            paths.walk('桥头',5.05,(side*21.85,cy),(side*22.64,cy),(side*22.64,y),(start,y))
        paths.flight('二层连廊',(start,y),(finish,y),5.05,z,n)
        paths.walk('桥头',z,(finish,y),(limit,y))


def outside(paths):
    f = paths.f
    h,side,w = f.floors[0],-f.sign,f.w
    n = 8 if f.boya else 2
    paths.walk('侧翼入口',h,(1.45,10),(-side*w,10))
    paths.flight('匾侧外阶',(-side*w,10),(-side*(w+(3.70 if f.boya else 1.20)),10),h,0,n)
    paths.walk('架空通道',h,(1.45,-8),(side*w,-8))
    paths.walk('玻璃门',h,(side*w,0),(side*(w-2.6),0),(side*(w-2.6),-2.725),
               (side*21.85,-2.725))
    if f.boya:
        paths.walk('西侧宽阶',h,(-w,-8),(-w-2.36,-8))
        paths.flight('西侧宽阶',(-w-2.36,-8),(-w-6.04,-8),h,0,8)
        paths.walk('西侧宽阶',.024,(-w-6.04,-8),(-w-9.45,-8))
        paths.walk('D16折道',h,(-21.85,-18.1),(-27,-18.1),(-27,-20.5),
                   (-w-3.96,-20.5),(-w-3.96,-19))
        paths.flight('D16折道',(-w-3.96,-19),(-w-3.96,-15.48),h,0,8)
        paths.walk('D16折道',.026,(-w-3.96,-15.48),(-w-3.96,-14),(-w-22.2,-14))
    else:
        paths.flight('东侧外阶',(w,-8),(w+1.2,-8),h,0,2)
        paths.walk('东侧步道',.034,(w+1.2,-8),(w+16.2,-8))
        for j in range(5):
            y = -35.5+8*j+.68
            paths.flight('低看台',(-w-6.15,y),(-w-1.39,y),0,2.1,14)
            paths.walk('低看台',2.1,(-w-1.39,y),(-w-.64,y))


def check(boya):
    f = academies.assemble(boya)
    paths = Paths(f)
    for test in (galleries,first_classrooms,sliding_windows,outer_blinds,stairs,bridges,outside):
        test(paths)
    print(f.title, '共',sum(paths.count.values()),'段', dict(paths.count))
    for error in paths.errors:
        print('  ',error)
    return len(paths.errors)


if __name__=='__main__':
    errors = sum(check(boya) for boya in (True,False))
    if errors:
        raise SystemExit(f'有 {errors} 项未通过')
    print(f'全部通过。检查通行带宽 {2*RADIUS:.2f} 米，净高 {HEIGHT:.2f} 米。'
          f'首层内窗单扇行程 {SLIDE:.2f} 米，南北外百叶与二层对齐。')
