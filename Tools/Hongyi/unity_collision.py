"""弘毅楼静态步行碰撞。沿用单体构件分组、校园坐标和面绕序。"""

from math import isclose


def _prisms(faces):
    """Model.prism 顺序为底面、顶面、各侧面。忽略单独的装饰面。"""
    i = 0
    while i + 1 < len(faces):
        material, bottom = faces[i]
        other, top = faces[i+1]
        n = len(bottom)
        if (material == other and n in (3, 4) and len(top) == n and
                all(x == a and z == c and y < b for (x,y,z),(a,b,c) in zip(reversed(bottom),top))):
            yield material, list(reversed(bottom)), top
            i += n + 2
        else:
            i += 1


def _solid(out, bottom, top):
    # MeshCollider 单面生效，地板底、窗的内外面及墙端均保留。
    out.append(bottom[::-1])
    out.append(top)
    for i in range(len(top)):
        out.append([bottom[i-1], bottom[i], top[i], top[i-1]])


def _drop(out, top, depth):
    _solid(out, [(x, y-depth, z) for x,y,z in top], top)


def _box(out, a, b, s, n, low, high):
    _drop(out, [(a,high,s), (a,high,n), (b,high,n), (b,high,s)], high-low)


def _stair(out, material, bottom, top, height):
    if material == "HallWhite":
        # 以实际斜梁为基准，梁底距两端平台均为 33 cm。坐标从梁底上移，
        # 不改变井口、折返位置和层高，也不把整跑楼梯下方封死。
        _solid(out, bottom, [(x,y+.33,z) for x,y,z in bottom])
    elif material == "HallFloor" or (material == "Paving" and isclose(height,.30)):
        # 入口、出口的平段与半层平台。每一级 .31 m 厚的踏板不单独碰撞。
        _solid(out, bottom, top)
    elif material == "YhFascia" and isclose(height,.09):
        _drop(out, top, 1.14)


def _entry(out, prisms):
    # 门前六级室外踏步连成斜面，最后一级与平台共边。
    steps = []
    for mat,bottom,top in prisms:
        if mat == "Granite":
            _solid(out,bottom,top)
        elif mat == "YhStone":
            steps.extend(top)
    xs,ys,zs = zip(*steps)
    a,b,s,n,y = min(xs),max(xs),min(zs),max(zs),max(ys)
    _solid(out, [(a,-.01,s), (a,-.01,n), (b,-.01,n), (b,-.01,s)],
           [(a,0.,s), (a,y,n), (b,y,n), (b,0.,s)])


def _desks(out, name, top):
    # 每组普通课桌用一个实心轮廓，向座位一边延伸到椅背。讲台保持原深度。
    xs,ys,zs = zip(*top)
    a,b,s,n,y = min(xs),max(xs),min(zs),max(zs),max(ys)
    if min(b-a,n-s) < .6:
        if "北翼" in name:
            if "西" in name:
                a -= .535
            else:
                b += .535
        elif "南翼" in name:
            s -= .55
        else:
            n += .52
        height = .78
    else:
        height = .96
    _box(out,a,b,s,n,y-height,y)


def _part(name, faces):
    out = []
    prisms = _prisms(faces)
    if name.startswith("连廊 / "):
        return out  # 全校连廊组件负责完整的跨楼碰撞
    if name == "首层 / 室外前阶与平台":
        _entry(out,prisms)
        return out
    if name == "场地 / 庭院铺装":
        # 36 × 43 块地砖之间的分缝不参与碰撞。
        x,y,z = zip(*(p for mat,face in faces if mat.startswith("CourtTile") for p in face))
        out.append([(min(x),max(y),min(z)), (min(x),max(y),max(z)),
                    (max(x),max(y),max(z)), (max(x),max(y),min(z))])
        return out
    if name == "首层 / 大厅与架空层":
        out.extend(pts for mat,pts in faces if mat == "HallFloor")
    if name == "三层 / 心理教室":
        # 按 C8 六张拼桌与座位的六边形外沿取轮廓，避免矩形侵入门边过道。
        for x in (14.88-2.37,14.88+2.37):
            for z in (115.625-3.44*.96,115.625+3.44*.96):
                top = [(x+dx,12.31,z+dz) for dx,dz in
                       ((-1.45,0),(-.77,1.25),(.77,1.25),(1.45,0),(.77,-1.25),(-.77,-1.25))]
                bottom = [(a,11.50,c) for a,b,c in top]
                for i in range(6):
                    out.append([bottom[i-1],bottom[i],top[i],top[i-1]])
                out.extend([top[:4], [top[0],*top[3:]], bottom[:4][::-1],
                            [bottom[5],bottom[4],bottom[3],bottom[0]]])
        return out

    stair = name.endswith(("折返梯","梯段与平台","续梯"))
    for material,bottom,top in prisms:
        xs,ys,zs = zip(*top)
        width,depth = max(xs)-min(xs), max(zs)-min(zs)
        h = top[0][1]-bottom[0][1]
        if stair:
            _stair(out,material,bottom,top,h)
        elif name.endswith(("门厅平地","门外缓坡","侧地面收口")):
            _solid(out,bottom,top)
        elif name.endswith("中庭环廊") and material == "YhFascia":
            # 四面回廊的连续水平扶手代替数百根栏杆。
            if isclose(h,.075) and max(width,depth)>10:
                _drop(out,top,1.10)
        elif name.endswith(("梯井栏杆","梯口栏杆","外廊栏杆","临院走廊")):
            if material == "YhFascia" and isclose(h,.09):
                _drop(out,top,1.14)
        elif name.endswith("中厅栏板与扶手"):
            if material == "HallTimber" and isclose(h,.082):
                _drop(out,top,1.16)
            elif material == "HallWhite" and h>2:
                _solid(out,bottom,top)
        elif material == "RmOak":
            _desks(out,name,top)
        elif material == "HallTable" or (
                name.endswith("架空层桌椅") and material in ("HallGold","HallStool")
                and min(width,depth)>.3):
            _drop(out,top,max(ys)-.04)
        elif material in ("CourtSlate","CourtSoil") or (
                name.endswith("树池与坐凳") and material in ("YhFrame","YhSoffit")):
            _solid(out,bottom,top)
        elif material in ("YhFrame","YhStone","YhAmber","HallWhite","HallStone",
                          "HallYellow","HallBronze","LobbyGlass","HySouthGlass","YhPane"):
            # 楼板取结构板，跳过板面上 12 mm 厚的贴砖和外墙薄饰条。
            if h>.18 and (min(width,depth)>.055 or material.endswith("Glass")):
                _solid(out,bottom,top)
        elif material == "YhSoffit" and "翼教室 " in name and h>2:
            _solid(out,bottom,top)  # 向内开启的门扇及门框
        elif name.endswith("雨棚与支柱") and material == "YhFascia" and h>3:
            _solid(out,bottom,top)
        elif name.endswith("南门框与玻璃") and material in ("YhReflect","Ink") and h>3:
            _solid(out,bottom,top)
        elif material == "LobbyFrame" and h>2:
            _solid(out,bottom,top)
    return out


def collision(m):
    """返回部件名到三角形或四边形的映射，保留原校园绝对位置及米制单位。"""
    result = {}
    for name,faces in m.groups.items():
        # 相邻实体共享的反向内壁不参与接触，尤其是台阶坡顶和侧面收坡。
        shell = {}
        for points in _part(name,faces):
            key = tuple(sorted(tuple(round(v,5) for v in p) for p in points))
            if key in shell:
                del shell[key]
            else:
                shell[key] = points
        if shell:
            part = result[name] = []
            for points in shell.values():
                # 东西侧地面同时接三种标高，非共面的四边形按可见网格对角线分割。
                if name.endswith("侧地面收口") and len(points)==4 and len({y for _,y,_ in points})>2:
                    part.extend((points[:3], [points[0],points[2],points[3]]))
                else:
                    part.append(points)
    return result
