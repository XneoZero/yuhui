"""Generate the campus in Unity metres. Run from any directory with Python 3.10+."""
from math import cos, sin, pi, radians, isfinite
from pathlib import Path
import json
import buildings
import sports
import grounds
import terrain
import pavilions
import hall
import gym
import theatre
import routes
import lake_gallery

ROOT = Path(__file__).resolve().parents[2]


class Model:
    def __init__(self):
        self.datum = 0
        self.groups = {}
        self.palette = {}
        self.colliders = {}

    def group(self, name):
        self.active = name
        self.faces = self.groups.setdefault(name, [])
        self.solids = self.colliders.setdefault(name, [])

    def color(self, key, value):
        assert self.palette.setdefault(key, value) == value, key
        return key

    def face(self, mat, vertices):
        assert mat in self.palette and len(vertices) >= 3, mat
        if self.datum:
            vertices = [(x,y+self.datum,z) for x,y,z in vertices]
        self.faces.append((mat, vertices))

    def collider(self, x, y, z, width, height, depth, yaw=0):
        self.solids.append(dict(center=dict(x=x, y=y+self.datum, z=z),
                                size=dict(x=width, y=height, z=depth), yaw=yaw))

    def box(self, mat, x, y, z, width, height, depth, yaw=0, solid=False):
        assert min(width, height, depth) > 0, (self.active, width, height, depth)
        c, s = cos(radians(yaw)), sin(radians(yaw))
        r, h, t = width / 2, height / 2, depth / 2
        base = [(x + a*c + b*s, y-h, z - a*s + b*c)
                for a, b in ((-r, -t), (-r, t), (r, t), (r, -t))]
        self.prism(mat, base, [(u, y+h, v) for u, _, v in base])
        if solid:
            self.collider(x, y, z, width, height, depth, yaw)

    def prism(self, mat, base, top):
        self.face(mat, base[::-1])
        self.face(mat, top)
        for i in range(len(base)):
            self.face(mat, [base[i-1], base[i], top[i], top[i-1]])

    def cylinder(self, mat, x, y, z, radius, height, sides=12):
        xy = [(x+radius*cos(2*pi*i/sides), z-radius*sin(2*pi*i/sides))
              for i in range(sides)]
        self.prism(mat, [(u, y-height/2, v) for u, v in xy],
                   [(u, y+height/2, v) for u, v in xy])

    def export(self, dest):
        # Plain OBJ with one object per landmark. Unity's editor script also
        # reads the adjacent palette, local origins and simplified collision boxes.
        dest.mkdir(exist_ok=True, parents=True)
        info = {'palette':[dict(key=k, hex=v) for k, v in self.palette.items()], 'parts':[]}
        with (dest/'Yuhui.mtl').open('w', encoding='ascii') as file:
            for key, color in self.palette.items():
                rgb = ' '.join(f'{int(color[i:i+2], 16)/255:.5f}' for i in (1, 3, 5))
                file.write(f'newmtl {key}\nKd {rgb}\n\n')
        with (dest/'Yuhui.obj').open('w', encoding='ascii') as file:
            file.write('mtllib Yuhui.mtl\n')
            offset = 1
            for key, faces in self.groups.items():
                vertices, surfaces = {}, {}
                for mat, points in faces:
                    ids = [vertices.setdefault(tuple(p), offset + len(vertices)) for p in points]
                    assert len(set(ids)) == len(ids), (key, mat, points)
                    surfaces.setdefault(mat, []).append(ids)
                file.write(f'o {key}\n')
                for x, y, z in vertices:
                    assert all(map(isfinite, (x,y,z)))
                    file.write(f'v {x:.5f} {y:.5f} {z:.5f}\n')
                for mat, items in surfaces.items():
                    file.write(f'usemtl {mat}\n')
                    for ids in items:
                        file.write('f ' + ' '.join(map(str, ids)) + '\n')
                offset += len(vertices)
                x, _, z = zip(*vertices)
                origin = dict(x=(min(x)+max(x))/2, y=0, z=(min(z)+max(z))/2)
                info['parts'].append(dict(key=key, origin=origin, boxes=self.colliders[key]))
                print(f'{key:18} {len(vertices):7} points, {len(faces):6} faces, {len(self.colliders[key]):4} colliders')
        (dest/'Yuhui.json').write_text(json.dumps(info, indent=1), encoding='utf-8')


def assemble():
    model = Model()
    for key, color in grounds.COLORS.items():
        model.color(key, color)
    buildings.build(model)
    sports.build(model)
    grounds.build(model)
    terrain.create(model)
    pavilions.build(model, terrain.RED, terrain.GREY)
    hall.build(model)
    gym.build(model)
    theatre.build(model)
    routes.build(model)
    lake_gallery.build(model)
    return model


if __name__ == '__main__':
    assemble().export(ROOT/'SourceArt'/'Export')
