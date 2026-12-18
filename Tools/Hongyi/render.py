"""弘毅楼独立模型和相机。仅在 Blender 后台运行。

blender --background --factory-startup --python Tools/Hongyi/render.py
追加 -- --render 输出所有视图，或在 --render 后用空格列出所需的视图 ID。
生成的 .blend 可用时间轴逐帧切换视角。手工调整前请另存到其他文件。
"""

import argparse
import json
from math import pi, radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "SourceArt" / "Hongyi"
PREVIEW = ROOT / "Preview" / "Hongyi"
sys.path[:0] = [str(HERE), str(HERE.parent / "Campus")]
from model import assemble
from preview import add_mesh, cycles, material


def collection(scene, name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def architecture(scene, model):
    """沿用校园的坐标、面绕序和材质，每个部件在其自身底面中心设置原点。"""
    finishes = {k: material(k, v) for k, v in model.palette.items()}
    glass = finishes["LobbyGlass"]
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .23
    glass.diffuse_color = (*glass.diffuse_color[:3], .23)
    glass.surface_render_method = "BLENDED"
    # 正面三排窗带的反光和底色比回廊内窗深，仍能透过玻璃辨认教室。
    south = finishes["HySouthGlass"]
    shader = south.node_tree.nodes["Principled BSDF"].inputs
    shader["Alpha"].default_value = .56
    shader["Roughness"].default_value = .22
    shader["Metallic"].default_value = .27
    south.diffuse_color = (*south.diffuse_color[:3], .56)
    south.surface_render_method = "BLENDED"
    groups, parts = {}, {}
    for key, faces in model.groups.items():
        if not faces:
            continue
        group = key.partition("/")[0].strip()
        if group not in groups:
            groups[group] = collection(scene, group)
        add_mesh(groups[group], key, faces, finishes)
        obj = groups[group].objects[-1]
        # 紧邻的盒体可能共用整面。导出前去掉重复面，并验证写入的拓扑。
        obj.data.validate(clean_customdata=False)
        obj.data.update()
        if obj.data.validate(clean_customdata=False):
            raise ValueError(f"网格未通过检查 {key}")
        obj["part"] = key
        parts[key] = obj
    if not parts:
        raise ValueError("弘毅楼未生成任何网格")
    return parts


def export_glb(parts, path):
    # 先导出所有分组，再添加展示用地面、相机、照明和可见性关键帧。
    for obj in parts.values():
        obj.select_set(True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_extras=True, export_yup=True, export_animations=False,
        export_cameras=False, export_lights=False, check_existing=False,
    )
    if "FINISHED" not in result:
        raise RuntimeError(f"GLB 导出失败 {path}")
    bpy.ops.object.select_all(action="DESELECT")


def studio(scene,views):
    stage = collection(scene, "展示 · 光照与背景")

    def light(name, kind, position, power, color, size):
        data = bpy.data.lights.new(name, kind)
        data.energy, data.color = power, color
        if kind == "AREA":
            data.shape, data.size = "DISK", size
        else:
            data.angle = radians(size)
        obj = bpy.data.objects.new(name, data)
        obj.location = position
        stage.objects.link(obj)
        return obj

    rays = Vector((.55, .68, -1.0)).normalized()
    sun = light("西南日光", "SUN", (-105, -45, 195), 3.6, (1, .92, .82), 10)
    sun.rotation_euler = rays.to_track_quat("-Z", "Y").to_euler()
    for name, xyz, watts, size in (
        ("校徽墙", (0, 60, 10.7), 2200, 6),
        ("西侧回廊", (-12, 59, 10.65), 1350, 6),
        ("东侧回廊", (12, 59, 10.65), 1350, 6),
        ("电子屏", (-17.5, 56.17, 6.6), 700, 4),
        ("乒乓球区", (-29.5, 61, 6.5), 750, 5),
        ("西架空层", (-29, 87, 6), 800, 6),
        ("东架空层", (29, 87, 6), 800, 6),
    ):
        light(name, "AREA", xyz, watts, (1, .95, .88), size)
    for x in (-27.35,27.35):
        for i in range(4):
            light("教室", "AREA", (x + (3.2 if x>0 else -3.2), 76.3+8.625*i, 10.98), 540, (1,.96,.9), 4)
        light("梯口", "AREA", (x, 61, 10.8), 440, (1,.96,.92), 4)
    for side in (-1,1):
        for x in (4.96,14.88):
            light("北翼教室", "AREA", (side*x,115.55,10.98), 590, (1,.96,.90), 4)
        light("一楼梯厅", "AREA", (side*24.8,111,6.95), 550, (1,.97,.93), 3)
        light("北梯休息平台", "AREA", (side*24.9,119.8,7.1), 290, (1,.97,.93), 2.4)
        light("二楼北廊", "AREA", (side*12,108.25,10.95), 315, (1,.97,.94), 3)

    # 室内补光随上一层楼板一起隐藏，剖面图使用原有日光。
    for tag,y in (("四层",14.91),("五层",18.81),("屋顶",22.91)):
        lamps=[]
        def lamp(x,z,watts,size):
            lamps.append(light("上层室内", "AREA",(x,z,y),watts,(1,.969,.933),size))
        for x in (-12.40,0,12.40):
            for z in (55.3,63.5):
                lamp(x,z,510,5)
        for s in (-1,1):
            for x,z,power,d in ((25.5,58,510,3),(30.5,63,510,4),(24.9,116.45,540,3),
                                (31,113,485,4),(14.88,115.5,485,4),(4.96,115.5,430,4),
                                (10,70.1,240,2.75),(10,108.3,240,2.75)):
                lamp(s*x,z,power,d)
        previous=None
        for frame,view in enumerate(views,1):
            hidden=tag in view["hide"]
            if hidden!=previous:
                for obj in lamps:
                    obj.hide_render=hidden
                    obj.keyframe_insert(data_path="hide_render",frame=frame)
                previous=hidden

    # 地平线两侧采用同一亮度。只有相机可见的射线获得暖白底色，
    # 漫反射和玻璃反射仍保留冷色天光，地面可接收楼体的自然投影。
    sky = (.74, .86, 1.0)
    paper = (.94, .87, .79)
    fill = (1.03, .99, .93)
    horizon = tuple(
        fill[i] + paper[i] * (sky[i] - rays.z * sun.data.energy * sun.data.color[i] / pi)
        for i in range(3)
    )
    world = scene.world = bpy.data.worlds.new("弘毅楼 · 天光")
    world.use_nodes = True
    nodes, link = world.node_tree.nodes, world.node_tree.links.new
    color = nodes.new("ShaderNodeMixRGB")
    color.location = (-520, 300)
    color.inputs[1].default_value = (*sky, 1)
    color.inputs[2].default_value = (*horizon, 1)
    light_path = nodes.new("ShaderNodeLightPath")
    light_path.location = (-800, 300)
    link(light_path.outputs["Is Camera Ray"], color.inputs[0])
    link(color.outputs[0], nodes["Background"].inputs["Color"])

    base = bpy.data.meshes.new("展示地面")
    base.from_pydata([(-4000, -4000, 0), (4000, -4000, 0),
                      (4000, 4000, 0), (-4000, 4000, 0)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new(base.name, base)
    floor.location.z = -.012
    floor.hide_select = True
    floor.display_type = "WIRE"
    stage.objects.link(floor)
    mat = bpy.data.materials.new("暖白底")
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*paper, 1)
    shader.inputs["IOR"].default_value = 1
    shader.inputs["Emission Color"].default_value = (*fill, 1)
    light_path = nodes.new("ShaderNodeLightPath")
    light_path.location = (-520, -50)
    link(light_path.outputs["Is Camera Ray"], shader.inputs["Emission Strength"])
    base.materials.append(mat)


def cameras(scene, views, parts):
    group = collection(scene, "视角 · 时间轴逐帧切换")
    scene.frame_start, scene.frame_end = 1, len(views)
    for frame, view in enumerate(views, 1):
        name = f"{frame:02} {view['name']}"
        camera = bpy.data.cameras.new(name)
        camera.sensor_fit, camera.sensor_width = "HORIZONTAL", 36
        camera.clip_start, camera.clip_end = .04, 5000
        if view["lens"]:
            camera.lens = view["lens"]
        else:
            camera.type = "ORTHO"
            camera.ortho_scale = view["span"]
        obj = bpy.data.objects.new(name, camera)
        group.objects.link(obj)
        obj.location = view["eye"]
        aim = Vector(view["target"]) - obj.location
        # 正俯视时，默认无旋转，图像向上为北。
        if aim.x or aim.y or aim.z > 0:
            obj.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
        scene.timeline_markers.new(name, frame=frame).camera = obj
        if frame == 1:
            scene.camera = obj

    for key, obj in parts.items():
        hidden = [key.startswith(tuple(v.get("hide", ()))) for v in views]
        if not any(hidden):
            continue
        # 首帧和每次改变可见性的帧，视口与渲染同步。
        for frame, hide in enumerate(hidden, 1):
            if frame > 1 and hide == hidden[frame - 2]:
                continue
            obj.hide_render = obj.hide_viewport = hide
            for prop in ("hide_render", "hide_viewport"):
                obj.keyframe_insert(data_path=prop, frame=frame)
    scene.frame_set(1)
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.camera = scene.camera
            space.clip_end = 5000
            space.shading.color_type = "MATERIAL"
            space.overlay.show_extras = False
            space.overlay.show_floor = False
            space.region_3d.view_location = views[0]["target"]
            space.region_3d.view_distance = 90
            space.region_3d.view_perspective = "CAMERA"


def main():
    if not bpy.app.background:
        raise RuntimeError("仅支持 Blender 后台运行，以免覆盖正在编辑的场景")
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", nargs="*", metavar="ID")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    views = json.loads((HERE / "views.json").read_text(encoding="utf-8-sig"))
    ids = {v["id"] for v in views}
    if not views or len(views) != len(ids):
        parser.error("视角列表为空或存在重复 ID")
    unknown = set(args.render or []) - ids
    if unknown:
        parser.error("未知视角 " + ", ".join(sorted(unknown)))

    model = assemble()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    parts = architecture(scene, model)
    SOURCE.mkdir(parents=True, exist_ok=True)
    export_glb(parts, SOURCE / "Hongyi.glb")
    studio(scene,views)
    cameras(scene, views, parts)
    cycles(scene)  # 与校园保持同一色彩管理，按 OPTIX、CUDA、CPU 依次选择。
    scene.cycles.samples = 12
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1125
    scene.render.filepath = f"//../../Preview/Hongyi/{views[0]['id']}.jpg"
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Hongyi.blend"),
                                compress=True, relative_remap=False)
    if args.render is None:
        return
    PREVIEW.mkdir(parents=True, exist_ok=True)
    scene.render.use_persistent_data = True
    frames = {v["id"]: (i,v) for i,v in enumerate(views,1)}
    for key in args.render or frames:
        frame,view = frames[key]
        scene.frame_set(frame)
        scene.render.filepath = str(PREVIEW / (view["id"] + ".jpg"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
