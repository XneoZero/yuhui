"""Blender 5.3 后台导出及渲染。单体使用绝对坐标，另将相邻的弘毅楼放入独立场景。"""
from pathlib import Path
import argparse, sys
from array import array
from math import radians
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEST=ROOT/'SourceArt'/'Academies'
OUT=ROOT/'Preview'/'Academies'
sys.path[:0]=[str(HERE),str(HERE.parent/'Campus')]
from academies import assemble
from structure import PALETTE
from preview import cycles,material
import approach,garden

def group(parent,name):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c

def finish(key,color):
    mat=material(key,color)
    shader=mat.node_tree.nodes['Principled BSDF'].inputs
    if key in ('Glass','Clear','Smoke'):
        a={'Glass':.49,'Clear':.20,'Smoke':.74}[key]
        mat.surface_render_method='BLENDED'
        mat.diffuse_color=(*mat.diffuse_color[:3],a)
        shader['Alpha'].default_value=a
        shader['Roughness'].default_value=.21
        shader['Metallic'].default_value=.33
    elif key in ('Gold','Chrome','Brass','Steel','Screen','Roof','Rail','Seam'):
        shader['Metallic'].default_value=.41 if key!='Gold' else .57
        shader['Roughness'].default_value=.42 if key!='Gold' else .26
    if key in ('RoomLamp','Lamp','Gold'):
        shader['Emission Color'].default_value=mat.diffuse_color
        shader['Emission Strength'].default_value={'RoomLamp':4.4,'Gold':.21,'Lamp':1.6}[key]
    return mat

def add(parent,groups,palette):
    mats={k:finish(k,v) for k,v in palette.items()}
    cols={}
    for name,faces in groups.items():
        col=name[1]
        if col not in cols:
            cols[col]=group(parent,col+' · '+('室外','首层','二层','三层','四层','屋顶')[int(col)])
        index,slots,seen,loops,ids={},{},set(),[],array('i')
        for mat,ps in faces:
            face=tuple(index.setdefault(p,len(index)) for p in ps)
            key=frozenset(face)
            if len(key)<3 or key in seen:
                continue
            seen.add(key)
            loops.append(face)
            ids.append(slots.setdefault(mat,len(slots)))
        mesh=bpy.data.meshes.new(name)
        xs,ys,zs=zip(*index)
        x,y,z=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs)
        mesh.from_pydata([(a-x,b-y,c-z) for a,b,c in index],[],loops)
        for mat in slots:
            mesh.materials.append(mats[mat])
        mesh.polygons.foreach_set('material_index',ids)
        mesh.validate(clean_customdata=False)
        mesh.update()
        assert not mesh.validate(clean_customdata=False),name
        ob=bpy.data.objects.new(name,mesh)
        ob.location=(x,y,z)
        cols[col].objects.link(ob)
    return list(parent.all_objects)

def export_glb(objects,key):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    result=bpy.ops.export_scene.gltf(filepath=str(DEST/(key+'.glb')),export_format='GLB',
          use_selection=True,export_yup=True,export_animations=False,export_lights=False,
          export_cameras=False,export_tangents=False,check_existing=False)
    assert 'FINISHED' in result
    bpy.ops.object.select_all(action='DESELECT')

def backdrop(sc):
    parent=group(sc.collection,'对景 · 弘毅楼与桥下庭院')
    add(parent,approach.surroundings(),PALETTE|garden.PALETTE)
    # 用同一坐标系下已有的弘毅楼，去掉它的短桥头，由书院侧提供完整桥段。
    path=DEST.parent/'Hongyi'/'Hongyi.blend'
    with bpy.data.libraries.load(str(path),link=False) as (data,out):
        out.objects=[s for s in data.objects if ' / ' in s and not s.startswith('连廊')]
    col=group(parent,'弘毅楼')
    for obj in out.objects:
        if obj.type!='MESH':
            continue
        obj.animation_data_clear()
        obj.hide_viewport=obj.hide_render=False
        obj.name='F0_'+obj.name
        col.objects.link(obj)
    assert len(col.objects)>20
    # 只读复用校园生成器的远景。西侧折桥仅在两座书院的合景里出现。
    import generate,routes
    sys.path.insert(0,str(HERE.parent/'Hongyi'))
    import unity_links
    campus=generate.assemble()
    unity_links._library(campus)
    campus.group('书院对景')
    unity_links._return_bridge(campus,-1)
    routes.balcony(campus,'Xingzhi','class')
    for edge in routes.LINKS:
        if edge[-2:] in (('Library','Xingzhi'),('Hongyi','Mingde')):
            routes.bridge(campus,*edge)
    def original(key):
        return [(mat,[(x,z,y) for x,y,z in pts[::-1]]) for mat,pts in campus.groups[key]]
    add(group(parent,'南面远景'),{'F0_明德演艺厅':original('Mingde')},campus.palette)
    add(group(sc.collection,'总图 · 既有北侧建筑'),{
        'F0_行知书院':original('Xingzhi'),'F0_图书馆':original('Library'),
        'F0_场馆与平台连接段':original('书院对景')},campus.palette)
    return list(parent.all_objects)

def studio(sc,center):
    col=group(sc.collection,'展示 · 地面及日照')
    def light(name,kind,pos,power,color,size):
        data=bpy.data.lights.new(name,kind)
        data.energy=power
        data.color=color
        if kind=='AREA':
            data.shape='DISK'
            data.size=size
        else:
            data.angle=radians(size)
        obj=bpy.data.objects.new(name,data)
        obj.location=pos
        col.objects.link(obj)
        return obj
    x,y=center
    sun=light('西北日光','SUN',(x-90,y+72,115),4.35,(1,.91,.785),8)
    sun.rotation_euler=Vector((.86,-.50,-1.10)).to_track_quat('-Z','Y').to_euler()
    for dx in (2.56,7.56):
        for dy in (-22.68,-28.08):
            light('教室','AREA',(x+dx,y+dy,8.54),168,(1,.97,.93),4)
    for i in range(6):
        light('外廊','AREA',(x-17+i*6.8,y-18.15,8.38),128,(1,.97,.90),2.6)
    sc.world=bpy.data.worlds.new('天光')
    sc.world.use_nodes=True
    sky=sc.world.node_tree
    mix=sky.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.74,.88,1.08,1)
    mix.inputs[2].default_value=(2.02,2.22,2.40,1)
    lp=sky.nodes.new('ShaderNodeLightPath')
    sky.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0])
    sky.links.new(mix.outputs[0],sky.nodes['Background'].inputs[0])
    mesh=bpy.data.meshes.new('底板')
    mesh.from_pydata([(-700,-700,0),(700,-700,0),(700,700,0),(-700,700,0)],[],[(0,1,2,3)])
    mat=material('米灰背景','#E8E4DB')
    node=mat.node_tree.nodes['Principled BSDF'].inputs
    node['Emission Color'].default_value=(.48,.53,.60,1)
    ray=mat.node_tree.nodes.new('ShaderNodeLightPath')
    mat.node_tree.links.new(ray.outputs['Is Camera Ray'],node['Emission Strength'])
    mesh.materials.append(mat)
    obj=bpy.data.objects.new('投影地面',mesh)
    obj.location.z=-.047
    obj.hide_select=True
    obj.display_type='WIRE'
    col.objects.link(obj)
    return sun

def cameras(sc,f,views):
    col=group(sc.collection,'视角 · 按时间轴切换')
    sc.frame_start=1
    sc.frame_end=len(views)
    for i,(key,title,eye,aim,lens) in enumerate(views,1):
        cam=bpy.data.cameras.new(key)
        cam.sensor_fit='HORIZONTAL'
        cam.sensor_width=36
        cam.clip_start=.035
        cam.clip_end=1400
        if lens<0:
            cam.type='ORTHO'
            cam.ortho_scale=-lens
        else:
            cam.lens=lens
        ob=bpy.data.objects.new(title,cam)
        col.objects.link(ob)
        ob.location=f.base.at(*eye)
        target=Vector(f.base.at(*aim))
        if aim[:2]!=eye[:2]:
            ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
        sc.timeline_markers.new(title,frame=i).camera=ob
        if i==1:
            sc.camera=ob
    sc.frame_set(1)
    for a in bpy.context.screen.areas if bpy.context.screen else []:
        if a.type=='VIEW_3D':
            s=a.spaces.active
            s.camera=sc.camera
            s.shading.color_type='MATERIAL'
            s.overlay.show_extras=False
            s.overlay.show_floor=False
            s.region_3d.view_location=f.base.at(0,0,9)
            s.region_3d.view_distance=98
            s.region_3d.view_perspective='CAMERA'
            s.clip_end=1500


def window_views(f):
    z=f.floors[0]
    eye=(.38,16.60,z+1.68)
    target=(.0,19.29,z+1.83)
    return [('Slider','内廊双轨推拉窗 · 关闭',eye,target,16.8),
            ('Open','内廊双轨推拉窗 · 开启',eye,target,16.8)]


def window_frames(scene,parts):
    # 与查看页共用同一组四个活动物体。最后两个书签显示关窗和开窗。
    from wings import SLIDE
    sashes=[ob for ob in parts if '翼推拉窗' in ob.name]
    assert len(sashes)==4
    for ob in sashes:
        ob.keyframe_insert(data_path='location',index=0,frame=scene.frame_end-1)
        ob.location.x+=SLIDE*(-1 if '左扇' in ob.name else 1)
        ob.keyframe_insert(data_path='location',index=0,frame=scene.frame_end)
    scene.frame_set(1)


def classroom_lights(sc,f):
    """整栋近景的补光。仅在内廊的两个相机书签开启。"""
    col=group(sc.collection,'展示 · 首层内廊窗')
    for x,y in [(-1.68,22.6),(1.68,22.6),(-1.68,27.3),(1.68,27.3),(0,17.53)]:
        data=bpy.data.lights.new('首层补光','AREA')
        data.shape='DISK'
        data.size=2.7
        data.color=(1,.97,.94)
        ob=bpy.data.objects.new(data.name,data)
        ob.location=f.base.at(x,y,4.46)
        col.objects.link(ob)
        for frame,value in ((sc.frame_end-2,0.),(sc.frame_end-1,190.)):
            data.energy=value
            data.keyframe_insert(data_path='energy',frame=frame)
    sc.frame_set(1)


def make(key,args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    f=assemble(key!='Chengyi')
    context=key=='Link'
    parts=add(group(sc.collection,f.title),f.groups,f.palette)
    if context:
        objects=backdrop(sc)
        other=assemble(False)
        add(group(sc.collection,other.title),other.groups,other.palette)
        views=[('D16','朝南 · 左博雅右弘毅',(-42.30,19.60,14.85),(-42.30,-20,9.5),21.85),
               ('Steps','入口 · 西面台阶',(-41,5.75,4.2),(-32.4,-7.6,1.75),18.65),
               ('Links','楼间交通 · 朝南俯视',(-44,5,72),(-44,-10,0),-68),
               ('Threshold','首层 · 折向通道',(-47,-14.15,1.7),(-32.4,-16.5,2),22),
               ('Pair','总览 · 西诚意东博雅',(-90.75,-231,176),(-90.75,-16,7),-306)]
    else:
        views=[('Overview','西北鸟瞰',(-88,75,61),(-4 if f.boya else 1,0,10),-119),
               ('North','自北望南',(0,112,12),(0,0,8.3),37),
               ('West','西侧立面',(-101,51,6.9),(-22,1,9.2),34),
               ('Court','临院回廊',(16.6,-13,9.5),(-4,15,8.5),20),
               ('Gallery','南翼二层',(-18.25,-18.15,6.65),(-3,-18.4,6.71),21),
               ('Class','二层教室',(9.49,-26.78,6.76),(.1,-25.4,6.51),19),
               ('Plan','二层剖切俯视',(-4,0,106),(-4,0,0),-136),
               ('Sign','竖匾与退廊',(64*f.sign,44,10),(30*f.sign,15,10),33),
               ('South','自南望北',(0,-112,12),(0,0,8.3),37),
               ('Screens','南立面 · 一二层窗墙',(-5.4,-41.5,3.9),(0,-31.3,4.15),30),
               ('NorthScreens','北立面 · 一二层窗墙',(5.4,41.5,3.9),(0,31.3,4.15),30),
               *window_views(f)]
    if not args.draft:
        export_glb(objects if context else parts,'Context' if context else key)
    sun=studio(sc,f.center)
    cameras(sc,f,views)
    if not context:
        window_frames(sc,parts)
        classroom_lights(sc,f)
        for ob in parts:
            if ob.name[1] in '345':
                for frame in (1,7,8):
                    ob.hide_viewport=ob.hide_render=frame==7
                    for prop in ('hide_viewport','hide_render'):
                        ob.keyframe_insert(data_path=prop,frame=frame)
        sc.frame_set(1)
    cycles(sc)
    sc.cycles.samples=6 if args.draft else 18
    sc.cycles.diffuse_bounces=3
    sc.cycles.max_bounces=6
    sc.cycles.transparent_max_bounces=12
    sc.render.resolution_percentage=48 if args.draft else 100
    sc.render.resolution_x,sc.render.resolution_y=1920,1080
    sc.render.filepath=f'//../../Preview/Academies/{key}_{views[0][0]}.jpg'
    bpy.context.preferences.filepaths.save_version=0
    if not args.draft:
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(key+'.blend')),compress=True,relative_remap=False)
    if args.views is None:
        return
    sc.render.use_persistent_data=True
    for i,(v,*_) in enumerate(views,1):
        if args.views and v not in args.views:
            continue
        sc.frame_set(i)
        direction=(.86,-.50,-1.10)
        if v in ('South','Screens'):
            direction=(.72,.63,-1.15)
        if v=='Sign' and f.boya:
            direction=(-.96,-.51,-1.1)
        if v in ('D16','Steps','Threshold'):
            direction=(.52,-.32,-1.56)
        sun.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=str((Path(args.draft) if args.draft else OUT)/(key+'_'+v+'.jpg'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('仅在 Blender 后台运行')
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',nargs='*')
    parser.add_argument('--keys',nargs='+',default=['Boya','Chengyi','Link'])
    parser.add_argument('--draft')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    DEST.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    for key in args.keys:
        make(key,args)
