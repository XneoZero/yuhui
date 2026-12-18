"""只读合看两份 GLB。输出对接参考图，不写回任何楼栋和校园场景。"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import ROOT,PHOTOS,studio,cycles
from arcade import ORIGIN

def load_model(file,shift):
    result=bpy.ops.import_scene.gltf(filepath=str(ROOT/'SourceArt'/file),import_shading='NORMALS')
    assert 'FINISHED' in result
    for obj in bpy.context.selected_objects:
        if obj.parent is None:
            obj.location+=Vector(shift)
    bpy.ops.object.select_all(action='DESELECT')

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    load_model('Hongyi/Hongyi.glb',(-ORIGIN[0],-ORIGIN[1],0))
    load_model('Xingjian/Xingjian-Interior.glb',(0,0,0))
    studio(scene)(-1)
    bpy.data.objects['日光'].rotation_euler=Vector((-.55,.51,-1.5)).to_track_quat('-Z','Y').to_euler()
    cycles(scene)
    scene.cycles.samples=20
    scene.render.resolution_x,scene.render.resolution_y=2000,1440
    cam=bpy.data.objects.new('桥头与门廊试拼',bpy.data.cameras.new('向北看'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.ortho_scale=91
    target=Vector((43.,-3.,4.5))
    cam.location=target+Vector((29,-112,149))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(PHOTOS/'fit.jpg')
    bpy.ops.render.render(write_still=True)
