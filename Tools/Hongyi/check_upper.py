"""检查弘毅楼二至五层续梯和上层回廊。独立运行只读取模型生成器。"""
from collections import defaultdict
from itertools import accumulate
from math import ceil, floor

from model import assemble
from buildings import MAIN
import north_stairs as north
import stairs as south


def _clip(points, axis, bound, sign):
    """将面裁到行走路线一侧，斜底板不能只比较整个包围盒的高度。"""
    cut = []
    a = points[-1]
    for b in points:
        da = (a[axis]-bound)*sign
        db = (b[axis]-bound)*sign
        if (da >= 0) != (db >= 0):
            t = da / (da-db)
            cut.append(tuple(u+t*(v-u) for u,v in zip(a,b)))
        if db >= 0:
            cut.append(b)
        a = b
    return cut


def _cells(a, b, c, d):
    for i in range(floor(a/2), floor(b/2)+1):
        for j in range(floor(c/2), floor(d/2)+1):
            yield i, j


class Paths:
    """对全部分组检查，不使用相机隐藏列表。沿中心线检查落脚面和连续净空。"""
    def __init__(self, model):
        self.bins = defaultdict(list)
        self.count = 0
        for key, faces in model.groups.items():
            for mat, points in faces:
                x,y,z = zip(*points)
                if max(y)<7 or min(y)>22 or max(z)<53 or min(z)>121:
                    continue
                a,b,c,d = min(x),max(x),min(z),max(z)
                if a>29 or b<-29:
                    continue
                item = a,b,c,d,min(y),max(y),key,mat,points
                for cell in _cells(a,b,c,d):
                    self.bins[cell].append(item)

    def query(self, a,b,c,d,low,high):
        seen = set()
        for cell in _cells(a,b,c,d):
            for item in self.bins[cell]:
                l,r,s,n,lo,hi = item[:6]
                if r<a or l>b or n<c or s>d or hi<low or lo>high or id(item) in seen:
                    continue
                seen.add(id(item))
                yield item

    def walk(self, name, start, end, y):
        # 中心线两边各 20 cm，留出铺地面层和踏步收边。净空 2.1 m 是本模型的测试值。
        x,z = start
        u,v = end
        assert x == u or z == v
        along_x = x != u
        a,b,c,d = min(x,u),max(x,u),min(z,v),max(z,v)
        begin, finish = (a,b) if along_x else (c,d)
        if along_x:
            c,d = c-.2,d+.2
        else:
            a,b = a-.2,b+.2
        # 排除分段端点恰好相邻的下一级立面。
        a,b,c,d = a+.0001,b-.0001,c+.0001,d-.0001
        support = []
        for l,r,s,n,lo,hi,key,mat,points in self.query(a,b,c,d,y-.003,y+2.10):
            if lo==hi and y-.003<=lo<=y+.03 and l<r and s<n:
                if along_x and s<=z<=n:
                    support.append((l,r))
                elif not along_x and l<=x<=r:
                    support.append((s,n))
            if hi<=y+.03:
                continue
            for axis,bound,sign in ((0,a,1),(0,b,-1),(2,c,1),(2,d,-1)):
                points = _clip(points, axis, bound, sign)
                if not points:
                    break
            if points:
                heights = [p[1] for p in points]
                if max(heights)>y+.03 and min(heights)<y+2.10:
                    raise ValueError(f"{name} 净空受阻，{key} {mat}，位置 {points[0]}，行走标高 {y:.3f}")
        covered = begin
        for left,right in sorted(support):
            if left > covered+.002:
                break
            covered = max(covered, right)
        if covered < finish-.002:
            raise ValueError(f"{name} 缺少落脚面，{start} 至 {end}，标高 {y:.3f}，断点 {covered:.3f}")
        self.count += 1

    def opening(self, name, shaft, side, high):
        left, right = sorted((side*shaft.INNER, side*shaft.OUTER))
        for l,r,s,n,lo,hi,key,mat,_ in self.query(
                left+.03, right-.03, shaft.SOUTH+.03, shaft.NORTH-.03, high-.30, high+.02):
            if lo==hi and l<r and s<n and "梯井栏杆" not in key and not key.endswith("续梯"):
                raise ValueError(f"{name} 楼板侵入梯井，{key} {mat}，X={l,r} Z={s,n} Y={lo}")


def _steps(faces, x, direction):
    # 正法线的 Paving 面为踏面，长于一米的是折返平台。
    result = []
    for mat,pts in faces:
        if mat != "Paving":
            continue
        xs,ys,zs = zip(*pts)
        if not (min(xs)<x<max(xs) and min(ys)==max(ys) and 0<max(zs)-min(zs)<1):
            continue
        a,b,c = pts[:3]
        if (b[2]-a[2])*(c[0]-a[0]) > (b[0]-a[0])*(c[2]-a[2]):
            result.append((min(zs),max(zs),ys[0]))
    return sorted(result,reverse=direction<0)


def _stair(model, paths, name, shaft, side, low, high, last):
    faces = model.groups[name+"续梯"]
    guards = model.groups[name+"梯井栏杆"]
    paths.opening(name, shaft, side, high)
    direction = 1 if shaft is north else -1
    edge,back,corridor = ((shaft.SOUTH,shaft.NORTH,108.3) if direction==1
                          else (shaft.NORTH,shaft.SOUTH,70.2))
    half = (low+high)/2
    inner = side*(shaft.INNER+shaft.WIDTH/2)
    outer = side*(shaft.OUTER-shaft.WIDTH/2)
    turn = shaft.TURN
    center = (turn+back)/2
    paths.walk(name, (inner,center), (outer,center), half)
    for first,x in ((True,inner),(False,outer)):
        # 从梯口向折返点检查。内侧递增、外侧递减，两个梯段同处一块平台。
        rows = _steps(faces, x, direction)
        count = ceil((half-low)/.165)
        if len(rows)!=count:
            raise ValueError(f"{name} X={x} 踏面数 {len(rows)}，预期 {count}")
        floor_y = low if first else high
        start = rows[0][0 if direction==1 else 1]
        approach = edge-direction*.65 if first and low==MAIN[0] else corridor
        paths.walk(name, (x,approach), (x,start), floor_y)
        if approach==corridor:
            paths.walk(name, (x,corridor), (side*23.35,corridor), floor_y)
        prev = start
        for i,(a,b,y) in enumerate(rows):
            p,q = (a,b) if direction==1 else (b,a)
            expected = floor_y+(half-floor_y)*(i+int(first))/count
            if abs(prev-p)>.001 or abs(y-expected)>.001:
                raise ValueError(f"{name} X={x} 第 {i+1} 级踏面断开或标高不符，{p,q,y}")
            paths.walk(name, (x,p), (x,q), y)
            prev = q
        if abs(prev-turn)>.001:
            raise ValueError(f"{name} 未接折返平台")
        paths.walk(name, (x,turn), (x,center), half)

    def top_bar(x,z):
        for mat,pts in guards:
            xs,ys,zs = zip(*pts)
            if (mat=="YhFascia" and min(ys)>high+1 and min(xs)<=x<=max(xs)
                    and min(zs)<=z<=max(zs)):
                return True
        return False
    front = edge-direction*.06
    if (top_bar(inner, front)!=last or top_bar(outer, front)
            or not top_bar((inner+outer)/2, front)
            or not top_bar((inner+outer)/2, back+direction*.06)
            or not top_bar(side*(shaft.INNER-.06), center)
            or not top_bar(side*(shaft.OUTER+.06), center)):
        raise ValueError(f"{name} 梯井护栏或进出口不符")


def _perimeter(m,paths,tag,base):
    """真实门洞、平台外窗和窗下墙。按窗格中部的法向线检查。"""
    def window(name,x,z,across_x,material):
        def surfaces(dy):
            found=set()
            for mat,pts in m.groups[name]:
                u,v,w=zip(*pts)
                if min(u)<=x<=max(u) and min(w)<=z<=max(w) and min(v)<=base+dy<=max(v):
                    found.add(mat)
                elif min(v)<base+dy<max(v):
                    if across_x and min(w)<z<max(w) and abs(u[0]-x)<.19 and min(u)==max(u):
                        found.add(mat)
                    if not across_x and min(u)<x<max(u) and abs(w[0]-z)<.19 and min(w)==max(w):
                        found.add(mat)
            return found
        assert surfaces(1.64)=={material},(name,x,z,surfaces(1.64))
        assert "YhStone" in surfaces(.42),name

    for i in range(3):
        x=-18.60+i*12.40+1.33
        paths.walk(tag+"南教室", (x,67.55),(x,70.2),base)
    for side,label in ((-1,"西"),(1,"东")):
        for i in range(2):
            x=side*(9.92*i+1.25)
            paths.walk(tag+"北教室", (x,108.3),(x,111.1),base)
        window(tag+" / 南立面"+label+"侧平台窗墙",31.57*side,50.47,False,"HySouthGlass")
        window(tag+" / 北平台窗墙",32.47*side,121.15,False,"LobbyGlass")
        for z in (60.52,109.4,115.45):
            window(tag+" / "+label+"立面",36.15*side,z,True,"LobbyGlass")


def run(m):
    paths = Paths(m)
    levels = tuple(accumulate(MAIN))
    for i,tag in enumerate(("三层","四层","五层"),1):
        low,high = levels[i-1],levels[i]
        _perimeter(m,paths,tag,high)
        for side, label in ((1,"东"),(-1,"西")):
            for wing,shaft in (("南",south),("北",north)):
                _stair(m,paths,f"{tag} / {label}{wing}",shaft,side,low,high,i==3)
            x = side*23.35
            paths.walk(tag+label+"廊", (x,70.2), (x,108.3), high)
        for label,z in (("南",70.2),("北",108.3)):
            paths.walk(tag+label+"廊", (-23.35,z), (23.35,z), high)
    print(f"三至五层 12 处折返梯和三圈回廊、南北教室门洞及四角窗墙通过，共检查 {paths.count} 段。")


if __name__ == "__main__":
    run(assemble())
