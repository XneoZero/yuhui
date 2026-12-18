"""东南侧看二层，追加 -- --first 可看一层。标注仅用于展示图。"""
from pathlib import Path
from math import sin, cos, tau
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render import PHOTOS, model_scene, studio, cycles, group
from layout import east_rooms, walls, DECK


def flat_material(name, linear):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    emitter = nodes.new("ShaderNodeEmission")
    emitter.inputs[0].default_value = (*linear, 1)
    mat.node_tree.links.new(emitter.outputs[0], nodes["Material Output"].inputs[0])
    return mat


def anchors(first):
    height = .035 if first else DECK + .035
    for name, north, south, _ in east_rooms(0 if first else 1)[-2:]:
        # 首层展示时东侧窗墙更高，引线落点稍向走廊侧挪，露出地坪。
        yield name, Vector((24.34 if first else 25.67, (north + south) / 2, height)), False
    if first:
        for name, axis, north, left, right, _ in walls(0):
            if axis == "x" and name in ("西会议室", "东会议室"):
                yield name, Vector(((left+right)/2, (north-27.1)/2, height)), True


def room_names(cam, first):
    col = group("展示用房间标注")
    ink = flat_material("标注底色", (.014, .073, .079))
    white = flat_material("标注文字", (2.65, 2.65, 2.57))
    font = bpy.data.fonts.load("C:/Windows/Fonts/msyhbd.ttc")
    rot = cam.rotation_euler.to_quaternion()
    origin = cam.location

    def add(name, data, mat, pos):
        obj = bpy.data.objects.new(name, data)
        col.objects.link(obj)
        data.materials.append(mat)
        obj.location = origin + rot @ pos
        obj.rotation_euler = cam.rotation_euler
        obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False
        return obj

    def polygon(name, points, depth, mat):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x, y, 0) for x, y in points], [], [tuple(range(len(points)))])
        add(name, mesh, mat, Vector((0, 0, depth)))

    for name, anchor, left in anchors(first):
        x, y, _ = rot.inverted() @ (anchor - origin)
        # 南侧会议室的引线朝左，东侧房间的引线朝下。
        if left:
            cx, cy = -35.7, y
            polygon(name, [(cx,y-.053),(x,y-.053),(x,y+.053),(cx,y+.053)], -4, white)
        else:
            cx, cy = x, y - 7.84
            polygon(name, [(x-.053,cy),(x+.053,cy),(x+.053,y),(x-.053,y)], -4, white)
        for r, color, z in ((.34, white, -3.9),(.225, ink, -3.8)):
            disk = [(x+r*cos(tau*i/48),y+r*sin(tau*i/48)) for i in range(48)]
            polygon(name, disk, z, color)
        polygon(name, [(cx-3.52,cy-1.20),(cx+3.52,cy-1.20),
                       (cx+3.52,cy+1.20),(cx-3.52,cy+1.20)], -3.7, ink)
        text = bpy.data.curves.new(name, type="FONT")
        text.font, text.body = font, name
        text.align_x, text.align_y = "CENTER", "CENTER"
        label = add(name, text, white, Vector((cx, cy, -3.6)))
        bpy.context.view_layer.update()
        scale = 5.44 / label.dimensions.x
        label.scale = (scale,) * 3
        box = [Vector(p) for p in label.bound_box]
        label.location -= rot @ ((min(v.y for v in box) + max(v.y for v in box)) *
                                 .5 * scale * Vector((0, 1, 0)))


if __name__ == "__main__":
    if not bpy.app.background:
        raise SystemExit("请从 Blender 后台运行")
    first = "--" in sys.argv and "--first" in sys.argv[sys.argv.index("--")+1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    # 一层展示图切在首层门楣和篮板上方。量图用的水平剖面仍在 1.35 米。
    model_scene(True, 4.16 if first else 6.0)
    for obj in scene.objects:
        # 标注图优先看室内。完整顶棚和连廊在入口、连廊视角中显示。
        if obj.name.startswith(("连廊 /","东南门廊 / 平顶","东南门廊 / 深灰")):
            obj.hide_render=True
        if first and obj.name.startswith("高看台 /"):
            obj.hide_render=True
    studio(scene)(-1)
    cycles(scene)
    scene.render.resolution_x, scene.render.resolution_y = 1900, 1390
    scene.cycles.samples = 40
    data = bpy.data.cameras.new("一层剖视" if first else "二层剖视")
    cam = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    data.type, data.ortho_scale, data.clip_end = "ORTHO", 94 if first else 99, 1800
    center = Vector((6.6, -.45, 2.75)) if first else Vector((2.9, -.6, 2.35))
    cam.location = center + Vector((93,-44,96))
    cam.rotation_euler = (center-cam.location).to_track_quat("-Z", "Y").to_euler()
    room_names(cam, first)
    scene.render.filepath = str(PHOTOS/("ground.jpg" if first else "classrooms.jpg"))
    bpy.ops.render.render(write_still=True)
