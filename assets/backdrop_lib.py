"""Shared helpers for the flat, layered stage backdrops (run inside Blender).
Part = flat extruded polygons merged into one object; empty = a group node. Custom properties become glTF extras
(anim, speed, amp, phase, lean...) that index.html animBackdrop reads."""
import math

import bmesh
import bpy


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


MATS = {}


def mat(h, rough=.85):
    if h in MATS:
        return MATS[h]
    m = bpy.data.materials.new('fl' + h.lstrip('#'))
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*lin(h), 1)
    b.inputs['Roughness'].default_value = rough
    MATS[h] = m
    return m


class Part:
    """Flat extruded polygons collected into one object (one material slot per colour)."""

    def __init__(self, name, origin=(0, 0, 0)):
        self.name, self.o, self.bm, self.slots = name, origin, bmesh.new(), []

    def slot(self, col):
        if col not in self.slots:
            self.slots.append(col)
        return self.slots.index(col)

    def poly(self, pts, y, col, d=.03):
        """pts: [(x, z)] world coords, front face at Blender y, extruded d towards the back."""
        ox, oy, oz = self.o
        vs = [self.bm.verts.new((x - ox, y - oy, z - oz)) for x, z in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.slot(col)
        r = bmesh.ops.extrude_face_region(self.bm, geom=[f])
        for v in r['geom']:
            if isinstance(v, bmesh.types.BMVert):
                v.co.y += d
        return self

    def rect(self, x0, z0, x1, z1, y, col, d=.03):
        return self.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, col, d)

    def circle(self, cx, cz, r, y, col, n=18, d=.03, sx=1.0):
        return self.poly([(cx + sx * r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y, col, d)

    def ring(self, cx, cz, r0, r1, y, col, n=20, d=.05):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            self.poly([(cx + r1 * math.cos(a), cz + r1 * math.sin(a)), (cx + r1 * math.cos(b), cz + r1 * math.sin(b)),
                       (cx + r0 * math.cos(b), cz + r0 * math.sin(b)), (cx + r0 * math.cos(a), cz + r0 * math.sin(a))],
                      y, col[i % len(col)] if isinstance(col, list) else col, d)
        return self

    def build(self, parent=None, **props):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for c in self.slots:
            me.materials.append(mat(c))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = self.o
        if parent:
            ob.parent = parent
            ob.location = (self.o[0] - parent.location.x, self.o[1] - parent.location.y, self.o[2] - parent.location.z)
        for k, v in props.items():
            ob[k] = v
        return ob


def empty(name, loc=(0, 0, 0), parent=None, **props):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    for k, v in props.items():
        e[k] = v
    return e




def export(path):
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('BD_TRIS', tris, 'OBJECTS', len(bpy.data.objects))
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_extras=True, export_draco_mesh_compression_enable=True,
                              export_apply=True, export_yup=True)
    import os
    print('BD_OK', path, os.path.getsize(path))
