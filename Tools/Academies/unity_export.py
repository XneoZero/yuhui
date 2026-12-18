"""从同一套单体参数导出校园增量。只写 Library，保持全校原始 OBJ 不变。"""
from pathlib import Path
import json,sys,contextlib,io,argparse

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent/'Campus'),str(HERE.parent/'Hongyi')]
import academies,approach,generate,grounds,routes,buildings,unity_links
from structure import Space,X0
from classroom import DESK_LINES

LEVELS=('室外','首层','二层','三层','四层','屋顶')
SCHOOLS=('Boya','Chengyi')


def support(batch):
    site=generate.assemble()
    unity_links._courtyard(site)
    # 仍让弘毅楼负责两座折桥。两栋书院各自携带完整的两桥，过滤原横桥和外圈栏杆。
    site.group('Walkways')
    site.faces.clear()
    site.solids.clear()
    for key,*_,kind in buildings.BUILDINGS:
        if key not in (*SCHOOLS,'Library','Xingjian','Mingde','Hongyi'):
            routes.balcony(site,key,kind)
    for link in routes.LINKS:
        if set(link[-2:]).intersection(SCHOOLS):
            continue
        if link[-2:]==('Hongyi','Library'):
            for sign in (-1,1):
                unity_links._return_bridge(site,sign)
        else:
            routes.bridge(site,*link)
    # 旧内院的四株树由单体树池替代。原场地标高低于台基，原低看台继续与主席台相接。
    def in_court(x,z):
        return (-105<x<-64 and 120<z<145) or (70<x<110 and 117<z<141)
    site.group('Gardens')
    site.faces[:]=[(mat,ps) for mat,ps in site.faces if not all(in_court(x,z) for x,_,z in ps)]
    site.solids[:]=[b for b in site.solids if not in_court(b['center']['x'],b['center']['z'])]
    batch.palette.update(site.palette)
    for key in ('Gardens','Walkways'):
        batch.group(key)
        batch.faces.extend(site.groups[key])
        batch.solids.extend(site.colliders[key])
    batch.group('Gardens')
    grove=Space({})
    grove.group('Grove')
    approach.grove(grove,campus=True)
    for mat,ps in grove.active:
        batch.faces.append(('Ac'+mat,[(x,z,y) for x,y,z in reversed(ps)]))
        if mat=='GdnPine' and all(z==.1 for x,y,z in ps):
            xs,ys,_=zip(*ps)
            batch.collider((max(xs)+min(xs))/2,.22,(max(ys)+min(ys))/2,
                           max(xs)-min(xs),.44,max(ys)-min(ys))


def hull(f,name,faces):
    """人体碰撞保留楼板、门窗、墙柱和栏杆。用斜板取代踏步，避免下楼时跳动。"""
    if name.startswith('F5_') or '竖匾与铜' in name or '吊灯' in name:
        return []
    parts={}
    m=Space(parts,(*f.center,0))
    m.group('hull')
    if '学生课桌椅' in name:
        for y in (1.75,4.30,6.85,9.40):
            m.box('Ink',2.25,8.1,-30.95+y-.69,-30.95+y+.69,5.05,6.09)
        return parts['hull']
    if '首层课桌椅' in name:
        sign=1 if '北翼' in name else -1
        distance=19.20 if sign>0 else 19.70
        for line in DESK_LINES:
            y=sign*(distance+line+(30.95-distance-11.15)*.5)
            z=f.floors[0]
            m.box('Ink',-2.14,2.79,y-.69,y+.69,z,z+1.04)
        return parts['hull']
    if '石材铺地' in name:
        z=f.floors[0]
        m.box('Ink',-20.25,20.25,-16.5,16,z-.12,z)
        return parts['hull']
    stair='折返梯' in name
    bridge='露天连廊' in name
    for mat,ps in faces:
        if mat in ('Lamp','RoomLamp','Joint','Edge','Violet','Chrome','Brass','Gold','Screen',
                   'GdnTip','GdnLime','GdnPine','GdnLeaf','GdnIvy','GdnFlower','GdnBark','RoomPaper'):
            continue
        if mat=='Tread' and (bridge or stair):
            xs,ys,zs=zip(*ps)
            if bridge:
                continue
            # 斜板用于通行。只保留半层平台的六个面，横向梯按实际东西跨度判断。
            if '横向' in name:
                begin=X0+(f.w-.39-X0)*4.68/6.82
                on_landing=min(abs(x-f.center[0]) for x in xs)>=begin-.001
            else:
                on_landing=min(abs(y-f.center[1]) for y in ys)>=28.62-.001
            if not on_landing:
                continue
        if bridge and mat=='Steel':
            # 桥下斜梁的上表面比理论行走面低 17 cm。只补它的朝上面。
            zs=[z for _,_,z in ps]
            if max(zs)-min(zs)>1.5 and max(zs)>6.5:
                a,b,c=ps[:3]
                if (b[0]-a[0])*(c[1]-a[1])>(b[1]-a[1])*(c[0]-a[0]):
                    ps=[(x,y,z+.17) for x,y,z in ps]
        parts['hull'].append(('Ink',ps))
    return parts['hull']


def export(dest):
    batch=generate.Model()
    # District support uses support() separately for the campus planting.
    batch.color('Ink',grounds.COLORS['Ink'])
    info={}
    for boya in (True,False):
        f=academies.assemble(boya)
        for k,v in f.palette.items():
            batch.color('Ac'+k,v)
        for name,faces in f.groups.items():
            if '低看台' in name:
                continue
            i=int(name[1])
            key=f.key+str(len(info)).zfill(3)
            z=f.floors[i-1] if i else 0
            info[key]=dict(floor=LEVELS[i],label=name[3:],level=z)
            for suffix,data in (('',faces),('_collision',hull(f,name,faces))):
                if not data:
                    continue
                batch.group(key+suffix)
                for mat,ps in data:
                    # Blender Z 向上，交换 YZ 轴并反绕面序以得到 Unity 米制网格。
                    batch.face('Ink' if suffix else 'Ac'+mat,
                               [(x,z,y) for x,y,z in reversed(ps)])
    used={mat for fs in batch.groups.values() for mat,_ in fs}
    batch.palette={k:v for k,v in batch.palette.items() if k in used}
    with contextlib.redirect_stdout(io.StringIO()):
        batch.export(dest)
    path=dest/'Yuhui.json'
    layout=json.loads(path.read_text('utf8'))
    index={p['key']:p for p in layout['parts']}
    for key,spec in info.items():
        p=index[key]
        p.update(spec)
        p['origin']['y']=spec['level']
        if key+'_collision' in index:
            index[key+'_collision']['origin']=p['origin']
    path.write_text(json.dumps(layout,ensure_ascii=False),encoding='utf8')
    print(len(info),'parts,',len(index)-len(info),'colliders ->',dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dest',type=Path,default=ROOT/'Library'/'AcademiesImport')
    export(p.parse_args().dest)
