"""导出行健体艺馆和湖区交互门，坐标、尺寸与 Unity 场景一致，单位为米。"""
import json
from pathlib import Path
import sys
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / p) for p in ('Lakeside', 'Xingjian', 'Academies')]
import court
import facade
import layout
import residences
from structure import Space

OUTPUT = TOOLS.parent / 'Library' / 'Doors' / 'Districts.json'
GYM = (-84.75, 0, 47)
LAKE = (0, 3.6, 241)
YAW = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): -90}


def world(origin, point):
    east, north, up = point
    return [round(a+b, 5) for a, b in zip(origin, (east, up, north))]


class Plan:
    def __init__(self):
        self.doors, self.cuts = [], []

    def add(self, name, origin, point, yaw, width, height, style, mode, opened=True, **options):
        x, y, z = world(origin, point)
        self.doors.append(dict(label=name, x=x, y=y, z=z, yaw=yaw, width=round(width, 5),
                               height=round(height, 5), style=style, mode=mode, open=opened,
                               **options))

    def cut(self, part, origin, p, q, mat=''):
        box = dict(part=part)
        if mat:
            box['mat'] = mat
        for k, d, a, b in zip('xyz', 'whd', world(origin, p), world(origin, q)):
            box[k] = round((a+b)/2, 5)
            box[d] = round(abs(a-b)+.004, 5)
        self.cuts.append(box)


def gym(plan):
    def add(name, point, yaw, width, height, style='glass', mode='double', opened=True):
        plan.add('行健体艺馆·'+name, GYM, point, yaw, width, height, style, mode, opened)

    # 东墙保留边框、固定侧玻璃和上亮，原来向内折开的玻璃及把手随扇移除。
    x = facade.WING - .72
    for part, center, half, z in (
        ('东南一层入口', facade.SE_GATE, (facade.SE_OPENING[1]-facade.SE_OPENING[0])/2, 0),
        ('一层入口', facade.EAST_GATE, 3.1, 0),
        ('二层连廊门', facade.EAST_GATE, 3.1, facade.DECK),
    ):
        add('东立面'+part, (x-.51,center,z+.024), -90, 2*(half-1.29), 2.69)
        for side in (-1, 1):
            u = center + side*(half-1.33)
            plan.cut(part, GYM, (x-1.912,u-side*.181,z), (x-.48,u+side*.052,z+2.73))

    # 两版西门。旧版合模采用一块实心背衬，新版有一楼看台侧门和向外折开的独立门扇。
    with (TOOLS.parent/'SourceArt/Xingjian/Xingjian-Interior.glb').open('rb') as f:
        f.seek(12)
        length = int.from_bytes(f.read(4),'little')
        f.seek(20)
        parts = {n['extras']['part'] for n in json.loads(f.read(length))['nodes']}
    revised = '西立面 / 一层看台侧门' in parts
    for west, center, width in ((True, -15.65, 2.8),
                                (False, facade.NORTH_GATE-facade.NORTH_WIDTH/4, facade.NORTH_WIDTH/2),
                                (False, facade.NORTH_GATE+facade.NORTH_WIDTH/4, facade.NORTH_WIDTH/2)):
        part = '看台入口' if west else '首层北门'
        z = facade.DECK if west else .024
        def pos(u, d, h):
            return (-18.2-d, center+u, z+h) if west else (center+u, 27.45+d, z+h)
        suffix = '' if west else ('西' if center < facade.NORTH_GATE else '东')
        if revised:
            for level, name in ([(.024,'一层看台侧门'),(facade.DECK,part)] if west else [(.024,part)]):
                z=level
                add(name+suffix,pos(0,.115,0),-90 if west else 0,width-.112,2.59,
                    'metal' if west else 'glass',opened=True)
                for side in (-1,1):
                    u=side*(width/2-.056)
                    plan.cut(name,GYM,pos(u-.124,.05,.01),pos(u+.124,width/2+.12,2.59))
            continue
        # 北立面有一道连续的 24 cm 基座，原门板埋在其中。门底抬至踏面。
        sill = 0 if west else .24-z
        add(part+suffix, pos(0,0,sill), -90 if west else 0, width-.112, 2.59-sill,
            'metal' if west else 'glass', opened=False)
        r = width/2
        plan.cut(part, GYM, pos(-r,-.45,0), pos(r,-.12,3.425), 'frame')
        plan.cut(part, GYM, pos(-r+.054,-.15,0), pos(r-.054,.112,2.61))
        plan.cut(part, GYM, pos(-.056,-.14,0), pos(.056,.073,3.36), 'stone')

    # 带门框的室内隔墙保留每侧 68mm 原门框。梯口为敞口。
    for i, z in enumerate((.022, facade.DECK)):
        for name, axis, line, _, _, gaps in layout.walls(i):
            for a, b in gaps:
                u = (a+b)/2
                hall = name in ('东侧通道', '南侧通道')
                if axis == 'x':
                    point, yaw = (u,line,z), (0 if hall else 180)
                else:
                    point, yaw = (line,u,z), (-90 if hall else 90)
                if '舞蹈' in name:
                    point = (u,line,z+.018)
                add(f'{i+1}层{name}', point, yaw, b-a-.136,
                    (2.95 if name == '东侧通道' else 2.30) - (point[2]-z),
                    'metal' if hall or name == '厕所' else 'wood',
                    'double' if hall else 'right' if '大舞蹈' in name else 'left')
        for j in range(3):
            u = layout.WC_S + .12 + 1.85*(j+.5)
            plan.cut('厕所隔间与洗手台', GYM, (26.70,u-.395,z+.15), (26.74,u+.395,z+2), 'paver')
            add(f'{i+1}层卫生间隔间{j+1}', (26.72,u,z+.012), 90, .806, 2.025,
                'metal', 'left', False)


def lobby(plan):
    # 只移除成对折叠的四片玻璃，给平移门让出外侧轨道，避免穿过固定玻璃。
    plan.add('共用玻璃厅·南向正门', LAKE, (0,-.16,0), 0, 4.74, 3.015, 'glass', 'slide')
    for sign, name in ((-1, '蕙兰雅苑'), (1, '劲松雅苑')):
        plan.cut('南向正门与固定玻璃', LAKE, (sign*2.10,-.014,.01), (sign*2.557,1.254,3.01))
        # 两侧向厅内开，避开穿堂首扇宿舍门和墙边长椅。
        plan.add('共用玻璃厅·通往'+name, LAKE, (sign*8.85,7,.009), -sign*90, 3.76,
                 3.105, 'glass', 'double')


def courtyard(plan, sign, name):
    for floor, (z, top) in enumerate(zip(residences.FLOORS, residences.FLOORS[1:]), 1):
        for label, ux, uy in (('北',1,0), ('东',0,-1), ('南',-1,0), ('西',0,1)):
            m = Space({})
            m.group('rooms')
            wing = court.Wing(m, sign, ux, uy, z, top-z)
            wing.rooms()
            # 依据木门饰面提取原门位及铰链侧，不重复推算穿堂处跳过的开间。
            panels = [ps for mat, ps in m.active if mat == 'courtOak']
            for n, panel in enumerate(panels, 1):
                x, y, _ = map(lambda v: sum(v)/4, zip(*panel))
                u = (x-wing.x)*ux + (y-wing.y)*uy
                plan.add(f'{name}·{floor}层{label}翼宿舍{n:02}', LAKE, wing.point(u,-3,0),
                         YAW[-uy,ux], 1.08, 2.24, 'wood', 'left' if n%2 else 'right',
                         False, pocket=1.6)
                plan.cut('宿舍门窗', LAKE, wing.point(u-.54,-3,0), wing.point(u+.54,-2.866,2.24))
    for j in range(5):
        x = sign*(10.7+3.63*j)
        plan.add(f'{name}·1层穿堂{j+1}', LAKE, (x,9,0), 0, 1.16, 2.45,
                 'wood', 'left' if sign > 0 else 'right', False, pocket=1.3)
        plan.cut('分流穿堂', LAKE, (x-.58,8.88,0), (x+.58,9,2.45))
    # 五道门共用一根踢脚条，单扇裁除无法清空门槛。
    plan.cut('分流穿堂', LAKE, (sign*9,8.96,0), (sign*28,9,.15), 'frame')


def balconies(plan, sign, name):
    # 以原立面程序提供的各阳台开间为准。每组保留两侧固定玻璃和上亮，
    # 去掉通高背板及中间两片，滑动行程限制在本开间内。
    m = Space({}, ex=(sign,0))
    for i, z in enumerate(residences.FLOORS[1:-1], 1):
        for side, x, y, ex, ey in (('临湖',9,0,(1,0),(0,1)), ('外侧',85,0,(0,1),(-1,0)),
                                   ('北',9,70,(1,0),(0,-1)), ('内侧',9,0,(0,1),(1,0))):
            w = m.local(x,y,ex=ex,ey=ey)
            part = f'{i+1}层 · {side}立面'
            w.group(part)
            top = residences.FLOORS[i+1]
            with patch.object(residences, 'balcony') as balcony:
                residences.facade(w,side,i,z,top-z,None,None)
            plan.cut(part, LAKE, w.at(0,1.56,z), w.at(76 if ex[0] else 70,1.65,top-.24), 'balcony')
            for n, call in enumerate(balcony.call_args_list, 1):
                _, a, b = call.args[:3]
                u, r = (a+b)/2, (b-a)/4
                plan.add(f'{name}·{i+1}层{side}阳台{n:02}', LAKE, w.at(u,1.65,z),
                         YAW[w.ey], 2*r, 2.20, 'glass', 'slide', False,
                         pocket=1.3, travel=round(r-.018, 5))
                plan.cut(part, LAKE, w.at(u-r,1.535,z+.13), w.at(u+r,1.535,z+2.19))


def build():
    plan = Plan()
    gym(plan)
    assert len(plan.doors) in (26,27)
    lobby(plan)
    for sign, name in ((-1, '蕙兰雅苑'), (1, '劲松雅苑')):
        courtyard(plan, sign, name)
        balconies(plan, sign, name)
    assert len(plan.doors) == len({d['label'] for d in plan.doors}) in (1133,1134)
    assert all(d['width'] > .8 and d['height'] > 2 for d in plan.doors)
    return dict(doors=plan.doors, cuts=plan.cuts)


if __name__ == '__main__':
    data = build()
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')
    print(len(data['doors']), 'doors,', len(data['cuts']), 'cuts ->', OUTPUT)
