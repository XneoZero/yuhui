"""从操场、校门可见的立面。u 在西墙沿 +Z，在南墙沿 +X，v 是离地标高。"""
import academy_access
from signs import label


class Wall:
    def __init__(self, model, plane, west=False):
        self.m, self.plane, self.west = model, plane, west

    def rect(self, mat, left, right, bottom, top, depth=.12, back=0):
        """使用进深区间，避免把装饰件当成可进入的空间。"""
        length, height, d = right-left, top-bottom, depth-back
        a, b, c = (left+right)*.5, (bottom+top)*.5, self.plane-(depth+back)*.5
        if self.west:
            self.m.box(mat, c,b,a, d,height,length)
        else:
            self.m.box(mat, a,b,c, length,height,d)

    def glass(self, left, right, bottom, top, spacing=1.3, base=.13):
        self.rect('YhPane',left,right,bottom,top,base)
        self.rect('YhReflect',left,right,top-.46,top-.06,base+.022,base)
        n = max(1,round((right-left)/spacing))
        for j in range(n+1):
            u = left+(right-left)*j/n
            self.rect('YhFascia',u-.046,u+.046,bottom,top,base+.09,base)

    def fins(self, left, right, low, high, n):
        step=(right-left)/n
        self.glass(left,right,low,high,step/2)
        for j in range(n):
            u=left+step*j
            self.rect('YhAmber',u,u+step*.52,low,high,.69,.14)
            for side in (u,u+step*.52-.09):
                self.rect('YhSoffit',side,side+.09,low,high,.93,.69)
        self.rect('YhFrame',left-.1,right+.1,low-.22,low,.99)


def _side_shades(m, key, x, nx, s, n, levels, bridges=()):
    """D16、D18：朝向楼间绿地的深灰竖片、横百叶和橙色层间收边。"""
    def strip(mat, a,b,lo,hi,inside,outside):
        m.box(mat,x+nx*(inside+outside)/2,(lo+hi)/2,(a+b)/2,
              outside-inside,hi-lo,b-a)

    main = key=='Hongyi'
    if not main:
        _,center,_ = academy_access.CROSSINGS[key]
        for a,b in ((s+.9,center-academy_access.HALF),
                    (center+academy_access.HALF,n-.9)):
            academy_access.glazing(m,x,nx,a,b,levels[0]-.3)
    a,b = (s+4.48,n-8.02) if main else (s+3.84,n-3.14)
    # 弘毅二层环廊和两端楼梯保留敞口。书院低层格栅在天桥两边分别收口。
    top = sum(levels)
    first = 2 if main else 1
    for i in range(first,len(levels)):
        h = sum(levels[:i])
        cap = h+levels[i]-(1.12 if i==len(levels)-1 else .23)
        runs = [(a,b)]
        if i==1:
            for line in bridges:
                left,right = runs.pop()
                runs += [(left,line-academy_access.BRIDGE_HALF),
                         (line+academy_access.BRIDGE_HALF,right)]
        for l,r in runs:
            strip('YhFascia',l,r,h-.22,cap,.66,.77)
            strip('YhStone' if i==first else 'YhAmber',l,r,h-.23,h+.035,.76,1.22)
            strip('Ink',l,r,h+.035,h+.15,.77,1.22)
            count = max(1,round((r-l)/1.20))
            edge = .054 if i==1 else 0
            for j in range(count+1):
                z = l+edge+(r-l-2*edge)*j/count
                strip('YhFascia',z-.054,z+.054,h+.13,cap,.77,1.23)
                strip('YhZinc',z-.036,z+.036,h+.13,cap,1.23,1.245)
            for j in range(7):
                y = h+.17+j*.15
                strip('YhMetal',l,r,y,y+.072,.93,1.14)
    strip('YhStone',a-.12,b+.12,top-1.12,top,.66,1.24)
    if main:
        # D16 弘毅北端的浅色无百叶窗间墙。
        strip('YhStone',b+.10,n,sum(levels[:2])-.21,top,.65,.89)
        for i in range(2,len(levels)):
            h = sum(levels[:i])
            for z in (n-5.70,n-2.33):
                strip('YhFascia',z-.68,z+.68,h+.86,h+3.00,.89,1.12)
                strip('YhPane',z-.53,z+.53,h+.98,h+2.85,1.12,1.145)
                strip('YhMetal',z-.63,z+.63,h+.84,h+.94,1.12,1.21)


def _courtyard(m, levels):
    """D19 中庭，四面白柱及暖色饰板比内墙窗带向外凸出。"""
    academy_access.garden(m)
    top = sum(levels)
    for x,z,nx,nz,length,count in ((0,106.5,0,-1,43.5,6),(0,72,0,1,43.5,6),
                                     (-21.75,89.25,1,0,34.5,5),(21.75,89.25,-1,0,34.5,5)):
        def part(mat, u,y,d, width,height,depth, solid=False):
            m.box(mat,x-nz*u+nx*d,y,z+nx*u+nz*d,
                  width if nz else depth,height,depth if nz else width,solid=solid)
        for i in range(1,len(levels)):
            y = sum(levels[:i])
            part('YhFrame',0,y-.14,1.08,length-.4,.34,.42)
            part('YhAmber',0,y+.03,1.29,length-.40,.155,.11)
            part('YhFascia',0,y+1.06,1.12,length-.55,.075,.08)
        part('YhFrame',0,top-.24,1.08,length-.35,.48,.45)
        for j in range(count+1):
            u=(length-3)*(j/count-.5)
            # 南侧及东西架空层已有落地柱，北翼中间留出穿楼门洞。
            if nz==-1 and abs(u)>5.9:
                part('YhStone',u,levels[0]/2,.82,.78,levels[0],1.28,True)
                part('YhMetal',u,.15,.82,.82,.30,1.31)
            part('YhFrame',u,(top+levels[0])/2,.79,.87,top-levels[0],1.07)
            for i in range(1,len(levels)):
                y=sum(levels[:i])
                part('YhAmber',u,y+levels[i]/2,1.35,.63,levels[i]-.43,.075)


def academy(m, key, w, s, e, n, levels, bridges):
    """书院转角。149 秒跑道可定位诚意西墙，另两处按画面中的转角关系估放。"""
    if key=='Hongyi':
        _side_shades(m,key,w,-1,s,n,levels)
        _side_shades(m,key,e,1,s,n,levels)
        _courtyard(m,levels)
        return
    if key in academy_access.CROSSINGS:
        side = academy_access.CROSSINGS[key][0]
        _side_shades(m,key,w if side<0 else e,side,s,n,levels,bridges[side])
    # u 从转角沿挂匾立面向内量，d 从外墙向室外量。转角的另一面在 u<0。
    if key == 'Chengyi':
        title, x, nx, nz, length = '诚意书院',w,-1,0,n-s
    elif key == 'Boya':
        title, x, nx, nz, length = '博雅书院',e,1,0,n-s
    elif key == 'Xingzhi':
        title, x, nx, nz, length = '行知书院',e,0,1,e-w
    else:
        return

    def point(u, d):
        return x+nx*d-nz*u, n+nz*d-abs(nx)*u

    def panel(mat, a, b, low, high, back, front):
        px,pz = point((a+b)/2,(back+front)/2)
        width,depth = (front-back,b-a) if nx else (b-a,front-back)
        m.box(mat,px,(low+high)/2,pz,width,high-low,depth)

    top = sum(levels)
    # 白色石材包角遮住通用窗带。所有饰面均在外廊外，连廊层不跨接入口。
    corner = n-academy_access.CHENGYI_BAY[1] if key=='Chengyi' else 11.8
    panel('YhStone',-.74,corner,0,top,0,.74)
    panel('YhStone',-.74,0,0,top,-5.75,0)
    for d in (-1.54,-3.57):
        panel('YhFascia',-.82,-.74,.28,top-1.17,d-.55,d+.55)
        panel('YhPane',-.84,-.82,.43,top-1.32,d-.45,d+.45)
        for i in range(1,len(levels)):
            h = sum(levels[:i])
            panel('YhMetal',-.86,-.84,h-.1,h+.035,d-.46,d+.46)

    # 诚意、行知在镜头左端，博雅在右端，文字均靠近转角，格栅在远侧。
    y = top-5.08
    panel('Ink',2.41,8.33,y-3.0,y+3.0,.74,.94)
    panel('YhAmber',2.60,8.14,y-2.81,y+2.81,.94,.975)
    panel('YhFascia',2.68,8.06,y-2.73,y+2.73,.975,1.01)
    panel('YhSoffit',5.21,7.97,y-2.65,y+2.65,1.01,1.035)
    for i in range(14):
        u = 5.25+.195*i
        panel('YhAmber',u,u+.081,y-2.64,y+2.64,1.035,1.10)
    px,pz = point(3.97,1.085)
    label(m,title,'Gold',px,y,pz,1.13,4.57,west=nx<0,east=nx>0,north=nz>0,vertical=True)

    if key=='Chengyi':
        # 竖匾周围的石材分缝和铜色边框，西立面其余部分由 west() 建造。
        for i in range(1,8):
            u = -.74+(corner+.74)*i/8
            panel('YhZinc',u-.008,u+.008,0,top,.74,.75)
        for i in range(1,16):
            v = top*i/16
            panel('YhZinc',-.74,corner,v-.008,v+.008,.74,.75)
        for u in (2.66,5.17,8.07):
            panel('YhAmber',u-.038,u+.038,y-2.74,y+2.74,1.01,1.105)
        for v in (y-2.73,y+2.73):
            panel('YhAmber',2.62,8.11,v-.035,v+.035,1.01,1.105)
        return

    # 转角和深色百叶之间保留一跨内凹走廊。行知北面中轴处的二层连廊从下方通过。
    start, end = 18.6,length-2.1
    panel('YhStone',end,end+.90,sum(levels[:2]),top,.0,.89)
    for i in range(2,len(levels)):
        h = sum(levels[:i])
        cap = h+levels[i]-(1.0 if i==len(levels)-1 else .18)
        panel('YhPane',11.8,start,h+.03,cap,.66,.72)
        panel('YhFascia',start,end,h+.03,cap,.66,.81)
        panel('YhAmber',11.8,start,h-.31,h+.16,.68,.88)
        panel('YhAmber',start,end,h-.18,h+.045,.68,1.19)
        panel('Ink',start,end,h+.045,h+.145,.81,1.12)
        for j in range(6):
            low = h+.17+j*.145
            panel('Ink',11.8,end,low,low+.076,.81,.96)
        count = round((end-start)/1.28)
        for j in range(count+1):
            u = start+(end-start)*j/count
            panel('YhFascia',u-.075,u+.075,h+.14,cap,.81,1.15)
            panel('YhZinc',u-.038,u+.038,h+.14,cap,1.15,1.17)
    panel('YhStone',11.8,end+.9,top-1,top,.65,1.19)
    panel('YhSoffit',-.74,length-.7,top-.11,top,1.19,1.34)


def _chengyi_west(m, x, s, n, levels):
    """沿跑道从南向北为办公室、退进的三层开敞走廊、书院竖匾。"""
    wall = Wall(m,x,True)
    a = s+5.3
    b,c = academy_access.CHENGYI_BAY
    second,third,top = levels[0],sum(levels[:2]),sum(levels)
    wall.rect('YhStone',s,a,0,top,.79)
    wall.glass(a,b,.16,second-.31,1.48)
    for j in range(7):
        u = a+(b-a)*j/6
        wall.rect('YhFascia',u-.24,u+.24,0,second-.28,.6)

    # 二层：赭色竖向窗间墙，穿插外推窗和浅灰机箱。
    wall.rect('YhFrame',a,b,second-.42,second+.17,1.16)
    wall.glass(a,b,second+.23,third-.32,(b-a)/22)
    step = (b-a)/22
    for j in range(22):
        u = a+step*j
        wall.rect('YhAmber',u,u+.51*step,second+.16,third-.26,.80,.14)
        wall.rect('YhSoffit',u+.47*step,u+.51*step,second+.16,third-.26,.88,.80)
        if j%4==0:
            wall.rect('YhStone',u,u+.68,second+.23,second+.76,1.05,.8)
            for k in range(5):
                y = second+.32+k*.085
                wall.rect('YhMetal',u+.07,u+.61,y,y+.043,1.08,1.05)
        elif j%5!=1:
            lower = [(x-.77+dx,second+1.26,u+step*t) for dx,t in
                     ((0,.56),(0,.96),(.065,.96),(.065,.56))]
            m.prism('YhZinc',lower,[(px+.48,y+1.30,z) for px,y,z in lower])

    for i in range(1,len(levels)):
        h = sum(levels[:i])
        # 退进开间只放栏杆和楼板外沿，视线可越过栏杆直达内侧门窗。
        wall.rect('YhAmber',b,c,h-.37,h+.055,.38)
        wall.rect('Ink',b,c,h+.055,h+.14,.27)
        wall.rect('YhFascia',b,c,h+1.07,h+1.15,.12)
        for j in range(1,57):
            u = b+j*(c-b)/57
            wall.rect('YhFascia',u-.021,u+.021,h+.13,h+1.08,.093,.035)
        if i==1:
            continue

        # 三、四层：竖向深窗套前另架水平百叶，转至北侧收口。
        cap = h+levels[i]-(1.02 if i==len(levels)-1 else .24)
        wall.rect('YhAmber',a,b,h-.26,h+.045,1.21)
        wall.rect('Ink',a,b,h+.045,cap,.35)
        for j in range(27):
            u = a+(b-a)*j/26
            wall.rect('YhFascia',u-.065,u+.065,h+.045,cap,1.18,.35)
            wall.rect('YhMetal',u-.029,u+.029,h+.045,cap,1.192,1.18)
        for j in range(8):
            y = h+.12+j*.145
            wall.rect('YhMetal',a,b,y,y+.058,1.17,.95)
        wall.rect('YhFascia',b,b+.09,h+.045,cap,1.21)
    wall.rect('YhStone',a,b,top-1.02,top,1.24)
    wall.rect('YhStone',b,c,top-.75,top,.38)

    # 悬挑屋檐下方的木色格条和外侧双道深色滴水边。
    for j in range(2):
        y = top+.16+.28*j
        wall.rect('Ink',s-1.35,n+1.35,y-.063,y+.063,1.48,1.34)
    for j in range(215):
        u = s-1.28+j*.302
        wall.rect('YhSoffit',u,u+.09,top-.085,top,1.34,.03)


def west(m, key, x, s, n, levels):
    wall=Wall(m,x,True)
    h=sum(levels)
    ground=levels[0]
    if key=='Chengyi':
        _chengyi_west(m,x,s,n,levels)
        return

    # 跑道侧能看到高看台以下的首层、平台上的入口和上部通高厅。
    band=sum(levels[:2])
    wall.glass(s+.4,n-.45,.2,ground-.28,1.55)
    wall.rect('YhFascia',s,n,ground-.32,ground-.02,.62)
    wall.glass(s+.3,n-.33,ground+.08,band-.15,1.15)
    wall.rect('YhStone',s-.15,n+.15,band-.24,band+.72,1.21)
    if key=='Xingjian':
        a,b=s+7.7,57.7
        wall.rect('YhFrame',30.2,32.45,ground+.05,band-.2,.33)
        wall.rect('YhMetal',31.28,31.38,ground+.06,band-.24,.37)
    else:
        a,b=s+6.0,n-5.6
    wall.fins(a,b,band+.72,h-1.25,16 if key=='Xingjian' else 20)
    wall.rect('YhFascia',a,b,band+3.24,band+3.60,1.02)
    wall.rect('YhAmber',a,b,band+3.28,band+3.42,1.08)
    wall.rect('YhStone',s,n,h-.96,h,1.34)


def south(m,key,w,e,s,levels,gap):
    wall=Wall(m,s)
    h=sum(levels)
    cx=(w+e)/2
    if key!='Hongyi':
        wall.glass(w+.35,e-.35,.18,levels[0]-.33)
        wall.glass(w+.45,e-.45,levels[0]+.12,sum(levels[:2])-.42)
        a,b=w+3.8,e-3.8
        wall.fins(a,b,sum(levels[:2])+.44,h-.98,14)
        wall.rect('YhFascia',a,b,h-6.12,h-5.84,1.04)
        if key=='Mingde':
            wall.rect('YhFascia',cx-12.6,cx+12.6,levels[0]-.1,levels[0]+1.4,1.20)
            label(m,'明德演艺厅','Gold',cx,levels[0]+.64,s-1.23,8.6,1.01)
        return

    # 弘毅楼南门挑高，外廊上方的重复窗带按楼层参数排列。
    first=levels[0]
    for a,b in ((w+.34,cx-gap*.5),(cx+gap*.5,e-.34)):
        wall.glass(a,b,.12,first-.3,1.55)
    wall.rect('YhFascia',w,e,first-.15,first+.36,.68)
    wall.glass(w+.31,e-.31,first+.36,first+levels[1]-.74)
    wall.rect('YhStone',w-.12,e+.12,first+levels[1]-1.05,first+levels[1]+.32,1.22)
    a,b=cx-24.7,cx+24.7
    for i in range(2,len(levels)):
        y=sum(levels[:i])
        for l,r in ((w+.36,a-3.2),(b+3.2,e-.36)):
            wall.glass(l,r,y+.28,y+levels[i]-.28,1.01)
            for j in range(9):
                u=l+(r-l)*j/8
                wall.rect('YhMetal',u-.09,u+.09,y+.13,y+levels[i]-.16,1.12)
        wall.glass(a,b,y+.38,y+levels[i]-.49)
        wall.rect('YhStone',a,b,y-.13,y+.31,1.27)
        for j in range(5):
            wall.rect('YhFascia',a,b,y+.39+j*.19,y+.47+j*.19,1.28,1.2)
        for u in (-18,-6,6,18):
            for direction in (-1,1):
                x=cx+u+direction*.78
                wall.rect('YhAmber',x-.53,x+.53,y+.03,y+levels[i]-.05,1.19,.17)
        if i>2:
            wall.rect('YhAmber',a,b,y-.06,y+.21,1.35)
    for u in (-18,-6,6,18):
        wall.rect('YhStone',cx+u-.23,cx+u+.23,sum(levels[:2]),h,1.42)
    wall.rect('YhFrame',w,e,h-.62,h,1.31)
    # 从广场仰望时，雨棚前沿不能遮住题字。
    wall.rect('YhFascia',cx-5.35,cx+5.35,first+1.45,first+3.15,.89)
    label(m,'弘毅楼','Gold',cx,first+2.3,s-.93,6.5,1.27)
