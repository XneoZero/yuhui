"""新版行健、双苑和湖的场地接缝。只输出 Unity 增量，不改旧校园底稿。"""
from pathlib import Path
from random import Random
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOOLS / key) for key in ('Academies', 'Campus', 'Hongyi')]
from unity_export import support as academy_support, SCHOOLS
import buildings, garden, generate, grounds, lake_gallery, portal, routes, stands, structure
import unity_links
from terrain import BASE, block, steps


def walkways(m):
    m.group('Walkways')
    m.faces.clear()
    m.solids.clear()
    # 双苑外侧是完整的阳台和墙体。原二层桥改为外梯，均从室外地面上桥。
    for key, *_, kind in buildings.BUILDINGS:
        if key in ('Xingzhi', 'Siyuan', 'Xianzhu', 'Xingui'):
            routes.balcony(m, key, kind)
    for link in routes.LINKS:
        src, dst = link[-2:]
        if {src, dst}.intersection((*SCHOOLS, 'Xingjian', 'Huilan', 'Jinsong')):
            continue
        if (src, dst) == ('Hongyi', 'Library'):
            for sign in (-1, 1):
                unity_links._return_bridge(m, sign)
        else:
            routes.bridge(m, *link)

    # 弘毅楼的独立版带桥头，但 Unity 版把这一段交给校园连廊。
    west = routes.WALLS['Hongyi'][0]
    h = routes.LEVEL['Hongyi']
    routes.bar(m, 'x', west-5.2, west, 64, 3.6, h-.31, h, 'Paving', True)
    routes.bar(m, 'x', west-5.2, west, 64, 3.69, h-.50, h-.31, 'YhFascia')
    for sign in (-1, 1):
        routes.guard(m, 'x', west-5.2, west, 64+sign*1.74, h)

    # 劲松东侧平地接食堂西外廊。蕙兰一侧借馨桂台地折向北上楼。
    h = routes.LEVEL['Siyuan']
    routes.stairs(m, 'x', 250, 89, 101, BASE['Siyuan'], h, 3.6)
    right = routes.WALLS['Siyuan'][0]
    routes.bar(m, 'x', 101, right, 250, 3.6, h-.31, h, 'Paving', True)
    for z in (248.26, 251.74):
        routes.guard(m, 'x', 101, right, z, h)
        for x in (101.25, 107):
            routes.bar(m, 'x', x-.18, x+.18, z, .36, 3.6, h-.31, 'YhStone', True)
    h = routes.LEVEL['Xingui']
    left = routes.WALLS['Xingui'][2]
    routes.stairs(m, 'z', -93, 246.2, 256.2, BASE['Xingui'], h, 3.6)
    routes.bar(m, 'x', left, -91.2, 258, 3.6, h-.31, h, 'Paving', True)
    routes.guard(m, 'x', left, -94.8, 256.26, h)
    routes.guard(m, 'x', left, -91.2, 259.74, h)
    routes.guard(m, 'z', 256.2, 259.8, -91.26, h)
    for x in (-94.62, -91.4):
        routes.bar(m, 'z', 259.28, 259.64, x, .36, 5.1, h-.31, 'YhStone', True)


def terraces(m):
    m.group('Terraces')

    def pad(l, r, s, n, h):
        block(m, 'Granite', l, r, s, n, h-.09)
        block(m, 'Paving', l, r, s, n, h, h-.09)

    # 玻璃厅 (0, 3.60, 241)。单体含湖岸、拱桥、三道登岸梯、宿舍地基与内院。
    # 仅在地基外围补齐台地，避免旧地面覆盖红砖、草坪、院内铺装及水面。
    pad(-48, 53, 142, 166, 1.8)
    pad(-60, 60, 166, 203.6, 1.8)
    pad(-60, -53.5, 203.6, 235.8, 1.8)
    pad(53.5, 60, 203.6, 235.8, 1.8)
    pad(-90, -85, 237, 311, 3.6)
    pad(85, 184, 237, 311, 3.6)
    pad(-90, 184, 311, 316.5, 3.6)
    pad(-160, -90, 237, 316.5, 5.1)
    pad(-258, -160, 237, 316.5, 6.6)
    block(m, 'Granite', -85, 85, 235.8, 311, .49)
    block(m, 'Granite', -53.5, 53.5, 203.6, 235.8, .49)
    steps(m, 'z', 138.45, 142, 0, 11, 0, 1.8)
    for x in (-42, 45):
        steps(m, 'z', 136, 142, x, 7, 0, 1.8)
    for side in (-1, 1):
        steps(m, 'x', 65*side, 60*side, 222, 4.2, 0, 1.8)
    steps(m, 'z', 161.3, 166, 55, 4.2, 0, 1.8)
    steps(m, 'z', 225.8, 235.8, -73, 6, 0, 3.51)
    for x in (90, 144):
        steps(m, 'z', 227, 237, x, 9, 0, 3.6)
    for z in (244, 284):
        steps(m, 'x', -87, -90, z, 5, 3.6, 5.1)
        steps(m, 'x', -154, -160, z, 5, 5.1, 6.6)
    for x in (-45, 50):
        block(m, 'Moss', x-3, x+3, 151, 197, 1.83, 1.8, False)
    for x, h in ((-128, 5.1), (-204, 6.6)):
        block(m, 'Turf', x-8, x+7, 271, 287, h+.018, h, False)

    # 保留从环湖廊通往博雅、行知与食堂的支廊。廊下通行面由台地和步梯提供。
    low, high = lake_gallery.LOW, lake_gallery.HIGH
    run, pave = lake_gallery.run, lake_gallery.paving
    run(m, 'z', 0, 200.65, 203.48, low, [])
    pave(m, 'z', 0, 200.65, 203.6, 1.8)
    run(m, 'z', 55, 161.3, 203.48, low, [(162, 0)]+[(u, 1.8) for u in range(168, 203, 6)])
    pave(m, 'z', 55, 166, 205.8, 1.8)
    for side, branch, end in ((-1, -73, 235.8), (1, 90, 237)):
        a, b = sorted((side*53.61, branch+side*2.1))
        run(m, 'x', 222, a, b, low,
            [(side*58.6, 1.8)]+[(side*u, 0) for u in range(66, abs(branch), 5)])
        pave(m, 'x', 222, *sorted((side*53.5, side*60)), 1.8)
        pave(m, 'x', 222, *sorted((side*65, branch+side*1.76)), 0)
        run(m, 'z', branch, 224.1, end-8, low, [(225, 0)])
        run(m, 'z', branch, end-8, end+1.8, high, [(end-6, 1.4), (end-.9, 3.2)])
        lake_gallery.clerestory(m, branch, end-8)
        pave(m, 'z', branch, 223.76, end-10, 0)
    run(m, 'x', 238.8, 92.1, 131.25, high, [(u, 3.6) for u in range(97, 128, 6)], 3.6)
    pave(m, 'x', 238.8, 88.24, 131.25, 3.6, 3.12)


def remove_in(m, inside):
    m.faces[:] = [(mat, ps) for mat, ps in m.faces if not all(inside(x, z) for x, _, z in ps)]
    m.solids[:] = [b for b in m.solids if not inside(b['center']['x'], b['center']['z'])]


def stands_and_gate(m):
    portal.build(m)
    # 西门房北侧的花台收短，让出行健南折段的出口。
    remove_in(m, lambda x, z: -37 < x < -15 and 12.5 < z < 17.5)
    m.box('YhStone', -20, .23, 15, 9, .46, 4.6, solid=True)
    m.box('Hedge', -20, .58, 15, 8.4, .43, 4)

    # 新高看台北缘有连续护栏。旧主席台南侧陡梯改为下至地面的侧梯。
    # 仅筛选旧高看台，不影响跑道灯、旗杆和整段低看台。
    old = generate.Model()
    old.palette = m.palette
    stands.build(old, grounds.flag, grounds.label)
    m.group('Grandstand')
    m.faces.extend(old.groups['Grandstand'])
    m.solids.extend(old.colliders['Grandstand'])
    remove_in(m, lambda x, z: -122.4 < x < -102.6 and 25.9 < z < 76.01)
    # 高看台和主席台原来共用 z=76 的竖向接缝，补回露出的石面。
    m.face('YhStone', [(-122, 0, 76), (-122, 2.01, 76),
                       (-111.8, 2.01, 76), (-111.8, 0, 76)])
    m.face('Paving', [(-122.06, 2.01, 75.96), (-122.06, 2.1, 75.96),
                      (-111.74, 2.1, 75.96), (-111.74, 2.01, 75.96)])
    remove_in(m, lambda x, z: -116.3 < x < -107.7 and 75.95 < z < 78.15)
    for i in range(13):
        x = -111.8 + .36*i
        stands._step(m, x, x+.36, 76, 78.1, stands.STAGE-.15*(i+1))
    routes.guard(m, 'x', -121.96, -111.8, 76.06, stands.STAGE)
    routes.guard(m, 'x', -111.8, -107.12, 76.06, stands.STAGE, dy=-1.95)


def planting(m):
    m.group('Gardens')
    # 树干、树冠和碰撞一起移除，保留书院围合绿化和校园原有随机树序。
    remove_in(m, lambda x, z: -93 < x < 88 and 225 < z < 310)
    # 原 LakeGallery 中奔月广场一带的树池，在新湖区界外，继续保留。
    planters = generate.Model()
    planters.palette = m.palette
    planters.group('LakeGallery')
    lake_gallery.planting(planters)
    remove_in(planters, lambda x, z: x < 58)
    m.faces.extend(planters.faces)
    m.solids.extend(planters.solids)
    rng = Random(2021)
    for _ in range(225):
        rng.random()
    trees = generate.Model()
    trees.palette = m.palette
    grounds.planting(trees, rng)
    m.group('Avenue')
    m.faces.extend(trees.groups['Avenue'])
    m.solids.extend(trees.colliders['Avenue'])
    remove_in(m, lambda x, z: (-38 < x < -22 and 11 < z < 19)
              or (-45 < x < -39 and 46 < z < 52))


def assemble():
    m = generate.Model()
    academy_support(m)
    for key, value in (structure.PALETTE | garden.PALETTE).items():
        m.color('Ac'+key, value)
    walkways(m)
    terraces(m)
    stands_and_gate(m)
    planting(m)
    used = {mat for fs in m.groups.values() for mat, _ in fs}
    m.palette = {key: m.palette[key] for key in sorted(used)}
    return m


if __name__ == '__main__':
    assemble().export(generate.ROOT / 'Library' / 'DistrictSupport')
