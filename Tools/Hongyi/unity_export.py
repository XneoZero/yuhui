"""从单体的同一份参数输出 Unity 校园增量。仅写入 Library 的导入缓存。"""
import contextlib
import io
import json
from pathlib import Path
import tempfile

import model
import generate
import unity_links
from unity_collision import collision

DEST = Path(__file__).resolve().parents[2] / "Library/HongyiImport"
SUPPORT = ("Library", "Walkways", "Access", "Site", "Gardens")
FLOORS = {"场地":0., "首层":0., "二层":7.50, "三层":11.50, "四层":15.40,
          "五层":19.30, "屋顶":23.40, "主体":0.}


def export():
    building=model.assemble()
    colliders=collision(building)
    site=generate.assemble()
    unity_links.build(site)
    batch=generate.Model()
    batch.palette.update(site.palette)
    for mat,color in building.palette.items():
        batch.color("HyRoof" if mat=="YhRoof" else mat,color)

    labels={}
    for key in SUPPORT:
        batch.group(key)
        batch.faces.extend(site.groups[key])
        batch.solids.extend(site.colliders[key])

    for name,faces in building.groups.items():
        floor,label=name.split(" / ")
        if floor=="连廊":
            continue  # 校园版使用整桥，隐去单体的六截桥头
        key=f"part{len(labels):03}"
        labels[key]=dict(floor=floor,label=label,level=FLOORS[floor])
        batch.group(key)
        for mat,points in faces:
            batch.face("HyRoof" if mat=="YhRoof" else mat,points)
            # 旧校园的临庭细栏杆只有朝外一面。URP 剔除背面，须补内侧。
            if label=="中庭环廊" and mat=="YhFascia":
                heights=[p[1] for p in points]
                if round(max(heights)-min(heights),3) in (1.02,.064):
                    batch.face(mat,points[::-1])
        if name in colliders:
            batch.group(key+"_collision")
            batch.faces.extend(("Ink",points) for points in colliders[name])

    # 使用校园 OBJ 导入格式。碰撞和显示网格使用同一局部原点。
    used={mat for faces in batch.groups.values() for mat,_ in faces}
    batch.palette={k:v for k,v in batch.palette.items() if k in used}
    DEST.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        tmp=Path(tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            batch.export(tmp)
        path=tmp/"Yuhui.json"
        data=json.loads(path.read_text(encoding="utf8"))
        parts={part["key"]:part for part in data["parts"]}
        for key,info in labels.items():
            part=parts[key]
            part.update(info)
            part["origin"]["y"]=info["level"]
            if key+"_collision" in parts:
                parts[key+"_collision"]["origin"]=part["origin"]
        path.write_text(json.dumps(data,ensure_ascii=False),encoding="utf8")
        for ext in ("obj","json"):
            (tmp/("Yuhui."+ext)).replace(DEST/("Hongyi."+ext))
    print(f"{len(labels)} building parts, {len(batch.groups)-len(labels)-len(SUPPORT)} collision meshes, "
          f"{len(SUPPORT)} adjusted campus parts -> {DEST}")


if __name__=="__main__":
    export()
