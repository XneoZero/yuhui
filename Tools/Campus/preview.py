"""从校园生成器制作可编辑的 Blender 模型和日间鸟瞰图。

在项目根目录执行
blender --background --factory-startup --python Tools/Campus/preview.py

输出会更新 SourceArt/Yuhui.blend 和 Preview/Yuhui.jpg，手动编辑前请另存副本。
命令末尾加 -- --views 同步更新立面、室内和漫游点预览。
"""

from array import array
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from generate import assemble


def material(name, color):
    def linear(channel):
        v = int(channel, 16) / 255
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4

    rgba = tuple(linear(color[i:i+2]) for i in (1, 3, 5)) + (1.0,)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = rgba
    inputs = mat.node_tree.nodes.get("Principled BSDF").inputs
    inputs["Base Color"].default_value = rgba
    if name in {"GymLight","MdLight","HallLight","RmLight","MdLED"}:
        inputs["Emission Color"].default_value = rgba
        inputs["Emission Strength"].default_value = 1.25 if name=="MdLED" else 4.0
    rough, metal = .76, .0
    if name in {"YhPane", "YhBlue", "YhReflect"}:
        rough, metal = .24, .22
    elif name in {"YhRoof", "YhZinc", "YhMetal", "YhFascia"}:
        rough, metal = .49, .16
    elif "water" in name.lower() or "lake" in name.lower():
        rough = .21
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    return mat


def add_mesh(collection, key, faces, materials):
    vertices, slots = {}, {}
    polygons, indices = [], array('i')
    for name, points in faces:
        # Unity 米制 Y 向上转换成 Blender Z 向上，同时补偿镜像后的面绕序。
        ids = [vertices.setdefault((x, z, y), len(vertices)) for x, y, z in reversed(points)]
        ids = tuple(dict.fromkeys(ids))
        if len(ids) < 3:
            continue
        polygons.append(ids)
        indices.append(slots.setdefault(name, len(slots)))
    if not polygons:
        return

    xs, ys, zs = zip(*vertices)
    origin = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
    ox, oy, oz = origin
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata([(x-ox, y-oy, z-oz) for x, y, z in vertices], [], polygons)
    for name in slots:
        mesh.materials.append(materials[name])
    mesh.polygons.foreach_set("material_index", indices)
    mesh.update()
    obj = bpy.data.objects.new(key, mesh)
    obj.location = origin
    collection.objects.link(obj)


def daylight(scene):
    # 柔和的冷色天光补足庭院和背阴处，阳光从西南落在建筑正立面。
    world = bpy.data.worlds.new("Yuhui Sky")
    scene.world = world
    world.use_nodes = True
    sky = world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (.65, .81, 1.0, 1.0)
    sky.inputs["Strength"].default_value = .81
    sun = bpy.data.lights.new("Afternoon", "SUN")
    sun.energy = 3.7
    sun.angle = radians(5.5)
    sun.color = (1, .89, .76)
    obj = bpy.data.objects.new(sun.name, sun)
    obj.location = (-240, -185, 280)
    obj.rotation_euler = Vector((.54, .65, -1.0)).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(obj)
    for name, p, watts, size in (
        ("会场", (14,131.5,3.0),450,5), ("心理教室",(15,114.5,14.4),520,5),
        ("美术教室",(-70,48,7.5),360,4), ("校徽墙",(0,60,6.6),1000,4),
        ("西侧屏幕",(-17.5,56.17,6.6),520,3),
        ("食堂西区",(127,246,7.1),1100,7), ("食堂东区",(161,246,7.1),1100,7),
        ("宿舍",(-193.5,257.8,13.63),320,3), ("教室",(-19.75,151.55,10),680,5),
        ("舞蹈室",(-88.6,27.8,7.9),630,5), ("合唱室",(-88.6,65.2,7.9),630,5),
        ("观众席",(77.5,42,12),4400,12), ("舞台",(77.5,60,10),3500,8),
        ("球场北",(-85,55,14),6000,10), ("球场南",(-85,38,14),6000,10)):
        light = bpy.data.lights.new(name,"AREA")
        light.energy,light.size = watts,size
        light.color = (1,.94,.84)
        fixture = bpy.data.objects.new(name,light)
        fixture.location = p
        scene.collection.objects.link(fixture)


def aerial_view(scene):
    camera = bpy.data.cameras.new("South Gate")
    camera.lens = 74
    camera.sensor_width = 36
    camera.sensor_fit = 'HORIZONTAL'
    camera.clip_start, camera.clip_end = 1, 5000
    obj = bpy.data.objects.new(camera.name, camera)
    scene.collection.objects.link(obj)
    scene.camera = obj
    pitch = radians(48)
    target = Vector((-42, 137, 2))
    obj.location = target + Vector((0, -cos(pitch), sin(pitch))) * 1080
    obj.rotation_euler = (target - obj.location).to_track_quat('-Z', 'Y').to_euler()
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.clip_end = 5000
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
            view.region_3d.view_location = target
            view.region_3d.view_distance = 400
            view.region_3d.view_perspective = 'CAMERA'


def cycles(scene):
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    scene.cycles.device = 'CPU'
    for backend in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, RuntimeError):
            continue
        if any(device.type == backend for device in prefs.devices):
            for device in prefs.devices:
                device.use = device.type == backend
            scene.cycles.device = 'GPU'
            break
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.sample_clamp_indirect = 4
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 96
    scene.render.filepath = '//../Preview/Yuhui.jpg'


def views(scene):
    # 与校门、操场的航拍方向相同，使用米制的 Blender 坐标 (东, 北, 高)。
    scene.cycles.samples = 16
    scene.render.resolution_x, scene.render.resolution_y = 1200, 675
    camera = scene.camera
    camera.data.clip_start, camera.data.clip_end = .12, 1100
    for name, source, target in (
        ('South', (0,-19,1.65), (0,2,4.85)),
        ('Field', (-164,75,1.65), (-116,75,8.8)),
        ('BackHill', (-215,60,1.65), (-215,250,11.65)),
        ('Main', (0,13,1.65), (0,51,9)),
        ('Lake', (0,208.6,3.45), (0,251,9)),
        ('StoneBridge', (11,209.25,3.45), (0,222,4.1)),
        ('Canteen', (142,245.45,5.3), (127,246.5,4.74)),
        ('Trays', (139.6,250.65,5.16), (134,253,4.13)),
        ('TheatreDoor', (77.5,1,1.65), (77.5,14,3.75)),
        ('Courtside', (-74.68,39,10.6), (-89,50,3.2)),
        ('TrackElevation', (-244,87,27), (-107,87,13)),
        ('GateElevation', (0,-76,33), (0,48,16)),
        ('Courtyard', (2.2,77.8,1.65), (-15,88.8,4.5)),
        ('WestWing', (-45,75,14.3), (-40,119,12.3)),
        ('EastWing', (47,131.5,13), (47.5,109,8.6)),
        ('Arcade', (68.5,120.05,1.9), (53,121.3,1.6)),
        ('Entry', (0,31,1.65), (0,50,3.8)),
        ('Dorm', (-193.5,254.3,12.45), (-193.5,260,12.1)),
        ('Classroom', (-14.85,150.05,8.5), (-23.75,151.3,8.03)),
        ('Dance', (-87,25.8,6.3), (-94,29.9,6.3)),
        ('Choir', (-90.5,67.25,6.3), (-94.4,63.3,5.64)),
        ('GymScreen', (-82,46.5,1.71), (-98.8,46.5,6)),
        ('GymGallery', (-76.1,60,6.72), (-86,39.9,3.6)),
        ('GymExterior', (-48,27,23), (-55,62,6.5)),
        ('GymLink', (-37.8,64,9.15), (-66.85,64,6.3)),
        ('Chengyi', (-135,177,9.8), (-116.65,144.5,9.0)),
        ('Motto', (89,194,1.65), (79,194,1.9)),
        ('Benyue', (113,196,1.65), (116,208,2.05)),
        ('Deck', (-39,130,20), (0,132,7.4)),
        ('Skywalk', (44,99,13.8), (48,109,6.2)),
        ('LakeBridge', (-5,205,3.45), (-38,205,3.45)),
        ('LakeGallery', (190,213,58), (0,222,4.2)),
        ('DormEntry', (0,229,3.98), (0,242,5.9)),
        ('TableTennis', (-28,65,1.65), (-33,65,1.5)),
        ('Lobby', (0,54.5,1.65), (0,65.5,3.4)),
        ('Display', (-11.0,56.17,1.65), (-21.5,56.17,3.3)),
        ('Gym', (-89,58,1.76), (-85,39,4.9)),
        ('Theatre', (77.5,37.25,3.53), (77.5,66,5.7)),
        ('Red', (-68,170,1.65), (-68,182,3.15)),
        ('Grey', (-241,263,8.25), (-241,275,9.45)),
        ('Dining', (94,278,10), (112,271,9)),
        ('Terraces', (-335,129,71), (-106,260,17)),
        ('Meeting', (9,131.5,1.65), (20,131.5,1.6)),
        ('Psychology', (9.4,114.5,13.15), (15,117,12.8)),
        ('Art', (-69.9,53.6,6.35), (-70,43,5.9)),
    ):
        camera.data.lens = 27 if name.endswith('Elevation') else 17 if name in ('Art','Psychology','Classroom','Dorm','Choir','Dance') else 21.5
        if name == 'BackHill':
            camera.data.lens = 39
        if name == 'GymGallery':
            camera.data.lens = 17
        if name in ('StoneBridge','LakeGallery'):
            camera.data.lens = 30
        camera.location = source
        camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(ROOT / 'Preview' / (name + '.jpg'))
        bpy.ops.render.render(write_still=True)

    # 正交俯视，图像竖直中线穿过南门、教学楼、拱桥及两栋宿舍之间的通道。
    camera.data.type = 'ORTHO'
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.ortho_scale = 354
    camera.location = (0, 148, 500)
    camera.rotation_euler = (0, 0, 0)
    scene.render.resolution_x, scene.render.resolution_y = 1260, 1770
    scene.render.filepath = str(ROOT / 'Preview' / 'Axis.jpg')
    bpy.ops.render.render(write_still=True)


def main():
    if not bpy.app.background:
        raise RuntimeError("请在 Blender 后台模式执行，以免重置交互编辑中的场景。")
    model = assemble()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    campus = bpy.data.collections.new("Yuhui")
    scene.collection.children.link(campus)
    materials = {name: material(name, color) for name, color in model.palette.items()}
    for key, faces in model.groups.items():
        add_mesh(campus, key, faces, materials)
    daylight(scene)
    aerial_view(scene)
    cycles(scene)
    for folder in ("SourceArt", "Preview"):
        (ROOT / folder).mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "SourceArt/Yuhui.blend"),
                                compress=True, relative_remap=False)
    bpy.ops.render.render(write_still=True)
    if '--views' in sys.argv:
        views(scene)


if __name__ == "__main__":
    main()
