"""从两栋书院的原始门洞导出 Unity 交互门与固定门扇的裁除范围。"""
import json
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import academies
import wings


OUTPUT = Path(__file__).resolve().parents[2] / 'Library' / 'Doors' / 'Academies.json'


def cut_bounds(part, faces):
    # 2 mm 容差小于木门扇与门框之间的间距。显示和碰撞使用同一范围。
    xs, zs, ys = zip(*(v for _, polygon in faces for v in polygon))
    box = dict(part=part)
    for axis, size, coords in zip('xyz', 'whd', (xs, ys, zs)):
        a, b = min(coords), max(coords)
        box[axis] = round((a + b) / 2, 5)
        box[size] = round(b - a + .004, 5)
    return box


def door(label, point, forward, width, height, style, mode):
    # 单体为东、北、高，Unity 为东、高、北。局部 +Z 指向开启侧。
    x, z, y = (round(c, 5) for c in point)
    yaw = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): -90}[forward]
    return dict(label=label, x=x, y=y, z=z, yaw=yaw, width=width,
                height=round(height, 5), style=style, mode=mode, open=True)


def academy(boya):
    # 直接记录 wings.build 发出的门洞，复用各层开间、镜像和首层改造。
    # patch 只在本次模型生成期间有效，Blender 与原始 Unity 导出不受影响。
    openings = []
    original = wings.classroom_door

    def record(m, x, reverse):
        original(m, x, reverse)
        local = m.local(x, ex=(-1 if reverse else 1, 0))
        # 原门最后四个长方体依次为门扇、扇梃和两件五金。
        leaf = m.active[-24:]
        assert [mat for mat, _ in leaf[::6]] == ['Oak', 'Timber', 'Chrome', 'Steel']
        openings.append((local, leaf))

    with patch.object(wings, 'classroom_door', record):
        f = academies.assemble(boya)

    assert len(openings) == 108
    names = {id(faces): key for key, faces in f.groups.items()}
    doors, cuts = [], []
    numbers = Counter()
    for space, leaf in openings:
        name = names[id(space.active)]
        wing = name[3:5]
        floor = name[1]
        numbers[floor, wing] += 1
        label = f'{f.title}·{floor}层{wing}·{numbers[floor, wing]:02d}'
        front = space.vector(0, -1)
        # 单体局部 +X 从铰链侧指向锁边，映射至 Unity 门自身的左右侧。
        mode = 'left' if space.ex == (front[1], -front[0]) else 'right'
        doors.append(door(label, space.at(.575, .043, 0), front,
                          1.056, 2.19, 'wood', mode))
        cuts.append(cut_bounds(name[3:], leaf))

    # 首层临中轴的双扇玻璃门向室内开启。其余架空口和桥头没有门扇。
    name = next(k for k in f.groups if k.startswith('F1_') and '双桥入口' in k)
    entry = f.floor(1).local(-f.sign * f.w, .16)
    height = f.floors[1] - f.floors[0] - .28 - 1
    doors.append(door(f.title + '·首层玻璃门', entry.o, (f.sign, 0),
                      2.92, height, 'glass', 'double'))
    leaves = f.groups[name][-60:]
    for leaf in (leaves[:30], leaves[30:]):
        assert [mat for mat, _ in leaf[::6]] == ['Steel', 'Steel', 'Clear', 'Steel', 'Brass']
        cuts.append(cut_bounds(name[3:], leaf))
    return doors, cuts


if __name__ == '__main__':
    doors, cuts = [], []
    for boya in (True, False):
        entries, boxes = academy(boya)
        doors.extend(entries)
        cuts.extend(boxes)
    assert len({(d['x'], d['y'], d['z']) for d in doors}) == len(doors)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(dict(doors=doors, cuts=cuts), ensure_ascii=False, indent=2),
                      encoding='utf-8')
    print(f'Academies: {len(doors)} openings, {len(cuts)} leaf bounds -> {OUTPUT}')
