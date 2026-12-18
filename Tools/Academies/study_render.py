"""从带批注的首层方案导出独立 Blender 场景、GlTF 模型及相机视图。"""
import sys
import argparse
from pathlib import Path
from unittest.mock import patch

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from academies import assemble
from structure import Space, WELL, rail
import render

ROOT=HERE.parents[1]
DEST=ROOT/'SourceArt'/'Academies'/'FirstFloor'
OUT=ROOT/'Preview'/'Academies'/'FirstFloor'


def ceiling(f):
    # 单层查看页把二层楼板和三个保留的角梯洞口栏杆归到同一个显隐层。
    a,b,c,e=WELL
    d=-f.sign
    m=f.floor(2)
    m.group('楼板及梯井')
    for sx in (-1,1):
        for sy in (-1,1):
            if sx==d and sy==1:
                continue
            t=m.local(a*sx,c*sy,ex=(sx,0),ey=(0,sy))
            rail(t,0,2.61,-.045,kerb=False)
            rail(t,0,b-a,e-c+.035,kerb=False)
            for x in (-.036,b-a+.036):
                rail(t.local(x,ex=(0,1),ey=(1,0)),0,e-c,kerb=False)
    return m.active,f.groups['F2_折返梯上平台']


def build(boya):
    # 完整地将吊灯和顶梁归入顶板图层，避免俯视图中浮空或截断墙柱。
    upper=set()
    orig=Space.prism
    def trace(m,mat,lo,hi):
        orig(m,mat,lo,hi)
        if m.prefix.startswith('F1_') and mat in ('Lamp','White','Panel','Stone'):
            if min(z for x,y,z in lo)+m.o[2]>=4.35:
                upper.update(id(ps) for _,ps in m.active[-len(lo)-2:])
    with patch.object(Space,'prism',trace):
        f=assemble(boya)
    groups={}
    for name,faces in f.groups.items():
        if not name.startswith(('F0_','F1_')):
            continue
        for mat,ps in faces:
            k=name
            if mat=='GdnBark' or (mat.startswith('Gdn') and max(z for x,y,z in ps)>f.floors[0]+1.47):
                k='F3_中庭 · 乔木'
            elif id(ps) in upper and '折返梯' not in name:
                k='F2_顶梁与灯具'
            groups.setdefault(k,[]).append((mat,ps))
    groups['F2_首层顶板'],groups['F1_梯口上平台']=ceiling(f)
    assert len([k for k in groups if '折返梯' in k])==4
    return f,groups


def lights(sc,f):
    sun=render.studio(sc,f.center)
    d=-f.sign
    sun.rotation_euler=Vector((.69*d,.41,-1.12)).to_track_quat('-Z','Y').to_euler()
    lights=[ob for ob in sc.objects if ob.type=='LIGHT' and ob!=sun]
    for ob,(x,y,w,r) in zip(lights,[(26.9*d,8,420,5),(22*d,12.7,215,3),(27*d,3.2,230,4),
           (27*d,-2,240,5),(-1.68,22.6,160,3),(1.68,22.6,160,3),(-1.68,27.3,160,3),
           (1.68,27.3,160,3),(26*d,18.3,340,4),(22*d,6.2,130,2)]):
        ob.location=f.base.at(x,y,4.51)
        ob.name='展陈补光'
        ob.data.energy=w
        ob.data.size=r
    return lights


def make(key,args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    f,model=build(key=='Boya')
    d=-f.sign
    eye=f.floors[0]+1.62
    parent=render.group(sc.collection,f.title+' · 首层')
    parts=render.add(parent,model,f.palette)
    for col in parent.children:
        if col.name.startswith('2'):
            col.name='2 · 可隐藏顶板与照明'
        if col.name.startswith('3'):
            col.name='3 · 中庭乔木'
    if not args.draft:
        render.DEST=DEST
        render.export_glb(parts,key)
    lamps=lights(sc,f)
    views=[
        ('Hall','01 · 临院梯厅',(10*d,-8.2,18.7),(25.4*d,8,1.40),27),
        ('Stair','02 · 横向双跑梯',(18.4*d,4.75,10.65),(27.55*d,13.5,2.40),34),
        ('Overview','03 · 首层全景',(-35*d,-98,101),(-1.7*d,-.8,1.95),-108),
        ('Entrance','04 · 从中庭看梯口',(21.91*d,7.25,eye),(27.5*d,13.55,eye+.43),18.5),
        ('Glass','05 · 玻璃门内侧',(30.5*d,1.5,eye),(26.10*d,13.9,eye+.26),23),
        ('Class','06 · 北翼中间教室',(3.36,20.49,eye),(-3.86,24.67,eye+.07),20),
        ('South','07 · 南侧教室外窗',(-3.7,-45,3.6),(0,-31.15,2.45),40),
        ('North','08 · 北侧教室外窗',(3.7,45,3.6),(0,31.15,2.45),40),
        ('NorthRoom','09 · 从北侧看教室与内廊',(3.8,35,25),(0,25.4,1.85),-25),
        ('SouthRoom','10 · 从南侧看教室与内廊',(3.8,-35,25),(0,-25.4,1.85),-25),
        *render.window_views(f),
    ]
    render.cameras(sc,f,views)
    render.window_frames(sc,parts)
    for ob in lamps+[p for p in parts if p.name.startswith('F2_')]:
        for frame in (1,4,9,11):
            ob.hide_viewport=ob.hide_render=not (4<=frame<9 or frame>=11)
            for prop in ('hide_viewport','hide_render'):
                ob.keyframe_insert(data_path=prop,frame=frame)
    sc.frame_set(1)
    render.cycles(sc)
    sc.cycles.samples=5 if args.draft else 24
    sc.cycles.diffuse_bounces=4
    sc.cycles.max_bounces=7
    sc.cycles.transparent_max_bounces=12
    sc.render.resolution_percentage=44 if args.draft else 100
    sc.render.resolution_x,sc.render.resolution_y=1920,1200
    sc.render.filepath=f'//../../../Preview/Academies/FirstFloor/{key}_Hall.jpg'
    if not args.draft:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(key+'.blend')),compress=True,relative_remap=False)
    if args.views is None:
        return
    sc.render.use_persistent_data=True
    for i,(v,*_) in enumerate(views,1):
        if args.views and v not in args.views:
            continue
        sc.frame_set(i)
        assert sc.camera.data.name==v
        sc.render.filepath=str((Path(args.draft) if args.draft else OUT)/(key+'_'+v+'.jpg'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('仅在 Blender 后台运行')
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',nargs='*')
    parser.add_argument('--keys',nargs='+',default=['Chengyi','Boya'])
    parser.add_argument('--draft')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for folder in (DEST,OUT):
        folder.mkdir(exist_ok=True,parents=True)
    for key in args.keys:
        make(key,args)
