"""Blender 后台渲染首层彩色剖切俯视图，北朝上，术语及坐标与书院单体一致。

剖高取首层完成面以上 1.30 米。四角楼梯及外阶以完整首层投影显示。
只在内存中构建临时场景，不读写 Blender 源文件及 Unity 资产。
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from floorstudy import assemble
from render import add, group, cycles, studio

OUT = HERE.parents[1] / 'Preview' / 'Academies' / 'FirstFloor'


def clipped(points, h):
    out = []
    p = points[-1]
    for q in points:
        if (p[2] < h) != (q[2] < h):
            t = (h - p[2]) / (q[2] - p[2])
            out.append((p[0] + t*(q[0]-p[0]), p[1] + t*(q[1]-p[1]), h))
        if q[2] < h:
            out.append(q)
        p = q
    return out


def planes(f):
    # 楼板、室外及楼梯保留原形。窗口以上的灯具、梁、楼板和整片树冠退出投影。
    cut = f.floors[0] + 1.30
    for name, faces in f.groups.items():
        if name.startswith('F0_') or (name.startswith('F1_') and '折返梯' in name):
            yield name, faces
            continue
        if not (name.startswith('F1_') or '露天连廊' in name):
            continue
        result = []
        for i, (mat, ps) in enumerate(faces):
            ps2 = clipped(ps, cut)
            if len(ps2) >= 3:
                result.append((mat, ps2))
            # Space.prism 按底、顶、侧面顺序输出。只为穿过剖面的竖直棱柱补断面。
            if i == 0 or len(ps) != 4 or min(p[2] for p in ps) <= cut:
                continue
            prev, base = faces[i-1]
            if prev != mat or len(base) != 4 or max(p[2] for p in base) >= cut:
                continue
            if not all(p[:2] == q[:2] for p, q in zip(reversed(base), ps)):
                continue
            tint = {'Glass':'CutGlass', 'Clear':'CutGlass', 'Oak':'CutOak',
                    'Timber':'CutOak', 'Brass':'CutOak', 'Board':'Board'}.get(mat, 'Cut')
            result.append((tint, [(x,y,cut) for x,y,_ in ps]))
        if result:
            yield name, result


def render(boya):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    f = assemble(boya)
    palette = dict(f.palette, Cut='#172D37', CutGlass='#397C95', CutOak='#A75118',
                   Tread='#ADC0C4', Edge='#53666D', Warm='#FAF0D9', Joint='#AEA08B')
    model = dict(planes(f))
    assert len([k for k in model if '折返梯' in k]) == 4
    assert len([k for k in model if '露天连廊' in k]) == 2
    add(group(scene.collection, f.title), model, palette)
    sun = studio(scene, f.center)
    sun.rotation_euler = Vector((.45, -.52, -1.08)).to_track_quat('-Z', 'Y').to_euler()
    for obj in list(scene.objects):
        if obj.type == 'LIGHT' and obj != sun:
            obj.hide_render = True
    data = bpy.data.cameras.new('首层正投影')
    data.type = 'ORTHO'
    data.sensor_fit = 'HORIZONTAL'
    data.ortho_scale = 98
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    camera.location = f.base.at(-8*f.sign, 0, 65)
    scene.camera = camera
    cycles(scene)
    scene.cycles.samples = 12
    scene.render.resolution_x, scene.render.resolution_y = 2940, 2400
    scene.render.image_settings.quality = 98
    scene.render.filepath = str(OUT / (f.key + '_Cut.jpg'))
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('仅支持 Blender 后台渲染')
    OUT.mkdir(exist_ok=True, parents=True)
    for boya in (True, False):
        render(boya)
