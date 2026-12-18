"""从交付 GLB 复核场线、室内通道、东南门廊及对外连廊。只用 Python 标准库。"""
import json
import struct
from pathlib import Path
from math import isclose

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'SourceArt'/'Xingjian'
def read(name,faces=None):
    raw=(BASE/(name+'.glb')).read_bytes()
    sig,version,size,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (sig,version,size,kind)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    assert not doc.get('cameras') and not doc.get('animations')
    parts={}
    for node in doc['nodes']:
        assert not {'rotation','scale','matrix','children'}.intersection(node)
        dx,dy,dz=node.get('translation',(0,0,0))
        part=node['extras']['part']
        assert part not in parts
        groups=parts[part]={}
        for p in doc['meshes'][node['mesh']]['primitives']:
            mat=doc['materials'][p['material']]['name']
            a=doc['accessors'][p['attributes']['POSITION']]
            assert a['type']=='VEC3' and a['componentType']==5126
            view=doc['bufferViews'][a['bufferView']]
            pos=28+n+view.get('byteOffset',0)+a.get('byteOffset',0)
            pts=groups.setdefault(mat,[])
            start=len(pts)
            for i in range(a['count']):
                x,y,z=struct.unpack_from('<fff',raw,pos+i*view.get('byteStride',12))
                pts.append((x+dx,-z-dz,y+dy))
            if faces is not None:
                triangles=faces.setdefault(part,{}).setdefault(mat,[])
                assert p.get('mode',4)==4
                idx=doc['accessors'][p['indices']]
                view=doc['bufferViews'][idx['bufferView']]
                pos=28+n+view.get('byteOffset',0)+idx.get('byteOffset',0)
                fmt={5121:'B',5123:'H',5125:'I'}[idx['componentType']]
                ids=struct.unpack_from(f"<{idx['count']}{fmt}",raw,pos)
                for i in range(0,len(ids),3):
                    triangles.append(tuple(pts[start+j] for j in ids[i:i+3]))
    return parts

def bounds(pts,k):
    values=[p[k] for p in pts]
    return min(values),max(values)

def near(a,b):
    assert isclose(a,b,abs_tol=.0001),(a,b)

def check_east(parts):
    limit=-14.17
    for floor,room1,room2 in [('一层','休息室1','休息室2'),
                              ('二层','美术教室','音乐教室')]:
        prefix=floor+' / '
        near(sum(bounds(parts[prefix+'东侧南端']['stone'],1))/2,limit)
        for name,south,north in [('杂物间',13.49,15.06),('厕所',5.06,10.91),
                                 (room1,-5.25,5.06),(room2,limit,-5.25)]:
            wall=parts[prefix+name]
            near(sum(bounds(wall['stone'],0))/2,22.95)
            lo,hi=bounds(wall['stone'],1)
            near(lo,south)
            near(hi,north)
            a,b=bounds(wall['frame'],1)
            assert lo<a<b<hi,(floor,name,a,b)

    # 按踏面标高从下往上检查每级的水平位置。北半跑向东，南半跑向西。
    flight=parts['双跑楼梯 / 东翼梯段与休息平台']
    deck=flight['paver']
    near(bounds(deck,2)[1],(.022+4.65)/2)
    near(bounds(deck,0)[0],27.16)
    near(bounds(deck,0)[1],28.60)
    for i in range(28):
        z=.022+(4.65-.022)*(i+1)/28
        step=[p for p in flight['granite'] if abs(p[2]-z)<.0001]
        assert step,('missing tread',i+1)
        x=23.10+.29*min(i,27-i)
        a,b=bounds(step,0)
        near(a,x)
        near(b,x+.29)
        s,n=bounds(step,1)
        assert (12.20<s<n<13.49 if i<14 else 10.91<s<n<12.20),(i,s,n)
    print('East wing: 4 rooms per floor, 28 treads and east landing OK.')

def wall_runs(triangles,axis,z):
    """在标高 z 水平截取成品内墙，合并各三角面交线，保留所有门洞。"""
    spans=[]
    for tri in triangles:
        cuts=[]
        for i,b in enumerate(tri):
            a=tri[i-1]
            if (a[2]<z)!=(b[2]<z):
                t=(z-a[2])/(b[2]-a[2])
                cuts.append(a[axis]+t*(b[axis]-a[axis]))
        if cuts:
            spans.append((min(cuts),max(cuts)))
    runs=[]
    for a,b in sorted(spans):
        if runs and a<=runs[-1][1]+.0001:
            runs[-1][1]=max(b,runs[-1][1])
        else:
            runs.append([a,b])
    return runs

def check_passages(parts,faces):
    # 验证两层走廊的教室侧墙线、球场侧的首层墙线及上层板边与护栏轴线。
    for name in ('一层 / 西会议室','一层 / 东会议室','二层 / 小舞蹈教室','二层 / 大舞蹈教室'):
        near(sum(bounds(parts[name]['stone'],1))/2,-17.45)
    near(bounds(parts['二层 / 南廊与教室楼板']['stone'],1)[1],-14.17)
    near(sum(bounds(parts['二层 / 南廊临场栏杆']['ink'],1))/2,-14.17)
    for name,axis,line,lo,a,b,hi,height in (
        ('一层 / 东侧通道',1,19.25,-14.17,24.12,26.34,27.08,2.95),
        ('一层 / 南侧通道',0,-14.17,-17.87,-15.90,-13.50,19.25,2.30)):
        wall=parts[name]
        near(sum(bounds(wall['stone'],1-axis))/2,line)
        near(bounds(wall['frame'],axis)[0],a)
        near(bounds(wall['frame'],axis)[1],b)
        # 全长逐段比较，除了指定开口，其余范围（包括东南角两面）均应连续。
        head=.022+height
        for z,expected in ((1.35,[(lo,a),(b,hi)]),(head-.05,[(lo,a),(b,hi)]),
                           (head+.15,[(lo,hi)])):
            runs=wall_runs(faces[name]['stone'],axis,z)
            assert len(runs)==len(expected),(name,z,runs)
            for (u,v),(p,q) in zip(runs,expected):
                near(u,p)
                near(v,q)
    print('South galleries aligned. Only northeast and southwest court doors remain.')

def check_open_doors(faces):
    """从幕墙反算洞口，再在门框、外开门扇和上横档处截取实物。"""
    west=[]
    for side,floor,part,z,axis,plane,center,width,count in (
            ('西','首层','一层看台侧门',.024,1,-18.20,-15.65,2.80,1),
            ('西','二层','看台入口',4.65,1,-18.20,-15.65,2.80,1),
            ('北','首层','首层北门',.024,0,27.45,-12.45,7.20,2)):
        prefix=side+'立面 / '
        panels=faces[prefix+floor+'幕墙']['ink']
        runs=wall_runs(panels,axis,z+1.35)
        assert len(runs)==2,(side,floor,runs)
        lo,hi=runs[0][1],runs[1][0]
        near(hi-lo,width)
        near((lo+hi)/2,center)
        if side=='西':
            slab(faces,prefix+part,'paver',z,-18.20,-17.78,lo,hi)
            west.append((lo,hi))
        else:
            slab(faces,prefix+part,'paver',z,lo-.23,hi+.23,27.03,29.40)

        # 坐标改为沿门洞、向室外、相对地坪高度。北面两组门共用中梃。
        sign=-1 if side=='西' else 1
        doors=[[(p[axis],sign*(p[1-axis]-plane),p[2]-z) for p in tri]
               for material in faces[prefix+part].values() for tri in material]
        section=wall_runs(doors,0,1.8)
        for i in range(count+1):
            jamb=center+width*(i/count-.5)
            assert any(a-.001<=jamb<=b+.001 for a,b in section),(side,floor,'jamb',jamb,section)
        for i in range(count):
            mid=center+width*((i+.5)/count-.5)
            heads=[min(p[2] for p in tri) for tri in doors
                   if min(p[0] for p in tri)<=mid<=max(p[0] for p in tri)
                   and min(p[2] for p in tri)>1]
            near(min(heads),2.60)
            for direction in (-1,1):
                # 每扇都须从门边伸向室外，删除或仅移动门板也不能通过。
                leaf=[tri for tri in doors if all(.05<direction*(p[0]-mid)<width/(2*count) for p in tri)]
                projection=wall_runs(leaf,1,1.8)
                assert projection,(side,floor,mid,direction)
                # 门扇从门面外 0.122 米处连续延伸到自由端。
                near(projection[-1][0],.122)
                near(projection[-1][1],width/(2*count)+.052)
    for a,b in zip(*west):
        near(a,b)

def slab(faces,part,mat,z,x0,x1,y0,y1):
    """检查指定高程真正绘制的水平面，避免只见到两个端点却没有踏面。"""
    pts=[]
    area=0
    for a,b,c in faces[part][mat]:
        if all(abs(p[2]-z)<.0001 for p in (a,b,c)):
            pts.extend((a,b,c))
            area+=abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2
    assert pts,(part,mat,z)
    for i,span in enumerate(((x0,x1),(y0,y1))):
        for measured,want in zip(bounds(pts,i),span):
            near(measured,want)
    assert isclose(area,(x1-x0)*(y1-y0),abs_tol=.0001,rel_tol=.00001),(part,mat,z,area)

def check_clearance(faces):
    # 净空带内的门、栏杆及柱均为正交构件。逐三角面检查，包含玻璃、门框和踢脚。
    paths=[
        ('东南门及平台',23.8,40.3,-19.0,-16.2,.032,2.70),
        ('门内转入南廊',23.8,26.6,-17.6,-14.9,.032,2.70),
        ('南北廊',36.25,38.25,-31.4,17.9,.032,2.40),
        ('南折廊',37.25,57.26,-31.4,-29.6,.032,2.40),
        ('弘毅横廊',37.25,62.08,-.35,1.45,.032,2.40),
        ('门厅平台',64.5,65.90,-.35,1.45,.785,3.1),
        ('东北门及桥下',26.5,48.61,16.,18.,.032,2.40),
        ('东北二层门及平台',26.5,33.54,16.,18.,4.68,7.25),
        ('二层桥头',40.40,43.41,16.,18.,7.505,9.8),
        # 让出拉手后，西门两层各验 2.44 米，北门两组各验 3.24 米。
        ('西侧台下门',-24.5,-17.9,-16.87,-14.43,.032,2.614),
        ('西侧看台门',-24.5,-17.9,-16.87,-14.43,4.66,7.24),
        # 入馆后北边有临场方柱，一层柱脚含软包。
        ('台下门至南廊柱内侧',-17.9,-17.1,-16.87,-14.56,.032,2.614),
        ('看台门至南廊柱内侧',-17.9,-17.1,-16.87,-14.54,4.66,7.24),
        # 篮球场木地板止于 y=26.98，门洞剖检从地板的北侧开始。
        ('北门西侧',-15.87,-12.63,27.00,29.40,.032,2.614),
        ('北门东侧',-12.27,-9.03,27.00,29.40,.032,2.614)]
    def hits(pts,candidates):
        a,b=bounds(pts,0)
        s,n=bounds(pts,1)
        l,h=bounds(pts,2)
        for path in candidates:
            _,x0,x1,y0,y1,z0,z1=path
            if a<=x1 and b>=x0 and s<=y1 and n>=y0 and l<=z1 and h>=z0:
                yield path
    for name,materials in faces.items():
        for mat,triangles in materials.items():
            tested=list(hits([p for tri in triangles for p in tri],paths))
            if not tested:
                continue
            for tri in triangles:
                for path in hits(tri,tested):
                    raise AssertionError((path[0],name,mat,tri))

def check_portico(faces):
    # 四毫米地坪收口由室内 0.022、门内 0.024、平台 0.026 三张相搭的完成面组成。
    slab(faces,'东立面 / 附楼基座及层间梁','paver',.022,19.29,29.14,-27.71,27.71)
    slab(faces,'东立面 / 东南一层入口','paver',.024,26.69,29.85,-20.561667,-14.62)
    porch='东南门廊 / '
    footprint=(29.13,40.35,-21.75,-7.75)
    slab(faces,porch+'门前石材平台','paver',.026,*footprint)
    slab(faces,porch+'平顶与檐下灯','stone',4.04,*footprint)
    posts=faces[porch+'石材方柱']['stone']
    for x in (29.99,39.04):
        row=[tri for tri in posts if all(abs(pt[0]-x)<.35 for pt in tri)]
        for z in (.18,3.94):
            runs=wall_runs(row,1,z)
            assert len(runs)==2,(x,z,runs)
            for (a,b),y in zip(runs,(-20.61,-8.89)):
                near(a,y-.285)
                near(b,y+.285)
    for i in range(3):
        x=40.35+i*.39
        slab(faces,porch+'广场侧宽阶','stone',.026-i*.12,x,x+.39,-21.67,-7.83)

def check_links(ext,inside,links):
    # 按部件、材质和实际索引三角面比较三个成品，允许独立文件重新编排节点。
    def subset(faces,prefix):
        return {k:v for k,v in faces.items() if k.startswith(prefix)}
    for prefix in ('东南门廊 / ','东立面 / 东南一层入口','东立面 / 首层幕墙'):
        assert subset(ext,prefix)==subset(inside,prefix),prefix
    assert len(links)==8 and links==subset(ext,'连廊 / ')==subset(inside,'连廊 / ')
    for model in (ext,inside):
        check_portico(model)
        check_clearance(model)
        # 体艺馆侧桥头，比主桥宽的两肩有栏杆，中间平接。
        slab(model,'东立面 / 一层入口','paver',.026,29.85,30.88,13.44,20.56)
        slab(model,'东立面 / 二层连廊门','paver',4.65,26.69,30.53,13.90,20.1)
    north,south,gate,hall,below,deck=['连廊 / '+name for name in (
        '门廊往北接桥下','门廊往南接校门','南折段预留门卫接口',
        '横廊接弘毅楼南门厅','东北一层下廊铺装','东北两端平台与梯板')]
    for name,a,b,s,n in ((north,35.45,39.05,-7.75,15.2),(south,35.45,39.05,-32.3,-21.75),
                         (gate,39.05,57.25,-32.3,-28.7),(hall,39.05,65.89,-1.25,2.35)):
        slab(links,name,'frame',3.92,a,b,s,n)
        slab(links,name,'paver',.026,a,62.09 if name==hall else b,s,n)
    for i in range(6):
        x=62.09+i*.4
        slab(links,hall,'stone',.026+.754*(i+1)/6,x,x+.4,-1.25,2.35)
    slab(links,hall,'paver',.78,64.49,65.89,-1.25,2.35)
    slab(links,below,'paver',.026,30.88,48.60,15.2,18.8)
    slab(links,deck,'paver',4.65,30.53,33.545,15.2,18.8)
    for i in range(18):
        x=33.545+i*.38
        slab(links,deck,'granite',4.65+2.85*(i+1)/18,x,x+.38,15.2,18.8)
    slab(links,deck,'paver',7.50,40.385,43.40,15.2,18.8)
    meta=json.loads((BASE/'Xingjian-Links.json').read_text(encoding='utf-8'))
    assert meta['units']=='m' and meta['axes']=='east, north, up'
    assert meta['origin_campus_ENU']==[-84.75,47.,0]
    sockets={s['name']:s for s in meta['sockets']}
    assert len(sockets)==len(meta['sockets'])==4
    for name,x,y,z in (('弘毅楼西侧二层桥头',43.4,17.,7.50),('弘毅楼西侧架空层',48.6,17.,.026),
                       ('弘毅楼南门厅平台',65.89,.55,.78),('南校门方向预留',57.25,-30.5,.026)):
        entry=sockets[name]
        assert entry['outward']=='+E' and entry['width']==3.6
        assert entry['local_ENU']==[x,y,z] and entry['campus_ENU']==[round(x-84.75,4),y+47.,z]
    print('SE entrance, canopy, 8 matching links, 18 bridge steps and 4 sockets OK.')

if __name__=='__main__':
    ext,faces,links={},{},{}
    base,all_parts=read('Xingjian',ext),read('Xingjian-Interior',faces)
    read('Xingjian-Links',links)
    check_links(ext,faces,links)
    for model in (ext,faces):
        check_open_doors(model)
    print('West doors aligned on both floors, all 8 west and north leaves open in both models.')
    assert not any(k.startswith(('羽毛球场','篮球场','双跑楼梯')) for k in base)
    assert all('东立面 / 一层入口' in v and '北立面 / 首层北门' in v for v in (base,all_parts))
    lines=all_parts['篮球场 / 边线与投篮区']['paint']
    center=(sum(bounds(lines,0))/2,sum(bounds(lines,1))/2)
    near(center[0],1.4)
    near(center[1],6.4)
    # 直接读取白色边线，不含网架与网带。线宽 4 cm，端线中心向内收 2 cm。
    offsets=[]
    for side in '西东':
        ends=[]
        for pole in '北南':
            pts=[p for p in all_parts['羽毛球场 / '+side+pole]['paint'] if p[2]<.08]
            a,b=bounds(pts,1)
            near(b-a,13.44)
            offsets.append(sum(bounds(pts,0))/2-center[0])
            ends.append(a+.02 if pole=='北' else b-.02)
        near(sum(ends)/2,center[1])
        near(ends[0]-center[1],2.25)
        near(center[1]-ends[1],2.25)
        print('End lines, court center, half gap (m):',round(ends[0],4),round(ends[1],4),round(center[1],4),round((ends[0]-ends[1])/2,4))
    near(sum(offsets),0)
    check_east(all_parts)
    check_passages(all_parts,faces)
    assert len([k for k in all_parts if '北墙镜面' in k])==2
    print('Exterior:',len(base),'parts. Interior:',len(all_parts),'parts. OK.')
