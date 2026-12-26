"""Патио для раздела «От рисунка к саду». blender --background --python tools/patio.py -- <папка> <сезон> <side|top> <выборки> [масштаб]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patio_layout as L
from flora import *  # noqa: F403

start()
paving = surface("paving", "c2baa9", "958c7a", 0.68, 1.4, 0.35, 0.002, 110, photo="brushed_concrete_03")
trim = surface("trim", "d3ccbd", "aea591", 0.75, 1.2, 0.3, 0.002, 90)
lime = surface("lime", "ddd3c1", "c2b39a", 0.92, 0.7, 0.4, 0.003, 50, vary=0)
wood = surface("wood", "a5794f", "74502f", 0.6, 1.8, 0.3, 0.0015, 14, (0.35, 12, 12))
paint = surface("paint", "35463b", "2a392f", 0.5, 2, 0.12, 0.001, 60)
steel = surface("corten", "7a4526", "4a2817", 0.75, 3, 0.4, 0.002, 60)
black = surface("black", "1f2120", "151716", 0.45, 2, 0.1)
linen = surface("linen", "d8cdb8", "bfb39c", 0.95, 8, 0.3, 0.001, 300)
rust = surface("rust", "a4583a", "864630", 0.95, 8, 0.3, 0.001, 300)
soil = surface("soil", "453627", "2a2018", 1, 5, 1, 0.03, 40)
turf = surface("turf", "46521f", "37431a", 1, 4, 1, 0.02, 60)


def block(rect, z0, z1, material, bevel=0.01):
    x0, y0, x1, y1 = rect
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), material, bevel, 0)


# --- Земля, плиты метр на метр, стены, открытая дверь ---
plane(-30, -14, 30, 40, -0.03, turf)
plane(*L.BED[:2], *L.BED[2:], -0.01, soil)
plane(5.05, L.Y0, 5.85, L.Y1, -0.01, soil)
x = L.X0
while x < L.EDGE - 0.01:
    for row in range(7):
        block((x + 0.004, L.Y0 + row + 0.004, min(x + 1, L.EDGE) - 0.004, L.Y0 + row + 0.996), 0, 0.06 + rnd.uniform(-0.001, 0.001), paving, 0.004)
    x += 1
block((L.EDGE, L.Y0, L.EDGE + 0.01, L.Y1), -0.05, 0.075, steel, 0)
block((L.EDGE, L.BED[1] - 0.01, L.X1, L.BED[1]), -0.05, 0.075, steel, 0)
W = L.WALL
walls = [(L.X0 - W, L.Y1, 5.9, L.Y1 + W, 0), (L.X0 - W, L.Y0, L.X0, L.DOOR[0], 0), (L.X0 - W, L.DOOR[1], L.X0, L.Y1, 0), (L.X0 - W, L.DOOR[0], L.X0, L.DOOR[1], 2.1)]
for *rect, z in walls:
    block(rect, z, L.HIGH, lime, 0)
block((L.X0 - W - 0.04, L.Y0 - 0.04, L.X0 + 0.04, L.Y1 + W + 0.04), L.HIGH, L.HIGH + 0.06, trim, 0.01)
block((L.X0 + 0.04, L.Y1 - 0.04, 5.94, L.Y1 + W + 0.04), L.HIGH, L.HIGH + 0.06, trim, 0.01)
d0, d1 = L.DOOR
block((L.X0, d0, L.X0 + d1 - d0, d0 + 0.05), 0.08, 2.08, paint, 0.006)
for k in range(6):
    for y in (d0 - 0.014, d0 + 0.05):
        block((L.X0 + 0.036 + k * 0.155, y, L.X0 + 0.185 + k * 0.155, y + 0.014), 0.12, 2.04, paint, 0.005)
knob = L.X0 + d1 - d0 - 0.1
for y, near in ((d0 - 0.014, -1), (d0 + 0.064, 1)):
    a, b = sorted((y, y + near * 0.01))
    block((knob - 0.024, a, knob + 0.024, b), 0.94, 1.16, black, 0.003)
    a, b = sorted((y, y + near * 0.06))
    block((knob - 0.011, a, knob + 0.011, b), 1.06, 1.082, black, 0.003)
    a, b = sorted((y + near * 0.045, y + near * 0.065))
    block((knob - 0.14, a, knob + 0.011, b), 1.058, 1.084, black, 0.006)

# --- Бассейн ---
x0, y0, x1, y1 = L.POOL
for rect in ((x0 - 0.3, y0 - 0.3, x1 + 0.3, y0), (x0 - 0.3, y1, x1 + 0.3, y1 + 0.3), (x0 - 0.3, y0, x0, y1), (x1, y0, x1 + 0.3, y1)):
    block(rect, 0, 0.07, trim, 0.008)
water = Nodes.new("water")
water.b.inputs["Base Color"].default_value = lin("152c2b")
water.b.inputs["Roughness"].default_value = 0.015
ripple = water.add("Bump", Strength=0.12, Distance=0.012)
water.link(water.noise(7, 2), ripple.inputs["Height"])
water.link(ripple.outputs[0], water.b.inputs["Normal"])
plane(x0, y0, x1, y1, 0.03, water.m)

# --- Мебель ---
x0, y0, x1, y1 = L.SOFA
block((x0, y0, x1, y1), 0.14, 0.24, wood, 0.01)
for x in (x0 + 0.1, x1 - 0.1):
    for y in (y0 + 0.1, y1 - 0.1):
        block((x - 0.03, y - 0.03, x + 0.03, y + 0.03), 0.06, 0.15, black, 0.003)
half = (x0 + x1) / 2
for a, b in ((x0 + 0.02, half - 0.005), (half + 0.005, x1 - 0.02)):
    block((a, y0, b, y1 - 0.2), 0.24, 0.44, linen, 0.05)
    back = block((a, y1 - 0.24, b, y1 - 0.02), 0.4, 0.82, linen, 0.06)
    back.rotation_euler[0] = -0.12
for x, m in ((x0 + 0.35, rust), (x1 - 0.35, rust)):
    cushion = box((0.44, 0.14, 0.42), (x, y1 - 0.34, 0.62), m, 0.06, 0.1)
    cushion.rotation_euler[0] = -0.3
x0, y0, x1, y1 = L.ARMCHAIR
block((x0, y0, x1, y1), 0.14, 0.24, wood, 0.01)
block((x0 + 0.03, y0 + 0.03, x0 + 0.77, y1 - 0.03), 0.06, 0.14, black, 0.003)
block((x0 + 0.2, y0 + 0.02, x1, y1 - 0.02), 0.24, 0.44, linen, 0.05)
block((x0 + 0.01, y0 + 0.02, x0 + 0.22, y1 - 0.02), 0.3, 0.8, linen, 0.06)
x, y, r = L.ROUND
lathe([(0.0001, 0.0), (0.2, 0.0), (0.14, 0.06), (0.12, 0.22), (0.18, 0.3), (r - 0.01, 0.33), (r, 0.345), (r, 0.37), (r - 0.01, 0.38), (0.0001, 0.38)], trim, (x, y, 0.06))
x0, y0, x1, y1 = L.TABLE
for k in range(6):
    w = (y1 - y0) / 6
    block((x0, y0 + k * w + 0.004, x1, y0 + (k + 1) * w - 0.004), 0.76, 0.795, wood, 0.004)
for x in (x0 + 0.12, x1 - 0.12):
    for y in (y0 + 0.08, y1 - 0.08):
        block((x - 0.025, y - 0.025, x + 0.025, y + 0.025), 0.06, 0.76, black, 0.003)
for x, y in L.CHAIRS:
    c, far = L.CHAIR / 2, -1 if y < y0 else 1
    block((x - c, y - c, x + c, y + c), 0.48, 0.52, wood, 0.008)
    for a in (-1, 1):
        for b in (-1, 1):
            block((x + a * (c - 0.03) - 0.014, y + b * (c - 0.03) - 0.014, x + a * (c - 0.03) + 0.014, y + b * (c - 0.03) + 0.014), 0.06, 0.92 if b == far else 0.48, black, 0.003)
    for z in (0.66, 0.78, 0.9):
        block((x - c, y + far * (c - 0.03) - 0.01, x + c, y + far * (c - 0.03) + 0.01), z - 0.035, z + 0.035, wood, 0.004)
x0, y0, x1, y1 = L.BOX
for rect in ((x0, y0, x1, y0 + 0.012), (x0, y1 - 0.012, x1, y1), (x0, y0, x0 + 0.012, y1), (x1 - 0.012, y0, x1, y1)):
    block(rect, 0.06, 0.66, steel, 0.003)
block((x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012), 0.5, 0.6, soil, 0)

# --- Посадка ---
made = {}
for x, y, r, z in [(*b, 0) for b in L.BUSHES] + [((x0 + x1) / 2, (y0 + y1) / 2, 0.46, 0.6)]:
    if r not in made:
        made[r] = dome(r)
    for mesh in made[r]:
        put(mesh, (x, y, z + r * 0.35), 0)
misc, low, sage, cone, onion = tall_grass("calamagrostis"), low_grass(), spikes(), cones(), alliums()
for x, y in L.GRASS:
    put(rnd.choice(misc), (x, y, -0.01), None, 1.0, 0.05)
taken = [(x, y, r + 0.08) for x, y, r in L.BUSHES] + [(x, y, 0.2) for x, y in L.GRASS] + [(*L.TRUNK, 0.15)]
rnd.seed(21)
for shapes, count, gap in ((sage, 22, 0.24), (cone, 14, 0.24), (onion, 20, 0.14), (low, 60, 0.16)):
    done = tries = 0
    while done < count and tries < 4000:
        tries += 1
        x, y = rnd.uniform(L.BED[0] + 0.1, L.BED[2] - 0.05), rnd.uniform(L.BED[1] + 0.1, L.BED[3] - 0.1)
        if all(math.hypot(x - a, y - b) > max(gap, r) for a, b, r in taken):
            taken.append((x, y, 0))
            done += 1
            put(rnd.choice(shapes), (x, y, -0.01), None, rnd.uniform(0.85, 1.1), 0.06)
for k in range(24):
    put(rnd.choice(low), (5.1 + rnd.uniform(0, 0.06), L.Y0 + k * 0.29, -0.01), None, rnd.uniform(0.6, 0.85), 0.06)
main = tree("tree_small_02", "tree_small_02_LOD0")
put(main, (*L.TRUNK, -0.03), 1.1, 1.05)
for x, y, s in ((-9, 9, 1.8), (-5.2, 11.5, 2.1), (-1.6, 9.5, 1.7), (2.2, 12, 2.2), (6.2, 9.6, 1.8), (10, 11, 2.2), (14, 15, 2.5), (-13, 14, 2.4)):
    put(main, (x, y, -0.03), None, s)
hedge(-14, 16, 6.4, L.HEDGE)
p = L.POOL
keep = lambda x, y: L.X0 - 0.35 < x < L.EDGE + 0.04 and L.Y0 - 0.04 < y < 4 or p[0] - 0.36 < x < p[2] + 0.36 and p[1] - 0.36 < y < p[3] + 0.36 or L.EDGE < x < 5.9 and y > L.BED[1] - 0.05 or 5.0 < x < 5.9 and y > L.Y0
lawn(-8.0, -7.6, 11.0, 6.0, 0.088, keep)

light(1.2)
# летнее небо у горизонта сизое, а здесь горизонт в кадре: берём небо с облаками
sky = scene.world.node_tree.nodes
next(n for n in sky if n.type == "TEX_ENVIRONMENT").image = bpy.data.images.load(f"{ASSETS}/kloofendal_48d_partly_cloudy_puresky.hdr")
sky["Background"].inputs[1].default_value = 0.95
if VIEW == "side":
    render("patio", *L.SIDE, 11, 5.6)
else:
    render("patio", *L.TOP)
