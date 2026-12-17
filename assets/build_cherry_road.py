"""Spring backdrop: a cherry-blossom road. Blossom clusters fall away (bare branches stay) when spring is lost.

Run:  Blender -b -P assets/build_cherry_road.py
Writes assets/bd_spring_cherry.glb with one root, bd_spring, in world position like backdrops.glb.

Animated children (glTF extras, read by index.html):
  bloom (+idx) - blossom clusters: index.html shows round(health * count) of them in idx order, so they drop one by one
  fly          - butterflies / birds
  drift        - clouds
  sway         - the bench lamp's banner
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdrop_lib import Part, empty, export  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bd_spring_cherry.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(4)
W = 6.8
root = empty('bd_spring')

# ---------- sky and hills
sky = Part('ch_sky')
for i, c in enumerate(['#e9f4fb', '#dcedf8', '#cfe6f6', '#c1def3', '#b3d6f0']):
    sky.rect(-W, 1.0 + i * 1.15, W, 1.0 + (i + 1) * 1.15 + .02, 10.02, c, .02)
sky.rect(-W, -1.5, W, 1.05, 10.02, '#f1f8fc', .02)
sky.build(root)

hl = Part('ch_hills')
hl.poly([(-W - .2, -.5), (-W - .2, 2.0), (-4.6, 2.7), (-2.6, 2.2), (-.6, 2.9), (1.6, 2.3), (3.8, 2.8), (W + .2, 2.1), (W + .2, -.5)], 9.99, '#b9d99a')
hl.poly([(-W - .2, -.5), (-W - .2, 1.5), (-3.6, 1.9), (-1.2, 1.55), (1.0, 1.85), (3.4, 1.5), (W + .2, 1.75), (W + .2, -.5)], 9.97, '#9fcb7c')
hl.build(root)

# ---------- road to the vanishing point, grass, stone walls, bench, lamp
gd = Part('ch_ground')
gd.rect(-W, -1.0, W, 1.45, 9.94, '#8cc26c')
gd.poly([(-1.6, -1.0), (1.6, -1.0), (.18, 1.45), (-.18, 1.45)], 9.935, '#e8d8bd')
gd.poly([(-1.6, -1.0), (-1.45, -1.0), (-.14, 1.45), (-.18, 1.45)], 9.932, '#cdbb9c', .005)
gd.poly([(1.45, -1.0), (1.6, -1.0), (.18, 1.45), (.14, 1.45)], 9.932, '#cdbb9c', .005)
for side in (-1, 1):  # low stone walls along the road
    for k in range(9):
        t0, t1 = k / 9, (k + .85) / 9
        xa, xb = side * (1.75 - 1.5 * t0), side * (1.75 - 1.5 * t1)
        za, zb = -.2 + 1.6 * t0, -.2 + 1.6 * t1
        hgt = .22 * (1 - .8 * t0)
        gd.poly([(xa, za), (xb, zb), (xb, zb + hgt * .9), (xa, za + hgt)], 9.93, '#b7b2a8' if k % 2 else '#a9a49a', .005)
bx = 2.6  # bench
gd.rect(bx, .55, bx + .9, .62, 9.925, '#8a5a36')
gd.rect(bx, .7, bx + .9, .76, 9.925, '#8a5a36')
for lx in (bx + .08, bx + .8):
    gd.rect(lx, .3, lx + .05, .58, 9.925, '#5b3c24')
gd.rect(-2.9, .2, -2.84, 2.2, 9.925, '#3f4a52')  # lamp post
gd.circle(-2.87, 2.25, .12, 9.922, '#fff4c8', 12)
gd.build(root)

# ---------- cherry trees: trunks and branches stay; blossoms are separate bloom clusters
TREES = [(-5.3, -.2, 1.6), (-3.3, .3, 1.3), (3.3, .3, 1.3), (5.3, -.2, 1.6), (0.0, .95, .85)]
bark = Part('ch_trees')
clusters = []
def branch(p, x0, z0, x1, z1, w0, w1, y):
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz) or 1
    nx, nz = -dz / L, dx / L
    p.poly([(x0 - nx * w0, z0 - nz * w0), (x1 - nx * w1, z1 - nz * w1), (x1 + nx * w1, z1 + nz * w1), (x0 + nx * w0, z0 + nz * w0)], y, '#6e4636', .02)

for ti, (tx, tz, s) in enumerate(TREES):
    y = 9.9 if ti < 4 else 9.92
    top = tz + 2.1 * s
    branch(bark, tx, tz, tx + .05 * s, top, .16 * s, .1 * s, y)
    tips = []
    for bi, (ang, ln) in enumerate([(-55, 1.25), (-25, 1.1), (5, 1.0), (35, 1.15), (62, 1.2), (-80, .85), (85, .8)]):
        a = math.radians(ang)
        bz0 = tz + (1.2 + .12 * bi % 3) * s
        x1, z1 = tx + math.sin(a) * ln * s, bz0 + math.cos(a) * ln * s * .75
        branch(bark, tx + .03 * s, bz0, x1, z1, .07 * s, .025 * s, y - .002)
        tips.append((x1, z1))
        mx, mz = (tx + x1) / 2 + .15 * s * math.sin(a + 1), (bz0 + z1) / 2 + .2 * s
        branch(bark, (tx + x1) / 2, (bz0 + z1) / 2, mx, mz + .2 * s, .03 * s, .012 * s, y - .002)
        tips.append((mx, mz + .25 * s))
    # 9 clusters per tree, centred on the branch tips
    for ci, (cx, cz) in enumerate(random.sample(tips, min(9, len(tips))) + [(tx, top + .1 * s)]):
        clusters.append((ti, cx, cz, s, y - .02))
bark.build(root)

PINKS = ['#f9c6d4', '#f4adc3', '#fbdbe5', '#f29bb6', '#fde6ee']
order = list(range(len(clusters)))
random.shuffle(order)  # idx order mixes the trees, so no single tree goes bare first
for idx, ci in enumerate(order):
    ti, cx, cz, s, y = clusters[ci]
    p = Part(f'ch_bloom{ci}', (cx, y, cz))
    r = .4 * s
    for k in range(7):
        a = k / 7 * 2 * math.pi + random.random() * .4
        d = r * (.25 + .45 * random.random())
        p.circle(cx + math.cos(a) * d, cz + math.sin(a) * d * .8, r * (.45 + .25 * random.random()), y - .002 * k,
                 PINKS[(k + ci) % len(PINKS)], 9, .01)
    p.circle(cx, cz, r * .55, y - .016, PINKS[ci % len(PINKS)], 9, .01)
    p.build(root, anim='bloom', idx=idx)

# ---------- butterflies, birds, clouds
for i, (x, z, sp, col) in enumerate([(-1.5, 1.6, .35, '#ffd86b'), (1.2, 2.1, .45, '#ffffff'), (-.4, 3.6, .6, '#7b8fa6'), (2.4, 4.2, .5, '#7b8fa6')]):
    b = Part(f'ch_fly{i}', (x, 9.8, z))
    if i < 2:
        b.circle(x - .07, z, .08, 9.8, col, 8, .005)
        b.circle(x + .07, z, .08, 9.8, col, 8, .005)
        b.rect(x - .01, z - .07, x + .01, z + .07, 9.798, '#3b3b3b', .003)
    else:
        b.poly([(x - .2, z + .1), (x, z), (x + .2, z + .1), (x, z + .03)], 9.8, col, .005)
    b.build(root, anim='fly', speed=sp, amp=.12)
for i, (x, z, s) in enumerate([(-4.2, 5.6, 1.0), (.8, 6.0, .8), (4.6, 5.3, .9)]):
    c = Part(f'ch_cloud{i}', (x, 9.8, z))
    c.circle(x, z, .35 * s, 9.8, '#ffffff', 16, .02, 2.6)
    c.circle(x + .45 * s, z + .1, .25 * s, 9.8, '#ffffff', 14, .02, 2.2)
    c.build(root, anim='drift', speed=.08 + .03 * i)

print('BLOOMS', len(clusters))
export(OUT)
