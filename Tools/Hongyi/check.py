"""几何关系和已导出的 Blender GLB 校验，使用 python Tools/Hongyi/check.py。"""
import json
from math import isclose
from pathlib import Path
from struct import unpack_from

from model import assemble, floor, stairs, east, buildings, north

here = Path(__file__).resolve().parent
project = here.parents[1]
m = assemble()
assert m.removed == 6
assert floor.height(floor.SOUTH) == floor.height(floor.DOOR) == floor.LEVEL
assert isclose(floor.height(floor.TOE),floor.YARD)
assert not any("室外楼梯" in k for k in m.groups)
assert not any(k in m.groups for k in ("主体 / 东翼","主体 / 西翼"))

def spans(key, axis):
    vs=[p[axis] for mat,pts in m.groups[key] for p in pts]
    return min(vs),max(vs)

def mirror(key):
    other=key.replace("东","西")
    for i in range(3):
        a,b=spans(key,i)
        expected=(-b,-a) if i==0 else (a,b)
        assert all(isclose(v,t,abs_tol=.0001) for v,t in zip(spans(other,i),expected)), key

def clear(path, position):
    # 采样点不应位于面上。斜梯底板的包围盒可覆盖采样点，用面法线复核。
    x,y,z=position
    for key,faces in m.groups.items():
        for mat,pts in faces:
            if not min(p[0] for p in pts)<=x<=max(p[0] for p in pts): continue
            if not min(p[2] for p in pts)<=z<=max(p[2] for p in pts): continue
            if min(p[1] for p in pts)<=y<=max(p[1] for p in pts):
                a,b,c=pts[:3]
                u,v,w=(q-t for q,t in zip(b,a))
                i,j,k=(q-t for q,t in zip(c,a))
                normal=(v*k-w*j,w*i-u*k,u*j-v*i)
                if abs(sum(n*(q-t) for n,q,t in zip(normal,position,a)))>1e-6:
                    continue
                raise ValueError((path,key,position,mat))

for idx,level in enumerate(("二层","三层","四层","五层"),1):
    base=sum(buildings.MAIN[:idx])
    for i in range(east.ROOMS):
        key=f"{level} / 东翼教室 {i+1:02}"
        mirror(key)
        entry=east.FRONT+(east.END-east.FRONT)*i/east.ROOMS+1.18
        for sign in (-1,1):
            clear("门洞",(sign*east.DOOR,base+1.4,entry))
            clear("走廊",(sign*23.3,base+1.4,entry))
        for mat,pts in m.groups[key]:
            if mat!="HallLight":  # 走廊照明也按每间教室生成
                assert min(x for x,_,_ in pts)>east.DOOR-.16
    mirror(level+" / 东翼门前走廊")

mirror("首层 / 东侧折返梯")
mirror("二层 / 东翼教室外窗百叶")
for s in (-1,1):
    for x in (24.17,27.03):
        clear("二楼梯井",(s*x,7.36,59.1))
    clear("校徽背后",(s*1.5,1.8,66.95))
    clear("二楼平台",(s*29,8.35,66.4))
for z in (51.86,53.5,58.9,64.12):
    clear("中厅挑空",(0,7.31,z))
clear("校徽后廊",(0,8.42,68.3))

# 北翼二层。直接从真实面读取平台、桥头和楼梯踏步，不依赖截图或视角显隐。
def decks(key,x,z,y):
    for _,points in m.groups[key]:
        u,v,w=zip(*points)
        if (min(u)<x<max(u) and min(w)<z<max(w)
                and max(v)-min(v)<.0001 and abs(max(v)-y)<.0001):
            return True
    return False

def flights(key,x):
    result=[]
    for mat,p in m.groups[key]:
        u,v,w=zip(*p)
        if (mat=="Paving" and min(u)<x<max(u) and north.stair.SOUTH-.001<=min(w)
                and max(w)<=north.stair.TURN+.001 and max(v)-min(v)<.0001):
            result.append(((max(w)+min(w))/2,max(v)))
    return [h for _,h in sorted(result)[1::2]]

plate="二层 / 北翼开敞平台与楼板"
assert not any("中轴通道" in k or "北翼室内楼梯" in k for k in m.groups)
assert len([k for k in m.groups if k.startswith("二层 / 北翼教室")])==4
assert decks(plate,0,115,7.5)
assert isclose(spans("二层 / 北翼教室 西1",0)[1],0)
assert isclose(spans("二层 / 北翼教室 东1",0)[0],-.085)
assert decks("二层 / 北翼教室 东1",0,115,north.CEILING)
mirror("首层 / 东北梯段与平台")
mirror("连廊 / 北翼东侧接图书馆")
for s,label in ((-1,"西"),(1,"东")):
    assert decks(plate,s*30.1,116,7.5)
    assert decks(plate,s*20.95,116,7.5)
    assert not decks(plate,s*24.08,117.65,7.5)
    bridge=f"连廊 / 北翼{label}侧接图书馆"
    assert decks(bridge,s*north.BRIDGE_MID,123,7.5)
    assert min(map(abs,spans(bridge,0)))>north.stair.OUTER
    for room in (0,1):
        clear("北侧教室门",(s*(room*north.BAY+1.19),8.95,north.DOOR))
    clear("北侧走廊",(s*9,9,108.1))
    clear("北侧连廊入口",(s*north.BRIDGE_MID,9,north.NORTH))
    key=f"首层 / {label}北梯段与平台"
    first=flights(key,s*23.395)
    second=flights(key,s*26.405)
    assert len(first)==len(second)==23
    assert all(a<b for a,b in zip(first,first[1:]))
    assert all(a>b for a,b in zip(second,second[1:]))
    assert isclose(first[-1],north.stair.MID) and isclose(second[0],7.5)
    # 返回梯段测点在扶手之间，梯口上方不得遗留旧板。
    clear("北侧梯口",(s*26.405,7.4,116.24))

import check_upper
check_upper.run(m)

glb=(project/"SourceArt/Hongyi/Hongyi.glb").read_bytes()
magic,version,size,meta=unpack_from("<4sIII",glb)
assert (magic,version,size)==(b"glTF",2,len(glb))
data=json.loads(glb[20:20+meta])
assert {n["extras"]["part"] for n in data["nodes"]}==set(m.groups)
views=json.loads((here/"views.json").read_text(encoding="utf8"))
for view in views:
    jpg=project/"Preview/Hongyi"/(view["id"]+".jpg")
    assert jpg.read_bytes()[-2:]==b"\xff\xd9",view["id"]
    assert isinstance(view["hide"],list) and type(view["span"]) in (int,float)
print(f"{len(m.groups)} editable parts, {len(views)} renders. Geometry and GLB checks passed.")
