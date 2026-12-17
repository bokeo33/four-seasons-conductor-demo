"""Crisis villains for the experimental crisis mode (index-crisis.html).

Run:  Blender -b -P assets/build_villains.py
Writes assets/villains.glb with four roots, vl_spring / vl_summer / vl_autumn / vl_winter, in the same
world space as the season backdrops; the game moves their children into the matching backdrop.

Every child has anim 'villain' with:
  ci  - which crisis it belongs to (0, 1, 2; -1 = every crisis)
  dir - the side it comes from and runs back to (-1 left, 1 right)
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdrop_lib import Part, empty, export  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'villains.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
INK = '#1d1d22'


def strip(p, x0, z0, x1, z1, w, y, col):
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz) or 1
    nx, nz = -dz / L * w, dx / L * w
    p.poly([(x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz), (x0 + nx, z0 + nz)], y, col, .004)


# ---------- spring: a blossom-thief squirrel in a bandit mask, hugging a sack of cherry blossoms
sp = empty('vl_spring')
for ci, (x, z, d) in enumerate([(-3.3, 2.95, -1), (0.0, 2.95, 1), (3.3, 2.95, 1)]):
    y = 9.86
    s = Part(f'vl_squirrel{ci}', (x, y, z))
    f = -d  # faces the middle of the stage
    s.circle(x - f * .3, z + .5, .3, y + .004, '#b97848', 18, .02, .8)             # bushy tail
    s.circle(x - f * .3, z + .52, .19, y + .002, '#d29a64', 16, .01, .75)
    s.circle(x, z + .28, .24, y, '#a0643a', 18, .02, .8)                              # body
    s.circle(x + f * .05, z + .22, .14, y - .002, '#e6c49a', 14, .01, .8)             # belly
    s.circle(x + f * .12, z + .58, .16, y - .002, '#a0643a', 16)                     # head
    s.poly([(x + f * .04, z + .68), (x + f * .1, z + .86), (x + f * .16, z + .7)], y - .003, '#a0643a', .01)  # ear
    s.rect(x + f * .12 - .15, z + .58, x + f * .12 + .15, z + .66, y - .005, INK, .004)  # bandit mask
    for ex in (-.06, .06):
        s.circle(x + f * .12 + ex, z + .62, .025, y - .007, '#ffffff', 6, .003)
    s.circle(x + f * .27, z + .55, .03, y - .006, INK, 6, .003)                       # nose
    s.circle(x + f * .3, z + .22, .2, y - .006, '#d8c7a4', 16, .01)                   # loot sack
    for k in range(6):
        a = k * 1.05
        s.circle(x + f * .3 + .12 * math.cos(a), z + .38 + .06 * math.sin(a), .06, y - .008, '#f6b6cc', 8, .004)
    s.build(sp, anim='villain', ci=ci, dir=d).scale = (1.45, 1.45, 1.45)

# ---------- summer: a shark in sunglasses chomping on a swim ring, out in the back sea
su = empty('vl_summer')
for ci, (x, z, d) in enumerate([(-3.2, 2.86, -1), (0.2, 2.86, 1), (3.3, 2.86, 1)]):
    y = 9.965
    s = Part(f'vl_shark{ci}', (x, y, z))
    f = -d
    body = [(x - f * .7, z + .05), (x - f * .35, z + .2), (x + f * .2, z + .24), (x + f * .55, z + .14), (x + f * .68, z + .02), (x + f * .3, z - .04), (x - f * .5, z - .02)]
    s.poly(body, y, '#7d8a98', .02)
    s.poly([(x - f * .1, z + .22), (x + f * .08, z + .62), (x + f * .22, z + .23)], y, '#6c7987', .02)  # dorsal fin
    s.poly([(x - f * .68, z + .05), (x - f * .95, z + .3), (x - f * .88, z - .12)], y, '#6c7987', .02)  # tail
    s.poly([(x - f * .3, z + .0), (x + f * .3, z + .0), (x + f * .55, z + .08), (x + f * .3, z - .035), (x - f * .4, z - .015)], y - .003, '#e8edf1', .005)  # belly
    s.rect(x + f * .3 - .1, z + .12, x + f * .3 + .1, z + .18, y - .005, INK, .004)  # sunglasses
    s.rect(x + f * .22 - .1, z + .17, x + f * .44 + .02, z + .185, y - .006, INK, .003)
    for k in range(4):  # grin of teeth
        tx = x + f * (.4 + k * .06)
        s.poly([(tx - .025, z + .05), (tx + .025, z + .05), (tx, z + .0)], y - .006, '#ffffff', .003)
    s.ring(x + f * .72, z + .06, .07, .16, y - .008, ['#e8473f', '#f4f4f4'], 12, .03)  # the stolen swim ring
    s.build(su, anim='villain', ci=ci, dir=d).scale = (1.4, 1.4, 1.4)

# ---------- autumn: a gang of grumpy sparrows diving at the rice
au = empty('vl_autumn')
for ci, (x, z, d) in enumerate([(-3.6, 2.75, -1), (0.0, 2.9, 1), (3.4, 2.75, 1)]):
    y = 9.78
    s = Part(f'vl_sparrows{ci}', (x, y, z))
    for j, (dx, dz) in enumerate([(-.45, .05), (-.15, .3), (.15, 0), (.45, .25), (.0, .55)]):
        bx, bz, f = x + dx, z + dz, (-1 if j % 2 else 1)
        s.circle(bx, bz, .11, y, '#8b5a3a', 12, .02, 1.25)                            # body
        s.circle(bx, bz - .02, .06, y - .002, '#e8d2b0', 10, .005, 1.3)              # chest
        s.circle(bx + f * .11, bz + .09, .07, y - .002, '#8b5a3a', 12)              # head
        s.poly([(bx + f * .17, bz + .1), (bx + f * .25, bz + .08), (bx + f * .17, bz + .06)], y - .004, '#f0a33a', .003)  # beak
        s.circle(bx + f * .13, bz + .11, .016, y - .005, INK, 6, .002)
        strip(s, bx + f * .08, bz + .155, bx + f * .17, bz + .13, .012, y - .006, INK)  # angry brow
        s.poly([(bx - f * .02, bz + .05), (bx - f * .2, bz + .22), (bx - f * .12, bz + .02)], y - .003, '#6f452b', .005)  # wing up
    s.build(au, anim='villain', ci=ci, dir=d).scale = (1.5, 1.5, 1.5)

# ---------- winter: the sun's space heater, blasting hot air at the ice
wi = empty('vl_winter')
x, z, y = 2.5, 4.55, 9.76
h = Part('vl_heater', (x, y, z))
h.rect(x - .38, z - .3, x + .38, z + .3, y, '#e3ddd0', .03)
h.rect(x - .3, z - .22, x + .3, z + .18, y - .003, '#3a3a40', .01)
for k in range(4):
    h.rect(x - .26, z - .17 + k * .1, x + .26, z - .13 + k * .1, y - .006, '#ff6a3d', .004)  # glowing coils
h.rect(x - .3, z - .38, x - .22, z - .3, y, '#9a948a', .01)
h.rect(x + .22, z - .38, x + .3, z - .3, y, '#9a948a', .01)
for ex in (-.14, .14):  # grumpy little face on top
    h.circle(x + ex, z + .24, .03, y - .006, INK, 6, .002)
strip(h, x - .2, z + .3, x - .08, z + .27, .012, y - .007, INK)
strip(h, x + .2, z + .3, x + .08, z + .27, .012, y - .007, INK)
for k in range(3):  # hot air blowing down-left toward the floe
    pts = []
    for j in range(10):
        t = j / 9
        pts.append((x - .45 - t * 1.6, z - .05 - k * .16 - t * 1.3 + .05 * math.sin(t * 12 + k)))
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        strip(h, x0, z0, x1, z1, .018, y - .002, '#ffb36b')
h.build(wi, anim='villain', ci=-1, dir=1)

export(OUT)
