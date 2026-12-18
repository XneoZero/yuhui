"""三层至五层。平面采用同一套轴线，剖切时按到达层显示各梯段。"""
import buildings
from generate import Model
import rooms
import north
import stairs
import upper_front
import upper_side
import upper_stairs
from north import rect
from routes import guard

SOUTH, ENTRY, COURT = 50.35, 68.40, 72.
AXES = upper_front.AXES
SIDE = north.SIDE
LEVELS = upper_front.LEVELS


def replaced(mat,xs,ys,zs):
    """清除旧的实心体块和表面窗带，保留中庭栏杆、结构柱和屋面。"""
    if not 11.18 <= min(ys) < sum(buildings.MAIN)-.001:
        return False
    a,b=min(zs),max(zs)
    if b<=SOUTH+.001 or a>=north.NORTH-.001 or min(xs)>=SIDE-.001 or max(xs)<=-SIDE+.001:
        return True
    if mat=="YhStone" and (b<=COURT+.001 or a>=north.SOUTH-.001):
        return True
    return a==b and (72.14<a<72.25 or 106.25<a<106.36)


def prepare_study(m):
    # 沿用 C8 桌组、风扇和黑板。原样板房西门及外围墙窗不再生成。
    class Furniture(Model):
        def prism(self,mat,base,top):
            if any(abs(x)>6.38 or abs(z)>4.41 for x,_,z in base):
                return
            super().prism(mat,base,top)
    sample=Furniture()
    sample.group("C8")
    rooms.psychology(sample,0,0,0)
    for key,col in sample.palette.items():
        m.color(key,col)
    return sample.faces


def study_room(m,items):
    # C8 样板转向临院门洞，沿进深压缩 4%，书写面贴合西隔墙。
    m.group("三层 / 心理教室")
    for mat,pts in items:
        dest=m.faces
        if min(y for _,y,_ in pts)>2.7:
            dest=m.groups.setdefault("四层 / 三层照明",[])
        def place(x,y,z):
            if z>4.10 and .80<y<2.7:
                return 14.88-z*1.102,y+11.512,115.625+x*.75
            return 14.88-z,y+11.512,115.625+x*.96
        dest.append((mat,[place(*p) for p in pts]))


def plates(m,tag,y):
    m.group(tag+" / 北翼平台与楼板")
    north.floor_plate(m,y,.28)
    m.group(tag+" / 南翼平台与楼板")
    rect(m,"YhFrame",-stairs.INNER,stairs.INNER,SOUTH,COURT,y-.28,y)
    for s in (-1,1):
        rect(m,"YhFrame",s*stairs.OUTER,s*SIDE,SOUTH,COURT,y-.28,y)
        for a,b in ((SOUTH,stairs.SOUTH),(stairs.NORTH,COURT)):
            rect(m,"YhFrame",s*stairs.INNER,s*stairs.OUTER,a,b,y-.28,y)


def north_back(m,tag,base,top):
    m.group(tag+" / 北平台窗墙")
    for s in (-1,1):
        def part(mat,l,r,y0,y1,z0=121.05,z1=121.25):
            rect(m,mat,s*l,s*r,z0,z1,base+y0,base+y1)
        h=top-base
        # 转折平台紧靠北外墙。距墙的缝隙留在北梯背侧。
        a=north.CORE
        for l,r,n in ((20.62,27.27,5),(29.24,34.85,4)):
            part("YhStone",a,l,0,h)
            part("YhStone",l,r,0,.95)
            part("YhStone",l,r,2.97,h)
            part("LobbyGlass",l,r,.95,2.97,121.14,121.16)
            part("YhMetal",l,r,.89,.95,121.02,121.39)
            for j in range(n+1):
                x=l+(r-l)*j/n
                part("YhFascia",x-.05,x+.05,.95,2.97,121.06,121.33)
            for y in (.95,2.43,2.97):
                part("YhFascia",l,r,y-.036,y+.036,121.06,121.32)
            a=r
        part("YhStone",a,SIDE,0,h)
        for x in (north.CORE,28.32,35.60):
            part("YhFrame",x-.24,x+.24,0,h,121.25,121.80)
    rect(m,"YhFrame",-SIDE,SIDE,121.15,121.71,base-.28,base)
    rect(m,"YhAmber",-SIDE,SIDE,121.71,121.76,base-.25,base-.16)


def southern(m,tag,base,top):
    for i,(a,b) in enumerate(zip(AXES,AXES[1:])):
        m.group(f"{tag} / 南翼教室 {i+1:02}")
        h=top-base
        def span(mat,l,r,lo=0,hi=h,depth=.18):
            rect(m,mat,l,r,ENTRY-depth/2,ENTRY+depth/2,base+lo,base+hi)
        def box(mat,x,y,z,w,H,d):
            m.box(mat,x,base+y,z,w,H,d)
        rect(m,"Paving",a,b,50.60,ENTRY,base,base+.012)
        for x in ([a,b] if i==2 else [a]):
            rect(m,"YhStone",x-.09,x+.09,50.6,ENTRY+.09,base,top)
        # 三个宽开间的门向北，门扇内开，不占用回廊。
        left,right=a+.65,a+2.02
        span("YhStone",a,left)
        span("YhStone",left,right,2.58,h)
        span("YhStone",right,a+2.48)
        for x in (left,right):
            span("YhSoffit",x-.05,x+.05,0,2.6,.245)
        span("YhSoffit",left-.05,right+.05,2.50,2.6,.245)
        box("YhSoffit",left+.062,1.26,ENTRY-.715,.078,2.49,1.33)
        box("YhPane",left+.114,1.87,ENTRY-.715,.03,.62,.92)
        box("YhMetal",left+.15,1.10,ENTRY-1.18,.09,.059,.18)
        for l,r in ((a+2.48,a+4.22),(a+10.06,b-.60)):
            span("YhStone",l,r,0,.87)
            span("YhStone",l,r,2.84,h)
            span("LobbyGlass",l,r,.87,2.84,.024)
            for j in range(3):
                x=l+j*(r-l)/2
                span("YhFascia",x-.035,x+.035,.87,2.84,.14)
            for y in (.9,2.36,2.81):
                span("YhFascia",l,r,y-.03,y+.03,.14)
            span("YhMetal",l,r,.78,.86,.285)
        # 黑板后为实墙，教室两侧开窗，墙上方另设采光气窗。
        span("YhStone",a+4.22,a+10.06,0,2.57)
        span("LobbyGlass",a+4.22,a+10.06,2.57,2.97,.024)
        span("YhStone",a+4.22,a+10.06,2.97,h)
        for y in (2.57,2.97):
            span("YhFascia",a+4.22,a+10.06,y-.03,y+.03,.14)
        for j in range(6):
            x=a+4.22+5.84*j/5
            span("YhFascia",x-.035,x+.035,2.57,2.97,.14)
        span("YhStone",b-.6,b)
        center=(a+b)/2
        box("RmChalkboard",a+7.14,1.70,ENTRY-.14,5.38,1.43,.08)
        box("YhMetal",a+7.14,.948,ENTRY-.19,5.53,.07,.20)
        box("RmOak",center,.965,ENTRY-1.42,1.97,.07,.72)
        box("RmWall",center,.46,ENTRY-1.42,1.61,.90,.58)
        for row in range(8):
            for col in range(5):
                x=center+(col-2)*2.09
                z=ENTRY-3.4-row*1.68-(.58 if row>3 else 0)
                box("RmOak",x,.75,z,1.28,.06,.51)
                for side in (-1,1):
                    box("RmChrome",x+side*.48,.368,z,.049,.72,.44)
                    box("RmWall",x+side*.33,.45,z-.61,.39,.06,.37)
                    box("RmChrome",x+side*.33,.214,z-.61,.29,.427,.27)
        for dx in (-3.65,0,3.65):
            for z in (53,57,61,65.5):
                box("RmLight",center+dx,h-.06,z,.24,.055,1.55)


def corridors(m,tag,base,top):
    for name,a,b in (("南",ENTRY,COURT),("北",north.SOUTH,north.DOOR)):
        m.group(tag+" / "+name+"翼临院走廊")
        rect(m,"HallFloor",-24.95,24.95,a,b,base,base+.012)
        for i in range(-19,20):
            m.box("HallGrout",i*1.25,base+.014,(a+b)/2,.012,.003,b-a)
        for dz in (1.2,2.4):
            m.box("HallGrout",0,base+.014,a+dz,49.90,.003,.012)
        for x in range(-20,21,5):
            m.box("HallLight",x,top-.05,(a+b)/2,1.64,.05,.24)
        # 原中庭护栏端点在角柱上，补齐四角的短边。
        for s in (-1,1):
            z=72.88 if name=="南" else 105.62
            guard(m,"x",*sorted((20.25*s,20.87*s)),z,base)
            guard(m,"z",*sorted((z,73.50 if name=="南" else 105.0)),20.87*s,base)
    m.group(tag+" / 平台边柱与灯具")
    for s in (-1,1):
        for x,z in ((22.30,55.4),(35.1,55.4),(22.3,67.08),(35.1,67.08),
                    (28.43,115.45),(35.45,115.45),(28.43,120.65),(35.45,120.65)):
            m.box("YhFrame",s*x,(base+top)/2,z,.68,top-base,.68)
            m.box("YhMetal",s*x,base+.09,z,.71,.18,.71)
        for x,z in ((25,52.2),(31.8,56.5),(31.8,62.2),(27,68.5),(21,62),
                    (24,110.5),(31.5,110.5),(31.5,117.0)):
            m.box("HallLight",s*x,top-.052,z,1.9,.06,.22)


def ceiling_lights(m):
    # 顶灯与上部楼板同时隐藏，正俯视看清门洞和桌椅。
    names=("二层","三层","四层","五层","屋顶")
    for idx,(tag,above) in enumerate(zip(names,names[1:]),1):
        lights=[]
        floor=sum(buildings.MAIN[:idx])
        for key,faces in m.groups.items():
            if not key.startswith(tag+" / ") or key.endswith("照明"):
                continue
            kept=[]
            for mat,points in faces:
                ceiling=(mat in ("HallLight","RmLight") and min(y for _,y,_ in points)>floor+2.7)
                (lights if ceiling else kept).append((mat,points))
            faces[:]=kept
        m.group(above+" / "+tag+"照明")
        m.faces.extend(lights)


def build(m,study):
    for tag,base,top in LEVELS:
        plates(m,tag,base)
        corridors(m,tag,base,top)
        southern(m,tag,base,top)
        north_back(m,tag,base,top)
        for side in (-1,1):
            for i in range(2):
                special=(tag=="三层" and side==1 and i==1)
                north.classroom(m,side,i,tag,base,top,special)
        if tag=="三层":
            study_room(m,study)
    upper_stairs.build(m)
    upper_front.build(m)
    upper_side.build(m)
    m.group("屋顶 / 南北翼顶板")
    for a,b in ((SOUTH,COURT),(north.SOUTH,north.NORTH)):
        rect(m,"YhFrame",-SIDE,SIDE,a,b,23.12,23.40)
    eaves(m)


def eaves(m):
    # 00:00.87 与 00:09.87，外檐出挑更远，内院仍开口。保留四坡环脊。
    m.group("屋顶 / 坡屋面与檐口")
    m.faces.clear()
    buildings.roof(m,(-38.90,47.60,38.90,123.90),(-20.75,73,20.75,105.50),24.24,False)
    m.palette["YhRoof"]="#2C3A50"
    m.color("HyTimber","#663D2B")
    m.color("HyShadow","#352A2B")
    m.group("屋顶 / 檐下格栅")
    def ring(mat,x,s,n,lo,hi,depth):
        rect(m,mat,-x,x,s,s+depth,lo,hi)
        rect(m,mat,-x,x,n-depth,n,lo,hi)
        for sign in (-1,1):
            rect(m,mat,sign*(x-depth),sign*x,s+depth,n-depth,lo,hi)
    ring("HyShadow",36.15,50.35,121.15,23.4,24.24,.31)
    ring("HyTimber",37.25,49.23,122.27,23.48,23.69,1.12)
    ring("HyShadow",38.63,47.87,123.63,24.1,24.24,2.52)
    ring("YhFascia",38.90,47.60,123.90,23.98,24.24,.32)
    for i in range(-58,59):
        for z in (48.96,122.54):
            m.box("HyTimber",i*.65,23.92,z,.17,.38,2.21)
    for i in range(-56,57):
        for x in (-37.32,37.32):
            m.box("HyTimber",x,23.92,85.75+i*.65,2.24,.38,.17)
    ring("YhFrame",21.75,72.,106.50,23.40,24.24,.32)
