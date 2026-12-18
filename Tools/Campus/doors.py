"""Generate door data for the campus base model and collect the three detailed models."""
from pathlib import Path
from unittest.mock import patch
from collections import Counter
import json
import subprocess
import sys

import buildings
import generate
import routes
import samples

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'Library/Doors'
TITLES = dict(Xingzhi='行知书院', Xianzhu='贤竹雅苑', Xingui='馨桂雅苑', Siyuan='思源食堂')


def campus():
    doors, cuts = [], []

    def door(label, x, y, z, yaw, width, height, style='glass', mode='double',
             opened=True, pocket=0, travel=0):
        doors.append(dict(label=label, x=round(x,5), y=round(y,5), z=round(z,5),
                          yaw=yaw, width=round(width,5), height=height, style=style,
                          mode=mode, open=opened, pocket=pocket, travel=travel))

    def cut(x,y,z,w,h,d,mat=''):
        cuts.append(dict(x=x,y=y,z=z,w=w,h=h,d=d,mat=mat))

    # Replace the stacks of three metal leaves on both sides of the stone piers.
    door('校园南门·主通道',0,.035,.76,0,18.30,2,'metal','gate')
    for sign,title in ((-1,'西'),(1,'东')):
        cut(7.51*sign,1,.78,3.36,2.1,.54)
        cut(14.51*sign,1,.75,2.96,2.1,.54)
        door('校园南门·'+title+'侧门',sign*17.26,.035,.75,0,8.78,2,'metal',
             'gateRight' if sign<0 else 'gateLeft')
        # Both faces of the guardhouse have an existing pair of handles.
        x=sign*(29.75-8.08+1.5*16.16/9)
        for side,face in ((-1,'南'),(1,'北')):
            z=2+side*2.544
            cut(x,1.34,z,.49,2.82,.38)
            door(title+'门卫·'+face+'门',x,.036,z,0 if side<0 else 180,1.65,2.59,
                 opened=False,pocket=2.551)

    for z,side in ((125,'南'),(138,'北')):
        door('图书馆·'+side+'门',0,.04,z,0,8,3.88,mode='slide')
    door('图书馆·小报告厅',7.60,.05,131.5,-90,2.80,2.405,'wood')
    door('明德演艺厅·正门',77.5,.067,14.84,0,7.18,3.56,mode='slide')
    door('明德演艺厅·西连廊',59.35,4.66,64,90,3.96,3.52,mode='slide')
    door('明德演艺厅·池座入口',77.5,.08,22.32,180,6.64,3.15,mode='slide')
    for sign,title in ((-1,'西'),(1,'东')):
        door('明德演艺厅·'+title+'侧厅门',77.5+14.99*sign,.07,55.15,90*sign,
             3.25,3.23,'wood','slide')
        door('明德演艺厅·'+title+'楼座',77.5+7.18*sign,4.66,22.34,180,2.70,2.86,'wood')

    for key,(left,_,_,offset) in samples.SPECS.items():
        x,y,z=left+offset,routes.LEVEL[key],routes.WALLS[key][1]+3.2
        cut(x+.848,y+1.213,z+.84,.074,2.431,1.437,'RmOak')
        cut(x+.806,y+1.03,z+1.39,.05,.21,.064,'RmWalnut')
        door(TITLES[key]+'·二层样间',x,y+.025,z+.074,0,1.587,2.398,'wood','right')

    # Read repeated door panels from the same geometry as the base scene.
    corridor, passage = buildings.corridor_back, buildings.passage_detail
    counts = Counter()
    def register(m,a,b,plane,sign,floor,along_z):
        corridor(m,a,b,plane,sign,floor,along_z)
        if m.active not in TITLES:
            return
        n=max(1,round((b-a)/7.4))
        for i in range(n):
            u=a+(i+.83)*(b-a)/n
            x,z=(plane,u) if along_z else (u,plane)
            y=floor+m.datum
            yaw=-90*sign if along_z else (0 if sign<0 else 180)
            counts[m.active]+=1
            door(f'{TITLES[m.active]}·外廊 {counts[m.active]:02}',x,y+.008,z,yaw,1.08,2.46,
                 'wood','left',False,1.75)
            cut(x,y+1.24,z,.27 if along_z else 1.09,2.50,1.09 if along_z else .27)

    def hall(m,x,south,north,width,pitch,branch=0):
        passage(m,x,south,north,width,pitch,branch)
        if m.active not in TITLES:
            return
        count=max(1,round((north-south)/5.4))
        step=(north-south)/count
        for j in range(count):
            for sign in (-1,1):
                z=south+(j+.5)*step
                u=x+sign*width/2
                cut(u-sign*.14,m.datum+1.52,z,.34,3.08,step-.84)
                door(TITLES[m.active]+'·穿堂侧门',u,m.datum+.04,z,sign*90,step-1.12,2.89,
                     'glass','double',False,2.56)

    with patch.object(buildings,'corridor_back',register), patch.object(buildings,'passage_detail',hall):
        m=generate.Model()
        m.palette.update(generate.grounds.COLORS)
        buildings.build(m)
    for key in TITLES:
        w,s,e,n=routes.WALLS[key]
        for mat,ps in m.groups[key]:
            if mat!='YhSoffit':
                continue
            xs,ys,zs=zip(*ps)
            dx,dz=max(xs)-min(xs),max(zs)-min(zs)
            if abs(max(dx,dz)-.98)>.0001 or abs(max(ys)-min(ys)-2.45)>.0001:
                continue
            x,y,z=(min(xs)+max(xs))/2,min(ys),(min(zs)+max(zs))/2
            # Face order of buildings.facade gives the direction towards the court.
            yaw=(0 if xs[2]>xs[0] else 180) if dx>dz else (-90 if zs[2]>zs[0] else 90)
            counts[key]+=1
            cut(x,y+1.225,z,dx+.08,2.47,dz+.08)
            door(f'{TITLES[key]}·内廊 {counts[key]:02}',x,y+.012,z,yaw,.98,2.43,
                 'wood','left',False,1.36)
        if key in ('Xingzhi','Siyuan'):
            for z,side in ((s,'南'),(n,'北')):
                door(TITLES[key]+'·'+side+'门',(w+e)/2,buildings.BASE[key]+.045,z,
                     0,8 if key=='Xingzhi' else 7,3.62,mode='slide')
    # The doors on the two faces of the north-east corner share a recess.
    # Keep the hinges on the far jambs and remove the crossing partition.
    for key in ('Xingzhi','Siyuan'):
        row=[d for d in doors if d['label'].startswith(TITLES[key]+'·外廊')]
        north=max((d for d in row if d['yaw']==180),key=lambda d:d['x'])
        east=max((d for d in row if d['yaw']==-90),key=lambda d:d['z'])
        north.update(corner=-1,mode='right',pocket=round(north['z']-east['z']+.54,5))
        east.update(corner=1,pocket=round(east['x']-north['x']+.54,5))
    return dict(doors=doors,cuts=cuts)


if __name__=='__main__':
    CACHE.mkdir(parents=True,exist_ok=True)
    for script in ('Academies/doors.py','Hongyi/doors.py','Campus/district_doors.py'):
        subprocess.run([sys.executable,str(ROOT/'Tools'/script)],check=True)
    batches=[campus()]
    for name in ('Academies','Hongyi','Districts'):
        batches.append(json.loads((CACHE/(name+'.json')).read_text(encoding='utf8')))
    for batch in batches:
        print(len(batch['doors']),len(batch['cuts']))
    out=ROOT/'Assets/Campus/Editor/DoorLayout.json'
    out.write_text(json.dumps(dict(batches=batches),ensure_ascii=False,separators=(',',':')),encoding='utf8')

