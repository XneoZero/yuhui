"""奔月广场 D1、D34 与弘毅楼前阶 D17、D29。坐标均为场地米制坐标。"""
from random import Random
from lake import rock
from signs import label
from terrain import block


def inscription(m, rng, x, z, w, h, east, pale, lines):
    # 让题字所在一面近似竖直，周围的石皮用不同倾斜角和色块勾出厚度。
    def point(u,y,d):
        return (x+d,y,z+u) if east else (x+u,y,z-d)
    stone=('SteleLight','SteleWarm','SteleOchre') if pale else ('SteleInk','SteleSlate','SteleAsh')
    ring=[(-.50,.04),(-.46,.36),(-.43,.74),(-.32,.94),(-.15,1.0),(.06,.96),
          (.24,.99),(.39,.87),(.46,.52),(.46,.2),(.51,.02),(.12,-.03),(-.27,-.01)]
    loops=[]
    for scale,depth in ((1,-.27),(1.04,-.04),(.89,.11),(.77,.14)):
        loops.append([point(u*w*scale,.40+h*(.49+(v-.49)*scale),w*depth)
                      for u,v in ring])
    for a,b in zip(loops,loops[1:]):
        for i in range(len(ring)):
            m.face(rng.choice(stone),[a[i-1],a[i],b[i]])
            m.face(rng.choice(stone),[a[i-1],b[i],b[i-1]])
    for k,sign in ((0,-1),(-1,1)):
        contour=loops[k][::sign]
        for i,p in enumerate(contour):
            m.face(stone[1],[contour[i-1],p,point(0,h*.5+.4,(-.27 if k==0 else .14)*w)])
    for content,shift,span in lines:
        label(m,content,'SteleRed',*point(shift*w,.4+h*.61,w*.14+.026),
              w*span,h*.215,east=east)
    m.collider(*point(0,h*.5,-w*.06),w*(.42 if east else .97),h+.54,w*(.97 if east else .42))


def garden(m):
    m.group('Benyue')
    for key,tone in {'SteleLight':'#D2C2A2','SteleWarm':'#C1A984','SteleOchre':'#A78D74',
                     'SteleInk':'#525055','SteleSlate':'#656368','SteleAsh':'#797977',
                     'SteleRed':'#AB1428'}.items():
        m.color(key,tone)
    rng=Random(108)
    # 航拍可辨的白灰相间矩形铺装和广场北侧的树岛。
    for i in range(51):
        for j in range(44):
            x,z=64+i*1.5,170+j*1.01
            if x>131 and z<186 or x<78 and z>204:
                continue
            mat=rng.choice(('YhStone','Paving','YhFrame','YhStone','Tile','Granite','Curb'))
            m.box(mat,x,.022,z,1.48,.022,.99)
    for x,z,r in ((76,194,6.4),(116,211,5.6)):
        m.cylinder('YhFascia',x,.21,z,r,.42,42)
        m.cylinder('Moss',x,.42,z,r-.23,.09,42)
        for i in range(8):
            u,v=rng.uniform(-.61,.61)*r,rng.uniform(-.59,.59)*r
            rock(m,rng,x+u,.46,z+v,1,.67,.81,('Leaf','Forest','Jade'))
    inscription(m,rng,79.3,194,6.8,2.85,True,False,
                [('未来已来',-.179,.313),('未来我来',.179,.313)])
    inscription(m,rng,116,207.5,3.7,2.24,False,True,[('奔月广场',0,.65)])
    for x,z,r,h in ((113.8,211,1.4,2.54),(116.8,211.2,1.9,4.31),(119.4,209.8,1.12,2.05),
                    (78.3,189.8,1.41,1.31),(78.1,198,1.52,1.51)):
        rock(m,rng,x,.42,z,r,h,r*.83,('SteleOchre','SteleWarm','SteleLight'))
        m.collider(x,h/2,z,r*1.4,h,r)
    for i in range(6):
        block(m,'YhStone',123,134,207+i*.52,207.52+i*.52,(i+1)*.135)
    block(m,'Paving',123,134,210.12,214,.81)
    for i in range(6):
        block(m,'YhStone',123,134,214+i*.52,214.52+i*.52,(6-i)*.135)


def entrance(m, cx, s):
    # 六级浅灰宽台阶和连续门廊。内侧折回到既有大厅地面，保留东西架空层。
    for i in range(6):
        a=s-12+i*.46
        block(m,'YhStone',cx-18.86,cx+18.86,a,a+.46,(i+1)*.13)
        m.box('YhMetal',cx,(i+1)*.13-.042,a-.008,37.7,.022,.02)
        b=s+i*.36
        block(m,'Paving',cx-5.24,cx+5.24,b,b+.36,(6-i)*.13)
    block(m,'Granite',cx-18.86,cx+18.86,s-9.24,s,.78)
    # D29 中间的玻璃门向两侧收起，门后可看到校徽。
    for side in (-1,1):
        for distance in (3.05,5.16,8.18,11.2,14.2,17.22):
            x=cx+side*distance
            m.box('Ink',x,3.74,s-.23,.13,6.04,.24)
            if distance>3.1:
                continue
            m.box('YhReflect',cx+side*4.04,3.77,s-.13,2.01,5.98,.12,solid=True)
            m.box('YhMetal',x+side*.22,2.25,s-.36,.054,1.26,.07)
        m.box('FlagRed',cx+side*10.18,2.02,s-.398,14.24,.065,.022)
        m.box('YhFascia',cx+side*16.97,3.61,s-7.35,1.46,6.22,1.68,solid=True)
        m.box('Tile',cx+side*16.97,3.66,s-8.21,1.19,5.73,.14)
    m.box('Ink',cx,5.73,s-.38,34.6,.13,.16)
    m.box('YhFascia',cx,6.73,s-8.47,38.1,.53,.41)
    for i in range(96):
        m.box('YhSoffit',cx+(i-47.5)*.386,6.42,s-8.33,.105,.38,.18)
