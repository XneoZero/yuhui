"""把弘毅楼的六个二层出口接回校园。输入为 generate.assemble() 的世界坐标模型。"""
from math import ceil

import buildings
import grounds
import north
import routes
from terrain import block


DECK_X = routes.DECK[2]
DECK_SOUTH = routes.DECK[1]
TURN = DECK_SOUTH + north.BRIDGE_W / 2
HEIGHT = routes.LEVEL["Hongyi"]


def _library(m):
    # 保留原图书馆首层、屋顶板和行知书院桥口。南边中线不留豁口，
    # 弘毅楼来桥从甲板东西两边进入，原来的两段侧栏随之缩短。
    w, s, e, n = routes.DECK
    m.group("Library")
    m.faces[:] = [(mat, pts) for mat, pts in m.faces
                  if not (mat in ("YhFascia", "YhMetal") and min(p[1] for p in pts) > HEIGHT-.05)]
    m.solids[:] = [b for b in m.solids if b["center"]["y"] < HEIGHT]
    routes.guard(m, "x", w+.1, e-.1, s+.08, HEIGHT)
    routes.guard(m, "x", w+.04, e-.04, n-.08, HEIGHT, [(routes.AXIS_X, 1.90)])
    for x in (w+.1, e-.1):
        routes.guard(m, "z", s+north.BRIDGE_W-.08, n, x, HEIGHT)


def _return_bridge(m, sign):
    # 图书馆每侧比北侧桥头轴线窄约 10 米。暂按直角折回，
    # 两个桥段不叠板，栏杆沿外边界连续，转角处不设横栏。
    x, r = north.BRIDGE_MID, north.BRIDGE_W/2
    z0, z1, z2 = north.NORTH, DECK_SOUTH, DECK_SOUTH + 2*r
    assert routes.DECK[0] == -DECK_X and DECK_X < x-r and z0 < z1 and z2 < routes.DECK[3]
    assert HEIGHT == routes.LEVEL["Library"] == north.SECOND

    def span(l, u):
        return sorted((sign*l, sign*u))

    for a, b, south, end in ((x-r,x+r,z0,z1), (DECK_X,x+r,z1,z2)):
        left, right = span(a,b)
        block(m,"Paving",left,right,south,end,HEIGHT,HEIGHT-.31)
        block(m,"YhFascia",left,right,south,end,HEIGHT-.31,HEIGHT-.49,False)
        block(m,"YhFrame",left,right,south,end,HEIGHT-.49,HEIGHT-.53,False)
    for i in range(1,4):
        m.box("Granite",sign*x,HEIGHT+.002,z0+(z1-z0)*i/4,2*r-.10,.004,.015)
    count = ceil((x-r-DECK_X)/1.25)
    for i in range(1,count+1):
        u = DECK_X+(x-r-DECK_X)*i/count
        m.box("Granite",sign*u,HEIGHT+.002,TURN,.015,.004,2*r-.10)
    for u, end in ((x-r+.06,z1+.08),(x+r-.06,z2-.08)):
        routes.guard(m,"z",z0,end,sign*u,HEIGHT)
        routes.guard(m,"x",*span(DECK_X-.1,u),end,HEIGHT)
    # 转角框柱放在桥边，桥下保留南北通行净宽。
    for u in (x-r+.47,x+r-.47):
        for z in (z1+.47,z2-.47):
            m.box("YhStone",sign*u,(HEIGHT-.53)/2,z,.46,HEIGHT-.53,.46,solid=True)
        m.box("YhFrame",sign*u,HEIGHT-.65,TURN,.52,.24,2*r-.22)


def _walkways(m):
    m.group("Walkways")
    m.faces.clear()
    m.solids.clear()
    # 单体自带二层的外廊、窗墙和开口。其余校园连廊按原参数保留。
    for key, *_, kind in buildings.BUILDINGS:
        if key not in ("Library","Xingjian","Mingde","Hongyi"):
            routes.balcony(m,key,kind)
    for edge in routes.LINKS:
        axis,line,a,b,west,east = edge
        if (west,east) == ("Hongyi","Library"):
            for sign in (-1,1):
                _return_bridge(m,sign)
        else:
            routes.bridge(m,*edge)
            if (west,east) == ("Hongyi","Boya"):
                # routes.bridge 在南栏给旧外梯留有 3.06 米豁口。补齐横杆、
                # 竖杆与碰撞，端柱沿用两侧已经存在的立柱。
                z = line-1.74
                for y,h,d,mat in ((1.05,.09,.11,"YhFascia"),(.14,.05,.09,"YhMetal")):
                    routes.bar(m,axis,40.47,43.53,z,d,HEIGHT+y,HEIGHT+y+h,mat)
                for i in range(1,10):
                    u = 40.47+i*.306
                    routes.bar(m,axis,u-.024,u+.024,z,.055,HEIGHT-.03,HEIGHT+1.09,"YhFascia")
                m.collider(42,HEIGHT+.56,z,3.06,1.18,.11)


def _courtyard(m):
    # 园景组原有两株树与新版乔木同位。按范围删除这些树的枝叶和树干，
    # 其余随机植被直接沿用，不改变随机数序列。
    def in_court(x,z):
        return abs(x)<20 and 80<z<92
    m.group("Gardens")
    m.faces[:] = [(mat,pts) for mat,pts in m.faces if not all(in_court(x,z) for x,_,z in pts)]
    m.solids[:] = [b for b in m.solids if not in_court(b["center"]["x"],b["center"]["z"])]

    # 校园旧铺装与 court._paving 同标高。只保留楼外 2 米边带和整片公共地面碰撞。
    w,s,e,n = next(buildings.rect(ext) for key,ext,*_ in buildings.BUILDINGS if key=="Hongyi")
    m.group("Site")
    old = m.faces.copy()
    m.faces.clear()
    for mat,pts in old:
        xs,ys,zs = zip(*pts)
        if mat=="Moss" and min(xs)>-20 and max(xs)<20 and min(zs)>=80 and max(zs)<=92:
            continue
        if (mat=="Paving" and min(ys)==max(ys)==.018 and
                (min(xs),min(zs),max(xs),max(zs))==(w-2,s-2,e+2,n+2)):
            for a,b,c,d in ((w-2,e+2,s-2,s),(w-2,e+2,n,n+2),(w-2,w,s,n),(e,e+2,s,n)):
                grounds.slab(m,mat,(a+b)/2,(c+d)/2,b-a,d-c,.018)
        else:
            m.faces.append((mat,pts))


def build(m):
    """就地更新已生成的校园。弘毅楼自身及其门厅由调用方单独替换。"""
    assert m.datum==0
    _library(m)
    _walkways(m)
    _courtyard(m)
    # 原 Access 里食堂的西梯独立保留。其余为旧东外梯、穿北翼直梯与旧心理教室。
    m.group("Access")
    m.faces[:] = [(mat,pts) for mat,pts in m.faces if min(z for _,_,z in pts)>130.]
    m.solids[:] = [b for b in m.solids if b["center"]["z"]>130.]
