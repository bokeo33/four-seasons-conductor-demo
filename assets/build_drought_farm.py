"""Autumn backdrop: a harvest field drying up in a drought (farm, thatched house, scarecrows, golden rice).

Run:  Blender -b -P assets/build_drought_farm.py
Writes assets/bd_autumn_farm.glb with one root, bd_autumn, in world position like backdrops.glb.

Animated children (glTF extras, read by index.html animBackdrop):
  wilt  - rice rows / scarecrows: as the drought grows (dryLv) they shrink by amp, sink and lean by `lean`
  fly   - sparrows
  drift - thin dry clouds
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdrop_lib import Part, empty, export  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bd_autumn_farm.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
W = 6.8
root = empty('bd_autumn')

# ---------- sky: warm autumn afternoon
sky = Part('fa_sky')
for i, c in enumerate(['#f7dcae', '#f4cf98', '#f0c184', '#ebb372', '#e6a762']):
    sky.rect(-W, 1.0 + i * 1.15, W, 1.0 + (i + 1) * 1.15 + .02, 10.02, c, .02)
sky.rect(-W, -1.5, W, 1.05, 10.02, '#f8e2b8', .02)
sky.build(root)

# ---------- far mountains
mt = Part('fa_mountains')
def ridge(pts, y, col):
    mt.poly([(-W - .2, -.5)] + pts + [(W + .2, -.5)], y, col)
ridge([(-W - .2, 2.2), (-5.2, 3.3), (-3.9, 2.6), (-2.4, 3.6), (-.8, 2.5), (.9, 3.2), (2.6, 2.4), (4.3, 3.4), (5.9, 2.7), (W + .2, 3.0)], 9.99, '#c99868')
ridge([(-W - .2, 1.6), (-4.6, 2.3), (-2.8, 1.7), (-1.0, 2.2), (1.4, 1.6), (3.3, 2.3), (5.2, 1.7), (W + .2, 2.0)], 9.97, '#b98455')
mt.build(root)

# ---------- cracked earth (shows when the rice shrinks)
gr = Part('fa_ground')
gr.rect(-W, -2.6, W, 1.55, 9.93, '#d2aa74')
cracks = [[(-6.2, 1.2), (-5.7, .9), (-5.9, .5), (-5.3, .2)], [(-4.2, 1.35), (-3.9, 1.0), (-4.3, .6), (-3.8, .3), (-4.0, 0)],
          [(-2.3, 1.1), (-1.8, .8), (-2.1, .45), (-1.6, .1)], [(-.4, 1.3), (.1, 1.0), (-.2, .7), (.3, .35), (.1, 0)],
          [(1.6, 1.2), (2.0, .85), (1.7, .5), (2.2, .2)], [(3.4, 1.35), (3.8, 1.0), (3.5, .6), (4.0, .3)],
          [(5.2, 1.15), (5.6, .8), (5.3, .45), (5.9, .15)], [(-5.7, .9), (-4.9, .95)], [(-1.8, .8), (-1.0, .75)],
          [(2.0, .85), (2.8, .9)], [(3.8, 1.0), (4.6, .95)], [(.3, .35), (1.0, .4)]]
gr.build(root)
# cracked mud: a network of jittered tiles on the field, opening in four stages as the drought grows
# (anim 'show': visible once dryLv > th); seen as the rice shrinks away
import random
rng = random.Random(11)
cols = [-W - .3 + c * .55 for c in range(int((2 * W + .6) / .55) + 2)]
rows = [.5 + r * .2 for r in range(5)]
P = [[(x + rng.uniform(-.17, .17), z + rng.uniform(-.06, .06)) for x in cols] for z in rows]
edges = []
for r in range(len(rows)):
    for c in range(len(cols)):
        if c + 1 < len(cols): edges.append((P[r][c], P[r][c + 1]))
        if r + 1 < len(rows): edges.append((P[r][c], P[r + 1][c]))
cps = [Part(f'fa_crack{k}') for k in range(4)]
for (x0, z0), (x1, z1) in edges:
    k = rng.randrange(4)
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz) or 1
    w = .016 + .009 * (3 - k)
    nx, nz = -dz / L * w, dx / L * w
    cps[k].poly([(x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz), (x0 + nx, z0 + nz)], 9.925, '#5a3a1e', .003)
for k, cp in enumerate(cps):
    cp.build(root, anim='show', th=.12 + .2 * k)

# ---------- thatched house + barn + persimmon tree + utility poles
hs = Part('fa_village')
hx = -4.6
hs.rect(hx, 1.2, hx + 1.5, 2.05, 9.91, '#ecd8ad')
hs.poly([(hx - .25, 1.95), (hx + 1.75, 1.95), (hx + 1.55, 2.35), (hx + 1.2, 2.55), (hx + .3, 2.55), (hx - .05, 2.35)], 9.905, '#c99a4e')
hs.poly([(hx - .25, 1.95), (hx + 1.75, 1.95), (hx + 1.7, 2.02), (hx - .2, 2.02)], 9.9, '#a87b38', .005)
hs.rect(hx + .6, 1.2, hx + .9, 1.7, 9.905, '#8a5a32', .005)
hs.rect(hx + .15, 1.5, hx + .45, 1.75, 9.905, '#f6e9c8', .005)
hs.rect(hx + 1.05, 1.5, hx + 1.35, 1.75, 9.905, '#f6e9c8', .005)
bx = 3.9
hs.rect(bx, 1.2, bx + 1.4, 2.2, 9.91, '#a8452f')
hs.poly([(bx - .15, 2.15), (bx + 1.55, 2.15), (bx + .7, 2.75)], 9.905, '#7c3022')
hs.rect(bx + .45, 1.2, bx + .95, 1.85, 9.905, '#f3e2c4', .005)
hs.poly([(bx + .45, 1.2), (bx + .52, 1.2), (bx + .95, 1.78), (bx + .95, 1.85), (bx + .88, 1.85), (bx + .45, 1.27)], 9.903, '#a8452f', .005)
tx = -1.9  # persimmon tree
hs.rect(tx - .07, 1.2, tx + .07, 2.4, 9.915, '#6b4428')
hs.circle(tx, 2.75, .62, 9.912, '#8f7a3a', 18, .03, 1.25)
for i, (dx, dz) in enumerate([(-.45, .1), (-.2, .35), (.15, .2), (.4, .4), (.5, .0), (-.1, -.1), (.25, -.2), (-.4, -.25), (0, .55)]):
    hs.circle(tx + dx, 2.75 + dz, .07, 9.905, '#ef7a22', 10, .01)
for px in (-6.2, 1.2, 6.3):  # utility poles + sagging wires
    hs.rect(px - .04, 1.1, px + .04, 3.6, 9.915, '#5b4632')
    hs.rect(px - .3, 3.4, px + .3, 3.46, 9.915, '#5b4632')
for (a, b) in [(-6.2, 1.2), (1.2, 6.3)]:
    n = 12
    for j in range(n):
        x0, x1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
        z0 = 3.42 - .35 * math.sin(math.pi * j / n)
        z1 = 3.42 - .35 * math.sin(math.pi * (j + 1) / n)
        hs.poly([(x0, z0), (x1, z1), (x1, z1 + .015), (x0, z0 + .015)], 9.914, '#3d3127', .003)
hs.build(root)

# ---------- golden rice rows (wilt): origin at the row's foot so shrinking pulls the heads down
def rice_row(name, y, top, col_stalk, col_head, seed, n=46):
    p = Part(name, (0, y, -.2))
    p.rect(-W - .3, -1.0, W + .3, top - .28, y, col_stalk)  # the dense lower body of the row
    for i in range(n):
        x = -W - .2 + (2 * W + .4) * (i + .5) / n + .05 * math.sin(i * 7.3 + seed)
        h = top + .08 * math.sin(i * 3.1 + seed)
        lean = .12 * math.sin(i * 1.7 + seed)
        p.poly([(x - .025, top - .3), (x + .025, top - .3), (x + .025 + lean, h), (x - .025 + lean, h)], y - .002, col_stalk, .005)
        p.circle(x + lean + .05, h - .02, .085, y - .004, col_head, 8, .006, .55)
    return p.build(root, anim='wilt', amp=.55, lean=0)

rice_row('fa_rice0', 9.89, 1.55, '#c7a447', '#e8c35a', 0.0)
rice_row('fa_rice1', 9.85, 1.05, '#d2ad4c', '#f0cd62', 1.3)
rice_row('fa_rice2', 9.81, .55, '#dbb552', '#f6d66d', 2.6)

# ---------- scarecrows (wilt with lean)
def scarecrow(name, x, base, y, lean):
    s = Part(name, (x, y, base))
    s.rect(x - .04, base, x + .04, base + 1.5, y, '#7a5532')
    s.rect(x - .55, base + 1.05, x + .55, base + 1.12, y - .003, '#7a5532')
    s.poly([(x - .32, base + .55), (x + .32, base + .55), (x + .38, base + 1.15), (x - .38, base + 1.15)], y - .006, '#4f7ab3')
    s.rect(x - .32, base + .75, x + .32, base + .82, y - .008, '#c94a3a', .003)
    s.circle(x, base + 1.35, .2, y - .006, '#e8d7a8', 14)
    s.poly([(x - .42, base + 1.43), (x + .42, base + 1.43), (x + .2, base + 1.55), (x - .2, base + 1.55)], y - .01, '#d8b25a', .006)
    s.poly([(x - .2, base + 1.55), (x + .2, base + 1.55), (x + .12, base + 1.75), (x - .12, base + 1.75)], y - .01, '#d8b25a', .006)
    s.circle(x - .07, base + 1.38, .025, y - .012, '#2b2b2b', 6, .003)
    s.circle(x + .07, base + 1.38, .025, y - .012, '#2b2b2b', 6, .003)
    s.poly([(x - .08, base + 1.27), (x + .08, base + 1.27), (x, base + 1.24)], y - .012, '#a23a2c', .003)
    for sx in (-1, 1):  # straw sticking out of the sleeves
        for k in range(3):
            s.poly([(x + sx * .55, base + 1.07), (x + sx * (.7 + .04 * k), base + .98 + .06 * k), (x + sx * .55, base + 1.1)], y - .004, '#e2bf62', .003)
    ob = s.build(root, anim='wilt', amp=.0, lean=lean, speed=.8)
    return ob

scarecrow('fa_scare0', -3.0, .45, 9.835, .35)
scarecrow('fa_scare1', 2.55, .25, 9.795, -.3)

# ---------- sparrows and thin clouds
for i, (x, z, sp) in enumerate([(-2.0, 3.9, .5), (1.0, 4.3, .65), (3.6, 3.7, .55)]):
    b = Part(f'fa_bird{i}', (x, 9.8, z))
    b.circle(x, z, .09, 9.8, '#7a5a3c', 10, .01, 1.4)
    b.poly([(x - .02, z + .03), (x - .2, z + .16), (x - .1, z + .02)], 9.798, '#5e442c', .005)
    b.poly([(x + .02, z + .03), (x + .2, z + .16), (x + .1, z + .02)], 9.798, '#5e442c', .005)
    b.build(root, anim='fly', speed=sp, amp=.08)
for i, (x, z, s) in enumerate([(-4.0, 5.5, 1.0), (1.5, 5.9, .8), (5.0, 5.2, .9)]):
    c = Part(f'fa_cloud{i}', (x, 9.8, z))
    c.circle(x, z, .35 * s, 9.8, '#fbeedb', 16, .02, 2.6)
    c.circle(x + .45 * s, z + .1, .25 * s, 9.8, '#fbeedb', 14, .02, 2.2)
    c.build(root, anim='drift', speed=.08 + .03 * i)

# lift the field and everything on it above the orchestra's heads (sky and clouds stay)
for ob in root.children:
    if not (ob.name.startswith('fa_sky') or ob.name.startswith('fa_cloud')):
        ob.location.z += 1.0

export(OUT)
