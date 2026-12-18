"""湖岸门廊与共用门厅。原点为玻璃厅正门，向北进厅，再向东西分流。"""
from math import ceil
from random import Random

COLORS={'Lamp':'#FFF2CE','Coffer':'#906142','Walnut':'#764830',
        'Rail':'#27343C','Porcelain':'#EDEAE0','Slate':'#293B46','Nickel':'#9DA8A7',
        'Clay':'#C58765','Brick':'#C99070','Terra':'#C0825D','Mortar':'#AA7253'}


def column(m,x,y,z,h,w=.48):
    w/=2
    m.box('stone',x-w,x+w,y-w,y+w,z,h)
    for j in range(1,round(h-z)):
        d=z+j*1.01
        m.box('joint',x-w-.007,x+w+.007,y-w-.007,y+w+.007,d,d+.019)
    m.box('granite',x-w-.032,x+w+.032,y-w-.032,y+w+.032,z,z+.24)
    m.box('clad',x-w-.085,x+w+.085,y-w-.085,y+w+.085,h-.19,h+.025)


def lamp(m,x,y,z,r=.182):
    m.disk('frame',x,y,z-.05,z,r+.025,16)
    m.disk('Lamp',x,y,z-.071,z-.05,r,16)


def canopy(m,a,b,c,d,h,inside='white'):
    m.box('lead',a,b,c,d,h-.35,h-.028)
    m.box('zinc',a-.10,b+.10,c-.115,d+.115,h-.034,h+.045)
    m.box('edge',a+.18,b-.18,c+.18,d-.18,h+.045,h+.068)
    m.box('ink',a-.025,b+.025,c-.03,d+.03,h-.425,h-.34)
    m.box(inside,a+.095,b-.095,c+.1,d-.1,h-.446,h-.425)


def glazing(m,a,b,y,lo,hi,n):
    # 固定玻璃独立于开启扇。留空处既没有玻璃也没有门槛碰撞面。
    w=(b-a)/n
    for j in range(n):
        x=a+j*w
        m.box('clear',x+.031,x+w-.031,y-.012,y+.012,lo+.065,hi-.052)
        if hi-lo<1.21:
            continue
        m.box('Nickel',x+.03,x+w-.03,y-.02,y+.02,lo+1.03,lo+1.073)
        for k in range(3):
            u=x+w*.5+(k-1)*.115
            m.box('white',u-.033,u+.033,y-.024,y+.024,lo+1.14,lo+1.205)
    for j in range(n+1):
        x=a+j*w
        m.box('Slate',x-.034,x+.034,y-.068,y+.068,lo,hi)
    for h in (lo+.04,hi-.04):
        m.box('Slate',a,b,y-.057,y+.057,h-.04,h+.04)


def doors(m):
    for s in (-1,1):
        f=m.local(ex=(s,0))
        glazing(f,2.46,8.97,0,0,3.25,5)
        # 每侧一对折叠扇，开启时沿通行方向停靠在门框内侧。
        door=f.local(2.40,0,ex=(0,1),ey=(1,0))
        glazing(door,.02,1.22,0,.01,3.01,1)
        glazing(door,.02,1.22,-.14,.01,3.01,1)
        for side in (-1,1):
            x=2.33+side*.199
            f.box('Nickel',x-.021,x+.021,.18,.23,.71,1.9)
            for z in (.78,1.82):
                f.box('Nickel',min(x,2.33),max(x,2.33),.18,.23,z,z+.03)
        f.box('frame',2.37,2.55,-.10,.10,0,3.25)
        f.box('clad',8.72,9,-.09,.11,0,3.80)
        # 后侧连续玻璃，没有直穿到两楼背面的门。
        glazing(f,.034,8.93,10.95,0,3.47,7)
        f.box('lead',8.71,9,10.77,11.03,0,3.8)
        for a,b in ((.04,4.88),(9.12,10.93)):
            f.box('stone',8.93,9,a,b,0,3.82)
            f.box('lead',8.906,8.93,a,b,0,.17)
            for i in range(1,4):
                f.box('jointFine',8.924,8.93,a,b,i-.01,i+.01)
    m.box('Slate',-9,9,-.12,.13,3.02,3.27)
    glazing(m,-8.94,8.94,0,3.25,3.84,15)
    m.box('stone',-8.99,8.99,10.82,11.02,3.47,3.89)


def room(m):
    m.group('共用玻璃厅 / 花岗岩地面')
    m.box('joint',-9,9,-.19,11.1,-.31,-.009)
    for i in range(15):
        a=-9+i*1.2
        for j in range(10):
            b=-.19+j*1.129
            tone='granite' if i in (1,13) or j in (0,8) else 'Porcelain'
            m.face(tone,[(a,b,0),(a+1.194,b,0),(a+1.194,b+1.122,0),(a,b+1.122,0)])
    for s in (-1,1):
        f=m.local(ex=(s,0))
        f.box('lead',2.15,2.21,-.18,4.98,0,.004)
        f.box('lead',2.15,9,4.98,5.04,0,.004)
        f.box('lead',0,9,8.93,8.99,0,.004)
    m.group('共用玻璃厅 / 南向正门与固定玻璃')
    doors(m)
    m.group('共用玻璃厅 / 厅内分流与侧门')
    for s in (-1,1):
        f=m.local(ex=(s,0))
        for y in (4.95,9.05):
            f.box('frame',8.74,9.01,y-.119,y+.119,0,3.39)
            f.box('oak',8.70,8.74,y-.115,y+.115,0,3.39)
        f.box('Slate',8.71,9.03,4.83,9.17,3.15,3.74)
        f.box('cedar',8.69,8.725,4.82,9.18,3.12,3.174)
        for y in (2.8,9.95):
            column(f,5.95,y,0,3.89,.45)
        f.box('Walnut',.005,4.61,9.84,10.21,0,3.81)
        for j in range(30):
            u=.029+j*.154
            f.box('cedar',u,u+.092,9.762,9.845,.13,3.74)
        f.box('Slate',.015,4.55,9.653,9.767,1.6,2.59)
        f.box('gold',.015,4.55,9.633,9.656,1.613,1.64)
        for dy in (-.238,.238):
            f.beam('clock',(3.55,9.623,2.11+dy),(3.87,9.623,2.11),.059)
        f.box('clock',3.12,3.83,9.606,9.64,2.079,2.141)
        f.box('lead',.005,4.61,9.72,10.25,0,.16)
        # 靠两侧墙的等候座椅。
        for y in (1.45,3.31):
            f.box('lead',7.79,8.42,y-.12,y+.12,0,.405)
        for i in range(5):
            f.box('cedar',7.77+.135*i,7.89+.135*i,1.15,3.61,.405,.49)
        for i in range(3):
            f.box('cedar',8.38,8.45,1.15,3.61,.52+i*.137,.63+i*.137)
    m.group('共用玻璃厅 / 高窗与双层挑檐')
    # 门厅两侧与宿舍贴合，门前连续长廊在厅前加深。
    m.box('white',-9,9,-.18,11.12,3.82,4.08)
    canopy(m,-10.7,10.7,-6.06,-.04,4.38,'Coffer')
    for s in (-1,1):
        for x in (4.81,9.93):
            column(m,s*x,-4.84,0,3.935,.62)
        column(m,s*7.87,-.69,0,3.935,.49)
        m.box('stone',s*8.72-.275,s*8.72+.275,-3.88,10.72,4.04,6.91)
    m.box('clad',-9,9,-3.95,-3.62,4.39,6.9)
    m.box('clad',-9,9,10.56,10.88,4.04,6.9)
    for j in range(20):
        x=(j-10)*.778
        m.box('ink',x,x+.779,-4.052,-3.947,4.423,5.603)
        for lo,hi in ((4.51,5.08),(5.138,5.529)):
            m.box('glass' if j%4 else 'blue',x+.042,x+.733,-4.079,-4.052,lo,hi)
    m.box('frame',-7.91,7.91,-4.13,-3.95,5.58,5.67)
    for j in range(-8,9):
        m.box('jointFine',j-.006,j+.006,-3.96,-3.95,5.67,6.93)
    canopy(m,-9.82,9.82,-5.27,11.52,7.35,'Walnut')
    for j in range(-28,29):
        x=j*.335
        m.box('cedar',x-.045,x+.045,-5.15,-3.945,6.82,6.92)
    for j in range(-20,21):
        x=j*.49
        m.box('cedar',x-.034,x+.034,-5.90,-.25,3.87,3.94)
    for x in (-7.5,-2.35,2.35,7.5):
        for y in (-4.52,-1.71):
            lamp(m,x,y,3.865)
        for y in (1.56,4.15,7,9.55):
            lamp(m,x,y,3.82)
    for s in (-1,1):
        m.box('cedar',s*3.57-.055,s*3.57+.055,0,9.75,3.68,3.83)


def floor(m,a,b,c,d,z):
    m.box('Mortar',a,b,c,d,z-.27,z-.012)
    rng=Random(134)
    nx,ny=round((b-a)/1.24),round((d-c)/.63)
    for i in range(nx):
        x=a+(b-a)*i/nx
        for j in range(ny):
            y=c+(d-c)*j/ny
            u,v=x+(b-a)/nx-.012,y+(d-c)/ny-.012
            m.face(rng.choice(('Clay','Brick','Terra','Clay')),[(x,y,z),(u,y,z),(u,v,z),(x,v,z)])
    for y in (c+.068,d-.068):
        m.box('stone',a,b,y-.068,y+.068,z-.03,z+.003)


def gallery(m,a,b,c,d,z):
    h=z+4.21
    canopy(m,a,b,c,d,h)
    count=round((b-a)/5.96)
    for i in range(count):
        x=a+(i+.45)*(b-a)/count
        if x-a>1 and b-x>1:
            for y in (c+.49,d-.49):
                column(m,x,y,z,h-.44)
            m.box('stone',x-.17,x+.17,c+.18,d-.18,h-.81,h-.44)
        lamp(m,x+1.10,(c+d)/2,h-.446)
    for y in (c+.49,d-.49):
        m.box('white',a,b,y-.165,y+.165,h-.71,h-.446)


def build(m):
    room(m)
    m.group('育心湖 / 北岸红砖回廊')
    floor(m,-53.5,53.5,-5.20,-.19,0)
    for s in (-1,1):
        f=m.local(ex=(s,0))
        gallery(f,10.71,53.5,-4.93,-.25,0)
        f.box('stone',4.2,53.5,-5.23,-4.93,-2.15,.08)
        for z in (.17,1.06):
            f.box('Rail',4.21,53.5,-5.095,-5.025,z,z+.06)
        for j in range(216):
            x=4.23+j*.229
            f.box('Rail',x-.014,x+.014,-5.08,-5.04,.08,1.09)
    m.group('育心湖 / 南岸与东西折廊')
    floor(m,-53.5,53.5,-37.4,-33,-1.8)
    gallery(m,-53.5,53.5,-37.4,-33,-1.8)
    for s in (-1,1):
        f=m.local(ex=(s,0))
        wing=f.local(ex=(0,1),ey=(1,0))
        floor(wing,-33,-9.25,49.1,53.5,-1.8)
        gallery(wing,-33,-12.7,49.1,53.5,-1.8)
        canopy(wing,-12.7,-4.935,49.1,53.5,4.21)
        for u in (49.54,53.06):
            column(f,u,-11.7,-1.8,3.77)
            column(f,u,-5.58,0,3.77)
        wing.box('clad',-12.71,-12.51,49.1,53.5,2.41,3.78)
        for i in range(5):
            a=49.21+i*.85
            wing.box('blue',-12.739,-12.71,a,a+.75,2.53,3.57)
    m.group('育心湖 / 登岸台阶')
    for x,r in ((0,4.2),(-51.3,2.2),(51.3,2.2)):
        start=-8.6 if not x else -9.25
        for j in range(10):
            y=start+j*(-5.2-start)/10
            d=(-5.2-start)/10
            top=-1.8+.18*(j+1)
            m.box('granite',x-r,x+r,y,y+d,-2.18,top)
            m.box('white',x-r,x+r,y-.013,y+.037,top-.044,top+.002)
        for side in (-1,1):
            u=x+side*(r-.095)
            m.beam('stone',(u,start,-1.57),(u,-5.20,.23),.24,.4)
            for j in range(4):
                y=start+j*(-5.2-start)/3
                m.disk('Rail',u,y,-1.72+.6*j,-.72+.6*j,.038,10)
            m.beam('Rail',(u,start,-.71),(u,-5.2,1.09),.066)
