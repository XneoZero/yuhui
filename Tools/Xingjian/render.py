"""在 Blender 后台生成独立模型，追加 -- --render 则同时输出预览图。"""
from array import array
from pathlib import Path
from math import radians, pi
import sys
import argparse
import json
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEST=ROOT/'SourceArt'/'Xingjian'
PHOTOS=ROOT/'Preview'/'Xingjian'
sys.path[:0]=[str(HERE),str(HERE.parent/'Campus')]
from model import assemble, PALETTE
import arcade
from preview import cycles, material

# ID、视角名、相机、目标、焦距（负号为正交宽度）
VIEWS=[
    ('hero','西南鸟瞰',(-109,-64,54),(-3.8,.2,7.1),44),
    ('gate','东侧一层入口',(46.5,12.0,1.70),(29.1,17.0,4.27),34),
    ('back','东北鸟瞰',(125,101,70),(13,-3,8.7),39),
    ('west','操场侧立面',(-113,0,15.15),(0,0,15.15),-68.5),
    ('south','南立面',(14,-110,15.15),(14,0,15.15),-112),
    ('east','东立面',(110,-2,15.15),(0,-2,15.15),-69),
    ('north','北立面',(14,110,15.15),(14,0,15.15),-112),
    ('top','屋面俯视',(14,-1.85,130),(14,-1.85,0),-115),
    ('clock','钟楼与馆名',(-60,32.3,18.6),(-19.25,14.8,17.6),33),
    ('court','从操场看体艺馆',(-83,28,4.8),(-18,0,13.1),32),
    ('entrySE','东南入口与顶棚',(56,-21.8,2.42),(34,-13.85,3.52),33.5),
    ('links','东侧连廊与二层接桥',(115,-43,67),(42.5,-6.7,3.8),-79),
    ('portico','南门方向看东南门廊',(61,-54,20),(34,-14.7,3.75),59),
    ('bridge','通弘毅楼二层桥头',(55,-10,17),(36,17,4.45),48),
    ('westDoors','西侧上下两层入口',(-38,-19.55,4.06),(-18.2,-15.65,4.02),-15.4),
    ('passage','看台下的一层门',(-24.26,-17.44,1.52),(-18.20,-15.65,1.56),29),
    ('standDoor','二层看台门',(-25.1,-17.46,6.27),(-18.20,-15.65,6.25),31),
    ('northDoor','北门',(-16.6,41.2,2.34),(-12.45,27.45,1.96),42),
]

# 相机从场内看向两处转角，剖到栏杆以上以同时核对两层。
COURT_VIEWS=[
    ('courtNE','球场东墙北端入口',(-60,-42,32),(19.25,19.6,2.65),-22.0),
    ('courtSE','球场东南角',(-63,57,38),(16.25,-13.7,2.85),-24.0),
]

def group(name):
    c=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def finishes():
    result={}
    for k,hex_color in PALETTE.items():
        mat=material(k,hex_color)
        shader=mat.node_tree.nodes.get('Principled BSDF').inputs
        if k in ('clear','blue','shadow','glass'):
            shader['Roughness'].default_value=.245
            shader['Metallic'].default_value=.34
        if k=='mirror':
            shader['Metallic'].default_value=.96
            shader['Roughness'].default_value=.064
        if k=='clear':
            shader['Alpha'].default_value=.35
            mat.diffuse_color=(*mat.diffuse_color[:3],.35)
            mat.surface_render_method='BLENDED'
        if k in ('wood','oak','bronze','frame','gold','edge','ink','zinc','rim','roof','lead','seam'):
            shader['Roughness'].default_value=.48
            shader['Metallic'].default_value=.18 if k!='gold' else .47
        result[k]=mat
    return result

def model_scene(inside=False,cut=None,reference=False):
    pieces=assemble(inside,cut,reference).groups
    mats=finishes()
    groups={}
    for name,faces in pieces.items():
        if not faces:
            continue
        top=name.split(' / ')[0]
        if top not in groups:
            groups[top]=group(top)
        verts,polygons,order,indices,used={},[],{},array('i'),set()
        for k,points in faces:
            ids=tuple(verts.setdefault(tuple(round(u,6) for u in v),len(verts)) for v in points)
            if len(set(ids))<3:
                raise ValueError((name,points))
            sig=tuple(sorted(ids))
            if sig in used:
                continue
            used.add(sig)
            polygons.append(ids)
            indices.append(order.setdefault(k,len(order)))
        lo,hi=map(Vector,zip(*[(min(axis),max(axis)) for axis in zip(*verts)]))
        origin=(lo+hi)*.5
        origin.z=lo.z
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(v)-origin for v in verts],[],polygons)
        for k in order:
            mesh.materials.append(mats[k])
        mesh.polygons.foreach_set('material_index',indices)
        if mesh.validate(clean_customdata=False):
            raise ValueError(f'无效网格 {name}')
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        groups[top].objects.link(obj)
        obj.location=origin
        obj['part']=name
        obj.select_set(True)
    print('Parts:',len(pieces),'Faces:',sum(len(ob.data.polygons) for ob in bpy.context.scene.objects))
    if cut:
        return
    filename='Xingjian-Interior.glb' if inside else 'Xingjian.glb'
    result=bpy.ops.export_scene.gltf(filepath=str(DEST/filename),export_format='GLB',
        use_selection=True,export_extras=True,export_yup=True,export_animations=False,
        export_cameras=False,export_lights=False,check_existing=False)
    assert 'FINISHED' in result
    if not inside:
        # 以馆为同一原点，连廊既随单体交付，也能单独放入总场景。
        for obj in bpy.context.selected_objects:
            obj.select_set(obj.name.startswith('连廊 /'))
        result=bpy.ops.export_scene.gltf(filepath=str(DEST/'Xingjian-Links.glb'),export_format='GLB',
            use_selection=True,export_extras=True,export_yup=True,export_animations=False,
            export_cameras=False,export_lights=False,check_existing=False)
        assert 'FINISHED' in result
        data={'units':'m','axes':'east, north, up','origin_campus_ENU':[*arcade.ORIGIN,0],
              'sockets':list(arcade.sockets())}
        (DEST/'Xingjian-Links.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')

def studio(scene):
    col=group('展示用灯光与背景')
    # 预览用地面、灯光在模型导出后才加入场景。
    sky=(.57,.685,.85)
    paper=(.84,.855,.875)
    fill=(.52,.54,.55)
    scene.world=world=bpy.data.worlds.new('蓝灰天光')
    world.use_nodes=True
    nodes=world.node_tree.nodes
    link=world.node_tree.links.new
    mix=nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(*sky,1)
    rays=nodes.new('ShaderNodeLightPath')
    link(rays.outputs['Is Camera Ray'],mix.inputs[0])
    mix.location=(-420,260)
    rays.location=(-680,260)
    link(mix.outputs[0],nodes['Background'].inputs['Color'])
    light=bpy.data.lights.new('日光','SUN')
    light.energy=3.52
    light.angle=radians(8)
    light.color=(1,.925,.83)
    sun=bpy.data.objects.new('日光',light)
    sun.location=(-80,-40,95)
    col.objects.link(sun)
    def aim(sign):
        ray=Vector((sign*.90,sign*.47,-1.05)).normalized()
        sun.rotation_euler=ray.to_track_quat('-Z','Y').to_euler()
        mix.inputs[2].default_value=(*(fill[i]+paper[i]*(sky[i]-ray.z*light.energy*light.color[i]/pi)
                                     for i in range(3)),1)
    aim(1)
    for z in (3.15,7.52):
        data=bpy.data.lights.new('门廊照明','AREA')
        data.shape='RECTANGLE'
        data.size=6
        data.size_y=3
        data.color=(1,.932,.81)
        data.energy=420
        lamp=bpy.data.objects.new('门廊照明',data)
        lamp.location=(24.5,17,z)
        col.objects.link(lamp)
    data=bpy.data.lights.new('入口内侧补光','AREA')
    data.shape='DISK'
    data.size=12
    data.energy=1350
    lamp=bpy.data.objects.new('入口内侧补光',data)
    lamp.location=(8,15,7.7)
    col.objects.link(lamp)
    for x,y,z,power in ((25.2,-17.62,3.35,460),(32.1,-16.9,3.91,325),(36.85,-12.5,3.91,250)):
        data=bpy.data.lights.new('东南门廊照明','AREA')
        data.shape='DISK'
        data.size=3.6
        data.energy=power
        data.color=(1,.935,.835)
        lamp=bpy.data.objects.new('东南门廊照明',data)
        lamp.location=(x,y,z)
        col.objects.link(lamp)
    for x,y,z,energy in ((-20.4,-15.7,3.83,270),(-15.8,-15.8,4.02,185),
                         (-16.0,-15.85,7.49,180),(-12.45,24.9,6.1,680)):
        data=bpy.data.lights.new('西北门补光','AREA')
        data.shape='DISK'
        data.size=3.4
        data.energy=energy
        data.color=(1,.96,.89)
        lamp=bpy.data.objects.new('西北门补光',data)
        lamp.location=(x,y,z)
        col.objects.link(lamp)
    mesh=bpy.data.meshes.new('投影底板')
    # 仅广场侧为低地面，给门前宽阶留出下落空间。展示底板不进 GLB。
    edge=arcade.OUTER
    mats=[(-1000,edge,-1000,1000,0),(edge,1000,-1000,arcade.SOUTH,0),
          (edge,1000,arcade.NORTH,1000,0),(edge,1000,arcade.SOUTH,arcade.NORTH,-.353)]
    mesh.from_pydata([(x,y,z) for a,b,s,n,z in mats for x,y in ((a,s),(b,s),(b,n),(a,n))],[],
                     [tuple(range(i,i+4)) for i in range(0,16,4)])
    base=bpy.data.objects.new('投影底板',mesh)
    base.location.z=-.007
    base.hide_select=True
    base.display_type='WIRE'
    col.objects.link(base)
    mat=material('投影底色','#F0F0F0')
    nodes=mat.node_tree.nodes
    shader=nodes['Principled BSDF'].inputs
    shader['Base Color'].default_value=(*paper,1)
    shader['IOR'].default_value=1
    shader['Emission Color'].default_value=(*fill,1)
    rays=nodes.new('ShaderNodeLightPath')
    rays.location=(-440,140)
    mat.node_tree.links.new(rays.outputs['Is Camera Ray'],shader['Emission Strength'])
    mesh.materials.append(mat)
    return aim

def cameras(scene):
    col=group('视角 · 时间轴逐帧切换')
    scene.frame_start,scene.frame_end=1,len(VIEWS)
    for i,(key,title,eye,center,lens) in enumerate(VIEWS,1):
        data=bpy.data.cameras.new(title)
        data.sensor_fit='HORIZONTAL'
        data.sensor_width=36
        data.clip_start,data.clip_end=.07,1800
        if lens<0:
            data.type='ORTHO'
            data.ortho_scale=-lens
        else:
            data.lens=lens
        cam=bpy.data.objects.new(f'{i:02} {title}',data)
        col.objects.link(cam)
        cam.location=eye
        if eye[:2]!=center[:2]:
            cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.timeline_markers.new(cam.name,frame=i).camera=cam
        if i==1:
            scene.camera=cam
    scene.frame_set(1)
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.camera=scene.camera
            space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
            space.overlay.show_overlays=False
            space.clip_end=2000
            view=space.region_3d
            view.view_location=VIEWS[0][3]
            view.view_distance=85
            view.view_perspective='CAMERA'

def main():
    if not bpy.app.background:
        raise SystemExit('请从 Blender 后台运行')
    parser=argparse.ArgumentParser()
    parser.add_argument('--render',nargs='*',metavar='ID')
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--inside',action='store_true')
    parser.add_argument('--slice',type=int,choices=(1,2))
    parser.add_argument('--corners',action='store_true',help='从球场看东北侧门和东南侧实墙')
    parser.add_argument('--court-only',action='store_true',
                        help='按用户提供的旧版一层机位出对照图，仅应用球场移位')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    missing=set(args.render or ())-{v[0] for v in VIEWS}
    if missing:
        parser.error(f'未定义的视角 {missing}')
    DEST.mkdir(parents=True,exist_ok=True)
    PHOTOS.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    if args.court_only:
        args.slice=1
    if args.corners:
        args.slice=2
        VIEWS[:]=COURT_VIEWS
    elif args.slice:
        cx,w=(5.5,60) if args.court_only else (10.85,67.6)
        VIEWS[:]=[(f'level{args.slice}',f'{args.slice} 层俯视',(cx,0,120),(cx,0,0),-w)]
    model_scene(args.inside or bool(args.slice),{1:1.35,2:6.0}.get(args.slice),args.court_only)
    aim=studio(scene)
    cameras(scene)
    cycles(scene)
    scene.render.resolution_x,scene.render.resolution_y=2000,1250
    scene.cycles.samples=28
    scene.render.filepath='//../../Preview/Xingjian/hero.jpg'
    if not args.slice:
        # 在 Blender 中使用空物体标记对接断面的完成面中心点。
        col=group('对接点 · 米')
        for socket in arcade.sockets():
            pin=bpy.data.objects.new(socket['name'],None)
            col.objects.link(pin)
            pin.location=socket['local_ENU']
            pin.empty_display_type='ARROWS'
            pin.empty_display_size=.58
            pin['campus_ENU']=socket['campus_ENU']
            pin['width']=socket['width']
        target='Xingjian-Interior.blend' if args.inside else 'Xingjian.blend'
        if args.inside:
            scene.render.filepath='//../../Preview/Xingjian/inside.jpg'
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST/target),compress=True,relative_remap=False)
    elif args.corners:
        scene.render.resolution_x,scene.render.resolution_y=1600,1000
    else:
        scene.render.resolution_x,scene.render.resolution_y=2000,2120
    if args.render is None and not args.slice:
        return
    if args.draft:
        scene.render.resolution_percentage=55
        scene.cycles.samples=5
    scene.render.use_persistent_data=True
    for i,(key,*_) in enumerate(VIEWS,1):
        if args.render and key not in args.render:
            continue
        scene.frame_set(i)
        for obj in scene.objects:
            if obj.name.startswith('连廊 /'):
                obj.hide_render=key in ('gate','entrySE','level1','level2')
            if obj.name.startswith('高看台 /'):
                obj.hide_render=key=='westDoors' and '架空平台' not in obj.name
        aim(-1 if key in ('east','back','gate','north','links','entrySE','portico','bridge','northDoor') else 1)
        if key in ('links','entrySE','portico','bridge'):
            bpy.data.objects['日光'].rotation_euler=Vector((-.90,.47,-1.05)).to_track_quat('-Z','Y').to_euler()
        if key=='courtSE':
            bpy.data.objects['日光'].rotation_euler=Vector((.90,-.47,-1.05)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(PHOTOS/(key+'.jpg'))
        if args.court_only:
            scene.render.resolution_x,scene.render.resolution_y=850,901
            scene.render.image_settings.file_format='PNG'
            scene.render.filepath=str(PHOTOS/'court-aligned.png')
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
