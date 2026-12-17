"""Summer backdrop: a drowned city under a storm (sea-level rise).

Run:  Blender -b -P assets/build_flood_city.py
Writes assets/bd_summer_flood.glb with one root, bd_summer, in world position like backdrops.glb
(Blender y 9.66..10.05 = three.js z -10.05..-9.66, Blender z = three.js up).

Animated children carry glTF extras (custom properties) read by index.html animBackdrop:
  flood  - the water group; the game lifts it with the flood level (amp = full rise in metres)
  flow   - wave bands sliding sideways (inside the water group, so they rise with it)
  bob    - floating things (inside the water group)
  drift  - storm clouds
  sway   - leaning lamp posts / signs rocking a little
"""
import math
import os

import bmesh
import bpy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bd_summer_flood.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)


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


W = 6.8
root = empty('bd_summer')

# ---------- sky: soft morning (peach at the horizon to pale blue) in bands (the game darkens it to night when playing badly)
sky = Part('fl_sky')
bands = ['#ffdcc2', '#fbe3d2', '#ece6df', '#d7e5ee', '#c2ddef']
for i, c in enumerate(bands):
    sky.rect(-W, 1.2 + i * 1.1, W, 1.2 + (i + 1) * 1.1 + .02, 10.02, c, .02)
sky.rect(-W, -1.5, W, 1.25, 10.02, '#ffd4b3', .02)
# sun by day, moon and stars by night (anim 'show': visible once floodLv > th; inv flips it)
sun = Part('fl_sun', (4.6, 9.99, 5.3))
sun.circle(4.6, 5.3, .55, 10.0, '#ffd89a', 24)
sun.circle(4.6, 5.3, .42, 9.995, '#fff1cf', 24)
sun.build(root, anim='show', th=.45, inv=1)
moon = Part('fl_moon', (4.6, 9.99, 5.3))
moon.circle(4.6, 5.3, .42, 10.0, '#f4f1dc', 24)
moon.circle(4.78, 5.42, .36, 9.995, '#6f8fb0', 24)
moon.build(root, anim='show', th=.45)
import random
_r = random.Random(4)
st = Part('fl_stars')
for _ in range(46):
    sx, sz = _r.uniform(-W, W), _r.uniform(3.2, 6.6)
    st.circle(sx, sz, _r.uniform(.025, .05), 10.005, '#fffbe6', 6)
st.build(root, anim='show', th=.55)
sky.build(root)

# ---------- far skyline (pale silhouettes)
far = Part('fl_far')
x = -W
far_h = [2.6, 3.4, 2.2, 3.9, 2.9, 4.4, 2.5, 3.1, 3.7, 2.4, 3.3, 4.0, 2.7, 3.5, 2.3]
i = 0
while x < W:
    w = .62 + .25 * ((i * 7) % 3)
    h = far_h[i % len(far_h)]
    far.rect(x, -1, min(W, x + w), h, 9.98, '#dcc8c2')
    if i % 4 == 1:
        far.rect(x + w * .45, h, x + w * .55, h + .45, 9.98, '#dcc8c2')  # antenna
    x += w + .05
    i += 1
far.build(root)

# ---------- near buildings with windows
near = Part('fl_near')
B = [(-6.6, 1.25, 3.3, '#e6cfa8'), (-5.2, 1.0, 4.4, '#d9a585'), (-4.0, 1.35, 2.9, '#c7b6a2'),
     (-2.45, 1.1, 3.8, '#b5c2b0'), (-1.15, .9, 2.6, '#e6cfa8'), (.0, 1.3, 4.9, '#d9a585'),
     (1.55, 1.0, 3.2, '#c7b6a2'), (2.75, 1.25, 4.2, '#e6cfa8'), (4.2, .95, 2.8, '#b5c2b0'),
     (5.3, 1.4, 3.9, '#d9a585')]
for k, (bx, bw, bh, c) in enumerate(B):
    near.rect(bx, -1, bx + bw, bh, 9.92, c)
    near.rect(bx - .05, bh, bx + bw + .05, bh + .08, 9.915, '#7a6656')  # roof lip
    cols = max(2, int(bw / .3))
    rows = int((bh - .4) / .42)
    for r in range(rows):
        for cI in range(cols):
            lit = (k * 13 + r * 7 + cI * 5) % 6 == 0
            wx = bx + (cI + .5) * bw / cols
            wz = .35 + r * .42
            near.rect(wx - .075, wz, wx + .075, wz + .2, 9.913, '#f3d27c' if lit else '#8fb3cc', .01)
near.rect(.62, 4.9, .68, 5.6, 9.92, '#7a6656')  # mast on the tallest tower
near.circle(.65, 5.62, .05, 9.915, '#ff5b4d', 8)
near.build(root)

# ---------- the street: asphalt, lane marks, sidewalk (dry while playing well; the sea floods over it)
rd = Part('fl_road')
rd.rect(-W - .3, -1.6, W + .3, 1.3, 9.905, '#5b6068')
rd.rect(-W - .3, 1.3, W + .3, 1.48, 9.903, '#b9b3a8', .01)
rd.rect(-W - .3, 1.24, W + .3, 1.3, 9.902, '#8d877c', .005)
for j in range(14):
    lx = -W + j * 1.0
    rd.rect(lx, .55, lx + .5, .62, 9.9, '#f2f0e6', .005)
rd.build(root)
# cars driving along the street; they leave once the water comes (show inv)
for i, (cx, cz, col, sp) in enumerate([(-3.0, .72, '#e05a47', .55), (2.4, .15, '#3f7fd0', -.45), (5.2, .72, '#f2c94c', .5)]):
    grp = empty(f'fl_carg{i}', (0, 9.895, 0), root, anim='show', th=.12 + .08 * i, inv=1)
    c = Part(f'fl_car{i}', (cx, 9.895, cz))
    c.rect(cx - .45, cz + .08, cx + .45, cz + .32, 9.895, col, .02)
    c.poly([(cx - .25, cz + .32), (cx + .22, cz + .32), (cx + .12, cz + .5), (cx - .16, cz + .5)], 9.895, col, .02)
    c.poly([(cx - .2, cz + .33), (cx + .17, cz + .33), (cx + .09, cz + .46), (cx - .13, cz + .46)], 9.893, '#cfe7f5', .005)
    for wx in (-.27, .27):
        c.circle(cx + wx, cz + .08, .09, 9.892, '#22262c', 10, .005)
    c.build(grp, anim='drift', speed=sp)

# ---------- leaning street things standing in the water (behind the water surface)
def lamp(name, x, lean, h=2.2):
    p = Part(name, (x, 9.89, -.6))
    p.rect(x - .04, -.6, x + .04, h, 9.89, '#2a2f38')
    p.rect(x - .04, h - .06, x + .35, h + .02, 9.89, '#2a2f38')
    p.poly([(x + .2, h - .06), (x + .42, h - .06), (x + .37, h - .2), (x + .25, h - .2)], 9.888, '#f6e3a0')
    ob = p.build(root, anim='sway', speed=.7, amp=.03)
    ob.rotation_euler.y = lean
    return ob


lamp('fl_lamp0', -3.55, -.22)
lamp('fl_lamp1', 3.85, .18, 2.0)

sg = Part('fl_sign', (-.55, 9.89, -.6))
sg.rect(-.59, -.6, -.51, 1.7, 9.89, '#2a2f38')
sg.rect(-.95, 1.35, -.15, 1.85, 9.888, '#2f8f5b')
sg.rect(-.88, 1.42, -.22, 1.78, 9.886, '#e9f3ec', .005)
sg.rect(-.8, 1.55, -.3, 1.65, 9.884, '#2f8f5b', .005)
ob = sg.build(root, anim='sway', speed=.9, amp=.04)
ob.rotation_euler.y = .3

# ---------- clouds (drift): white by day
for i, (cx, cz, s) in enumerate([(-5.2, 5.6, 1.0), (-1.4, 6.05, .8), (2.4, 5.5, 1.15), (5.8, 6.1, .85), (-3.4, 4.95, .7)]):
    c = Part(f'fl_cloud{i}', (cx, 9.8, cz))
    tone = '#fff8f1' if i % 2 else '#fbebe2'
    for dx, dz, r in [(-.55, 0, .38), (0, .16, .5), (.55, .02, .4), (.95, -.08, .28), (-.95, -.08, .26)]:
        c.circle(cx + dx * s, cz + dz * s, r * s, 9.8, tone, 16, .02, 1.25)
    c.rect(cx - 1.05 * s, cz - .3 * s, cx + 1.05 * s, cz, 9.8, tone, .02)
    c.build(root, anim='drift', speed=.12 + .05 * (i % 3))

# ---------- the water: one group the game lifts with the flood level
WZ = 1.05  # the water's own waterline; the group starts sunk below the street and rises with the flood
water = empty('fl_water', (0, 9.85, 0), root, anim='flood', amp=3.4)

def wave_poly(top, amp, ph, n=40, x0=-W - 1.0, x1=W + 1.0, bottom=-6.0):
    pts = [(x0, bottom), (x1, bottom)]
    for j in range(n, -1, -1):
        xx = x0 + (x1 - x0) * j / n
        pts.append((xx, top + amp * math.sin(xx * 2.3 + ph)))
    return pts

body = Part('fl_water_body', (0, 9.86, 0))
body.poly(wave_poly(WZ, .05, 0), 9.86, '#2e6a96', .02)
# reflections of the lit windows
for xx in [-4.7, -2.0, .6, 3.1, 5.6]:
    body.rect(xx - .05, WZ - .7, xx + .05, WZ - .15, 9.855, '#5f8fb3', .005)
body.build(water)

for i, (top, col, sp) in enumerate([(WZ - .22, '#4b90c0', .25), (WZ - .5, '#37779f', -.2), (WZ - .85, '#285f86', .3)]):
    wv = Part(f'fl_wave{i}', (0, 9.84 - i * .02, 0))
    wv.poly(wave_poly(top, .07, i * 1.7, 48, -W - 2.6, W + 2.6), 9.84 - i * .02, col, .015)
    # foam caps
    for j in range(9):
        fx = -W - 1.5 + j * 1.75 + i * .5
        wv.circle(fx, top + .05 * math.sin(fx * 2.3 + i * 1.7) + .01, .07, 9.835 - i * .02, '#d9ecf6', 10, .005, 2.2)
    wv.build(water, anim='flow', speed=sp, amp=2.0, phase=i * .3)

# floating things
tube = Part('fl_tube', (-4.55, 9.82, WZ - .05))
tube.ring(-4.55, WZ - .05, .12, .26, 9.82, ['#e8473f', '#f4f4f4'], 16)
tube.build(water, anim='bob', speed=1.1, amp=.05)

crate = Part('fl_crate', (1.2, 9.82, WZ - .02))
crate.rect(1.0, WZ - .2, 1.42, WZ + .14, 9.82, '#a8743f')
crate.rect(1.0, WZ - .05, 1.42, WZ, 9.818, '#7d5530', .005)
crate.poly([(1.0, WZ - .2), (1.07, WZ - .2), (1.42, WZ + .07), (1.42, WZ + .14), (1.35, WZ + .14), (1.0, WZ - .13)], 9.817, '#7d5530', .005)
ob = crate.build(water, anim='bob', speed=.8, amp=.05)
ob.rotation_euler.y = .12

ball = Part('fl_ball', (3.3, 9.82, WZ - .03))
ball.circle(3.3, WZ - .03, .16, 9.82, '#f0c43a', 16)
ball.poly([(3.3, WZ - .03), (3.46, WZ - .03), (3.3, WZ + .13)], 9.818, '#e3593b', .005)
ball.build(water, anim='bob', speed=1.4, amp=.04)

duck = Part('fl_duck', (-1.9, 9.82, WZ))
duck.circle(-1.9, WZ, .17, 9.82, '#f2c94c', 14, .03, 1.4)
duck.circle(-1.72, WZ + .19, .1, 9.82, '#f2c94c', 12)
duck.poly([(-1.63, WZ + .2), (-1.5, WZ + .17), (-1.63, WZ + .15)], 9.818, '#ee8a2e', .005)
duck.circle(-1.7, WZ + .22, .018, 9.817, '#1d1d1d', 6, .005)
duck.build(water, anim='bob', speed=1.0, amp=.05)

for i, (lx, lc) in enumerate([(-5.9, '#7fa24a'), (5.0, '#c9a04a'), (-.2, '#6f9440')]):
    lf = Part(f'fl_leaf{i}', (lx, 9.81, WZ - .1 - .25 * i))
    lf.circle(lx, WZ - .1 - .25 * i, .09, 9.81, lc, 10, .01, 1.8)
    lf.build(water, anim='bob', speed=1.3 + .2 * i, amp=.04)

# lift the city and street above the orchestra's heads (sky, sun/moon/stars and clouds stay)
for ob in root.children:
    if not any(ob.name.startswith(k) for k in ('fl_sky', 'fl_cloud', 'fl_sun', 'fl_moon', 'fl_stars')):
        ob.location.z += .8
water.location.z -= 2.0  # children follow: the sea waits below the street

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print('FLOOD_TRIS', tris, 'OBJECTS', len(bpy.data.objects))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_draco_mesh_compression_enable=True,
                          export_apply=True, export_yup=True)
print('FLOOD_OK', OUT, os.path.getsize(OUT))
