"""双苑内院回廊。IMG_0031–0033 给出门窗组合、黄板、栏杆和明装管线。

楼板、房间实体墙及院内地面由主体模型提供。跨距与管线尺寸按照片估算。
"""

COLORS = {
    "courtAmber": "#EBA949", "courtJoint": "#C38236",
    "courtOak": "#DCBC9F", "courtTrim": "#BD9678",
    "courtRail": "#34383E", "courtRed": "#B74339",
    "courtGrout": "#B4B3B1",
}


class Wing:
    """从庭院正视一面回廊。u 自左向右，d 自板边向院心，h 自本层地坪向上。"""
    def __init__(self, model, sign, ux, uy, z, pitch):
        self.m, self.z, self.pitch = model, z, pitch
        self.ux, self.uy = ux, uy
        self.bays = (0, 8.6, 15.8, 23, 30.2, 37.4, 46) if ux else (0, 8, 16, 24, 32, 40)
        self.length = self.bays[-1]
        radius = 20 if ux else 23
        self.x = 47*sign - ux*self.length/2 - uy*radius
        self.y = 35 - uy*self.length/2 + ux*radius
        # 朝北的南翼，u 从东向西。两楼均在 |x|=28..32 接入分流通道。
        self.entry = 23 + 17*sign if ux == -1 and z == 0 else None

    def point(self, u, d, h):
        return (self.x + self.ux*u + self.uy*d, self.y + self.uy*u - self.ux*d, self.z+h)

    def block(self, mat, a, b, near, far, lo, hi):
        x, y, z = self.point(a, near, lo)
        X, Y, Z = self.point(b, far, hi)
        self.m.box(mat, min(x, X), max(x, X), min(y, Y), max(y, Y), z, Z)

    def facing(self, mat, a, b, d, lo, hi):
        self.m.face(mat, [self.point(u,d,h) for u,h in ((a,lo), (b,lo), (b,hi), (a,hi))])

    def floor(self, a, b, near, far):
        self.m.face("courtGrout", [self.point(u,d,.004)
                                   for u,d in ((a,far), (b,far), (b,near), (a,near))])

    def post(self, mat, a, b, near, far, lo, hi):
        # 两端接梁、板或横杆，省去封在构件内部的上下表面。
        plan = ((a,far), (b,far), (b,near), (a,near))
        for i, end in enumerate(plan):
            start = plan[i-1]
            self.m.face(mat, [self.point(*p,h) for p,h in
                              ((start,lo), (end,lo), (end,hi), (start,hi))])

    def structure(self):
        p, L = self.pitch, self.length
        self.block("white", 0,L, -.44,.027, p-.59,p-.24)
        # 立面的白色饰面跨过楼板厚度，顶部收在栏杆下的挡水坎。
        edge = p+.105 if self.z+p < 22.4 else p-.24
        self.block("stone", 0,L, .024,.045, p-.59,edge)
        if self.z:
            self.block("stone", 0,L, -.34,.027, 0,.105)
        tiles = round(L/.8)
        for i in range(1, tiles):
            u = i*L/tiles
            self.facing("courtGrout", u-.004,u+.004,.048, p-.59,edge)
        self.floor(0,L, -1.505,-1.495)
        for i in range(1,tiles):
            u = i*L/tiles
            self.floor(u-.004,u+.004, -3,-.02)
        for a,b in zip(self.bays, self.bays[1:]):
            u = a if a else -.23
            self.post("white", u-.23,u+.23, -.46,0, 0,p-.59)
            self.block("white", u-.17,u+.17, -3,-.46, p-.45,p-.24)
            # 首层通道处整跨净空。敞廊照片中仅长边每跨有一块暖黄竖板。
            if self.entry and a < self.entry < b:
                continue
            left, right = (a+.23 if a else a), (b-.23 if b < L else b)
            if self.ux:
                left = a+1.92
                self.post("courtAmber", a+.208 if a else a,left, -.34,.018, .105 if self.z else 0,p-.59)
                for h in (1.06,2.11):
                    self.facing("courtJoint", a+.24,left,.022, h-.009,h+.009)
                for du in (.65,1.08,1.51):
                    self.facing("courtJoint", a+du-.004,a+du+.004,.023, .1,p-.59)
            if self.z:
                self.rail(left, right)

    def rail(self, a, b):
        # 栏杆在室内和庭院两侧均可见，竖杆用方管，粗立柱落在挡水坎上。
        self.block("courtRail", a,b, -.215,-.145, 1.15,1.205)
        self.block("courtRail", a,b, -.201,-.159, .202,.238)
        spans = round((b-a)/1.65)
        count = 11*spans
        for j in range(1,count):
            u = a+(b-a)*j/count
            main = j % 11 == 0
            r = .024 if main else .010
            self.post("courtRail", u-r,u+r, -.18-r,-.18+r, .105 if main else .238,1.15)

    def rooms(self):
        # 房门及高窄侧窗做在实墙表面，门套、窗台和五金单独出挑。
        for a,b in zip(self.bays, self.bays[1:]):
            if self.entry and a < self.entry < b:
                e = self.entry
                for x,y in ((a,e-2), (e+2,b)):
                    self.facing("edge", x,y,-2.988, .005,.105)
                continue
            mid = (a+b)/2 + (.82 if self.ux else 0)
            spacing = 1.84 if self.ux else 2.18
            for s in (-1,1):
                u = mid+s*spacing
                self.block("courtTrim", u-.54,u+.54, -3,-2.94, .005,2.24)
                self.facing("shadow", u-.49,u+.49,-2.935, .014,2.187)
                self.facing("courtOak", u-.48,u+.48,-2.932, .026,2.178)
                self.facing("lead", u-.116,u+.116,-2.923, 1.788,1.868)
                self.facing("rim", u-.08,u+.08,-2.918, 1.815,1.839)
                k = u-s*.393
                self.facing("ink", k-.034,k+.034,-2.922, .89,1.102)
                self.block("zinc", k-.076,k+.076, -2.93,-2.866, .994,1.02)
                w = u-s*1.065
                self.facing("ink", w-.34,w+.34,-2.975, .686,2.173)
                self.facing("shadow", w-.309,w+.309,-2.967, .728,1.52)
                self.facing("glass", w-.309,w+.309,-2.967, 1.55,2.134)
                self.facing("frame", w-.016,w+.016,-2.96, .721,2.14)
                self.block("granite", w-.36,w+.36, -3,-2.912, .652,.688)
            for x,y in ((a,mid-spacing-.54),(mid-spacing+.54,mid+spacing-.54),
                        (mid+spacing+.54,b)):
                self.facing("edge", x,y,-2.987, .005,.105)
            if self.ux:
                self.block("rim", mid-.30,mid+.30, -3,-2.886, .42,1.76)
                self.facing("paver", mid-.282,mid+.282,-2.88, .455,1.728)
                for du in (-.126,0,.126):
                    self.facing("courtRed", mid+du-.035,mid+du+.035,-2.876, 1.322,1.408)
                self.facing("frame", mid-.27,mid+.27,-2.876, .81,.825)

    def overhead(self):
        p, L = self.pitch, self.length
        z = p-.685
        # 四角依次收口。灰色线槽下吊，顶层旁边可见红色圆管。
        self.block("rim", -2.18,L+1.82, -2.18,-1.82, z,z+.155)
        self.block("edge", -2.191,L+1.809, -2.191,-1.809, z+.124,z+.165)
        pipe = "courtRed" if self.z > 18 else "joint"
        # 斜切圆管两端，令每个截面的顶点均与下一翼首端重合。
        ring = ((.05,0),(.035,.035),(0,.05),(-.035,.035),
                (-.05,0),(-.035,-.035),(0,-.05),(.035,-.035))
        lines = []
        for off,h in ring:
            d = off-1.53
            lines.append((self.point(d,d,z+.068+h), self.point(L-d,d,z+.068+h)))
        for i,(a,b) in enumerate(lines):
            c,d = lines[i-1]
            self.m.face(pipe,[c,d,b,a])
        for a,b in zip(self.bays, self.bays[1:]):
            for f in (.2,.5,.8):
                u = a + f*(b-a)
                self.block("zinc", u-.021,u+.021, -2.27,-1.41, z-.041,z)
                for d in (-2.24,-1.44):
                    self.post("frame", u-.01,u+.01, d-.01,d+.01, z,p-.24)
            c = (a+b)/2
            self.block("rim", c-.62,c+.62, -.99,-.83, p-.32,p-.24)
            self.block("clock", c-.57,c+.57, -.968,-.852, p-.344,p-.32)


def build(m, sign, name):
    z = 0
    for i, pitch in enumerate((4.20,)+(3.65,)*5):
        wings = [Wing(m,sign,ux,uy,z,pitch) for ux,uy in ((1,0),(0,-1),(-1,0),(0,1))]
        for label, fn in (("庭院回廊", Wing.structure), ("宿舍门窗", Wing.rooms),
                          ("回廊管线和灯具", Wing.overhead)):
            m.group(f"{name} / {i+1}层 · {label}")
            for wing in wings:
                fn(wing)
        z += pitch
