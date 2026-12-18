"""从两书院单体切出首层，更改本文件不会覆盖模型。Python 3 + Shapely 2。"""
from pathlib import Path
from math import atan2,cos,sin,pi,hypot
from html import escape
from collections import defaultdict
from unittest.mock import patch
from shapely import MultiPoint,union_all,box
import floorstudy
from structure import Space

HERE=Path(__file__).resolve().parent
DEST=HERE.parents[1]/'Preview'/'Academies'/'FirstFloor'
INK='#233039'
GRAY='#647780'
TEAL='#21685f'
MUTED='#71878b'
LIGHT='#adbdc1'
WINDOW='#52839a'
PAPER='#ffffff'
WIDTH,HEIGHT=1120,928

def extract(boya):
    # 记录生成器中的完整棱柱，在世界坐标下求剖切交点。跳过分缝等单面装饰。
    old=Space.prism
    blocks=[]
    def record(m,mat,lo,hi):
        old(m,mat,lo,hi)
        if m.prefix[:2] in ('F0','F1','F2'):
            blocks.append((m.active[-len(lo)-2][1],mat,[m.at(*p) for p in lo],[m.at(*p) for p in hi]))
    with patch.object(Space,'prism',record):
        f=floorstudy.assemble(boya)
    names={id(ps):k for k,fs in f.groups.items() for mat,ps in fs}
    def convert(ps):
        return tuple((round(x-f.center[0],5),round(y-f.center[1],5),round(z,5)) for x,y,z in ps)
    return f,[(names[id(g)],mat,convert(a),convert(b)) for g,mat,a,b in blocks if id(g) in names]


def section(a,b,height,axis=2):
    points=[]
    for j in range(len(a)):
        for p,q in ((a[j-1],a[j]),(b[j-1],b[j]),(a[j],b[j])):
            if (p[axis]<=height<q[axis] or q[axis]<=height<p[axis]):
                t=(height-p[axis])/(q[axis]-p[axis])
                points.append((p[0]+t*(q[0]-p[0]),p[3-axis]+t*(q[3-axis]-p[3-axis])))
    if len(points)>2:
        g=MultiPoint(points).convex_hull
        if g.area>1e-6:
            return g


def fmt(v):
    return f'{v:.3f}'.rstrip('0').rstrip('.')


class Sheet:
    def __init__(self,f,title):
        self.f=f
        self.cx=560+f.sign*80
        self.cy=470
        self.scale=10
        self.groups={}
        self.data={}
        self.g('Paper','图纸')
        self.add('<rect width="1120" height="928" fill="white"/>')
        self.title=title

    def g(self,key,label):
        self.out=self.groups.setdefault((key,label),[])
        self.layer=key

    def add(self,s):
        self.out.append(s)

    def pos(self,p):
        return (self.cx+self.scale*p[0],self.cy-self.scale*p[1])

    def path(self,pts,color=GRAY,w=1,fill='none',closed=False,dash='',paper=False):
        pts=list(pts)
        xy=pts if paper else [self.pos(p) for p in pts]
        d='M'+' '.join(fmt(x)+','+fmt(y) for x,y in xy)+('Z' if closed else '')
        pattern=f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}"{pattern}/>')
        if not paper and self.layer not in ('Text','Title','Dimensions'):
            self.data.setdefault(self.layer,[]).append(pts+([pts[0]] if closed else []))

    def rect(self,x,y,x2,y2,*args,**kwargs):
        self.path([(x,y),(x2,y),(x2,y2),(x,y2)],*args,closed=True,**kwargs)

    def text(self,x,y,s,size=12,c=GRAY,anchor='middle',bold=400,rot=0,paper=False):
        if not paper:
            x,y=self.pos((x,y))
        self.add(f'<text transform="translate({fmt(x)} {fmt(y)}) rotate({rot})" y="{fmt(.343*size)}" text-anchor="{anchor}" fill="{c}" font-size="{size}" font-weight="{bold}">{escape(str(s))}</text>')

    def arrow(self,a,b,color=TEAL):
        self.path([a,b],color,1.05)
        x,y=b
        t=atan2(y-a[1],x-a[0])
        self.path([(x-.61*cos(t+k),y-.61*sin(t+k)) for k in (-.4,.4)]+[(x,y)],color,.6,color,True)

    def dim(self,a,b,caption):
        vertical=a[0]==b[0]
        self.path([a,b],MUTED,.75,paper=True)
        for u,v in (a,b):
            self.path([(u-3.3,v+3.3),(u+3.3,v-3.3)],GRAY,1.25,paper=True)
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        dw,dh=(10,33) if vertical else (33,10)
        self.rect(x-dw,y-dh,x+dw,y+dh,'none',0,PAPER,paper=True)
        self.text(x,y,caption,13,GRAY,bold=500,rot=-90 if vertical else 0,paper=True)

    def save(self,stem):
        body=[]
        for (key,label),content in self.groups.items():
            body.append(f'<g id="{key}" inkscape:groupmode="layer" inkscape:label="{label}">')
            body.extend(content)
            body.append('</g>')
        markup='\n'.join(body)
        svg=f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1120" height="928" viewBox="0 0 1120 928" stroke-linecap="round" stroke-linejoin="round" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">
<title>{self.f.title} · {self.title}</title>
{markup}
</svg>"""
        (DEST/(stem+'.svg')).write_text(svg,encoding='utf8')

    def dxf(self):
        # ASCII DXF R12。用毫米保存相对建筑中心的二维线段，按类型分图层。
        rows=[]
        def emit(*items):
            rows.extend(map(str,items))
        emit(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$MEASUREMENT',70,1,0,'ENDSEC',
             0,'SECTION',2,'TABLES',0,'TABLE',2,'LTYPE',70,1,0,'LTYPE',2,'CONTINUOUS',
             70,0,3,'Solid line',72,65,73,0,40,0,0,'ENDTAB',0,'TABLE',2,'LAYER',70,len(self.data)+1)
        for name in ['0',*self.data]:
            color={'Windows':4,'Ground':8,'Planting':3,'DoorSwing':8,'Stairs':9,
                   'Sliding':4,'Louvers':8}.get(name,7)
            emit(0,'LAYER',2,name,70,0,62,color,6,'CONTINUOUS')
        emit(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
        seen=set()
        for layer,lines in self.data.items():
            for line in lines:
                for a,b in zip(line,line[1:]):
                    p,q=[tuple(round(1000*x,2) for x in point) for point in (a,b)]
                    tag=layer,tuple(sorted((p,q)))
                    if p==q or tag in seen: continue
                    seen.add(tag)
                    emit(0,'LINE',8,layer,10,p[0],20,p[1],30,0,11,q[0],21,q[1],31,0)
        emit(0,'ENDSEC',0,'EOF')
        (DEST/(self.f.key+'.dxf')).write_text('\n'.join(rows)+'\n',encoding='ascii')


def title(s,vertical=False):
    f=s.f
    s.g('Title','图签与比例尺')
    s.text(36,44,f.title,28,INK,'start',700,paper=True)
    s.path([(171,31),(171,57)],LIGHT,1.4,paper=True)
    s.text(193,45,s.title,21,TEAL,'start',600,paper=True)
    s.text(1083,43,'玉林市育辉高级中学     /     '+('BY' if f.boya else 'CY')+(' – 02' if vertical else ' – 01'),14,GRAY,'end',500,paper=True)
    s.path([(36,75),(1084,75)],INK,1.2,paper=True)
    s.path([(36,870),(1084,870)],LIGHT,.9,paper=True)
    if not vertical:
        s.text(1046,108,'北',14,INK,bold=600,paper=True)
        s.path([(1046,123),(1038,154),(1046,149),(1054,154)],INK,1,INK,True,paper=True)
        s.path([(1046,128),(1046,147),(1052,151)],PAPER,.55,PAPER,True,paper=True)
        s.text(36,897,'首层地面上方 1.30 m 水平剖切     /     首层标高 +%.2f m     /     尺寸据模型估算'%f.floors[0],13,GRAY,'start',paper=True)
        for j,label in enumerate(['墙柱','玻璃','开启门扇','推拉窗','百叶']):
            u=480+j*91
            if j==3:
                s.path([(u,897),(u+23,897)],WINDOW,1,paper=True)
                for t,d in ((u,1),(u+23,-1)):
                    s.path([(t+4*d,895),(t,897),(t+4*d,899)],WINDOW,1,paper=True)
            elif j==4:
                s.rect(u,895,u+23,899,GRAY,.7,'#dae0e2',paper=True)
            else:
                s.path([(u,897),(u+23,897)],[INK,WINDOW,TEAL][j],[4,1.7,2.35][j],paper=True)
            s.text(u+31,897,label,12,GRAY,'start',paper=True)
        for j in range(4):
            s.rect(958+25*j,893,983+25*j,899,INK,.9,INK if j%2==0 else PAPER,paper=True)
        for u,val in ((958,'0'),(1008,'5'),(1058,'10 m')):
            s.text(u,912,val,11,INK,paper=True)


def draw_stairs(s,stairs):
    s.g('Stairs','楼梯及室外踏步')
    for name,rects in stairs.items():
        inside='折返梯' in name
        horizontal='横向' in name
        for poly in rects:
            x0,y0,x1,y1=poly.bounds
            dash='2 2' if inside and (y0>14.15 if horizontal else abs((x0+x1)/2)>26.7) else ''
            s.rect(x0,y0,x1,y1,'#96a7ad' if not dash else '#b2bdc1',.72,'none',dash=dash)
        if inside:
            a,b,c,d=union_all(rects).bounds
            s.rect(a,b,c,d,GRAY,1.08)
            if horizontal:
                k=-s.f.sign
                v=12.18+.88
                t=16-.88
                s.arrow((k*24.0,v),(k*29.15,v))
                s.path([(k*29.15,v),(k*30.25,v),(k*30.25,t),(k*29.15,t)],TEAL,1.05)
                s.arrow((k*29.15,t),(k*24.0,t))
                s.text(k*30.75,17.1,'上',10,TEAL)
                continue
            sx,sy=(1 if a>0 else -1),(1 if b>0 else -1)
            s.arrow((sx*25.31,sy*24.48),(sx*25.31,sy*28.19))
            s.text(sx*26.65,sy*29.65,'上',10,TEAL)
    sg=s.f.sign
    s.arrow((sg*(s.f.w+(3.5 if s.f.boya else 2.2)),12.7),(sg*(s.f.w-.3),12.7))
    if s.f.boya:
        s.arrow((-38.96,-8),(-34.53,-8))
        s.arrow((-36.33,-15.22),(-36.33,-19.24))
    else:
        s.arrow((34.77,-8),(31.92,-8))


def ground_plan(f,blocks):
    s=Sheet(f,'一层平面剖切图')
    cut=f.floors[0]+1.30
    geo=defaultdict(list)
    steps=defaultdict(list)
    blinds=set()
    for name,mat,a,b in blocks:
        if name.startswith('F2_') and '露天连廊' not in name:
            continue
        site=name.startswith('F0')
        if site or '折返梯' in name or name.startswith('F1_中庭'):
            poly=MultiPoint([p[:2] for p in a+b]).convex_hull
            if mat=='Tread' or ('低看台' in name and mat=='Panel'):
                steps[name].append(poly)
            elif site and mat in ('Warm','Walk','Base','Panel') and poly.area<500:
                geo['ground'].append(poly)
            elif mat=='GdnBasalt' and poly.area>4:
                geo['beds'].append(poly)
            elif mat in ('GdnSeat','GdnSeatEnd'):
                geo['seats'].append(poly)
            continue
        if '面 · 窗墙与遮阳片' in name and mat=='Steel':
            # 百叶在 1.30 m 剖切线以下，取每格水平投影，不重复绘制八次。
            shape=MultiPoint([p[:2] for p in a+b]).convex_hull
            if len({p[2] for p in a})>1:
                blinds.add(shape.bounds)
                continue
        if mat in ('Lamp','Red','Joint','Brass','Chrome','Rail','Edge'): continue
        g=section(a,b,cut)
        if g is None: continue
        if mat=='Board':
            if '中间教室' in name:
                geo['boards'].append(g)
        elif mat in ('Glass','Clear'):
            geo['windows'].append(g)
            if '翼推拉窗' in name:
                geo['sliding'].append((g.centroid.x,g.centroid.y,-1 if '左扇' in name else 1))
        elif mat=='Oak':
            geo['frames' if '面 · 窗墙与遮阳片' in name else 'doors'].append(g)
        elif mat in ('White','Timber','Stone','Panel','Steel','Base','Frame'):
            geo['frames' if mat=='Frame' else 'wall'].append(g)
    s.g('Ground','外廊与平台轮廓')
    s.rect(-f.w,-31.15,f.w,31.15,LIGHT,.9)
    s.rect(-20.25,-16.5,20.25,16,'#b6c9c5',.9,'#f9fbfa')
    for p in geo['ground']:
        s.rect(*p.bounds,'#97a8af',.85)
    s.g('Planting','树池与长凳')
    for p in geo['beds']:
        s.rect(*p.bounds,'#94ada6',1,'#ecf3ee')
        x,y=p.centroid.coords[0]
        s.path([(x+.73*cos(j*pi/10),y+.73*sin(j*pi/10)) for j in range(20)],'#a6bcb4',.9,closed=True)
        s.path([(x-.43,y),(x+.43,y)],'#a6bcb4',.85)
        s.path([(x,y-.43),(x,y+.43)],'#a6bcb4',.85)
    for p in geo['seats']:
        s.rect(*p.bounds,'#b2bdb9',.6)
    assert sum('折返梯' in name for name in steps)==4
    draw_stairs(s,steps)
    s.g('Windows','玻璃与窗框')
    for p in geo['windows']:
        a,b,c,d=p.bounds
        if c-a>d-b:
            s.rect(a,b-.061,c,d+.061,WINDOW,.84,'#e9f2f6')
        else:
            s.rect(a-.061,b,c+.061,d,WINDOW,.84,'#e9f2f6')
    for p in geo['frames']:
        s.rect(*p.bounds,GRAY,.65,GRAY)
    assert len(blinds)==29 and len(geo['sliding'])==20
    s.g('Louvers','外窗百叶投影')
    for bounds in sorted(blinds):
        s.rect(*bounds,GRAY,.55,'#dae0e2')
    s.g('Sliding','内廊窗扇推拉方向')
    for x,y,direction in geo['sliding']:
        v=y+(.52 if y>0 else -.52)
        p=x+.74*direction
        s.path([(x-.27*direction,v),(p,v)],WINDOW,.9)
        s.path([(p-.32*direction,v-.17),(p,v),(p-.32*direction,v+.17)],WINDOW,.9)
    s.g('Walls','剖切墙柱')
    for p in sorted(geo['wall'],key=lambda g:-g.area):
        s.path(list(p.exterior.coords)[:-1],INK,.92,INK,True)
    s.g('Doors','木门扇')
    for p in geo['doors']:
        s.rect(*p.bounds,TEAL,1.05,TEAL)
    s.g('Chalkboards','教室黑板')
    for p in geo['boards']:
        x0,y0,x1,y1=p.bounds
        s.rect(x0+.09,y0,x1+.21,y1,TEAL,.75,TEAL)
    # 依据门扇旁的门框确定铰链位置及开弧方向。
    s.g('DoorSwing','开启方向')
    for p in geo['doors']:
        x,y=p.centroid.coords[0]
        vert=(p.bounds[2]-p.bounds[0])<.2
        group=[g.centroid.coords[0] for g in geo['wall'] if .019<g.area<.028]
        a,b=min(group,key=lambda u:hypot(u[0]-x,u[1]-y))
        if vert:
            hinge=(x,b)
            dx=1 if x>a else -1
            dy=1 if y>b else -1
        else:
            hinge=(a,y)
            dx=1 if x>a else -1
            dy=1 if y>b else -1
        pts=[(hinge[0]+dx*1.05*cos(j*pi/32),hinge[1]+dy*1.05*sin(j*pi/32)) for j in range(17)]
        s.path(pts,'#82a6a0',.68,dash='2 1.7')
    s.g('Dimensions','模型尺寸')
    l,t=s.pos((-f.w,31.15))
    r,b=s.pos((f.w,-31.15))
    u=r+52 if f.boya else l-54
    for x in (l,r):
        s.path([(x,99),(x,t-8)],LIGHT,.72,paper=True)
    for y in (t,b):
        s.path([(u+6*f.sign,y),(u-32*f.sign,y)],LIGHT,.72,paper=True)
    s.dim((l,106),(r,106),f'{f.w*2:.2f} m')
    s.dim((u,t),(u,b),'62.30 m')
    s.g('Text','名称与方位')
    s.text(0,10.8,'中　庭',16,'#668780',bold=500)
    s.text(0,8.67,'40.50 × 32.50 m',12,MUTED)
    for sy in (-1,1):
        s.text(0,sy*25.24,'教室',11,TEAL)
    s.text(-f.sign*27.4,-8,'架空通道',11,MUTED)
    s.text(f.sign*27.5,10,'入口',11,MUTED)
    if f.boya:
        s.text(-46.4,-7.94,'西侧宽阶',13,GRAY)
        s.text(-46.4,-9.89,'8 级',12,MUTED)
        s.text(-47,-14,'←  往弘毅楼',12,TEAL)
        s.text(-43.8,-.01,'玻璃门',12,GRAY)
        s.path([(-41.22,0),(-33.12,0)],LIGHT,.8,dash='3 3')
    else:
        s.text(-40,-15.1,'操场低看台',12,GRAY,rot=-90)
        s.text(42.32,-8,'往弘毅楼  →',12,TEAL)
    title(s)
    s.save(f.key)
    s.dxf()


def elevation(f,blocks):
    """A–A 从南向北看，在建筑中心以南 8 m 处剖切，第二个窗口放大临弘毅楼一侧。"""
    s=Sheet(f,'一层竖剖图  ·  A–A')
    h=f.floors[0]
    layers=defaultdict(list)
    for key,mat,a,b in blocks:
        if mat in ('Joint','Chrome','Board','Lamp','Red','Edge','Rail','Brass'):
            continue
        if key.startswith('F2') and '楼板及梯井' not in key: continue
        p=section(a,b,-8,1)
        if p is None or p.bounds[1]>5.05: continue
        glass=mat in ('Glass','Clear')
        slab=key.startswith('F0') or '楼板' in key or '石材铺地' in key
        layers['Glass' if glass else 'Slabs' if slab else 'Walls'].append(p)
    title(s,True)
    s.text(37,106,'01    东西向通剖',16,INK,'start',600,paper=True)
    s.text(1083,106,'楼心以南 8 m 处向北看，左西右东',13,GRAY,'end',paper=True)
    # 色块标明切到的楼板和墙体。室内只保留背后门洞和柱列的细线示意。
    for inset in (False,True):
        if not inset:
            s.scale=12.1
            s.cx,s.cy=560,309
            l,r=-42,42
        else:
            label='博雅西侧宽阶与穿堂' if f.boya else '诚意东侧外阶与穿堂'
            s.text(37,417,'02    '+label,16,INK,'start',600,paper=True)
            s.text(1083,417,'局部放大    /    取自同一剖切线',13,GRAY,'end',paper=True)
            s.path([(36,383),(1084,383)],LIGHT,.8,paper=True)
            s.scale=45
            s.cy=769
            l,r=(-41.5,-19.5) if f.boya else (19.5,41.5)
            s.cx=560-(l+r)/2*s.scale
        def outline(p,stroke,w,fill):
            if p.is_empty: return
            if p.geom_type=='Polygon':
                s.path(list(p.exterior.coords)[:-1],stroke,w,fill,True)
            elif hasattr(p,'geoms'):
                for child in p.geoms: outline(child,stroke,w,fill)
        crop=box(l,-.4,r,5.05)
        suffix='Detail' if inset else 'Section'
        s.g(suffix+'Background','投影轮廓' if not inset else '局部投影轮廓')
        s.rect(l,-.34,r,0,'none',0,'#e8ecec')
        s.path([(l,0),(r,0)],GRAY,1.15)
        for g,mat,a,b in blocks:
            if not g.startswith('F1') or mat not in ('Base','Steel','Stone','Panel'): continue
            xs,ys,zs=zip(*(a+b))
            if not -7.99<min(ys)<16.6 or max(zs)-min(zs)<3 or max(xs)-min(xs)>.94: continue
            p=box(min(xs),min(zs),max(xs),max(zs)).intersection(crop)
            outline(p,'#abbabd',.7,'#f4f6f6')
        for layer,stroke,fill in (('Slabs',INK,'#3f5158'),('Walls',INK,INK),('Glass',WINDOW,'#b8d8e4')):
            s.g(suffix+layer,suffix+' · '+layer)
            outline(union_all(layers[layer]).intersection(crop),stroke,1.1,fill)
        s.g(suffix+'Labels','尺寸和标高')
        def span(a,b,y,val):
            s.dim(s.pos((a,y)),s.pos((b,y)),val)
        def tick(x,z,text,side=1):
            u,v=s.pos((x,z))
            s.path([(u,v),(u-4,v-7),(u+4,v-7)],TEAL,.8,TEAL,True,paper=True)
            s.path([(u-7*side,v-7),(u+76*side,v-7)],TEAL,.85,paper=True)
            s.text(u+5*side,v-18,text,13,TEAL,'start' if side>0 else 'end',600,paper=True)
        if not inset:
            for x,label in ((0,'中 庭'),(-f.sign*27.84,'架空通道'),(f.sign*27.84,'房间')):
                s.text(x,(h+4.77)*.5,label,12,GRAY)
            for a,b,label in ((-f.w,-20.25,f'{f.w-20.25:.2f} m'),(-20.25,20.25,'40.50 m'),(20.25,f.w,f'{f.w-20.25:.2f} m')):
                span(a,b,-2.9,label)
                for u in (a,b):
                    s.path([(u,-.6),(u,-3.3)],LIGHT,.7)
            s.text(-41,9.25,'西',14,TEAL,bold=600)
            s.text(41,9.25,'东',14,TEAL,bold=600)
            s.text(-f.sign*26.35,7.4,'二层楼面   +5.05 m',12,GRAY)
            s.text(f.sign*26.35,7.4,'二层楼面   +5.05 m',12,GRAY)
            s.text(0,6.8,f'中庭地面   +{h:.2f} m',12,TEAL)
            if not f.boya:
                s.text(-35.9,4.1,'低看台',11,GRAY)
        else:
            # 以台阶外低坪为零点。
            side=f.sign
            tick(-side*40.85,0,'±0.00 m',side)
            tick(-side*(34.1 if f.boya else 31.30),h,f'+{h:.2f} m',side)
            tick(-side*30.7,5.05,'+5.05 m',side)
            s.text(-side*27.2,3.34,'架空通道',15,GRAY)
            s.text(-side*21.83,3.34,'内廊',13,GRAY)
            s.text(-side*36.57,3.91,'室外台阶',15,GRAY,bold=600)
            s.text(-side*36.57,3.31,'8 级 × 0.15 m' if f.boya else '2 级 × 0.12 m',13,TEAL)
            x0,x1=(-38.44,-34.76) if f.boya else (32.15,33.35)
            for x in (x0,x1):
                s.path([(x,-.42),(x,-1.33)],LIGHT,.72)
            span(x0,x1,-1.12,f'{x1-x0:.2f} m')
            s.dim(s.pos((-side*24.65,h)),s.pos((-side*24.65,4.77)),f'{4.77-h:.2f} m')
            s.text(-side*25.14,2.42,'板底净高',11,MUTED,rot=-90)
            s.text(-side*27.74,-1.12,'室内地坪',12,GRAY)
    s.text(36,897,'竖向和水平按相同比例绘制。深色为剖切实体，浅灰为背景柱位。',13,GRAY,'start',paper=True)
    s.text(1084,897,'标高与尺寸均按当前模型估算，单位为米。',13,GRAY,'end',paper=True)
    s.save(f.key+'_Section')


if __name__=='__main__':
    DEST.mkdir(exist_ok=True,parents=True)
    for boya in (True,False):
        floor,solids=extract(boya)
        ground_plan(floor,solids)
        elevation(floor,solids)
