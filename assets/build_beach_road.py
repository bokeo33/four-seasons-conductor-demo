"""Summer backdrop: a seaside road by a sandy beach with parasols. Playing well keeps a sunny morning;
playing badly brings night and a rising sea that swallows the beach and the road.

Run:  Blender -b -P assets/build_beach_road.py
Writes assets/bd_summer_beach.glb with one root, bd_summer, in world position like backdrops.glb.

Animated children (glTF extras, read by index.html animBackdrop; floodLv 0..1):
  flood - the front sea group: rises by amp
  show  - visible once floodLv > th (inv=1 flips it): sun/moon/stars, cars that leave as the water comes
  drift - clouds, cars;  fly - gulls;  sway - palms;  bob - boat and floating things;  flow - wave bands
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdrop_lib import Part, empty, export  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bd_summer_beach.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
W = 6.8
root = empty('bd_summer')
rng = random.Random(7)


def wave_poly(top, amp, ph, n=44, x0=-W - 2.6, x1=W + 2.6, bottom=-6.0, k=2.3):
    pts = [(x0, bottom), (x1, bottom)]
    for j in range(n, -1, -1):
        xx = x0 + (x1 - x0) * j / n
        pts.append((xx, top + amp * math.sin(xx * k + ph)))
    return pts


# ---------- sky: soft morning, peach at the horizon to pale blue above
sky = Part('sb_sky')
for i, c in enumerate(['#ffe2c6', '#fbe8d8', '#edeee9', '#d8e9f2', '#c4e1f2']):
    sky.rect(-W, 3.6 + i * .64, W, 3.6 + (i + 1) * .64 + .02, 10.02, c, .02)
sky.rect(-W, -1.5, W, 3.62, 10.02, '#ffdcbc', .02)
sky.build(root)

sun = Part('sb_sun', (3.9, 9.99, 5.4))
sun.circle(3.9, 5.4, .58, 10.0, '#ffd99c', 24)
sun.circle(3.9, 5.4, .44, 9.995, '#fff2d2', 24)
sun.build(root, anim='show', th=.45, inv=1)
moon = Part('sb_moon', (3.9, 9.99, 5.4))
moon.circle(3.9, 5.4, .42, 10.0, '#f4f1dc', 24)
moon.circle(4.08, 5.52, .36, 9.995, '#7d8fb0', 24)
moon.build(root, anim='show', th=.45)
st = Part('sb_stars')
for _ in range(44):
    st.circle(rng.uniform(-W, W), rng.uniform(4.2, 6.6), rng.uniform(.025, .05), 10.005, '#fffbe6', 6)
st.build(root, anim='show', th=.55)

for i, (cx, cz, s) in enumerate([(-4.8, 5.9, 1.0), (-.8, 6.25, .75), (5.6, 6.0, .9)]):
    c = Part(f'sb_cloud{i}', (cx, 9.99, cz))
    for dx, dz, r in [(-.5, 0, .32), (0, .13, .42), (.5, 0, .33), (.85, -.07, .22), (-.85, -.07, .2)]:
        c.circle(cx + dx * s, cz + dz * s, r * s, 9.99, '#fff8f1', 16, .02, 1.3)
    c.build(root, anim='drift', speed=.08 + .03 * i)

# ---------- the open sea behind the beach, an island and a sailboat
sea = Part('sb_sea')
sea.rect(-W, 2.7, W, 3.62, 9.97, '#5fb4d8')
sea.rect(-W, 3.56, W, 3.62, 9.968, '#9fd6ea', .005)  # bright horizon line
for j in range(16):
    sx, sz = -W + .4 + j * .85, 2.95 + .22 * ((j * 5) % 3)
    sea.rect(sx, sz, sx + .38, sz + .03, 9.966, '#8dcde6', .005)
sea.build(root)
isl = Part('sb_island')
isl.poly([(-6.9, 3.58), (-6.2, 3.95), (-5.6, 4.05), (-5.0, 3.8), (-4.5, 3.58)], 9.965, '#8fb2a4', .01)
isl.build(root)
boat = Part('sb_boat', (1.4, 9.962, 3.25))
boat.poly([(.95, 3.25), (1.85, 3.25), (1.7, 3.12), (1.1, 3.12)], 9.962, '#f4f1ea', .01)
boat.rect(1.38, 3.25, 1.42, 3.95, 9.962, '#7a6656', .005)
boat.poly([(1.43, 3.32), (1.43, 3.92), (1.8, 3.35)], 9.961, '#ffffff', .005)
boat.poly([(1.37, 3.36), (1.37, 3.8), (1.08, 3.38)], 9.961, '#ff8a6b', .005)
boat.build(root, anim='bob', speed=.6, amp=.03)

# ---------- the sandy beach: foam line, parasols, towels, a ball
sand = Part('sb_sand')
sand.poly(wave_poly(2.72, .04, .6, 40, -W - .3, W + .3, 1.95, 1.4), 9.94, '#f2daa8')
sand.poly(wave_poly(2.72, .04, .6, 40, -W - .3, W + .3, 2.6, 1.4), 9.938, '#e6c992', .005)  # wet sand by the water
for j in range(12):
    fx = -W + .2 + j * 1.15
    sand.circle(fx, 2.74 + .03 * math.sin(fx * 1.4), .09, 9.936, '#ffffff', 10, .005, 3.0)  # foam
for j in range(30):  # sand speckles
    sand.circle(rng.uniform(-W, W), rng.uniform(2.05, 2.55), .018, 9.936, '#d8bd88', 5, .003)
sand.build(root)

stripes = [('#e8473f', '#ffffff'), ('#2f8fd0', '#ffffff'), ('#f6c445', '#ff8a3d'), ('#3fb58a', '#ffffff'), ('#e05fa0', '#ffe9f3')]
for i, (px, pz, tilt) in enumerate([(-5.0, 2.25, -.08), (-2.7, 2.35, .06), (-.4, 2.2, -.04), (2.0, 2.3, .07), (4.5, 2.22, -.06)]):
    a, b = stripes[i]
    tw = Part(f'sb_towel{i}')
    tw.poly([(px + .1, pz - .02), (px + .75, pz - .02), (px + .7, pz + .1), (px + .15, pz + .1)], 9.932, b if i % 2 else a, .005)
    tw.build(root)
    pr = Part(f'sb_parasol{i}', (px, 9.925, pz))
    pr.rect(px - .025, pz, px + .025, pz + .95, 9.925, '#efe8da', .01)
    R, cz, n = .62, pz + .95, 8
    for k in range(n):  # striped canopy: a fan of wedges over the pole
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        pr.poly([(px, cz), (px + R * math.cos(t1), cz + R * .55 * math.sin(t1)),
                 (px + R * math.cos(t0), cz + R * .55 * math.sin(t0))], 9.922, a if k % 2 else b, .01)
    pr.circle(px, cz + .3, .035, 9.92, '#7a6656', 6, .005)
    ob = pr.build(root, anim='sway', speed=.8 + .1 * i, amp=.02, phase=i)
    ob.rotation_euler.y = tilt
ball = Part('sb_ball', (.9, 9.93, 2.18))
ball.circle(.9, 2.3, .13, 9.93, '#ffffff', 14)
ball.poly([(.9, 2.3), (.9, 2.43), (1.02, 2.36)], 9.928, '#e8473f', .005)
ball.poly([(.9, 2.3), (.78, 2.24), (.86, 2.17)], 9.928, '#2f8fd0', .005)
ball.build(root, anim='bob', speed=1.6, amp=.03)

# ---------- palm trees at both edges (sway)
for i, (px, lean) in enumerate([(-6.15, .18), (6.2, -.2)]):
    pm = Part(f'sb_palm{i}', (px, 9.915, 2.1))
    x, z = px, 2.1
    for k in range(9):  # curved trunk of rings
        nx_, nz_ = x + lean * .35, z + .36
        pm.poly([(x - .11, z), (x + .11, z), (nx_ + .09, nz_), (nx_ - .09, nz_)], 9.915, '#a77b4f' if k % 2 else '#8f6640', .02)
        x, z = nx_, nz_
    for ang in (-2.6, -2.0, -1.2, -.5, .2, .8):  # fronds
        L = 1.15
        ex, ez = x + L * math.cos(ang + math.pi / 2), z + L * .55 * math.sin(ang + math.pi / 2) - .15
        mx, mz = (x + ex) / 2, (z + ez) / 2 + .18
        pm.poly([(x, z), (mx - .05, mz + .1), (ex, ez), (mx + .05, mz - .1)], 9.912, '#3f9a5a', .015)
    pm.circle(x, z, .09, 9.91, '#6b4a2c', 8, .01)
    pm.build(root, anim='sway', speed=.6, amp=.03, phase=i * 1.3)

for i, (gx, gz) in enumerate([(-3.2, 4.9), (-1.0, 5.25), (2.4, 4.6)]):  # gulls
    g = Part(f'sb_gull{i}', (gx, 9.95, gz))
    g.poly([(gx - .22, gz + .06), (gx, gz - .02), (gx + .22, gz + .06), (gx, gz + .02)], 9.95, '#ffffff', .005)
    g.build(root, anim='fly', speed=.25 + .08 * i, amp=.08, phase=i)

# ---------- the seaside road in front of the beach: sea wall, asphalt, lane marks, cars
rd = Part('sb_road')
rd.rect(-W - .3, -1.6, W + .3, 1.98, 9.905, '#62676e')
rd.rect(-W - .3, 1.98, W + .3, 2.1, 9.903, '#ddd6c8', .01)  # sea wall / promenade edge
for j in range(14):
    rd.rect(-W + j * 1.0, 1.5, -W + j * 1.0 + .5, 1.56, 9.9, '#f2f0e6', .005)
for j in range(28):  # railing posts
    rx = -W + j * .5
    rd.rect(rx - .015, 2.1, rx + .015, 2.32, 9.902, '#f4f1ea', .004)
rd.rect(-W - .3, 2.29, W + .3, 2.32, 9.901, '#f4f1ea', .004)
rd.build(root)
for i, (cx, cz, col, sp) in enumerate([(-3.0, 1.62, '#e05a47', .55), (2.4, 1.2, '#3f7fd0', -.45), (5.2, 1.62, '#f2c94c', .5)]):
    grp = empty(f'sb_carg{i}', (0, 9.895, 0), root, anim='show', th=.12 + .08 * i, inv=1)
    c = Part(f'sb_car{i}', (cx, 9.895, cz))
    c.rect(cx - .45, cz + .08, cx + .45, cz + .32, 9.895, col, .02)
    c.poly([(cx - .25, cz + .32), (cx + .22, cz + .32), (cx + .12, cz + .5), (cx - .16, cz + .5)], 9.895, col, .02)
    c.poly([(cx - .2, cz + .33), (cx + .17, cz + .33), (cx + .09, cz + .46), (cx - .13, cz + .46)], 9.893, '#cfe7f5', .005)
    for wx in (-.27, .27):
        c.circle(cx + wx, cz + .08, .09, 9.892, '#22262c', 10, .005)
    c.build(grp, anim='drift', speed=sp)

# ---------- the rising sea: one group the game lifts with the flood level (hidden below the road at 0)
WZ = 1.05
water = empty('sb_water', (0, 9.85, 0), root, anim='flood', amp=4.2)
body = Part('sb_water_body', (0, 9.86, 0))
body.poly(wave_poly(WZ, .05, 0), 9.86, '#2f86b8', .02)
body.build(water)
for i, (top, col, sp) in enumerate([(WZ - .22, '#4fa6d4', .25), (WZ - .5, '#3a8fc0', -.2), (WZ - .85, '#2a77a6', .3)]):
    wv = Part(f'sb_wave{i}', (0, 9.84 - i * .02, 0))
    wv.poly(wave_poly(top, .07, i * 1.7, 48), 9.84 - i * .02, col, .015)
    for j in range(9):
        fx = -W - 1.5 + j * 1.75 + i * .5
        wv.circle(fx, top + .05 * math.sin(fx * 2.3 + i * 1.7) + .01, .07, 9.835 - i * .02, '#e4f4fb', 10, .005, 2.2)
    wv.build(water, anim='flow', speed=sp, amp=2.0, phase=i * .3)
tube = Part('sb_tube', (-3.9, 9.82, WZ - .05))
tube.ring(-3.9, WZ - .05, .12, .26, 9.82, ['#e8473f', '#f4f4f4'], 16)
tube.build(water, anim='bob', speed=1.1, amp=.05)
fl = Part('sb_floatball', (2.9, 9.82, WZ - .03))
fl.circle(2.9, WZ - .03, .15, 9.82, '#f6c445', 14)
fl.poly([(2.9, WZ - .03), (3.05, WZ - .03), (2.9, WZ + .12)], 9.818, '#2f8fd0', .005)
fl.build(water, anim='bob', speed=1.4, amp=.04)
ch = Part('sb_flipflop', (.6, 9.82, WZ - .02))
ch.circle(.6, WZ - .02, .12, 9.82, '#3fb58a', 12, .01, 2.0)
ch.build(water, anim='bob', speed=1.0, amp=.04)
water.location.z -= 2.0  # children follow: the sea waits below the road

export(OUT)
