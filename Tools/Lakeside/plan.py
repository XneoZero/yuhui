"""从双苑模型生成入口局部平面图。需要 Shapely、Node.js、Playwright 和 Edge。"""
from collections import defaultdict
from pathlib import Path
from random import Random
import os
import subprocess
import tempfile

from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union

HERE = Path(__file__).resolve().parent
from lakeside import assemble

OUTPUT = HERE.parents[1] / 'Preview' / 'Lakeside' / 'entry-plan.png'
CUT = 1.35
PAPER, INK, MUTED = '#faf9f5', '#203b38', '#536967'
WEST, EAST = '#b5541d', '#09766a'
WINDOW = box(-38, -9.5, 38, 22)
svg = []


def model_slice():
    """从首层网格提取剖切线段及下方朝上的铺装、踏步、坐凳等面。"""
    lines, paving = defaultdict(list), []
    for group, faces in assemble().items():
        if '层 ·' in group and '1层 ·' not in group:
            continue
        if '屋面' in group:
            continue
        for mat, points in faces:
            if '自然石岸' in group and mat not in ('Lawn','paver'):
                continue
            zs = [p[2] for p in points]
            if min(zs) > CUT:
                continue
            if max(zs) == min(zs):
                shape = Polygon([p[:2] for p in points])
                if shape.area > .005 and shape.exterior.is_ccw and shape.intersects(WINDOW):
                    paving.append((zs[0],group,mat,shape))
            elif max(zs) > CUT:
                ends = []
                for i,b in enumerate(points):
                    a = points[i-1]
                    if (a[2] <= CUT) != (b[2] <= CUT):
                        t = (CUT-a[2])/(b[2]-a[2])
                        ends.append(tuple(round(a[j]+t*(b[j]-a[j]),5) for j in (0,1)))
                if len(ends)==2 and ends[0]!=ends[1]:
                    lines[group,mat].append(LineString(ends))
    sections = []
    for (group,mat), edges in lines.items():
        parts = [p for p in polygonize(unary_union(edges)) if p.intersects(WINDOW)]
        if parts:
            sections.append((group,mat,unary_union(parts)))
    return sorted(paving,key=lambda item:item[0]), sections


def xy(x, y):
    return f'{800+20*x:.2f},{590-20*y:.2f}'


def draw(geom, fill, stroke='none', width=1):
    parts = [geom] if geom.geom_type=='Polygon' else geom.geoms
    paths = ['M'+' '.join(xy(x,y) for x,y in loop.coords)+'Z'
             for p in parts for loop in (p.exterior,*p.interiors)]
    svg.append(f'<path d="{" ".join(paths)}" fill="{fill}" fill-rule="evenodd" '
               f'stroke="{stroke}" stroke-width="{width}"/>')


def text(x,y,label,size,color=INK,weight=500,anchor='middle',track=1):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
               f'letter-spacing="{track}" text-anchor="{anchor}" dominant-baseline="central">{label}</text>')


def label(x,y,*args,**kwargs):
    text(800+20*x,590-20*y,*args,**kwargs)


def base():
    svg.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900"
        font-family="Noto Sans SC, Microsoft YaHei, sans-serif" stroke-linejoin="round">
    <defs>
      <clipPath id="frame"><rect x="40" y="150" width="1520" height="630"/></clipPath>
      <pattern id="ground" width="25" height="25" patternUnits="userSpaceOnUse">
        <rect width="25" height="25" fill="#f1f1e9"/>
        <circle cx="12" cy="12" r="1.1" fill="#d7ded1"/>
      </pattern>
    </defs>
    <rect width="100%" height="100%" fill="{PAPER}"/>
    <g clip-path="url(#frame)">
    <rect width="100%" height="100%" fill="url(#ground)"/>
    <rect y="692" width="1600" height="100" fill="#d6e7e1"/>''')
    rng = Random(77)
    for _ in range(140):
        x,y = rng.randint(30,1570),rng.randint(699,784)
        svg.append(f'<path stroke="#bfd9d2" stroke-width="1.4" d="M{x} {y}h{rng.randint(7,32)}"/>')
    surfaces, sections = model_slice()
    for _,group,mat,poly in surfaces:
        if '自然石岸' in group:
            draw(poly,'#dfe7d4' if mat=='Lawn' else '#e7e6dd')
        elif '白石拱桥' in group:
            draw(poly,'#f4f3eb','#c3c7bd',.86)
        elif '中庭' in group:
            draw(poly,'#f6f6f0','#e4e5db',.9)
        elif '登岸台阶' in group:
            draw(poly,'#fcfcfa' if mat=='white' else '#e6e4dc','#a7aaa2',.85)
        elif '北岸红砖' in group:
            draw(poly,{'Brick':'#f3e9dc','Clay':'#f1e6d8','Terra':'#f1e4d5',
                       'stone':'#faf7f2'}.get(mat,'#e8d8c6'),'#e3d3c3',.5)
        elif '花岗岩地面' in group or '穿堂' in group:
            draw(poly,{'lead':'#c7d2ce','granite':'#edf1ef','joint':'#e3e6df'}.get(mat,'#fffefa'),
                 '#d9e0dc',.72)
        elif '宿舍体块' in group:
            draw(poly,'#fbfbf7')
        elif mat in ('cedar','Walnut'):
            draw(poly,'#bc906a','#87644f',.5)
        elif mat in ('stone','granite','frame','Rail','lead'):
            draw(poly,'#afbab6')
    for group,mat,geom in sections:
        if '宿舍体块' in group:
            west = group.startswith('蕙兰')
            draw(geom, '#f2decd' if west else '#d6e8e1', '#475e59',3)
    for group,mat,geom in sections:
        if '宿舍体块' in group:
            continue
        if mat == 'clear':
            draw(geom,'#62949c','#69999f',3)
        elif mat in ('courtAmber','cedar','courtTrim','Walnut','bronze','oak','courtOak'):
            draw(geom,'#b3835c','#846448',.85)
        elif mat in ('stone','white'):
            draw(geom,'#64756f','#405652',1.7)
        elif mat in ('frame','Slate','lead','zinc'):
            draw(geom,'#4c635f','#435b56',1.30)
        else:
            draw(geom,'#6c807b')
    # 两侧折叠门均已打开，虚线表示外扇回转范围。
    svg.append('''<path d="M752 566 A24 24 0 0 1 776 590 M848 566 A24 24 0 0 0 824 590"
        fill="none" stroke="#729ca0" stroke-dasharray="4 3" stroke-width="1.7"/>
        </g><rect x="40" y="150" width="1520" height="630" stroke="#c1ccc4" fill="none"/>''')


def route():
    # 行进线与三维查看页共用同一组转折点，延伸至湖畔台阶。
    for halo in (True,False):
        for path,colour in (('M800 757 V450',INK),('M800 450 H225 Q200 450 200 425 V232',WEST),
                            ('M800 450 H1375 Q1400 450 1400 425 V232',EAST)):
            svg.append(f'<path d="{path}" stroke="{"#fff" if halo else colour}" '
                       f'stroke-width="{18 if halo else 10}" stroke-linecap="round" fill="none"/>')
    for side,colour in ((-1,WEST),(1,EAST)):
        for i in (5,21):
            x = 800+20*side*i
            svg.append(f'<path d="M{x} 439 l{side*13} 11 {-side*13} 11" '
                       f'stroke="{colour}" fill="none" stroke-width="6" stroke-linecap="round"/>')
        x = 800+600*side
        svg.append(f'<path d="M{x-14} 240 l14 -19 14 19" fill="none" '
                   f'stroke="{colour}" stroke-width="7" stroke-linecap="round"/>')
    svg.append(f'''<g stroke="{INK}" fill="white" stroke-width="5">
        <circle cx="800" cy="757" r="10"/>
        <circle cx="800" cy="450" r="13"/>
        <path d="M788 629l12 -14 12 14 M788 526l12 -14 12 14" fill="none" stroke-width="6" stroke-linecap="round"/>
        </g>''')


def notes():
    text(40,55,'双苑首层入口与分流',43,INK,700,'start',2)
    text(42,110,'从育心湖一侧上台阶，进入共用玻璃厅后，左转通往蕙兰雅苑，右转通往劲松雅苑。',21,MUTED,450,'start',.6)
    text(1450,64,'玉林市育辉高级中学',21,INK,600,'end',2)
    text(1450,102,'宿舍区局部平面',17,MUTED,500,'end',3)
    svg.append(f'''<g transform="translate(1520 93)">
        <path d="M0 -29 L-17 22 L0 12 L17 22 Z" stroke="{INK}" stroke-width="2" fill="none"/>
        <path d="M0 -29 L-17 22 L0 12 Z" fill="{INK}"/></g>''')
    text(1520,42,'北',20,INK,550)
    for s,name,col in ((-1,'蕙兰雅苑',WEST),(1,'劲松雅苑',EAST)):
        label(s*15,17.8,name,35,col,700,track=2)
        label(s*15,15.3,'西侧' if s<0 else '东侧',20,MUTED,500,track=4)
        label(s*30,20.25,'内院',22,col,650,track=3)
        label(s*18.35,10.5,'进厅左转' if s<0 else '进厅右转',21,col,600,track=2)
        label(s*23,-2.6,'湖畔回廊',20,MUTED,500,track=4)
    label(0,17.8,'共用玻璃厅',30,INK,650)
    label(0,15.58,'厅内分流',19,MUTED,500,track=3)
    svg.append(f'''<path d="M800 303 V435 M817 596 l56 43 h68"
        fill="none" stroke="{INK}" stroke-width="1.8" stroke-dasharray="5 4"/>
        <circle cx="817" cy="596" r="3" fill="{INK}"/>''')
    label(7.6,-2.45,'共用入口',22,INK,650,'start',2)
    label(5.5,-7.32,'育心湖方向',21,INK,550,'start',2)
    text(42,837,'以门厅地面以上 1.35 米处为剖切面，尺寸根据影像和校园平面图估算。',18,MUTED,450,'start',.2)
    svg.append(f'''<g stroke="{INK}" stroke-width="1.6">
      <path d="M1310 848v-11h200v11z" fill="none"/>
      <rect x="1310" y="837" width="100" height="11" fill="{INK}"/></g>''')
    for x,t in ((1310,'0'),(1410,'5'),(1510,'10 米')):
        text(x,819,t,17,MUTED,550)
    svg.append('</svg>')


def render():
    # 在内存中排版 SVG，由本机 Edge 用系统中文字体输出 2 倍图。
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    env = os.environ.copy()
    env.setdefault('NODE_PATH',str(Path(tempfile.gettempdir())/'yuhui-hongyi-review'/'node_modules'))
    js = '''
    const {chromium}=require("playwright");
    (async()=>{
        const browser=await chromium.launch({channel:"msedge",headless:true});
        try {
            const page=await browser.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});
            await page.setContent('<!doctype html><body style="margin:0">'+require("fs").readFileSync(0,"utf8"));
            await page.evaluate(()=>document.fonts.ready);
            await page.screenshot({path:process.argv[1]});
        } finally {await browser.close()}
    })().catch(e=>{console.error(e);process.exitCode=1});
    '''
    subprocess.run(['node','-e',js,str(OUTPUT)],input=''.join(svg).encode(),check=True,env=env)


if __name__ == '__main__':
    base()
    route()
    notes()
    render()
