"""湖岸植物。以根部为基点，树冠由分枝支撑，调用者控制分组和随机种子。"""
from math import cos, sin, tau, hypot


COLORS = {
    "Bark": "#645043", "BarkShade": "#453C36", "BarkLight": "#897361",
    "Needle": "#213F36", "Juniper": "#315744", "PineTip": "#4D7152",
    "Holly": "#294939", "Laurel": "#40674A", "LaurelTip": "#5D8452",
    "Myrtle": "#547943", "MossTip": "#7F9E4A", "Chartreuse": "#A8BC47",
    "LimeTip": "#C5CD56", "Carmine": "#A93857", "Coral": "#D7586D",
    "Blush": "#F0928B", "Blade": "#42824B", "Midrib": "#87A859",
}

_PINE = ("Needle", "Juniper", "PineTip")
_DARK = ("Holly", "Laurel", "LaurelTip")
_GREEN = ("Laurel", "Myrtle", "MossTip")
_LIME = ("Myrtle", "Chartreuse", "LimeTip")
_ROSE = ("Carmine", "Coral", "Blush")
_TURN = 2.399963  # 黄金角，避免枝叶上下重叠成列。


def _tuft(m, rng, centre, rx, ry, rz, tones, n=5):
    """偏心叶团。上下缘交错，冠顶取亮色，近枝一侧较暗。"""
    x,y,z = centre
    phase = rng.random()*tau
    def ring(h, shift):
        points = []
        for i in range(n):
            a = phase + tau*(i+shift+rng.uniform(-.1,.1))/n
            r = rng.uniform(.77,1.07)
            points.append((x+rx*r*cos(a), y+ry*r*sin(a), z+rz*(h+rng.uniform(-.18,.18))))
        return points
    lower, upper = ring(-.36,0), ring(.39,.5)
    top = (x+.18*rx*cos(phase), y+.18*ry*sin(phase), z+rz)
    bottom = (x,y,z-rz)
    for i in range(n):
        a,b = lower[i-1],lower[i]
        c,d = upper[i-1],upper[i]
        m.face(tones[0],(a,bottom,b))
        m.face(tones[1],(a,b,c))
        m.face(tones[1 if rng.random()<.77 else 2],(c,b,d))
        m.face(tones[2],(c,d,top))


def _branch(m, a, b, r, tip, n=4):
    """沿斜枝轴线收分。裁掉埋入主干和树冠的端面。"""
    dx,dy,dz = (v-u for u,v in zip(a,b))
    horizontal = hypot(dx,dy)
    length = hypot(horizontal,dz)
    u,v = (dx/horizontal,dy/horizontal) if horizontal else (1,0)
    def ring(x,y,z,radius):
        for i in range(n):
            c,s = radius*cos(tau*i/n),radius*sin(tau*i/n)
            yield (x-v*c-u*s*dz/length, y+u*c-v*s*dz/length, z+s*horizontal/length)
    lo,hi = list(ring(*a,r)),list(ring(*b,tip))
    for i in range(n):
        m.face("BarkShade" if i==0 else "Bark", (lo[i-1],lo[i],hi[i],hi[i-1]))


def tree(m, rng, x, y, z, h, kind='broad'):
    """阔叶、平展的景松或开粉花小乔木。h 为含树冠的总高。"""
    pine = kind == 'pine'
    phase = rng.random()*tau
    lean = rng.uniform(-.05,.05)
    u,v = cos(phase),sin(phase)
    def point(r, t, a):
        return (x+h*(lean*t*u+r*cos(a)), y+h*(lean*t*v+r*sin(a)), z+h*t)

    # 以下各段共用截面，松干的转折较显著。
    levels = (0,.075,.26,.43,.59,.74,.91)
    radii = (.031,.020,.016,.013,.011,.007,.003)
    bends = (0,.004,.019,-.011,.021,-.013,.009)
    axis = [point(b*(2.1 if pine else .83), t, phase+.64) for t,b in zip(levels,bends)]
    for k,(centre,radius) in enumerate(zip(axis,radii)):
        ring = [(centre[0]+radius*h*cos(i*tau/7),centre[1]+radius*h*sin(i*tau/7),centre[2])
                for i in range(7)]
        if k:
            for i in range(7):
                mat = "BarkLight" if i==1 else "BarkShade" if i in (4,5) else "Bark"
                m.face(mat, (previous[i-1],previous[i],ring[i],ring[i-1]))
        previous = ring

    tones = _PINE if pine else rng.choice((_DARK,_DARK,_GREEN))
    if pine:
        # 主枝横向伸展，到末端才抬头，形成偏向一侧、层间透空的树冠。
        for i in range(10):
            a = phase+i*_TURN+rng.uniform(-.24,.24)
            t = .36+.058*i+rng.uniform(-.015,.015)
            r = (.221-.012*i)*rng.uniform(.81,1.10)
            elbow = point(.62*r,t-.058,a-.19)
            _branch(m,axis[2+i//3],elbow,.010*h,.006*h)
            centre = point(r,t,a)
            _branch(m,elbow,centre,.0067*h,.003*h)
            scale = h*(1-.027*i)
            _tuft(m,rng,centre,.133*scale,.118*scale,.048*scale,tones,8)
            for side in (-1,1):
                q = point(1.02*r, t+.018*side,a+side*.33)
                _branch(m,elbow,q,.0045*h,.002*h)
                _tuft(m,rng,q,.104*scale,.099*scale,.045*scale,tones,6)
            for j in range(3):
                q = point(r+.077*scale/h,t+.012*(j-1),a+(j-1)*.25)
                _tuft(m,rng,q,.061*scale,.057*scale,.039*scale,tones,4)
        _tuft(m,rng,point(.014,.938,phase),.168*h,.129*h,.062*h,tones,9)
        return

    for i in range(13):
        a = phase+i*_TURN+rng.uniform(-.26,.26)
        t = .48+.032*i+rng.uniform(-.016,.016)
        r = rng.uniform(.168,.214)*(1-.53*(i/12)**3)
        if i == 12:
            t,r = .864,.017
        elbow = point(.58*r,t-.107,a+.18)
        _branch(m,axis[2+i//4],elbow,.009*h,.006*h)
        accent = _GREEN if tones == _DARK and rng.random()<.19 else tones
        _tuft(m,rng,point(.83*r,t,a),.145*h,.135*h,.136*h,accent,7)
        for side in (-1,1):
            angle = a+.34*side
            tip = point(r+.03,t+.027*side,angle)
            _branch(m,elbow,tip,.006*h,.002*h)
            s = h*rng.uniform(.079,.105)
            _tuft(m,rng,tip,s,s*.92,s,accent)
            # 沿外缘补小叶簇，花树以散落的粉色花团替换部分亮叶。
            end = point(r+.096,t+.057*side,angle)
            _tuft(m,rng,end,.046*h,.043*h,.043*h,accent,3)
            if kind == 'flower' and (i%3==0 or side==1) and i<12 and rng.random()<.9:
                bloom = point(r+.124,t+.053*side+.019,angle)
                _tuft(m,rng,bloom,.022*h,.025*h,.021*h,_ROSE,3)


def bush(m, rng, x, y, z, r, h, kind='green'):
    tones = _LIME if kind=='lime' else rng.choice((_DARK,_GREEN))
    _tuft(m,rng,(x,y,z+.5*h),r*.74,r*.73,.5*h,tones,7)
    phase = rng.random()*tau
    for i in range(6):
        a = phase+i*tau/6
        s = r*rng.uniform(.43,.54)
        height = h*rng.uniform(.32,.45)
        centre = (x+.53*r*cos(a), y+.53*r*sin(a), z+height)
        _tuft(m,rng,centre,s,.91*s,height,tones)


def banana(m, rng, x, y, z, h):
    """扇状舒展的芭蕉。主脉上下略有厚度，叶缘向两侧下垂。"""
    phase = rng.random()*tau
    m.disk("Laurel",x,y,z,z+.39*h,.029*h,7)
    for i in range(11):
        a = phase+i*_TURN+rng.uniform(-.15,.15)
        u,v = cos(a),sin(a)
        span = .46-.037*i
        tip = .36+.064*i
        bow = .32-.026*i
        breadth = rng.uniform(.056,.093)
        def p(t,w=0,drop=0):
            r = span*t**1.38
            level = .245+(tip-.245)*t+bow*sin(tau*t/2)-drop
            return x+h*(u*r-v*w), y+h*(v*r+u*w), z+h*level
        m.beam("Midrib",p(0),p(.28),.011*h)
        for side in (-1,1):
            top,base = p(.28),p(.28,.0,.008)
            edge = p(.28,.008*side,.004)
            shade = "Blade" if side==1 else "LaurelTip"
            for t,w in ((.45,.79),(.63,1),(.80,.91),(.93,.46)):
                rib,back = p(t),p(t,0,.006)
                rim = p(t,w*side*breadth,.022*w)
                m.face(shade,(top,rib,rim,edge)[::side])
                m.face("Laurel",(base,edge,rim,back)[::side])
                top,base,edge = rib,back,rim
            m.face(shade,(top,p(1),edge)[::side])
            m.face("Laurel",(base,edge,p(1))[::side])


def grass(m, rng, x, y, z, h):
    """丛生的窄叶。每片以折线为脊，正反两面均有实体轮廓。"""
    phase = rng.random()*tau
    for i in range(12):
        a = phase+i*_TURN
        u,v = cos(a),sin(a)
        radius = rng.uniform(.38,.85) if i<9 else rng.uniform(.08,.30)
        rise = 1 if i==11 else rng.uniform(.50,.95)-radius*.19
        def p(r,w,t):
            return x+h*(r*u-w*v),y+h*(r*v+w*u),z+h*t
        root = p(.072,0,0)
        tip = p(radius,0,rise)
        left,right = p(.37*radius,.046,.69*rise),p(.37*radius,-.046,.69*rise)
        tone = rng.choice(("MossTip","LaurelTip","Midrib"))
        m.face("Myrtle",(root,tip,right))
        m.face("Myrtle",(root,left,tip))
        m.face(tone,(left,root,right))
        m.face(tone,(left,right,tip))
