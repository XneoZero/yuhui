"""从外墙与看台截取两张同尺度的水平剖面，输出可编辑的 SVG。"""
from pathlib import Path
from html import escape
from model import Model
import facade, tower, stand, arcade

OUT=Path(__file__).resolve().parents[2]/'Preview'/'Xingjian'
S=36
OX,OY=1480,1300
INK='#20333f'
GRAY='#586d7b'
PALE='#b0bfc7'
ACCENT='#007970'
AMBER='#ad641d'

class Cut(Model):
    """截取立面盒体，归并幕墙的背衬、玻璃和压条。"""
    def __init__(self,level):
        super().__init__()
        self.boxes=[]
        self.h=level+1.35

    def group(self,name):
        self.key=name
        super().group(name)

    def box(self,mat,x,X,y,Y,z,Z):
        if z<self.h<Z:
            self.boxes.append((self.key,mat,x,X,y,Y))

    def face(self,*a):
        pass

def x(u): return round(OX+S*u,2)
def y(v): return round(OY-S*v,2)

class Sheet:
    def __init__(self,i):
        self.i=i
        self.data=['<svg xmlns="http://www.w3.org/2000/svg" width="3000" height="2600" viewBox="0 0 3000 2600">',
                   '<rect width="3000" height="2600" fill="white"/>',
                   '<defs><pattern id="slash" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M0 18L18 0" stroke="#dce4e8" stroke-width="2"/></pattern></defs>',
                   '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
        self.add=self.data.append

    def rect(self,a,b,c,d,fill,stroke='none',w=1):
        self.add(f'<rect x="{x(a)}" y="{y(d)}" width="{round((b-a)*S,2)}" height="{round((d-c)*S,2)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')

    def path(self,points,color=GRAY,width=2,dash='',fill='none'):
        pts=' '.join(f'{x(a)},{y(b)}' for a,b in points)
        self.add(f'<polyline points="{pts}" fill="{fill}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')

    def label(self,a,b,txt,size=34,color=INK,weight=500,align='middle',angle=0):
        self.add(f'<text x="{x(a)}" y="{y(b)}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}" dominant-baseline="central" transform="rotate({angle} {x(a)} {y(b)})">{escape(txt)}</text>')

    def grid(self):
        self.add('<g id="grid">')
        for i in range(-18,30):
            a=27.45 if i<19.25 else 28.5
            self.path([(i,-a),(i,a)],'#ccd9de' if i%5==0 else '#e5ecee',1.65 if i%5==0 else 1)
        for j in range(-27,28):
            self.path([(-18.2,j),(29.1 if -22<=j<=22 else 29.85,j)],'#ccd9de' if j%5==0 else '#e5ecee',1.65 if j%5==0 else 1)
        self.add('</g>')

    def bleachers(self):
        a,b=stand.SOUTH, stand.NORTH
        w,t=stand.WEST,stand.LANDING
        self.add('<g id="terraces">')
        self.rect(w,t,a,b,'#f5f7f8',PALE,2.5)
        pos,n=w,0
        for k,run in enumerate(stand.FLIGHTS):
            if k:
                pos+=stand.REST
            for j in range(run):
                for dy in (a,b-stand.AISLE):
                    self.path([(pos+stand.TREAD/2,dy),(pos+stand.TREAD/2,dy+stand.AISLE)],PALE,1.6)
                pos+=stand.TREAD
                n+=1
                self.path([(pos,a),(pos,b)],PALE,1.8)
        for v in (a+stand.AISLE,b-stand.AISLE):
            self.path([(w,v),(t,v)],PALE)
        if not self.i:
            cut=w+4*stand.TREAD
            self.rect(cut,t,a,b,'#f2f5f6',PALE,2)
            self.rect(cut,t,a,b,'url(#slash)')
            self.path([(t,a),(t,b)],GRAY,5)
            for v in (a,b):
                self.path([(t,v),(-18.2,v)],GRAY,2,'12 8')
            self.label(-29.8,3.5,'高看台下部',34,GRAY,500,'middle',-90)
            self.label(-20.45,0,'台下通道',30,GRAY,500,'middle',-90)
        else:
            self.rect(t,-18.2,a,b,'#f2f6f7',PALE,2)
            for v in (a,b):
                self.path([(w,v),(-18.2,v)],GRAY,3)
            self.rect(-33.2,-28.6,2.2,4.6,'#f5f7f8')
            self.label(-30.9,3.4,'高看台',35,GRAY,600)
            self.label(-21.42,0,'看台平台',30,GRAY,500,'middle',-90)
        self.label(-39.15,3.5,'操 场 侧',38,GRAY,600,'middle',-90)
        self.add('</g>')

    def envelope(self):
        level=facade.DECK*self.i
        m=Cut(level)
        facade.build(m)
        stand.build(m)
        self.add('<g id="section">')
        for name,mat,a,b,c,d in m.boxes:
            if name.startswith('高看台'):
                if mat=='stone' and '平台' in name:
                    self.rect(a,b,c,d,GRAY)
                continue
            if '幕墙' in name:
                if mat=='ink':
                    self.rect(a,b,c,d,'#d5e6ec',INK,2.7)
                if mat=='frame':
                    self.rect(a,b,c,d,INK)
            elif '端墙' in name or '边框' in name:
                if mat=='joint' or '收口' in name:
                    self.rect(a,b,c,d,INK,INK,1)
                elif mat=='frame':
                    self.rect(a,b,c,d,'#d9e8ed',INK,3)
            elif name.startswith('东立面'):
                color='#aecdd8' if mat in ('glass','clear') else INK
                if mat!='rim':
                    self.rect(a,b,c,d,color,INK,2.2)
        # 在剖切高度呈现钟楼外轮廓，省略薄石材缝。
        a,b=tower.CY-tower.HALF,tower.CY+tower.HALF
        self.rect(tower.WEST,tower.EAST,a,b,'#e7edf0',INK,8)
        self.label((tower.WEST+tower.EAST)/2,tower.CY,'钟楼',37,INK,600)
        # 两层西门共用同一中心线和开启半径。台下门直接通向一层南廊。
        center,r=facade.WEST_GATE,facade.WEST_WIDTH/2
        self.rect(-18.56,-17.80,center-r,center+r,'white')
        for s in (-1,1):
            v=center+s*r
            self.path([(-18.2,v),(-18.2-r,v)],INK,4)
            self.add(f'<path d="M{x(-18.2-r)} {y(v)} A{S*r} {S*r} 0 0 {int(s<0)} {x(-18.2)} {y(center)}" stroke="{GRAY}" fill="none" stroke-width="2"/>')
        self.label(-21.82,center+1.26,'看台侧门' if self.i else '台下侧门',30,AMBER,600)
        self.path([(-24,center),(-20.2,center)],AMBER,5)
        self.path([(-20.8,center+.26),(-20.17,center),(-20.8,center-.26)],AMBER,4)
        if not self.i:
            c=facade.NORTH_GATE
            r=facade.NORTH_WIDTH/4
            self.rect(c-2*r,c+2*r,26.91,27.86,'white')
            for u in (c-r,c+r):
                for s in (-1,1):
                    v=u+s*r
                    self.path([(v,27.45),(v,27.45+r)],INK,4)
                    self.add(f'<path d="M{x(v)} {y(27.45+r)} A{S*r} {S*r} 0 0 {int(s<0)} {x(u)} {y(27.45)}" stroke="{GRAY}" fill="none" stroke-width="2"/>')
            self.label(c,30.38,'北门',38,ACCENT,700)
        self.add('</g>')

    def entrance(self):
        u=facade.EAST_GATE
        if self.i:
            self.rect(29.29,35.12,u-2.66,u+2.66,'#eff7f6')
            for v in (u-2.66,u+2.66):
                self.path([(29.29,v),(35.12,v)],ACCENT,3,'15 10')
        else:
            self.rect(29.85,30.88,u-3.46,u+3.46,'#eff7f6',PALE,1.8)
        self.path([(35.18,u),(29.47,u)],ACCENT,7)
        self.path([(30.38,u+.49),(29.45,u),(30.38,u-.49)],ACCENT,7)
        self.label(35.55,u+1.13,'连廊入口' if self.i else '东北入口',44,ACCENT,700)
        self.label(35.55,u-1.22,'接弘毅楼' if self.i else '对面为乒乓球区',31,GRAY)
        self.label(35.5,0,'弘 毅 楼 侧',36,GRAY,600,'middle',90)
        a,b,s,n=arcade.INNER,arcade.OUTER,arcade.SOUTH,arcade.NORTH
        self.add('<g id="southeast-entrance">')
        if self.i:
            self.rect(a+.43,b,s,n,'#f3f6f7',PALE,2.1)
            self.rect(a+.6,b-.18,s+.18,n-.18,'white',PALE,1.6)
            self.label(35,(s+n)/2,'下方为入口顶棚',31,GRAY)
        else:
            self.rect(a+.49,b,s,n,'#f3f9f8')
            for j in range(4):
                px=b+j*.39
                self.path([(px,s+.08),(px,n-.08)],PALE,2)
            for lo,hi in ((s-3.8,s),(n,n+3.8)):
                self.rect(arcade.LEFT,arcade.RIGHT,lo,hi,'#f3f9f8')
                for v in (arcade.LEFT,arcade.RIGHT):
                    self.path([(v,lo),(v,hi)],PALE,2.6)
                self.label(arcade.AXIS,(lo+hi)/2,'连廊',30,GRAY,600)
            self.path([(a+.49,s),(b,s),(b,n),(a+.49,n)],ACCENT,2.8,'14 9')
            for q in arcade.POST_X:
                for v in arcade.POST_Y:
                    self.rect(q-.285,q+.285,v-.285,v+.285,INK)
            self.label(34.95,-11.58,'入口顶棚',35,GRAY,600)
            self.label(34.95,-15.93,'东南入口',43,ACCENT,700)
            t=facade.SE_GATE
            self.path([(39.2,t),(28.93,t)],ACCENT,6)
            self.path([(29.91,t+.46),(28.93,t),(29.91,t-.46)],ACCENT,6)
        self.add('</g>')

    def furniture(self):
        self.label(-37,33.4,'行健体艺馆',58,INK,700,'start')
        self.path([(-27.65,32.6),(-27.65,34.16)],PALE,2.8)
        self.label(-26.6,33.4,'二层水平剖面' if self.i else '一层水平剖面',52,ACCENT,700,'start')
        self.label(29.85,33.43,'楼面 +4.65 m     剖切 +6.00 m' if self.i else '楼面 ±0.00 m     剖切 +1.35 m',33,GRAY,500,'end')
        self.path([(-37,31.58),(29.85,31.58)],PALE,2)
        self.label(35.5,33.32,'北',42,INK,700)
        self.path([(35.5,32.23),(34.68,28.65),(35.5,29.28),(36.32,28.65),(35.5,32.23)],INK,3)
        self.path([(35.5,32.23),(34.68,28.65),(35.5,29.28),(35.5,32.23)],INK,2,'',INK)
        # 图示比例尺在屏幕缩放或打印后仍与模型保持一致。
        for k in range(10):
            self.rect(-37+k,-36+k,-31,-30.67,INK if k%2==0 else 'white',INK,1.7)
        for k in (0,5,10):
            self.label(-37+k,-31.79,str(k)+(' m' if k==10 else ''),30,INK,500)
        self.label(6,-31.11,'南侧校门',34,GRAY)
        self.path([(-37,-33.02),(36.65,-33.02)],PALE,2)
        self.label(-37,-34.21,'每小格约 1 米，粗格约 5 米。外墙和门宽按资料估算。',31,GRAY,500,'start')
        self.label(36.65,-34.21,'请标出挑空、楼梯和房间范围' if self.i else '请标出球场、楼梯和房间范围',31,GRAY,500,'end')

    def write(self):
        self.grid()
        self.bleachers()
        self.envelope()
        self.entrance()
        self.furniture()
        self.add('</g></svg>')
        (OUT/f'{self.i+1}F.svg').write_text('\n'.join(self.data),encoding='utf-8')

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    for i in range(2):
        Sheet(i).write()
