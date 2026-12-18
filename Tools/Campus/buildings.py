"""育辉高中楼群。坐标取自 1280 × 710 总平面图，立面和檐高按航拍估算。"""

import elevations
import plaza
import academy_access
import dining
import samples
import lake_gallery
from terrain import AXIS_X, BASE, block

# 标高从室外地面起算。各项按自下而上的层高（米）排列，屋面另计。
# 弘毅楼首层净高 7.2 m，楼板厚 0.3 m。图书馆是同标高的单层屋面平台。
ACADEMY = (5.05, 4.10, 4.10, 4.55)
DORMITORY = (4.20,) + (3.65,)*5
MAIN = (7.50, 4.0, 3.90, 3.90, 4.10)  # 综合楼登记地上五层，首层含挑高大厅
GYM = (4.65, 4.30, 9.80)
AUDITORIUM = (4.65, 4.30, 9.80)

# 露天二层横桥：轴线 Z、西端、东端。立面开口与 routes.py 桥面共用。
CROSS_LINKS = (
    (64,'Xingjian','Hongyi'),
    (64,'Hongyi','Mingde'),
    (111,'Chengyi','Hongyi'),
    (109,'Hongyi','Boya'),
    (148,'Chengyi','Xingzhi'),
    (147,'Xingzhi','Boya'),
    (258,'Xianzhu','Xingui'),
    (258,'Xingui','Huilan'),
    (250,'Jinsong','Siyuan'),
)


def centered(width, top, bottom):
    """平面图上的中轴略有倾斜，南北向楼群按原宽度居中。"""
    mid = 551 + 2 * AXIS_X
    return mid - width / 2, top, mid + width / 2, bottom


# 名称、外檐像素框、天井内檐像素框、层高、形制。北端两栋宿舍之间的间隙也以南门为中线。
BUILDINGS = (
    ('Xianzhu',  (100, 30, 198, 154), (100, 62, 168, 122), DORMITORY, 'open'),
    ('Xingui',   (254, 32, 352, 155), (254, 65, 323, 123), DORMITORY, 'open'),
    ('Huilan',   (380, 29, 533, 171), (411, 61, 503, 139), DORMITORY, 'dorm'),
    ('Jinsong',  (569, 31, 721, 174), (598, 63, 690, 142), DORMITORY, 'dorm'),
    ('Siyuan',   (774, 72, 905, 172), (813,113, 864, 144), (5.0, 4.65, 4.65), 'dining'),
    ('Xingzhi',  centered(153,248,368), centered(97,283,332), (5.05, 4.10, 4.10, 4.10, 4.55), 'class'),
    ('Library',  centered(90,376,402), None, MAIN[:1], 'library'),
    ('Chengyi',  (315,322, 449, 452), (344,357, 421, 418), ACADEMY, 'class'),
    ('Boya',     (665,329, 800, 459), (694,364, 771, 425), ACADEMY, 'class'),
    ('Hongyi',   centered(150,407,554), centered(83,441,506), MAIN, 'main'),
    ('Xingjian', (343,501, 420, 615), (355,522, 400, 583), GYM, 'hall'),
    ('Mingde',   (667,504, 745, 625), (688,525, 732, 603), AUDITORIUM, 'hall'),
)


def rect(pixels):
    left, top, right, bottom = pixels
    return (left - 551) / 2, (652 - bottom) / 2, (right - 551) / 2, (652 - top) / 2


def wall_bounds(ext):
    left, bottom, right, top = rect(ext)
    eave = 1.35
    return left + eave, bottom + eave, right - eave, top - eave


def roof(m, outer, inner, height, open_west):
    """两面排水的四坡屋面，环脊及内外包边。开口宿舍省略西翼。"""
    def loop(bounds, y):
        w, s, e, n = bounds
        return [(w, y, s), (w, y, n), (e, y, n), (e, y, s)]

    ridge = [(a + b) * .5 for a, b in zip(outer, inner)]
    rise = min(2.0, (outer[2] - outer[0]) * .031)
    bands = [
        (outer, height, 'YhSoffit'),
        (outer, height + .16, 'YhFascia'),
        (outer, height + .42, 'YhZinc'),
        (outer, height + .55, 'YhRoof'),
        (ridge, height + .55 + rise, 'YhRoof'),
        (inner, height + .55, 'YhZinc'),
        (inner, height + .42, 'YhFascia'),
        (inner, height, 'YhSoffit'),
    ]
    for j, (bounds, y, material) in enumerate(bands):
        a = loop(bounds, y)
        b = loop(*bands[(j + 1) % len(bands)][:2])
        for i in range(int(open_west), 4):
            k = (i + 1) % 4
            m.face(material, [a[i], a[k], b[k], b[i]])
    if open_west:
        for i in (0, 1):
            cap = [loop(b, y)[i] for b, y, _ in bands if y not in (height + .16, height + .42)]
            m.face('YhFascia', cap[::-1] if i == 0 else cap)
    # 蓝灰金属面上的斜向接缝
    a, b = loop(outer, height + .56), loop(inner, height + .56)
    for i, ((x, y, z), (u, _, v)) in enumerate(zip(a, b)):
        if open_west and i < 2:
            continue
        for px, pz in ((x, z), (u, v)):
            mx, mz = (x + u) / 2, (z + v) / 2
            dx, dz = (mz - pz) * .009, (px - mx) * .009
            m.face('YhZinc', [(px - dx, y, pz - dz), (mx - dx, y + rise, mz - dz),
                              (mx + dx, y + rise, mz + dz), (px + dx, y, pz + dz)])


def facade(m, x, z, nx, nz, width, levels, kind, opening=0, axis=0, open_base=False, bridges=()):
    """在局部立面坐标中分层铺窗带、遮阳板、廊柱。d 为距外墙的距离。"""
    def point(u, y, d):
        return x - nz * u + nx * d, y, z + nx * u + nz * d

    def panel(mat, u, y, w, h, d):
        l, r, b, t = u - w / 2, u + w / 2, y - h / 2, y + h / 2
        m.face(mat, [point(l, b, d), point(l, t, d), point(r, t, d), point(r, b, d)])

    def trim(mat, u, y, w, h, depth):
        m.box(mat, *point(u, y, depth / 2), w if nz else depth, h, depth if nz else w)

    height = sum(levels)
    first = levels[0]
    bay_count = max(2, round((width - 3) / 7.4))
    bay = (width - 3) / bay_count
    inner = kind == 'atrium'
    dorm = kind in ('open', 'dorm')
    door = (x - axis) * nz + (axis - z) * nx
    for level, pitch in enumerate(levels):
        y = sum(levels[:level])
        lobby = level == 0
        if (open_base and lobby) or (level == 1 and not inner):
            continue
        if kind == 'dining' and level == 2 and nx == -1:
            continue
        sill = .28 if lobby else (.95 if dorm else .80)
        glass = pitch - sill - .45
        # 门洞下方所有装饰都跟随体块断开，保证视野贯通。
        gap = opening if lobby else 0
        spans = [(-width / 2 + 1.5, width / 2 - 1.5)]
        if gap:
            spans = [(spans[0][0], door - gap / 2), (door + gap / 2, spans[0][1])]
        for left, right in spans:
            mid, span = (left + right) / 2, right - left
            if not inner or lobby:
                panel('YhPane' if level % 2 else 'YhBlue', mid, y + sill + glass / 2, span, glass, .04)
                panel('YhReflect', mid, y + sill + glass - .34, span, .64, .064)
                panel('YhMetal', mid, y + sill + glass - .68, span, .085, .09)
            if lobby:
                panel('YhFascia', mid, .14, span, .28, .045)
            if (inner or dorm) and not lobby:
                trim('YhFrame', mid, y, span, .19, .98)
                for rise in (.13, 1.07):
                    panel('YhFascia', mid, y + rise, span, .064, .87)
                n = max(1, round(span / .27))
                for j in range(n + 1):
                    panel('YhFascia', left + j * span / n, y + .57, .042, 1.02, .88)
            if inner and not lobby:
                bays = max(1, round(span / 7.4))
                for col in range(bays):
                    u = left + span * (col+.5) / bays
                    pane = span / bays
                    panel('YhStone',u,y+pitch*.5,pane,pitch-.2,.15)
                    panel('YhBlue',u-.7,y+pitch*.48,pane*.53,1.78,.18)
                    for off in (-2,-1,0,1,2):
                        panel('YhMetal',u-.7+off*pane*.088,y+pitch*.48,.052,1.78,.20)
                    panel('YhSoffit',u+pane*.35,y+1.23,.98,2.45,.22)
                    panel('YhPane',u+pane*.35,y+1.95,.63,.6,.24)
                trim('YhAmber',mid,y-.06,span,.29,1.02)
            if not inner:
                n = max(1, round(span / 1.48))
                for j in range(1, n):
                    panel('YhMetal', left + j * span / n, y + sill + glass / 2, .105, glass, .105)
            # 暖色竖向遮阳片，体艺馆、演艺厅的二三层更密。
            if (kind == 'hall' and not lobby) or (kind == 'class' and level == 1 and nx):
                n = max(2, round(span / 2.25))
                for j in range(1, n):
                    trim('YhAmber', left + j * span / n, y + pitch / 2, .24, pitch - .18, .68)
        if level:
            trim('YhFrame', 0, y, width - .15, .37, .42)
            if kind in ('main', 'class', 'hall', 'dorm', 'open'):
                trim('YhAmber', 0, y - .16, width - .34, .075, .48)

    for j in range(bay_count + 1):
        u = bay * (j - bay_count / 2)
        low = first if open_base or (opening and abs(u - door) < opening / 2 + .6) else 0
        accent = (kind == 'main' and nz and 1 < j < bay_count - 1) or (
            (dorm or kind == 'dining') and j == max(1, bay_count // 3)) or (
            inner and not j % 3)
        w = 1.12 if accent else (.64 if dorm else .49)
        mat = 'YhAmber' if accent else 'YhFrame'
        if any(abs(z+nx*u-line)<academy_access.BRIDGE_HALF+w/2 for line in bridges):
            if low < first:
                trim(mat,u,(first+low)/2,w,first-low,.65)
            low = sum(levels[:2])
        trim(mat, u, (height + low) / 2, w, height - low, .65)
    if opening and not open_base:
        for sign in (-1, 1):
            trim('YhFrame', door + sign * (opening / 2 + .25), first / 2, .5, first, .54)


def passage_detail(m, x, south, north, width, pitch, branch=0):
    """穿楼门廊。每个柱跨以暗色玻璃和铜色吊顶收边。"""
    count = max(1, round((north - south) / 5.4))
    step = (north - south) / count
    for j in range(count):
        z = south + (j + .5) * step
        m.box('YhSoffit', x, pitch - .17, z, width, .34, .37)
        m.box('YhFrame', x, pitch - .35, z, width * .33, .05, .21)
        for sign in (-1, 1):
            if sign == branch and abs(z-lake_gallery.ENTRY_Z) < (step+lake_gallery.DOOR_WIDTH)/2:
                continue
            side = x + sign * width / 2
            m.box('YhFascia', side - sign * .055, 1.52, z, .14, 3.04, step - .87)
            m.box('YhPane', side - sign * .137, 1.55, z, .065, 2.80, step - 1.12)
            m.box('YhMetal', side - sign * .18, 1.55, z, .05, 2.84, .11)
            for dz in (-.18, .18):
                m.box('YhAmber', side - sign * .21, 1.27, z + dz, .09, .72, .058)


def corridor_back(m, a, b, plane, sign, floor, along_z):
    """二层走廊内侧的门窗。以墙面为基准，避免窗带跨过连廊出入口。"""
    def panel(mat, u, y, w, h, depth):
        f=plane+sign*depth
        x,z=(f,u) if along_z else (u,f)
        m.box(mat,x,floor+y,z,.035 if along_z else w,h,w if along_z else .035)
    count=max(1,round((b-a)/7.4))
    size=(b-a)/count
    for i in range(count):
        u=a+(i+.5)*size
        panel('YhBlue',u-.72,1.70,size*.54,1.57,.04)
        panel('YhReflect',u-.72,2.19,size*.54,.36,.08)
        for j in range(-2,3):
            panel('YhMetal',u-.72+j*size*.09,1.70,.05,1.57,.12)
        panel('YhSoffit',u+size*.33,1.24,1.08,2.48,.05)
        panel('YhPane',u+size*.33,1.88,.68,.58,.10)
    panel('Granite',(a+b)/2,.13,b-a,.26,.09)


def building(m, key, ext, void, levels, kind):
    m.group(key)
    outer = rect(ext)
    left, bottom, right, top = outer
    w, s, e, n = wall_bounds(ext)
    bridges = {
        -1: sorted(z for z,_,east in CROSS_LINKS if east==key),
         1: sorted(z for z,west,_ in CROSS_LINKS if west==key),
    }
    dorm_side = {'Huilan':1, 'Jinsong':-1}.get(key,0)
    height = sum(levels)
    pitch = levels[0]
    opened = kind == 'open'
    atrium = void and kind != 'hall'
    gap = {'main': 10.5, 'class': 8, 'library': 8, 'dorm': 5.4, 'dining': 7}.get(kind, 0)

    second = pitch + levels[1]
    # 二楼外围后退，形成真实可走的环廊。内院侧保留实体核心。
    def mass(a,b,c,d,passage=0):
        x = (a+c)/2
        open_base = key=='Hongyi' and b<105
        bay = key=='Chengyi' and a==w and d>academy_access.CHENGYI_BAY[0] and b<academy_access.CHENGYI_BAY[1]
        if bay:
            academy_access.west_bay(m,a,b,c,d,levels,courtyard=d<n)
        elif key == 'Siyuan' and b == s:
            dining.build(m,a,b,c,d,passage,pitch-.3)
        elif academy_access.passage(m,key,a,b,c,d,w,e,pitch):
            pass
        elif not open_base:
            if passage:
                branch = dorm_side if b==s else 0
                for side,start,end in ((-1,a,x-passage/2),(1,x+passage/2,c)):
                    if side == branch:
                        lake_gallery.dorm_passage(m,start,end,b,d,pitch-.3)
                    else:
                        block(m,'YhStone',start,end,b,d,pitch-.3,0)
                passage_detail(m,x,b,d,passage,pitch,branch)
            else:
                block(m,'YhStone',a,c,b,d,pitch-.3,0)
        block(m,'YhFrame',a,c,b,d,pitch,pitch-.3)
        # 弘毅楼北翼留出通往心理教室的楼梯口。
        study = key=='Hongyi' and b>105
        if study:
            for l,r,z0,z1 in ((a,-9,b,d),(5,c,b,d),(-9,5,b,113),(-9,5,116,d)):
                block(m,'YhStone',l,r,z0,z1,second,second-.28)
            block(m,'YhStone',a,c,b,d,height,second+levels[2]-.28)
            for u,v in ((a,-11),(25,c)):
                block(m,'YhStone',u,v,b,d,second+levels[2]-.28,second)
            for z in (b+.16,d-.16):
                block(m,'YhStone',-11,25,z-.16,z+.16,second+levels[2]-.28,second)
            return
        west = a+academy_access.GALLERY_DEPTH if a==w else a
        east = c-3.2 if c==e else c
        south = b+3.2 if b==s else b
        north = d-3.2 if d==n else d
        if b==s and key in samples.SPECS:
            samples.build(m,key,west,east,south,north,pitch,second-.28,corridor_back)
        else:
            block(m,'YhStone',west,east,south,north,second-.28,pitch)
            if b==s:
                corridor_back(m,west,east,south,-1,pitch,False)
        if d==n:
            corridor_back(m,west,east,north,1,pitch,False)
        if a==w:
            corridor_back(m,south,north,west,-1,pitch,True)
        if c==e:
            corridor_back(m,south,north,east,1,pitch,True)
        if bay:
            return  # 高层体块和退进楼板由 west_bay 分段生成。
        if key=='Siyuan' and a==w:
            block(m,'YhFrame',a,c,b,d,second,second-.28)
            block(m,'YhStone',west,c,b,d,height,second)
            block(m,'YhFrame',a,west,b,d,height,height-.28)
            corridor_back(m,b,d,west,-1,second,True)
        else:
            block(m,'YhStone',a,c,b,d,height,second-.28)

    def sides(a, b, c, d, inside=False):
        side = -1 if inside else 1
        style = 'atrium' if inside else kind
        for z, nz in ((b, -side), (d, side)):
            if not inside and nz == -1 and key in ('Hongyi', 'Mingde', 'Xingjian'):
                elevations.south(m, key, a, c, z, levels, gap)
                continue
            opened_ground = (key=='Hongyi' and nz == side*-1) or (key=='Siyuan' and z==s)
            facade(m, (a + c) / 2, z, 0, nz, c - a, levels, style, gap, (w + e) / 2, opened_ground)
        for x, nx in ((a, -side), (c, side)):
            if opened and x == a:
                continue
            if not inside and nx == -1 and key in ('Chengyi', 'Xingjian', 'Mingde'):
                elevations.west(m, key, x, b, d, levels)
                continue
            west_entry = inside and key=='Chengyi' and x==a
            facade(m, x, (b + d) / 2, nx, 0, d - b, levels, style,
                   opening=lake_gallery.DOOR_WIDTH if not inside and nx==dorm_side else 0,
                   axis=lake_gallery.ENTRY_Z if dorm_side else 0,
                   open_base=west_entry or key=='Hongyi' or academy_access.is_passage_side(key,nx*side),
                   bridges=() if inside else bridges[nx])

    if atrium:
        iw, ins, ie, inn = rect(void)
        iw = w if opened else iw - 1
        ie, ins, inn = ie + 1, ins - 1, inn + 1
        mass(w, s, e, ins, gap)
        mass(w, inn, e, n, gap)
        mass(ie, ins, e, inn)
        if opened:
            for a, b in ((s, ins), (inn, n)):
                facade(m, w, (a + b) / 2, -1, 0, b - a, levels, kind, bridges=bridges[-1])
        else:
            mass(w, ins, iw, inn)
        sides(iw, ins, ie, inn, True)
    else:
        mass(w, s, e, n, gap)
    sides(w, s, e, n)
    elevations.academy(m,key,w,s,e,n,levels,bridges)
    if key=='Chengyi':
        for y in (second,second+levels[2]):
            corridor_back(m,*academy_access.CHENGYI_BAY,w+academy_access.GALLERY_DEPTH,-1,y,True)
    if key=='Hongyi':
        plaza.entrance(m,cx=(w+e)/2,s=s)
    cx, cz = (w + e) / 2, (s + n) / 2
    if kind == 'hall':
        m.box('YhFascia', cx, height + .15, cz, right-left, .30, top-bottom)
        m.box('YhMetal', cx, height + .32, cz, right-left-.35, .06, top-bottom-.35)
    elif void:
        roof(m, outer, rect(void), height, opened)
    else:
        m.box('YhRoof', cx, height + .25, cz, right - left, .5, top - bottom)
    if kind == 'hall':
        iw, ins, ie, inn = rect(void)
        m.box('YhFrame', (iw + ie) / 2, height + .38, (ins + inn) / 2, ie - iw, .08, inn - ins)
        for i in range(3):
            m.box('YhMetal', iw + 3.5, height + .82, ins + 4 + i * 4, 3.0, .8, 2.4)
    if kind in ('main', 'dining') or key == 'Mingde':
        width, depth = {'main': (38, 8.2), 'dining': (26, 5.8), 'hall': (29, 4.6)}[kind]
        m.box('YhSoffit', cx, pitch - .5, s - depth / 2, width, .34, depth)
        m.box('YhFascia', cx, pitch - .16, s - depth / 2, width + .36, .36, depth + .35)
        m.box('YhFrame', cx, pitch + .06, s - depth / 2, width - .4, .12, depth - .4)
        for sign in (-1, 1):
            m.box('YhFrame', cx + sign * (width / 2 - 2), pitch / 2 - .32,
                  s - depth + .85, .82, pitch - .64, .82, solid=True)


def build(m):
    for name, color in {
        'YhStone': '#E6E3DF', 'YhFrame': '#F9F7EE', 'YhRoof': '#445F7F',
        'YhFascia': '#344458', 'YhZinc': '#99ACBE', 'YhSoffit': '#9F724C',
        'YhPane': '#36536B', 'YhBlue': '#405E77', 'YhReflect': '#64839C',
        'YhMetal': '#9DAFBA', 'YhAmber': '#D78C40',
    }.items():
        m.color(name, color)
    for spec in BUILDINGS:
        key = spec[0]
        if key in ('Xingjian','Mingde','Library'):
            continue  # 通高空间采用各自的空心结构
        m.datum=BASE[key]
        building(m,*spec)
    m.datum=0
