"""育辉校园牌匾。使用预先三角化的楷体字形，无需安装字体或几何库。"""
import json
from pathlib import Path


_GLYPHS = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))


def label(m, text, mat, x, y, z, width, height, west=False, *,
          east=False, north=False, vertical=False):
    """默认朝南。西墙沿用竖排，其他朝向可选从上到下的书院竖匾。"""
    if sum((west, east, north)) > 1:
        raise ValueError('只能指定一个朝向')
    if not text or min(width, height) <= 0:
        raise ValueError('牌匾文字和尺寸不能为空')
    points, triangles = [], []
    for index, character in enumerate(text):
        vertices, faces = _GLYPHS[character]
        offset = len(points)
        for u, v in vertices:
            # 数据单位为千分之一全角，字距略宽于字身。
            points.append((u, v - index * 1080) if west or vertical else (u + index * 1080, v))
        triangles.extend((offset + a, offset + b, offset + c) for a, b, c in faces)
    us, vs = zip(*points)
    left, right, bottom, top = min(us), max(us), min(vs), max(vs)

    def project(u, v):
        dx = width * ((u - left) / (right - left) - .5)
        dy = height * ((v - bottom) / (top - bottom) - .5)
        if east:
            return (x, y + dy, z + dx)
        if north:
            return (x - dx, y + dy, z)
        return (x, y + dy, z - dx) if west else (x + dx, y + dy, z)

    vertices = [project(*p) for p in points]
    for a, b, c in triangles:
        m.face(mat, [vertices[a], vertices[b], vertices[c]])
