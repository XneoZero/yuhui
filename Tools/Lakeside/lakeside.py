"""双苑与育心湖，局部坐标 X 东 Y 北 Z 上。"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Academies'),str(HERE.parent/'Xingjian')]
from structure import Space
from model import PALETTE as BASE
import residences, entrance, court, waterside, plants

PARTS={'蕙兰雅苑':'Huilan','劲松雅苑':'Jinsong','共用玻璃厅':'Entrance','育心湖':'YuxinLake'}
PALETTE=BASE|residences.COLORS|entrance.COLORS|court.COLORS|waterside.COLORS|plants.COLORS


def assemble():
    groups={}
    m=Space(groups)
    for sign,name in ((-1,'蕙兰雅苑'),(1,'劲松雅苑')):
        residences.build(m,sign,name)
    entrance.build(m)
    waterside.build(m)
    for label,faces in groups.items():
        assert label.split(' / ')[0] in PARTS
        assert faces, label
        for mat,ps in faces:
            assert mat in PALETTE,(label,mat)
            assert len(set(ps))>=3,(label,ps)
    return groups

if __name__=='__main__':
    model=assemble()
    for name in PARTS:
        parts=[fs for k,fs in model.items() if k.startswith(name)]
        print(name,len(parts),sum(len(ps)-2 for fs in parts for _,ps in fs))
