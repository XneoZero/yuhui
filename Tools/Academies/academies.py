"""四翼回字楼，调用 assemble(True) 为博雅，False 为诚意。"""
from structure import Academy,slabs,staircases,first_ceiling
import wings,facades,classroom,approach,garden

def roof(f):
    m=f.floor(5)
    m.group('顶板')
    for y0,y1 in ((-31.15,-16.50),(16,31.15)):
        m.box('White',-f.w,f.w,y0,y1,-.28,0)
    for a,b in ((-f.w,-20.25),(20.25,f.w)):
        m.box('White',a,b,-16.5,16,-.28,0)
    m.group('环脊深檐 · 金属坡屋面')
    def ring(x,y,h):
        return [(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)]
    # 外檐按操场实拍木色檐底比例加深，保留原墙面及内院轮廓。
    w=f.w+2.85
    outer=ring(w,34,.55)
    ridge=ring((w+19.25)/2,24.625,2.36)
    inner=ring(19.25,15.25,.55)
    sections=[(ring(w,34,0),'Eave'),(ring(w,34,.19),'Steel'),
              (ring(w+.10,34.10,.41),'Chrome'),(ring(w+.10,34.10,.51),'Eave'),
              (outer,'Roof'),(ridge,'Roof'),(inner,'Eave'),(ring(19.25,15.25,.25),'Stone'),
              (ring(19.25,15.25,0),'Wood')]
    for i,(a,mat) in enumerate(sections):
        b=sections[(i+1)%len(sections)][0]
        for k in range(4):
            m.face(mat,[a[k-1],a[k],b[k],b[k-1]])
    def interp(p,q,t):
        return tuple(a+t*(b-a) for a,b in zip(p,q))
    for k in range(4):
        m.beam('Chrome',outer[k],ridge[k],.122,.074)
        m.beam('Chrome',ridge[k],inner[k],.122,.074)
        m.beam('Seam',ridge[k-1],ridge[k],.14,.07)
        for eave in (outer,inner):
            for i in range(1,87):
                a=interp(eave[k-1],eave[k],i/87)
                b=interp(ridge[k-1],ridge[k],i/87)
                m.beam('Seam',a,b,.026,.023)
    m.group('出檐 · 木色格栅')
    for s in (-1,1):
        for ex,ey,u,v in (((1,0),(0,s),w,34),((0,1),(s,0),34,w)):
            t=m.local(ex=ex,ey=ey)
            n=round(2*u/.25)
            for j in range(1,n):
                x=-u+2*u*j/n
                length=min(2.87,u-abs(x))
                t.box('Timber',x-.049,x+.049,v-length,v-.04,-.061,.008)

def assemble(boya):
    f=Academy(boya)
    f.palette.update(classroom.PALETTE)
    f.palette.update(garden.PALETTE)
    approach.build(f)
    garden.build(f.floor(1),boya)
    for i in range(1,5):
        m=f.floor(i)
        h=f.floors[i]-f.floors[i-1]-.28
        if i==1:
            m.group('首层楼板')
            m.box('Warm',-f.w,f.w,-31.15,31.15,-.126,-.01)
            for y0,y1 in ((-31.15,-16.5),(16,31.15)):
                m.box('Warm',-f.w,f.w,y0,y1,-.01,0)
            for a,b in ((-f.w,-20.25),(20.25,f.w)):
                m.box('Warm',a,b,-16.5,16,-.01,0)
        elif i==2:
            first_ceiling(f)
        else:
            slabs(m,f)
        staircases(m,i,f)
        wings.build(f,i,m,h)
        facades.build(f,i,m,h)
    roof(f)
    return f

if __name__=='__main__':
    for b in (True,False):
        f=assemble(b)
        print(f.key,len(f.groups),sum(len(v) for v in f.groups.values()))
