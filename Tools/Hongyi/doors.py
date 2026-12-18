"""从弘毅楼的门框、原门扇与玻璃分格生成 Unity 交互门清单。"""
import json
from pathlib import Path

from model import assemble, floor
from unity_collision import _prisms

DEST = Path(__file__).resolve().parents[2] / "Library/Doors/Hongyi.json"


def bounds(points):
    return tuple((min(axis), max(axis)) for axis in zip(*points))


def door(label, x, y, z, yaw, width, height, mode, style="glass"):
    return dict(label="弘毅楼·" + label, x=x, y=y, z=z, yaw=yaw, width=width,
                height=height, mode=mode, style=style, open=True)


def remove(part, points):
    # Unity OBJ 中的顶点有毫米级舍入。保留门框，不限定材质，以便一并裁掉碰撞。
    box = bounds(points)
    center = [(a+b)/2 for a, b in box]
    size = [b-a+.004 for a, b in box]
    return dict(part=part, **dict(zip("xyzwhd", center+size)))


def classroom(name, faces):
    level, part = name.split(" / ")
    pieces = [(mat, low+list(high)) for mat, low, high in _prisms(faces)]
    # 东、西、北、南翼共用两门柱、横楣、内开门扇、观察窗、把手的构件顺序。
    start = next(i for i, (mat, _) in enumerate(pieces) if mat == "YhSoffit")
    group = pieces[start:start+6]
    assert [mat for mat, _ in group] == ["YhSoffit"]*4 + ["YhPane", "YhMetal"], name
    left, right, top, leaf, pane, handle = (points for _, points in group)
    yaw = {"东": 90, "西": -90, "北": 0, "南": 180}[part[0]]
    # 投影到室内为正的门局部坐标。镜像教室也按原门扇所在侧选择铰链。
    axis = 2 if abs(yaw) == 90 else 0
    direction = -1 if yaw in (90, 180) else 1
    a, b = sorted((bounds(left)[axis], bounds(right)[axis]))
    mid = (a[1]+b[0])/2
    pos = [(lo+hi)/2 for lo, hi in bounds(top)]
    pos[axis] = mid
    pos[1] = bounds(left)[1][0] + .012  # 教室及走廊铺砖完成面
    hinge = sum(bounds(leaf)[axis])/2
    mode = "left" if direction*(hinge-mid) < 0 else "right"
    width = b[0]-a[1]
    height = bounds(top)[1][0]-pos[1]
    assert 1.2 < width < 1.28 and 2.48 < height < 2.50, name
    assert abs(abs(hinge-mid)-width/2) < .02, name
    label = "心理教室" if name == "三层 / 北翼教室 东2" else part
    return (door(level+label, *pos, yaw, width, height, mode, "wood"),
            remove(part, leaf+pane+handle))


def export():
    building = assemble()
    doors, cuts = [], []
    for name, faces in building.groups.items():
        if "翼教室 " in name:
            entry, cut = classroom(name, faces)
            doors.append(entry)
            cuts.append(cut)
    assert len(doors) == 57

    # 门外侧有立柱和红色防撞条，活动玻璃走内侧轨道，保持两侧固定玻璃和上横梁。
    doors.append(door("首层南门", 0, floor.LEVEL, floor.SOUTH+.16, 0,
                      2*2.985, 5.665-floor.LEVEL, "slide"))
    # 每侧两处中庭门洞，实际净宽扣除共用立柱，每扇由大厅向院内开。
    for side, wing in ((-1, "西"), (1, "东")):
        for i, (a, b) in enumerate(((3.62, 6.22), (11.83, 14.43)), 1):
            doors.append(door(f"首层中庭{wing}门 {i}", side*(a+b)/2, floor.LEVEL,
                              floor.DOOR-.065, 0, b-a-.092, 3.08-.06, "double"))

    # 原来贴在门洞旁玻璃上的静态拉手，由活动扇上的把手替代。
    for part in ("南门框与玻璃", "中庭玻璃门"):
        handles = {}
        for mat, low, high in _prisms(building.groups["首层 / "+part]):
            if mat == "YhMetal":
                u = round(sum(bounds(low)[0])/2, 3)
                handles.setdefault(u, []).extend(low+list(high))
        assert len(handles) == (2 if part == "南门框与玻璃" else 8)
        cuts.extend(remove(part, points) for points in handles.values())

    assert len(set(d["label"] for d in doors)) == 62
    for item in doors + cuts:
        for key, value in item.items():
            if isinstance(value, float):
                item[key] = round(value, 5)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(dict(doors=doors, cuts=cuts), ensure_ascii=False,
                               indent=2), encoding="utf8")
    print(f"Hongyi: {len(doors)} doors, {len(cuts)} cuts -> {DEST}")


if __name__ == "__main__":
    export()
