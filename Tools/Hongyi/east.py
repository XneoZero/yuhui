"""两翼教室。按 B3 的开敞内廊逐层设置门窗，分间数量暂估。"""
import buildings
from terrain import block
import routes
from atrium import SECOND, CEILING

FRONT, END, ROOMS = 72., 106.5, 4
COURT, DOOR, OUTER = 21.75, 24.95, 36.15


def build(m):
    m.group("二层 / 东翼门前走廊")
    # 通廊与南北端不设墙体或高差。教室外移到外墙，门外走廊临中庭。
    block(m,"HallFloor",COURT,DOOR,FRONT,END,SECOND+.012,SECOND)
    for i in range(1,28):
        z=FRONT+i*(END-FRONT)/28
        m.box("HallGrout",(DOOR+COURT)/2,SECOND+.014,z,DOOR-COURT,.003,.015)
    for x in (22.30,35.1):
        for z in (55.4,68.55):
            block(m,"YhFrame",x-.35,x+.35,z-.35,z+.35,CEILING,SECOND)
            block(m,"YhMetal",x-.365,x+.365,z-.365,z+.365,SECOND+.19,SECOND)
    for z in (52.85,FRONT-2.5):
        m.box("HallLight",28.,CEILING-.05,z,2.4,.055,.13)
    width=(END-FRONT)/ROOMS
    def wall(x,a,b,low=0,high=CEILING-SECOND,mat="YhStone",depth=.16):
        block(m,mat,x-depth/2,x+depth/2,a,b,SECOND+high,SECOND+low,False)

    def window(x,a,b):
        wall(x,a,b,0,.87)
        wall(x,a,b,2.84)
        wall(x,a,b,.87,2.84,"LobbyGlass",.022)
        for i in range(6):
            z=a+i*(b-a)/5
            wall(x,z-.03,z+.03,.87,2.84,"YhFascia",.13)
        for y in (.88,2.37,2.81):
            wall(x,a,b,y-.034,y+.034,"YhFascia",.13)
        wall(x,a,b,.78,.86,"YhMetal",.29)

    for i in range(ROOMS):
        m.group(f"二层 / 东翼教室 {i+1:02}")
        lo,hi=FRONT+width*i,FRONT+width*(i+1)
        block(m,"Paving",DOOR,OUTER,lo,hi,SECOND+.012,SECOND)
        for z in ([lo,hi] if i==ROOMS-1 else [lo]):
            block(m,"YhStone",DOOR-.08,OUTER+.08,z-.095,z+.095,CEILING,SECOND)
        # 每间教室真实留门，门扇向教室内打开。
        wall(DOOR,lo,lo+.53)
        wall(DOOR,lo+.53,lo+1.84,2.55)
        wall(DOOR,lo+1.84,lo+2.65)
        window(DOOR,lo+2.65,hi-.62)
        wall(DOOR,hi-.62,hi)
        for z in (lo+.53,lo+1.84):
            wall(DOOR,z-.049,z+.049,0,2.6,"YhSoffit",.23)
        wall(DOOR,lo+.48,lo+1.89,2.5,2.61,"YhSoffit",.23)
        m.box("YhSoffit",DOOR+.68,SECOND+1.25,lo+.58,1.28,2.48,.068)
        m.box("YhPane",DOOR+.68,SECOND+1.88,lo+.62,.88,.57,.026)
        m.box("YhMetal",DOOR+1.15,SECOND+1.13,lo+.65,.17,.055,.10)
        wall(OUTER,lo,lo+1.04)
        window(OUTER,lo+1.04,hi-1.04)
        wall(OUTER,hi-1.04,hi)
        m.box("RmChalkboard",30.44,SECOND+1.66,lo+.132,4.75,1.42,.067)
        m.box("YhMetal",30.44,SECOND+.92,lo+.19,4.84,.067,.16)
        # 课桌只提示空间用途，桌位非实测。
        for row in range(4):
            for col in range(5):
                x,z=26.7+1.92*col,lo+2.48+row*1.42
                m.box("RmOak",x,SECOND+.75,z,1.28,.058,.51)
                for side in (-.48,.48):
                    m.box("RmChrome",x+side,SECOND+.371,z,.049,.72,.44)
                    m.box("RmWall",x+side*.69,SECOND+.45,z+.59,.39,.06,.37)
                    m.box("RmChrome",x+side*.69,SECOND+.214,z+.59,.29,.427,.27)
        for z in (lo+2.8,lo+6.4):
            m.box("HallLight",23.35,CEILING-.05,z,.19,.05,1.2)
            for x in (27.7,30.6,33.5):
                m.box("RmLight",x,CEILING-.05,z,.26,.05,1.32)
    louvers(m)


def louvers(m):
    """沿用楼上竖片、七道横百叶与金属包边，只包住两翼教室窗带。"""
    m.group("二层 / 东翼教室外窗百叶")

    def panel(mat,z0,z1,low,high,d0,d1):
        block(m,mat,OUTER+d0,OUTER+d1,z0,z1,SECOND+high,SECOND+low,False)

    span=(END-FRONT)/ROOMS
    for i in range(ROOMS):
        a=FRONT+i*span+1.04
        b=FRONT+(i+1)*span-1.04
        # 窗下深色背板，玻璃以上保持可透视，不把窗洞封实。
        panel("YhFascia",a,b,.14,.86,.10,.18)
        panel("YhFascia",a,b,2.84,3.12,.10,.68)
        panel("YhFrame",a-.09,b+.09,-.12,.04,.08,.81)
        panel("Ink",a,b,.04,.15,.12,.80)
        for j in range(6):
            z=a+(b-a)*j/5
            panel("YhFascia",z-.054,z+.054,.15,3.12,.07,.82)
            panel("YhZinc",z-.036,z+.036,.15,3.12,.82,.835)
        for j in range(7):
            y=.19+j*.15
            panel("YhMetal",a,b,y,y+.072,.54,.77)
        panel("YhFascia",a,b,1.20,1.28,.61,.82)


def upper_floors(m):
    # 从二层复用教室与开向中庭的门，外侧由 upper_side 重建连续百叶。
    # 三至五层平台外沿采用窗墙。各层不缩放桌椅和窗台，仅调整墙顶与照明。
    for side, wing in ((1,"东"),(-1,"西")):
        low, high = sorted((side*COURT,side*OUTER))
        for index, tag in enumerate(("三层","四层","五层"), 2):
            base = sum(buildings.MAIN[:index])
            top = base + buildings.MAIN[index] - .28
            m.group(f"{tag} / {wing}翼楼板")
            block(m,"YhFrame",low,high,FRONT,END,base,base-.28)
            if index==4:
                m.group(f"屋顶 / {wing}翼顶板")
                block(m,"YhFrame",low,high,FRONT,END,top+.28,top)
            m.group(f"{tag} / {wing}翼门前走廊")
            a,b=sorted((side*COURT,side*DOOR))
            block(m,"HallFloor",a,b,FRONT,END,base+.012,base)
            for i in range(1,28):
                m.box("HallGrout",(a+b)/2,base+.014,FRONT+i*(END-FRONT)/28,b-a,.003,.015)
            for i in range(ROOMS):
                suffix=f" / {wing}翼教室 {i+1:02}"
                m.group(tag+suffix)
                for mat,points in m.groups["二层"+suffix]:
                    def up(y):
                        return (top-CEILING if y>CEILING-.2 else base-SECOND)+y
                    m.face(mat,[(x,up(y),z) for x,y,z in points])


def bridge_end(m, edge):
    # 只取靠弘毅楼的水平桥头。另一端的落差和楼体不纳入单体。
    axis,v,start,end,src,dst=edge
    a,b = (start,min(end,start+5.2)) if src=="Hongyi" else (max(start,end-5.2),end)
    routes.bar(m,axis,a,b,v,3.60,SECOND-.31,SECOND,"Paving")
    routes.bar(m,axis,a,b,v,3.69,SECOND-.50,SECOND-.31,"YhFascia")
    for sign in (-1,1):
        routes.guard(m,axis,a,b,v+sign*1.74,SECOND)



def balcony(m):
    # 两端开敞平台沿外沿设栏，中段以教室外墙收口。保留五个连廊接口。
    w,s,e,n=routes.WALLS["Hongyi"]
    for x,axis in ((w,111),(e,109)):
        routes.guard(m,"z",s,FRONT,x,SECOND,[(64,1.91)])
        routes.guard(m,"z",END,n,x,SECOND,[(axis,1.91)])
