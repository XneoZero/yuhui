"""按校友 D16 标注建楼间地形。由书院向校园中轴的水平距离为 u。"""
from math import ceil
from random import Random
import garden
from structure import grid,rail,Space

# 首层标高为推定。外阶按 8 级，上层桥面保持既有校园标高。
BOYA_STEPS=8

def stair_down(r,a,b,c,d,h,n):
    for j in range(n):
        z=h*(1-j/n)
        x0=a+j*(b-a)/n
        x1=a+(j+1)*(b-a)/n
        r.box('Tread',x0,x1,c,d,-.02,z)
        r.box('Edge',x1-.041,x1,c+.025,d-.025,z,z+.005)
        for k in range(1,round((d-c)/1.4)):
            y=c+k*(d-c)/round((d-c)/1.4)
            r.box('Joint',x0,x1-.042,y-.007,y+.007,z,z+.003)


def entry(m,h):
    # 局部原点 = (58.35,129)。向西为 u 正，向北为 v 正。
    # D16 左下临玻璃门的一段宽阶，南边的折线通道单独下降。
    m.group('西入口 · 八级大台阶')
    m.box('Warm',0,2.36,-12,6,-.02,h)
    grid(m,0,2.36,-12,6,z=h+.003)
    stair_down(m,2.36,6.04,-12,6,h,BOYA_STEPS)
    m.box('Walk',6.04,9.45,-12,6,-.04,.024)
    grid(m,6.04,9.45,-12,6,z=.026)
    for y in (6.,-12.47):
        m.box('Base',0,6.04,y,y+.47,-.04,h+.10)
        m.box('Edge',0,6.04,y,y+.47,h+.10,h+.19)
    m.group('桥下 · 转角平台与横向通道')
    m.box('Warm',0,5.5,-22.1,-19,-.03,h)
    m.box('Warm',0,2.30,-19,-12.47,-.03,h)
    grid(m,0,5.5,-22.1,-19,z=h+.003)
    t=m.local(ex=(0,1),ey=(1,0))
    stair_down(t,-19,-15.48,2.30,5.50,h,BOYA_STEPS)
    m.box('Warm',2.3,22.2,-15.48,-12.47,-.03,.026)
    grid(m,2.3,22.2,-15.48,-12.47,z=.028)
    for y in (-15.445,-12.56):
        m.box('Edge',5.5,22.2,y,y+.061,.026,.030)
    m.box('Panel',2.30,2.49,-18.96,-12.47,-.02,h+.12)
    rail(m,2.28,5.48,-21.97,h)
    rail(t,-22.1,-19.03,5.45,h)
    m.beam('Rail',(5.48,-19,h+1.08),(5.48,-15.48,1.1),.082)
    for j in range(17):
        v=-19+3.52*j/16
        z=h*(1-j/16)
        m.box('Steel',5.46,5.5,v-.02,v+.02,z,z+1.08)


def bridge(m,length,z1):
    # 靠书院、靠对侧各保留一段平桥，台阶在跨中。
    z0=5.05
    n=ceil((z1-z0)/.165)
    c=(length-n*.38)/2
    d=length-c
    for a,b,z in ((0,c,z0),(d,length,z1)):
        m.box('Stone',a,b,-1.8,1.8,z-.305,z)
        m.box('Steel',a,b,-1.85,1.85,z-.53,z-.305)
        grid(m,a,b,-1.8,1.8,1.15,z+.003)
        for v in (-1.727,1.727):
            rail(m,a,b,v,z)
            for j in range(ceil((b-a)/3.3)):
                u=a+.22+j*(b-a)/ceil((b-a)/3.3)
                m.box('Base',u-.085,u+.085,v-.091,v+.091,z+.14,z+1.22)
    for i in range(n):
        x=c+i*.38
        z=z0+(z1-z0)*(i+1)/n
        m.box('Tread',x,x+.38,-1.80,1.80,z-.40,z)
        m.box('Edge',x,x+.036,-1.71,1.71,z,z+.005)
    m.prism('Steel',*[[ (c,-1.83,z0+t),(d,-1.83,z1+t),(d,1.83,z1+t),(c,1.83,z0+t)]
                       for t in (-.51,-.17)])
    for v in (-1.73,1.73):
        for z in (.214,1.16):
            m.beam('Rail',(c,v,z0+z),(d,v,z1+z),.086)
        for i in range(n*2):
            x=c+(i+.5)*.19
            z=z0+(z1-z0)*(i+.5)/(n*2)
            m.box('Rail',x-.022,x+.022,v-.021,v+.021,z,z+1.16)
    for x,z in ((c-.57,z0),(d+.57,z1)):
        for v in (-1.50,1.50):
            m.box('Panel',x-.25,x+.25,v-.25,v+.25,0,z-.50)
            for h in (1.1,2.2,3.3):
                m.box('Edge',x-.254,x+.254,v-.254,v+.254,h,h+.016)
        m.box('Panel',x-.35,x+.35,-1.8,1.8,z-.78,z-.52)
        m.disk('Lamp',x,0,z-.87,z-.78,.222)


def stand(m):
    # 与校园低看台同一坐标。宽级间有窄踏步的分段走道。
    m.group('诚意西侧 · 低看台')
    for j in range(7):
        u=6.15-j*.68
        z=.30*(j+1)
        for k in range(5):
            y=-35.5+8*k
            m.box('Tread',u-.68,u,y+1.36,y+8,-.03,z)
            m.box('Edge',u-.072,u,y+1.36,y+8,z,z+.005)
            for i in range(2):
                m.box('Panel',u-.34*(i+1),u-.34*i,y,y+1.36,-.02,z-.15*(1-i))
    m.box('Tread',0,1.39,-35.5,4.5,0,2.10)
    for v in (-35.45,4.43):
        m.beam('Rail',(1.55,v,3.03),(6.15,v,1.005),.075)
        for j in range(8):
            u=1.55+4.6*j/7
            z=2.1-j*.3
            m.box('Rail',u-.023,u+.023,v-.023,v+.023,z,z+.976)


def build(f):
    m=f.floor(0)
    h=f.floors[0]
    m.group('台基与外阶')
    m.box('Panel',-f.w,f.w,-31.15,31.15,-.045,h-.126)
    out=m.local(f.sign*f.w,ex=(f.sign,0))
    stair_down(out,0,3.7 if f.boya else 1.2,6.15,19.35,h,BOYA_STEPS if f.boya else 2)
    inside=m.local(-f.sign*f.w,ex=(-f.sign,0))
    if f.boya:
        entry(inside,h)
    else:
        stand(out)
        stair_down(inside,0,1.2,-22.11,1.62,h,2)
        inside.group('东侧穿堂步道')
        inside.box('Walk',1.2,16.2,-10,-6,0,.034)
        grid(inside,1.2,16.2,-10,-6,z=.037)
    for j,(y,end,z) in enumerate(zip(f.links,(36.15,36.90),(7.5,6.85))):
        name=('弘毅楼','行知书院')[j]
        b=f.base.local(-f.sign*f.w,y,ex=(-f.sign,0),prefix='F2_')
        b.group('露天连廊 · 通往'+name)
        bridge(b,abs(f.center[0])-f.w-end,z)


def grove(m,campus=False):
    """楼间树池。Unity 现有行道树在 (42,119)，跳过最近的重复树。"""
    rng=Random(731)
    for a,b,c,d,pts in (
            (37.0,51.2,92.,106.,[(39,95,8),(46,100,9.1),(49,94,10.2)]),
            (43.,50.5,111.3,113.25,[(45,112.25,5.2)]),
            (38.,49.,117.,121.,[(41,119,5.7),(47,119,5.8)]),
            (43.,48.7,126.,136.,[(45,129,5.1),(47,133,5.8)]),
            (51.1,57.45,136.,144.,[(55,138,7.1),(53,142,7.6)])):
        m.box('GdnPine',a,b,c,d,0,.10)
        for x,y,h in pts:
            if campus and (x,y)==(41,119):
                continue
            garden.tree(m,x,y,h,rng)
        for v in (c,d):
            m.box('Base',a,b,v-.13,v+.13,0,.29)
            m.box('Edge',a-.02,b+.02,v-.16,v+.16,.29,.37)
    if campus:
        return
    for j in range(14):
        garden.tree(m,rng.uniform(39.,58.),rng.uniform(38.,78.),rng.uniform(7.,11.6),rng)
    for u,v,h in ((53,85,9.2),(51,80,11),(54,100,7.2),(39,100,9.1),(42,103,10.8)):
        garden.tree(m,u,v,h,rng)


def surroundings():
    """单独的对景层。仅用于南望与台阶机位，不混入任一书院网格。"""
    groups={}
    m=Space(groups,prefix='F0_')
    m.group('弘毅东北侧 · 林荫步道')
    grove(m)
    m.box('Warm',36.15,58.35,74.,149.,-.05,.008)
    grid(m,36.15,58.35,74.,149.,1.55,z=.010)
    m.group('弘毅二层 · 图书馆东折桥')
    m.box('Stone',30.25,34.85,121.15,129.60,7.19,7.50)
    m.box('Steel',30.25,34.85,121.15,129.60,6.97,7.19)
    m.box('Stone',22.5,30.25,125,129.60,7.19,7.50)
    m.box('Steel',22.5,30.25,125,129.60,6.97,7.19)
    for x,y in ((30.32,125),(34.78,129.60)):
        rail(m.local(ex=(0,1),ey=(1,0)),121.15,y,x,7.5)
    for y,x in ((125.07,30.32),(129.53,34.78)):
        rail(m,22.50,x,y,7.5)
    for x in (30.78,34.32):
        for y in (125.56,129.04):
            m.box('Stone',x-.23,x+.23,y-.23,y+.23,0,7.)
    return groups
