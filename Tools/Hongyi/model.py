"""从现有校园的米制源模型提取弘毅楼，保留各个构件的完整六面及全校坐标。"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Campus"))

from generate import Model
import buildings
import grounds
import hall
import routes
import court
import threshold as floor
import atrium
import east
import lettering
import stairs
import north
import upper


def building_part(mat, points):
    """先按整件包围盒分类，再输出各个面，跨层柱及屋面不会被腰斩。"""
    xs, ys, zs = zip(*points)
    lo, hi = min(ys), max(ys)
    x = (max(xs)+min(xs))*.5
    z = (max(zs)+min(zs))*.5
    if lo >= sum(buildings.MAIN)-.0001:
        return "屋顶 / 坡屋面与檐口"
    if hi < 7.2 and 74 < z < 104 and abs(x) < 21:
        return "场地 / 树池与坐凳"
    if z < floor.SOUTH and hi < 7.62:
        if hi < 1:
            return "首层 / 室外前阶与平台"
        if z < 49:
            return "首层 / 雨棚与支柱"
        return "首层 / 南门框与玻璃"
    if mat == "Gold":
        return "二层 / 楼名"
    if lo < 7.19 and hi <= 7.51:
        tag = "首层"
    elif lo >= 11.19 and hi <= 11.501:
        tag = "三层"
    elif hi <= 11.501:
        tag = "二层"
    elif lo < 11.21:
        tag = "主体"
    elif hi <= 15.401:
        tag = "三层"
    elif hi <= 19.301:
        tag = "四层"
    elif lo >= 19.06:
        tag = "五层"
    else:
        tag = "主体"
    if z < 53.56:
        name = "南立面"
    elif z > 117.93:
        name = "北立面"
    elif abs(x) > 32.9:
        name = "西立面" if x < 0 else "东立面"
    elif 70.5 <= z <= 108.1 and abs(x) <= 22.1:
        name = "中庭环廊"
    elif z < 72:
        name = "南翼"
    elif z > 106.5:
        name = "北翼"
    else:
        name = "西翼" if x < 0 else "东翼"
    return tag + " / " + name


class Parts(Model):
    """校园生成器分楼栋，此处按完整几何件分组。只改变独立副本。"""
    source = None
    in_prism = False
    removed = 0

    def group(self, name):
        # buildings.build、routes.access 会自动切组。独立分组都带斜线。
        if " / " in name:
            self.source = None
            super().group(name)
        else:
            self.source = name

    def select(self, mat, points):
        key = self.source
        if key is None:
            return True
        if key == "Hongyi":
            xs,ys,zs = zip(*points)
            if north.replace_original(mat,xs,ys,zs) or upper.replaced(mat,xs,ys,zs):
                return False
            # B3 圈出的每层均有进深。去掉原三至五层的整翼实体、
            # 内院假门窗和重复柱，保留外侧百叶、临院栏杆和黄白结构柱。
            ax = tuple(map(abs, xs))
            if (min(zs)>=71.999 and max(zs)<=106.501 and min(ys)>7.49):
                if 21.50 <= min(ax) <= max(ax) < 21.61 and min(xs)==max(xs):
                    return False
                if abs(min(ax)-21.1)<.001 and abs(max(ax)-21.75)<.001 and max(ys)>23:
                    return False
                if (abs(min(ax)-21.75)<.001 and abs(max(ax)-36.15)<.001
                        and abs(min(ys)-11.22)<.001 and max(ys)>23):
                    return False
            # 原南翼整块楼板、二层实体和内墙窗带由 atrium 的开洞回廊替换。
            if min(ys) >= 7.19 and max(ys) <= 11.41:
                # 两翼的旧二层窗带、教室占位块与内廊贴片由同一套实墙取代。
                if min(map(abs,xs))>21.73 and min(ys)>=7.49 and max(ys)<=11.23 and max(map(abs,xs))<33.2:
                    return False
                if abs(max(zs)-72)<.001 and min(zs)<54 and min(xs)<-32 and max(xs)>32:
                    return False
                if 53.35 < min(zs) and max(zs)<53.56 and min(xs)<32.8 and max(xs)>-32.8:
                    return False
                if 72.14 < min(zs) and max(zs) < 72.25 and max(zs)==min(zs):
                    return False
            # plaza.entrance 原先在南门内用六个盒体降到场地。整个盒体移除，
            # 门前六级石阶及外平台仍逐面保留。
            if (mat == "Paving" and max(p[1] for p in points) <= .781
                    and all(abs(x) < 5.25 and floor.SOUTH-.001 <= z < 53 for x,_,z in points)):
                self.removed += 1
                return False
            group = building_part(mat, points)
        else:
            return False
        super().group(group)
        return True

    def face(self, mat, vertices):
        if self.in_prism or self.select(mat, vertices):
            super().face(mat, vertices)

    def prism(self, mat, base, top):
        if (self.source is None and self.active in ("首层 / 大厅与架空层","首层 / 电子屏与乒乓球区")
                and min(y for _,y,_ in base) > 6):
            # 原首层顶板与跨厅梁灯不得横跨二层挑空。两翼吊顶不动。
            if max(z for _,_,z in base) < 68.1:
                if min(x for x,_,_ in base)<28.3 and max(x for x,_,_ in base)>-28.3:
                    return
            old = self.active
            self.group("首层 / 天花与梁灯")
            super().prism(mat,base,top)
            self.group(old)
            return
        if self.source=="Hongyi" and min(y for _,y,_ in base)<11.18 and max(y for _,y,_ in top)>11.51:
            # 原外墙竖条贯穿五层，仅保留一、二层段。内院跨层柱不受影响。
            if (all(x>=36.149 for x,_,_ in base) or all(x<=-36.149 for x,_,_ in base)
                    or all(z>=121.149 or z<=50.351 for _,_,z in base)):
                top=[(x,11.5,z) for x,y,z in top]
        if self.select(mat, [*base,*top]):
            self.in_prism = True
            try:
                super().prism(mat, base, top)
            finally:
                self.in_prism = False

    def collider(self, *args, **kwargs):
        # 此副本只用于编辑与检查。主场景行走碰撞不导入 GLB。
        pass


def lobby(m):
    m.group("首层 / 大厅与架空层")
    hall.arcade(m)
    # 平台内的原地砖换为新平地。两翼原砖在缓坡以外保持不变。
    old = m.faces.copy()
    m.faces.clear()
    for mat, pts in old:
        if mat in ("HallFloor", "HallGrout") and max(p[2] for p in pts) <= floor.DOOR+.001:
            l, r = min(p[0] for p in pts), max(p[0] for p in pts)
            for a,b in ((l,min(r,-floor.HALF)), (max(l,floor.HALF),r)):
                if a < b:
                    m.face(mat, [(max(a,min(x,b)),y,z) for x,y,z in pts])
        else:
            m.face(mat, pts)
    atrium.build(m)
    lettering.build(m)
    m.group("首层 / 电子屏与乒乓球区")
    hall.ping_pong(m)
    m.group("首层 / 架空层桌椅")
    hall.activities(m)
    floor.floor(m)
    floor.doors(m)


def assemble():
    m = Parts()
    for k,v in {**grounds.COLORS, **hall.PALETTE}.items():
        m.color(k,v)
    buildings.build(m)
    assert m.removed == 6, "请检查校园生成器的南门内侧标高及踏步定义"
    court.build(m)
    lobby(m)
    m.group("二层 / 外廊栏杆")
    east.balcony(m)
    for edge in routes.LINKS:
        if "Hongyi" in edge:
            other = next(k for k in edge[-2:] if k != "Hongyi")
            if other=="Library":
                north.library_links(m)
                continue
            name = {"Boya":"博雅书院","Xingjian":"行健体艺馆","Chengyi":"诚意书院",
                    "Mingde":"明德演艺厅"}[other]
            m.group("连廊 / 通往" + name)
            east.bridge_end(m, edge)
    study = upper.prepare_study(m)
    east.build(m)
    for key, faces in list(m.groups.items()):
        if key.startswith(("二层 / 东翼教室","二层 / 东翼门前")):
            m.group(key.replace("东翼","西翼"))
            for mat, points in faces:
                m.face(mat, [(-x,y,z) for x,y,z in reversed(points)])
    east.upper_floors(m)
    stairs.build(m)
    north.build(m)
    upper.build(m,study)
    upper.ceiling_lights(m)
    m.groups = {k:v for k,v in m.groups.items() if v}
    return m


if __name__ == "__main__":
    model = assemble()
    print(len(model.groups), "objects,", sum(map(len, model.groups.values())), "faces")
    for name, faces in model.groups.items():
        print(name, len(faces))
