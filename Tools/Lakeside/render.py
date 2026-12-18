"""Blender 5.3 后台导出组合模型和预览。使用 --extras 另存单体 GLB 和组合 FBX。"""
from array import array
from math import pi, radians
from pathlib import Path
import argparse, os, sys

import bpy
from mathutils import Vector, Matrix

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEST=ROOT/'SourceArt'/'Lakeside'
OUT=ROOT/'Preview'/'Lakeside'
sys.path[:0]=[str(HERE),str(HERE.parent/'Campus')]
from lakeside import assemble, PALETTE, PARTS
from preview import material, cycles

VIEWS=[
    ('hero','双苑与育心湖',(-47,-175,107),(-6.5,14,5),35.5),
    ('lakeside','隔湖望向劲松',(-28,-28.6,.95),(5,-5,8.1),21),
    ('bridge','白石拱桥与门厅',(18.25,-28,.54),(-1.4,-13,2.64),29.7),
    ('entrance','桥上看共用玻璃厅',(0,-18.94,2.69),(0,0,3.85),24.8),
    ('foyer','进门后的左右分流',(0,.95,1.65),(0,8.8,1.75),13.6),
    ('court','蕙兰内院回廊',(-54,14.04,12.96),(-32,43,11.48),29),
    ('gallery','劲松回廊',(68,13.58,13.1),(47,13.63,13.17),22),
    ('front','临湖立面',(0,-155,11.3),(0,0,11.3),-184),
    ('aerial','北上南下总平面',(0,16,185),(0,16,0),-187),
    ('reflection','育心湖桥影',(-39.9,-19,.42),(0,-18.8,2.87),45)
]


def finish(key,color):
    mat=material(key,color)
    shader=mat.node_tree.nodes['Principled BSDF'].inputs
    if key in ('glass','blue','shadow','clear'):
        shader['Roughness'].default_value=.24
        shader['Metallic'].default_value=.29
    if key=='clear':
        mat.surface_render_method='BLENDED'
        mat.diffuse_color=(*mat.diffuse_color[:3],.23)
        shader['Alpha'].default_value=.23
    if key in ('gold','frame','lead','zinc','roof','seam','Nickel','Rail'):
        shader['Metallic'].default_value=.5 if key=='gold' else .26
        shader['Roughness'].default_value=.33 if key=='gold' else .5
    if key in ('Lamp','gold','clock'):
        shader['Emission Color'].default_value=mat.diffuse_color
        shader['Emission Strength'].default_value={'Lamp':3,'gold':.17,'clock':.55}[key]
    if key=='Pond':
        shader['Roughness'].default_value=.163
        shader['Metallic'].default_value=.24
        shader['IOR'].default_value=1.33
    return mat


def surface_detail(mats):
    """导出后增加 Cycles 的波纹与层石纹理，GLB 与 FBX 保留基础色与几何起伏。"""
    for key in ('Pond','Crag','Ash','Wet','Basalt','Graphite','Limestone','stone'):
        mat=mats[key]
        graph=mat.node_tree
        shader=graph.nodes['Principled BSDF']
        water=key=='Pond'
        rock=key in ('Crag','Ash','Wet','Basalt','Graphite')
        tex=graph.nodes.new('ShaderNodeTexCoord')
        tex.location=(-1030,180)
        size=graph.nodes.new('ShaderNodeVectorMath')
        size.operation='MULTIPLY'
        size.location=(-800,180)
        size.inputs[1].default_value=(.85,3.55,1) if water else (1,1,2.7)
        graph.links.new(tex.outputs['Object'],size.inputs[0])
        noise=graph.nodes.new('ShaderNodeTexNoise')
        noise.location=(-570,180)
        noise.inputs['Scale'].default_value=3.1 if water else 4.1 if rock else 36.0
        noise.inputs['Detail'].default_value=4.3
        graph.links.new(size.outputs[0],noise.inputs['Vector'])
        bump=graph.nodes.new('ShaderNodeBump')
        bump.location=(-245,100)
        bump.inputs['Strength'].default_value=.204 if water else .57 if rock else .10
        bump.inputs['Distance'].default_value=.027 if water else .144 if rock else .014
        graph.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        graph.links.new(bump.outputs[0],shader.inputs['Normal'])


def collection(parent,label):
    col=bpy.data.collections.new(label)
    parent.children.link(col)
    return col


def lettering(groups):
    # 楼名转成几何笔画，用户打开文件时无需字体。
    path=os.environ.get('LAKESIDE_FONT','C:/Windows/Fonts/msyhbd.ttc')
    font=bpy.data.fonts.load(path)
    cache={}
    def glyph(c):
        if c in cache:
            return cache[c]
        data=bpy.data.curves.new('字模','FONT')
        data.body=c
        data.font=font
        data.resolution_u=4
        data.extrude=.023
        obj=bpy.data.objects.new('字模',data)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        pts=[v.co.copy() for v in mesh.vertices]
        lo,hi=map(Vector,zip(*[(min(axis),max(axis)) for axis in zip(*pts)]))
        size=max(hi.x-lo.x,hi.y-lo.y)
        center=(lo+hi)*.5
        cache[c]=[[tuple((pts[j]-center)/size) for j in face.vertices] for face in mesh.polygons]
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
        bpy.data.curves.remove(data)
        return cache[c]
    for s,title in ((-1,'蕙兰雅苑'),(1,'劲松雅苑')):
        wall=groups.setdefault(title+' / 金属竖排楼名',[])
        guide=groups.setdefault('共用玻璃厅 / 两侧导向字',[])
        for i,c in enumerate(title):
            for poly in glyph(c):
                if s<0:
                    pts=[(-10.65+1.09*u,-.115-1.09*d,18.87-1.83*i+1.09*v) for u,v,d in poly]
                else:
                    pts=[(8.89-1.09*d,1.94-1.09*u,18.87-1.83*i+1.09*v) for u,v,d in poly]
                wall.append(('gold',tuple(pts)))
                guide.append(('clock',tuple((s*1.71+(i-1.5)*.591+.439*u,9.62-.44*d,2.11+.439*v)
                                           for u,v,d in poly)))
    bpy.data.fonts.remove(font)


def build(sc,mats):
    groups=assemble()
    lettering(groups)
    folders={}
    roots={}
    for name in PARTS:
        col=collection(sc.collection,name)
        folders[name]=col
        anchor=bpy.data.objects.new(name,None)
        anchor.empty_display_size=.5
        anchor['part']=name
        col.objects.link(anchor)
        roots[name]=anchor
    for label,faces in groups.items():
        title,detail=label.split(' / ')
        col=folders[title]
        if detail[0].isdigit():
            floor=title+' · '+detail[:2]
            if floor not in folders:
                folders[floor]=collection(col,floor)
            col=folders[floor]
        vertices,slots,seen,indices,loops={},{},set(),array('i'),[]
        for key,pts in faces:
            face=tuple(vertices.setdefault(tuple(round(p,6) for p in point),len(vertices))
                       for point in pts)
            sig=frozenset(face)
            if len(sig)<3 or sig in seen:
                continue
            seen.add(sig)
            loops.append(face)
            indices.append(slots.setdefault(key,len(slots)))
        xs,ys,zs=zip(*vertices)
        x,y,z=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs)
        mesh=bpy.data.meshes.new(label)
        mesh.from_pydata([(a-x,b-y,c-z) for a,b,c in vertices],[],loops)
        for k in slots:
            mesh.materials.append(mats[k])
        mesh.polygons.foreach_set('material_index',indices)
        if mesh.validate(clean_customdata=False):
            raise ValueError(label+' 存在无效面')
        if 'Pond' in slots:
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        mesh.update()
        ob=bpy.data.objects.new(label,mesh)
        col.objects.link(ob)
        ob.parent=roots[title]
        ob.location=(x,y,z)
        ob['part']=label
    bpy.context.view_layer.update()
    print(len(groups),'meshes',sum(len(obj.data.polygons) for obj in sc.objects if obj.type=='MESH'),'faces')
    return roots


def export(roots, *, extras=False):
    def gltf(file):
        result=bpy.ops.export_scene.gltf(filepath=str(DEST/(file+'.glb')),export_format='GLB',
           use_selection=True,export_yup=True,export_extras=True,export_animations=False,
           export_cameras=False,export_lights=False,check_existing=False)
        assert 'FINISHED' in result
    bpy.ops.object.select_all(action='SELECT')
    gltf('Lakeside')
    if not extras:
        bpy.ops.object.select_all(action='DESELECT')
        return
    # Unity 默认 FBX 导入会把 Blender 的东、北映至 -X、-Z。
    # 仅 FBX 预转半圈，与校园坐标一致，编辑源文件与 GLB 保持原朝向。
    transforms={root:root.matrix_world.copy() for root in roots.values()}
    try:
        for root,transform in transforms.items():
            root.matrix_world=Matrix.Rotation(pi,4,'Z') @ transform
        bpy.context.view_layer.update()
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(DEST/'Lakeside.fbx'),
            use_selection=True,object_types={'MESH','EMPTY'},apply_unit_scale=True,
            apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',
            bake_anim=False,add_leaf_bones=False,use_triangles=True,check_existing=False)
    finally:
        for root,transform in transforms.items():
            root.matrix_world=transform
        bpy.context.view_layer.update()
    for name,root in roots.items():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in [root,*root.children]:
            ob.select_set(True)
        gltf(PARTS[name])
    bpy.ops.object.select_all(action='DESELECT')


def studio(sc):
    col=collection(sc.collection,'展示用灯光与底板')
    sc.world=world=bpy.data.worlds.new('湖畔天光')
    world.use_nodes=True
    sky=world.node_tree.nodes['Background']
    sky.inputs['Color'].default_value=(.63,.774,.96,1)
    sky.inputs['Strength'].default_value=.88
    sun=bpy.data.lights.new('午后阳光','SUN')
    sun.energy=3.46
    sun.color=(1,.915,.806)
    sun.angle=radians(7.4)
    obj=bpy.data.objects.new('午后阳光',sun)
    obj.location=(-100,-90,125)
    obj.rotation_euler=Vector((.72,.75,-1.14)).to_track_quat('-Z','Y').to_euler()
    col.objects.link(obj)
    for x,y,z,power,r in [(0,-2.8,3.76,420,4),(0,4.8,3.71,560,5),
                          (6.9,7,3.56,180,3),(-6.9,7,3.56,180,3),
                          *[(x,13.48,14.53,49,2) for x in range(24,70,5)]]:
        lamp=bpy.data.lights.new('漫射补光','AREA')
        lamp.energy=power
        lamp.size=r
        lamp.color=(1,.875,.74)
        spot=bpy.data.objects.new(lamp.name,lamp)
        spot.location=(x,y,z)
        col.objects.link(spot)
    mesh=bpy.data.meshes.new('展台')
    mesh.from_pydata([(-1e3,-1e3,0),(1e3,-1e3,0),(1e3,1e3,0),(-1e3,1e3,0)],[],[(0,1,2,3)])
    mat=material('暖灰底板','#E7E9E6')
    mesh.materials.append(mat)
    obj=bpy.data.objects.new('仅供渲染的底板',mesh)
    obj.location.z=-3.115
    obj.display_type='WIRE'
    obj.hide_select=True
    col.objects.link(obj)


def cameras(sc):
    col=collection(sc.collection,'相机 · 时间轴逐帧切换')
    sc.frame_start=1
    sc.frame_end=len(VIEWS)
    for i,(key,name,eye,look,lens) in enumerate(VIEWS,1):
        data=bpy.data.cameras.new(name)
        data.clip_start=.045
        data.clip_end=1800
        data.sensor_width=36
        data.sensor_fit='HORIZONTAL'
        if lens<0:
            data.type='ORTHO'
            data.ortho_scale=-lens
        else:
            data.lens=lens
        cam=bpy.data.objects.new(f'{i:02} {name}',data)
        col.objects.link(cam)
        cam.location=eye
        if eye[:2]!=look[:2]:
            cam.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        sc.timeline_markers.new(name,frame=i).camera=cam
        if i==1:
            sc.camera=cam
    sc.frame_set(1)
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
            space.overlay.show_overlays=False
            space.clip_end=2500
            space.camera=sc.camera
            view=space.region_3d
            view.view_location=VIEWS[0][3]
            view.view_distance=115
            view.view_perspective='CAMERA'


def main():
    assert bpy.app.background
    parser=argparse.ArgumentParser()
    parser.add_argument('--render',nargs='*',choices=[v[0] for v in VIEWS])
    parser.add_argument('--draft',action='store_true')
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--preview-only',action='store_true')
    modes.add_argument('--extras',action='store_true',help='额外导出四个单体 GLB 和组合 FBX')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    DEST.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    mats={k:finish(k,v) for k,v in PALETTE.items()}
    roots=build(sc,mats)
    if not args.preview_only:
        export(roots,extras=args.extras)
    surface_detail(mats)
    studio(sc)
    cameras(sc)
    cycles(sc)
    sc.cycles.samples=32
    sc.cycles.transparent_max_bounces=16
    sc.render.resolution_x,sc.render.resolution_y=2200,1375
    sc.render.filepath='//../../Preview/Lakeside/hero.jpg'
    if not args.preview_only:
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST/'Lakeside.blend'),compress=True,relative_remap=False)
    if args.render is None:
        return
    sc.render.use_persistent_data=True
    if args.draft:
        sc.cycles.samples=5
        sc.render.resolution_percentage=46
    for i,(key,*_) in enumerate(VIEWS,1):
        if args.render and key not in args.render:
            continue
        sc.frame_set(i)
        sc.render.resolution_y={'aerial':1450,'front':690,'lakeside':1190,'foyer':1130}.get(key,1375)
        sc.render.filepath=str(OUT/(key+'.jpg'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
