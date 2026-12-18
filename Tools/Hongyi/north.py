"""弘毅楼北翼二层。坐标为校园的 X 东、Y 高、Z 北，按米计。

标注图楼体北边约 1365 px 对应 72.3 m，红区约 815 px、黄色横廊约 68 px。
四间教室保持初排开间、向中轴紧贴，原中心通道的面积平均归入两端平台。
"""
import north_stairs as stair
from atrium import SECOND, CEILING
from terrain import block
from routes import guard

SOUTH, DOOR, NORTH = 106.50, 110.10, 121.15
SIDE = 36.15
BAY = 9.92
CORE = 2*BAY
# 53 号视图校准，1800 px 对应 82 m。北边两处标线各约 100 px，轴线距中线约 715 px。
BRIDGE_MID, BRIDGE_W = 32.55, 4.60
BRIDGE_LEN = 4.8
THIRD = 11.50


def replace_original(material, xs, ys, zs):
    """仅筛掉被替换的整件，首层穿楼通道、框柱与上层立面沿用校园几何。"""
    if min(zs) < 106.249:
        return False
    low,high=min(ys),max(ys)
    if (material=="YhFrame" and abs(min(zs)-NORTH)<.001 and low<.01 and high>23.
            and abs(abs((min(xs)+max(xs))/2)-34.65)<.001):
        return True   # 跨层装饰条在新桥头处断开
    if (106.25 < min(zs) == max(zs) < 106.36 and low >= 7.49 and high <= 11.41):
        return True  # 北廊旧的无进深贴片
    if abs(min(zs)-SOUTH)>.001 or abs(max(zs)-NORTH)>.001:
        return False
    if material=="YhFrame" and abs(low-7.2)<.001 and abs(high-SECOND)<.001:
        return True  # 整板改为带洞楼板
    if material=="YhStone" and (max(xs)-min(xs))>8:
        return ((abs(low)<.001 and abs(high-7.20)<.001)
                or (abs(low-11.50)<.001 and abs(high-15.12)<.001))
    return False


def rect(m, material, x0,x1,z0,z1,lo,hi):
    block(m,material,min(x0,x1),max(x0,x1),z0,z1,hi,lo,False)


def floor_plate(m,y,depth):
    # 中段一块，每侧围绕矩形洞口分三条整板；洞内没有额外挡面或铺装。
    rect(m,"YhFrame",-stair.INNER,stair.INNER,SOUTH,NORTH,y-depth,y)
    for s in (-1,1):
        rect(m,"YhFrame",s*stair.OUTER,s*SIDE,SOUTH,NORTH,y-depth,y)
        for a,b in ((SOUTH,stair.SOUTH),(stair.NORTH,NORTH)):
            rect(m,"YhFrame",s*stair.INNER,s*stair.OUTER,a,b,y-depth,y)


def platforms(m):
    m.group("二层 / 北翼开敞平台与楼板")
    floor_plate(m,SECOND,.30)
    for side in (-1,1):
        for x,z in ((28.43,115.45),(35.45,115.45),(28.43,120.65),(35.45,120.65)):
            for low,high,size in ((.018,7.20,.69),(SECOND,CEILING,.69)):
                m.box("YhFrame",side*x,(low+high)/2,z,size,high-low,size)
                m.box("YhMetal",side*x,low+.09,z,size+.038,.18,size+.038)
        # 楼梯南侧进出，平台东/西两侧接既有桥口。
        for z in (110.5,117.0):
            m.box("HallLight",31*side,CEILING-.055,z,2.5,.055,.17)
    m.group("二层 / 北侧临院走廊")
    rect(m,"HallFloor",-24.95,24.95,SOUTH,DOOR,SECOND,SECOND+.012)
    for j in range(-19,20):
        m.box("HallGrout",1.25*j,SECOND+.014,(SOUTH+DOOR)/2,.012,.003,DOOR-SOUTH)
    for z in (107.7,108.9):
        m.box("HallGrout",0.,SECOND+.014,z,49.9,.0026,.012)
    for x in range(-20,21,5):
        m.box("HallLight",x,CEILING-.048,108.3,1.64,.052,.22)
    for side in (-1,1):
        # 同高铺地连续到绿区梯井，原来留给中轴的净宽在两端各收回 1.91 m。
        rect(m,"YhFrame",side*CORE,side*stair.INNER,DOOR,NORTH,SECOND,SECOND+.012)
    m.group("二层 / 北平台背墙与桥口")
    # 北侧用整高实墙，桥口外侧收边贴着平台边柱，教室北窗维持原位。
    for side in (-1,1):
        left,right=BRIDGE_MID-BRIDGE_W/2,BRIDGE_MID+BRIDGE_W/2
        for a,b in ((CORE+.085,left),(right,SIDE)):
            rect(m,"YhStone",side*a,side*b,NORTH-.12,NORTH+.08,SECOND,CEILING)
            rect(m,"Granite",side*a,side*b,NORTH-.14,NORTH-.12,SECOND,SECOND+.16)
        rect(m,"YhFrame",side*left,side*right,NORTH-.15,NORTH+.08,CEILING-.22,CEILING)
        for x in (left-.045,right+.045):
            m.box("YhFrame",side*x,(SECOND+CEILING)/2,NORTH-.034,.09,CEILING-SECOND,.26)
    m.group("主体 / 北角桥头收边")
    for side in (-1,1):
        for y0,y1 in ((0,SECOND-.31),(CEILING,THIRD)):
            m.box("YhFrame",side*34.65,(y0+y1)/2,NORTH+.325,.49,y1-y0,.65)


def library_links(m):
    """北面两座桥头均位于梯井外侧，单体模型只保留向北伸出的起始部分。"""
    start,end=NORTH,NORTH+BRIDGE_LEN
    r=BRIDGE_W/2
    for side, label in ((-1,"西"),(1,"东")):
        x=BRIDGE_MID*side
        m.group(f"连廊 / 北翼{label}侧接图书馆")
        rect(m,"Paving",x-r,x+r,start,end,SECOND-.31,SECOND)
        rect(m,"YhFascia",x-r-.05,x+r+.05,start,end,SECOND-.49,SECOND-.31)
        for edge in (-1,1):
            guard(m,"z",start,end,x+edge*(BRIDGE_W/2-.04),SECOND)
        for j in range(1,4):
            m.box("Granite",x,SECOND+.002,start+(end-start)*j/4,BRIDGE_W-.10,.003,.015)


def classroom(m, side, i, tag="二层", base=SECOND, top=CEILING, study=False):
    """以边跨为参考，面中庭留门，玻璃窗朝向中庭及北侧。"""
    prefix = "西" if side<0 else "东"
    m.group(f"{tag} / 北翼教室 {prefix}{i+1}")
    a=i*BAY
    b=a+BAY
    h=top-base

    def part(mat,l,r,z0,z1,low=0,high=h):
        rect(m,mat,side*l,side*r,z0,z1,base+low,base+high)

    def wall(l,r,z,y1=0,y2=h,mat="YhStone",d=.16):
        part(mat,l,r,z-d/2,z+d/2,y1,y2)

    def window(l,r,z):
        wall(l,r,z,0,.87)
        wall(l,r,z,2.84,h)
        wall(l,r,z,.87,2.84,"LobbyGlass",.024)
        for j in range(7):
            x=l+j*(r-l)/6
            wall(x-.032,x+.032,z,.87,2.84,"YhFascia",.12)
        for y in (.9,2.36,2.81):
            wall(l,r,z,y-.03,y+.03,"YhFascia",.13)
        wall(l,r,z,.78,.86,"YhMetal",.285)

    part("Paving",a,b,DOOR,NORTH,0,.012)
    # 一道共用中隔墙，另外两道隔墙与两道端墙分别随教室生成。
    for x in ([a,b] if i==0 and side==1 else [b]):
        part("YhStone",x-.085,x+.085,DOOR-.08,NORTH+.08)
    # 靠廊单扇门按 1.31 m 洞口估放。门扇向室内敞开。
    left,right=a+.55,a+1.86
    wall(a,left,DOOR)
    wall(left,right,DOOR,2.56,h)
    wall(right,a+2.62,DOOR)
    window(a+2.62,b-.69,DOOR)
    wall(b-.69,b,DOOR)
    for x in (left,right):
        wall(x-.045,x+.045,DOOR,0,2.58,"YhSoffit",.23)
    wall(left-.045,right+.045,DOOR,2.5,2.60,"YhSoffit",.23)
    part("YhSoffit",left+.015,left+.085,DOOR+.04,DOOR+1.30,.015,2.48)
    part("YhPane",left+.085,left+.11,DOOR+.21,DOOR+1.12,1.59,2.18)
    part("YhMetal",left+.1,left+.17,DOOR+.95,DOOR+1.13,1.09,1.145)
    # 北窗与中庭侧教室门相对。
    wall(a,a+.92,NORTH)
    window(a+.92,b-.92,NORTH)
    wall(b-.92,b,NORTH)
    if study:
        return
    # 黑板在侧墙，座位朝向黑板。开间及课桌布置均为暂估。
    part("RmChalkboard",a+.09,a+.16,113.04,118.18,.97,2.52)
    part("YhMetal",a+.08,a+.23,112.97,118.25,.90,.97)
    part("RmOak",a+1.02,a+1.74,114.56,116.34,.9,.98)
    part("RmWall",a+1.12,a+1.63,114.68,116.22,.02,.9)
    for row in range(5):
        for col in range(5):
            x,z=a+2.55+row*1.34,DOOR+1.46+col*2.01
            part("RmOak",x-.255,x+.255,z-.64,z+.64,.732,.79)
            for sign in (-1,1):
                v=z+sign*.49
                part("RmChrome",x-.21,x+.21,v-.025,v+.025,.012,.732)
                u=z+sign*.33
                part("RmWall",x+.42,x+.79,u-.195,u+.195,.42,.48)
                part("RmChrome",x+.47,x+.74,u-.145,u+.145,.012,.42)
    for x in (a+2.36,a+5.0,a+7.64):
        for z in (DOOR+2.98,DOOR+7.98):
            wall(x-.66,x+.66,z,h-.09,h-.025,"RmLight",.23)


def ground(m):
    m.group("首层 / 北翼梯厅")
    for s in (-1,1):
        # 原来北翼被整块实心墙填满，端部退至教室边界，露出首跑。
        rect(m,"YhStone",s*5.25,s*21.75,SOUTH,NORTH,0.,7.2)
        rect(m,"YhFrame",s*21.75,s*SIDE,121.04,121.15,.018,7.18)
        rect(m,"HallFloor",s*21.75,s*SIDE,106.5,121.04,.018,.024)
        m.box("HallLight",s*24.7,7.11,110.4,2.26,.09,.17)


def build(m):
    ground(m)
    platforms(m)
    for side in (-1,1):
        for i in range(2):
            classroom(m,side,i)
    stair.build(m)
