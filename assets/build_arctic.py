"""Winter backdrop: a polar bear on a melting ice floe in an Arctic sea (a plain polar bear, no brand character).

Run:  Blender -b -P assets/build_arctic.py
Writes assets/bd_winter_arctic.glb with one root, bd_winter, in world position like backdrops.glb.

Animated children (glTF extras, read by index.html animBackdrop):
  melt  - the ice floe: shrinks sideways by amp and sinks as the warming grows (meltLv); amp 0 = only sinks (the bear)
  flow  - sea bands
  bob   - small ice pieces
  drift - pale clouds
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdrop_lib import Part, empty, export  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bd_winter_arctic.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
W = 6.8
root = empty('bd_winter')

# ---------- sky: cold pale blue
sky = Part('ar_sky')
for i, c in enumerate(['#dcebf5', '#d2e5f2', '#c6ddee', '#b8d3ea', '#a9c9e4']):
    sky.rect(-W, 1.0 + i * 1.15, W, 1.0 + (i + 1) * 1.15 + .02, 10.02, c, .02)
sky.rect(-W, -1.5, W, 1.05, 10.02, '#e6f1f8', .02)
sky.build(root)

# ---------- far icebergs / ice shelf
far = Part('ar_far')
far.poly([(-W - .2, -0.5), (-W - .2, 2.7), (-5.6, 3.3), (-4.9, 3.0), (-4.4, 3.7), (-3.7, 2.8), (-3.0, 2.6), (-2.6, -0.5)], 9.98, '#f4f9fc')
far.poly([(-5.0, 3.05), (-4.4, 3.7), (-4.15, 3.2)], 9.978, '#cfe2ef', .005)
far.poly([(2.0, -0.5), (2.3, 2.8), (3.0, 3.1), (3.5, 4.0), (4.1, 3.4), (4.8, 3.6), (5.5, 2.9), (W + .2, 2.7), (W + .2, -0.5)], 9.98, '#f1f7fb')
far.poly([(3.5, 4.0), (3.75, 3.3), (4.1, 3.4)], 9.978, '#cfe2ef', .005)
far.poly([(-1.2, -0.5), (-.9, 2.4), (-.3, 2.65), (.3, 2.45), (.6, -0.5)], 9.975, '#e9f2f8')
far.build(root)

# ---------- sea
sea = Part('ar_sea')
sea.rect(-W, -1.5, W, 2.35, 9.95, '#4f8fbf')
sea.build(root)

def wave_poly(top, amp, ph, n=40, x0=-W - 2.6, x1=W + 2.6, bottom=-1.5):
    pts = [(x0, bottom), (x1, bottom)]
    for j in range(n, -1, -1):
        xx = x0 + (x1 - x0) * j / n
        pts.append((xx, top + amp * math.sin(xx * 2.1 + ph)))
    return pts

for i, (top, col, sp) in enumerate([(2.1, '#5f9cc8', .2), (1.75, '#4a86b5', -.16), (1.4, '#3b74a3', .24)]):
    wv = Part(f'ar_wave{i}', (0, 9.86 - i * .05, 0))
    wv.poly(wave_poly(top, .05, i * 1.9), 9.86 - i * .05, col, .015)
    wv.build(root, anim='flow', speed=sp, amp=2.0, phase=i * .4)

# ---------- the ice floe (melt) — in front of the first wave band
fx, fz, fy = 0.0, 1.82, 9.83  # raised so the bear sits above the orchestra
floe = Part('ar_floe', (fx, fy, fz))
floe.poly([(fx - 2.1, fz - .25), (fx + 2.0, fz - .25), (fx + 1.85, fz + .18), (fx + 1.2, fz + .28), (fx - 1.0, fz + .3), (fx - 1.9, fz + .15)], fy, '#f7fbfe')
floe.poly([(fx - 2.1, fz - .25), (fx + 2.0, fz - .25), (fx + 1.8, fz - .48), (fx - 1.85, fz - .5)], fy - .003, '#a9d0ea', .01)
for dx in (-1.3, -.3, .9):
    floe.poly([(fx + dx, fz + .05), (fx + dx + .35, fz + .08), (fx + dx + .2, fz + .12)], fy - .004, '#dcebf5', .003)
floe.build(root, anim='melt', amp=.7)

# ---------- polar bear standing on the floe (sinks with it, never squashed)
bx, bz, by = -.25, fz + .28, 9.815
bear = Part('ar_bear', (bx, by, bz))
fur, shade = '#fbf8f0', '#e3ddcf'
bear.circle(bx, bz + .42, .42, by, fur, 20, .03, 1.45)              # body
bear.circle(bx + .5, bz + .55, .23, by - .004, fur, 18)            # head
bear.circle(bx + .4, bz + .76, .07, by - .006, fur, 10)            # ear
bear.circle(bx + .4, bz + .76, .035, by - .008, shade, 8, .003)
bear.circle(bx + .72, bz + .5, .11, by - .006, fur, 12, .02, 1.3)   # snout
bear.circle(bx + .82, bz + .53, .035, by - .01, '#2a2a2a', 8, .003)  # nose
for lx in (-.42, -.18, .14, .36):                                  # legs
    bear.rect(bx + lx - .08, bz, bx + lx + .08, bz + .3, by + .002, shade if lx in (-.18, .36) else fur, .02)
bear.circle(bx - .58, bz + .5, .06, by - .004, fur, 8)              # tail
ob = bear.build(root, anim='melt', amp=0.0)
ob.scale = (1.7, 1.7, 1.7)  # big and central, scaled from its feet
# eyes: a calm dot while the ice holds, crying ㅠ eyes once it melts (mood picks which one shows)
ey = Part('ar_bear_eye', (bx, by, bz))
ey.circle(bx + .56, bz + .62, .025, by - .01, '#2a2a2a', 8, .003)
ey.build(root, anim='melt', amp=0.0, mood='calm').scale = (1.7, 1.7, 1.7)
sd = Part('ar_bear_sad', (bx, by, bz))
sd.rect(bx + .47, bz + .64, bx + .66, bz + .67, by - .012, '#2a2a2a', .002)          # ㅠ top bar
for tx in (.51, .62):                                                                 # ㅠ legs = tear streaks
    sd.rect(bx + tx - .018, bz + .48, bx + tx + .018, bz + .64, by - .012, '#4aa3e0', .002)
sd.circle(bx + .62, bz + .44, .04, by - .012, '#4aa3e0', 8, .002)                      # falling tear
sd.build(root, anim='melt', amp=0.0, mood='sad').scale = (1.7, 1.7, 1.7)
# front water: the bear sinks behind this as the ice goes
fs = Part('ar_frontsea', (0, 9.8, 0))
fs.poly(wave_poly(fz - .12, .05, .7, bottom=-2.6), 9.8, '#3f7fb3', .015)
fs.build(root, anim='flow', speed=.18, amp=2.0, phase=.9)

# ---------- penguins: a lively crowd while the ice holds; as it melts they dive into the sea one by one
# (anim 'peng': waddles; once floodLv > th it leaps toward `dir` and is gone)
def penguin(name, x, z, y, th, d, sc=1.0, sink=0.0):
    pg = Part(name, (x, y, z))
    h = .62 * sc
    pg.circle(x, z + h * .42, h * .36, y, '#1e2530', 16, .02, .66)                 # body
    pg.circle(x, z + h * .38, h * .27, y - .003, '#f7f7f2', 14, .01, .6)          # white belly
    pg.circle(x, z + h * .84, h * .16, y - .002, '#1e2530', 14)                     # head
    for ex in (-.06, .06):
        pg.circle(x + ex * sc, z + h * .9, .028 * sc, y - .005, '#ffffff', 6, .002)
        pg.circle(x + ex * sc, z + h * .9, .014 * sc, y - .007, '#111111', 6, .002)
    pg.poly([(x - .045 * sc, z + h * .82), (x + .045 * sc, z + h * .82), (x, z + h * .74)], y - .006, '#f39b2f', .003)  # beak
    for fx in (-.07, .07):
        pg.circle(x + fx * sc, z + .015, .05 * sc, y - .004, '#f39b2f', 8, .003, .5)  # feet
    pg.build(root, anim='peng', th=th, dir=d, phase=x, sink=sink)

PZ = fz + .2  # top of the big floe
for i, (x, z, th, d, sc) in enumerate([(1.55, PZ, .2, 1, 1.0), (1.2, PZ, .38, 1, .85), (-1.75, PZ, .3, -1, 1.0),
                                       (-1.4, PZ - .04, .52, -1, .8), (-4.75, 1.72, .14, -1, .9), (-4.35, 1.72, .45, 1, .75),
                                       (3.55, 1.62, .25, 1, .85), (3.9, 1.62, .62, 1, .7)]):
    penguin(f'ar_peng{i}', x, z, 9.812 if abs(x) < 3 else 9.776, th, d, sc, .5 if abs(x) < 3 else 0.0)

# ---------- small ice pieces and clouds
for i, (x, z, w) in enumerate([(-4.55, 1.65, .55), (3.72, 1.55, .5), (5.6, 1.3, .25), (-2.9, 1.25, .3)]):
    p = Part(f'ar_ice{i}', (x, 9.78, z))
    p.poly([(x - w, z - .06), (x + w, z - .06), (x + w * .8, z + .08), (x - w * .7, z + .09)], 9.78, '#f2f8fc', .02)
    p.poly([(x - w, z - .06), (x + w, z - .06), (x + w * .9, z - .14), (x - w * .9, z - .14)], 9.777, '#a9d0ea', .005)
    p.build(root, anim='bob', speed=.9 + .2 * i, amp=.04 if i > 1 else 0.0)
for i, (x, z, s) in enumerate([(-4.5, 5.6, 1.0), (.5, 6.0, .8), (4.6, 5.4, .9)]):
    c = Part(f'ar_cloud{i}', (x, 9.8, z))
    c.circle(x, z, .35 * s, 9.8, '#f6fafd', 16, .02, 2.6)
    c.circle(x + .45 * s, z + .1, .25 * s, 9.8, '#f6fafd', 14, .02, 2.2)
    c.build(root, anim='drift', speed=.07 + .03 * i)

export(OUT)
