"""中庭回廊、教室门窗与四翼分间。以 B5、B7、DSC_0074 为依据。"""
from structure import grid,panes,rail
import classroom

def classroom_door(m,x,reverse):
    d=m.local(x,ex=(-1 if reverse else 1,0))
    for u in (0,1.15):
        d.box('Timber',u-.047,u+.047,-.038,.211,0,2.80)
    d.box('Oak',.048,1.102,.067,.113,2.22,2.29)
    d.box('Frame',.048,1.102,.07,.105,2.72,2.8)
    d.box('Glass',.048,1.102,.086,.104,2.29,2.72)
    d.box('Timber',.048,1.102,.068,.112,2.19,2.24)
    # 木门打开九十度，扇梃和把手朝走廊。
    d.box('Oak',.057,.111,-1.003,.043,.018,2.19)
    d.box('Timber',.056,.112,-1.009,-.979,.018,2.19)
    d.box('Chrome',.11,.163,-.931,-.867,.91,1.13)
    d.box('Steel',.15,.19,-.94,-.72,1.015,1.049)


SLIDE=.90


def sliding_window(m,center,wing):
    """首层内廊铝合金窗。廊侧的两扇移向两端，室内侧的两扇固定。"""
    t=m.local(center)
    # 同一开间用一对连续的上、下轨和一道固定上亮。
    for x in (-1.90,1.85):
        t.box('Frame',x,x+.05,.008,.172,1.06,2.83)
    for z0,z1 in ((1.06,1.107),(2.29,2.35),(2.783,2.83)):
        t.box('Frame',-1.85,1.85,.008,.172,z0,z1)
    for y in (.048,.13):
        for h in (1.107,2.275):
            t.box('Chrome',-1.85,1.85,y-.005,y+.005,h,h+.015)
    t.box('Clear',-1.85,1.85,.083,.097,2.35,2.783)
    for x in (-.92,0,.92):
        t.box('Frame',x-.021,x+.021,.049,.131,2.35,2.783)

    def sash(r,a,b,y):
        for x0,x1 in ((a,a+.044),(b-.044,b)):
            r.box('Frame',x0,x1,y-.021,y+.021,1.107,2.29)
        for z0,z1 in ((1.107,1.158),(2.243,2.29)):
            r.box('Frame',a+.044,b-.044,y-.021,y+.021,z0,z1)
        r.box('Clear',a+.044,b-.044,y-.007,y+.007,1.158,2.243)

    for sign,leaf in ((-1,'左'),(1,'右')):
        r=t.local(ex=(sign,0))
        sash(r,.898,1.85,.130)
        # 窗扇独立成组，移动行程 900 mm。沿世界 X 方向滑动，南北两侧一致。
        r.group(wing+'翼推拉窗'+leaf+'扇')
        sash(r,0,.942,.048)
        for y in (.012,.077):
            for z in (1.535,1.694):
                r.box('Chrome',.009,.036,min(y-.004,.068),max(y+.004,.028),z,z+.020)
            r.box('Steel',.009,.036,y-.006,y+.001,1.535,1.714)


def inner_wall(m,a,b,h,depth,main=False,sliding=None):
    """朝向走廊的门窗墙在 y=0，教室向 +y 展开。"""
    if b-a<5:
        m.box('White',a,b,0,.18,0,h)
        return
    k=(a+b)*.50
    half=1.90 if sliding else min((b-a)*.25,2.35,(b-a)*.5-2.10)
    c,d=k-half,k+half
    for x0,x1 in ((a,a+.8),(a+1.95,c),(d,b-1.95),(b-.8,b)):
        m.box('White',x0,x1,0,.18,0,h)
        m.box('Base',x0,x1,-.016,.01,0,.123)
    for u in (a+.8,b-1.95):
        m.box('White',u,u+1.15,0,.18,2.80,h)
    classroom_door(m,a+.8,False)
    classroom_door(m,b-.8,True)
    m.box('White',c,d,0,.18,0,1.03)
    m.box('Base',c,d,-.016,.01,0,.123)
    m.box('White',c,d,0,.18,2.83,h)
    m.box('Stone',c-.032,d+.032,-.07,.22,1.,1.06)
    if sliding:
        sliding_window(m,k,sliding)
    else:
        panes(m,c,d,.052,1.06,2.83,5,'Clear')
    # 紫色班牌。照片中能辨出的具体班号未归属到某间教室。
    for u in (a+.54,b-.54):
        m.box('Chrome',u-.037,u+.037,-.057,.002,2.30,2.58)
        m.box('Violet',u-.016,u+.016,-.632,-.055,2.352,2.552)
        m.box('Brass',u-.018,u+.018,-.632,-.055,2.352,2.372)
        m.box('Stone',u-.018,u+.018,-.576,-.50,2.419,2.504)
    if not main:
        # 其他房间只表达黑板和灯位。
        v=depth*.46
        m.box('Board',a+.102,a+.17,v-1.83,v+1.83,.95,2.42)
        m.box('Edge',a+.096,a+.25,v-1.87,v+1.87,.90,.955)
        for x in (a+(b-a)*.29,b-(b-a)*.29):
            for y in (.29*depth,.69*depth):
                m.box('Lamp',x-.64,x+.64,y-.14,y+.14,h-.066,h)


def rooms(m,spans,h,depth,main=False,sliding=None):
    """走廊外各间一字排开。楼梯和大门口不画跨洞墙。"""
    walls=set()
    for a,b in spans:
        for u in (a,b):
            if u in walls:
                continue
            walls.add(u)
            m.box('White',u-.094,u+.094,0,depth,0,h)
        inner_wall(m,a,b,h,depth,main and a==0,sliding)


def gallery(m,length,n,h,i,accent=True,open_hall=False):
    """临院栏板位于 y=0，通廊位于 0..3.2。"""
    a,b=-length/2,length/2
    bay=length/n
    grid(m,a,b,0,3.2,1.07)
    if i>1:
        m.box('Stone',a,b,-.10,.13,-.34,.16)
        m.box('Brass',a,b,-.125,.01,-.345,-.249)
    m.box('Panel',a,b,-.04,.37,h-.405,h)
    for j in range(n+1):
        u=a+j*bay
        m.box('Stone',u-.216,u+.216,-.095,.442,0,h)
        for t in (1.13,2.26,3.39):
            m.box('Joint',u-.214,u+.214,-.1,-.094,t,t+.012)
        m.box('White',u-.164,u+.164,.439,3.2,h-.331,h)
        if j==n:
            continue
        width=1.46 if i>1 and accent and j<n-1 else 0
        if width:
            m.box('Orange',u+bay-.216-width,u+bay-.216,-.08,.46,.16,h-.39)
            for t in (1.14,2.27):
                m.box('Brass',u+bay-.216-width,u+bay-.216,-.085,-.08,t,t+.014)
            for x in (u+bay-.105,u+bay+.076):
                m.disk('White',x,-.193,-.35,h+.001,.066,10)
                for z in (.47,2.85):
                    m.disk('Chrome',x,-.193,z,z+.064,.072,10)
        if i>1:
            rail(m,u+.213,u+bay-.213-width,.12)
        for x in (u+bay*.25,u+bay*.75):
            m.disk('Lamp',x,1.78,h-.085,h,.193,12)
        m.box('White',u+bay*.50-.115,u+bay*.50+.115,.35,3.2,h-.25,h)
        if j%2==0 and not open_hall:
            # 侧翼末间和首层正中教室的箱体都留在窗下，避开两扇门的净宽。
            x=u+(4.20 if n==3 and j==2 else 2.20)
            if n==4 and j==2 and i==1:
                x=1.40
            m.box('Red',x-.19,x+.19,2.89,3.18,0,.62)
            m.box('Stone',x-.15,x+.15,2.88,2.89,.34,.486)


def build(f,i,m,h):
    for side in (-1,1):
        north=side>0
        name='北' if north else '南'
        court=16 if north else 16.50
        r=m.local(0,side*court,ey=(0,side))
        r.group(name+'廊 · 栏杆与柱网')
        gallery(r,40.50,4,h,i)
        r.group(name+'翼 · 教室')
        t=r.local(y=3.2)
        depth=31.15-court-3.2-.20
        if i>1:
            spans=[(j*10.125,(j+1)*10.125) for j in range(-2,2)]
        else:
            spans=[(-20.25,-12.125),(-12.125,-4),(4,12.125),(12.125,20.25)]
        rooms(t,spans,h,depth,not north and i==2,sliding=name if i==1 else None)
        if i==1:
            # 相邻教室已建好两侧共用墙，正中一跨只开向内廊的前后门。
            t.group(name+'翼 · 中间教室')
            inner_wall(t,-4.,4.,h,depth,sliding=name)
            t.group(name+'翼 · 首层课桌椅')
            classroom.middle(t,depth)
        if not north and i==2:
            # 让讲台题板、窗帘和书架均落在净空内。
            classroom.build(t.local(.095,depth,ex=(9.935/10.125,0),
                                    ey=(0,-(depth-.18)/11.15),prefix='样间 · '))
        r=m.local(20.25*side,-.25,ex=(0,1),ey=(side,0))
        name='东' if side>0 else '西'
        r.group(name+'廊 · 栏杆与柱网')
        inward=side!=f.sign
        gallery(r,32.5,3,h,i,False,inward and i==1)
        r.group(name+('翼 · 开敞梯厅' if inward and i==1 else '翼 · 门窗与房间'))
        t=r.local(.25,3.2)
        depth=f.w-23.45-.20
        if inward:
            if i==1:
                # 临中轴一侧设横穿的架空通道。蓝框的玻璃入口在通道以北。
                grid(t,-4.1,16.,0,depth)
                for x in (-15.6,-11.96,-4.37):
                    for d in (.28,depth-.36):
                        t.box('Steel',x-.29,x+.29,d-.31,d+.31,0,h)
                    t.box('White',x-.34,x+.34,0,depth,h-.4,h)
                grid(t,-16.5,-4.1,0,depth)
            else:
                end=12.0 if i==2 else 16.
                pts=(-16.5,-5.77,4.90,end)
                rooms(t,list(zip(pts,pts[1:])),h,depth)
        else:
            rooms(t,[(-16.5,-5.175),(-5.175,6.15)],h,depth)
            if i>1:
                rooms(t,[(6.15,16.)],h,depth-3.20)
            else:
                grid(t,6.15,16.,0,depth)
