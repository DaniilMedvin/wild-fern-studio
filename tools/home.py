"""Терраса у дома. blender --background --python tools/home.py -- <папка> <сезон> <side|top> <выборки> [масштаб]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora import *  # noqa: F403

start()
stone = surface("stone", "a9a294", "857e71", 0.62, 1.6, 0.35, 0.002, 120, photo="brushed_concrete_03")
render_wall = surface("render", "d9d2c4", "c9c1b1", 0.9, 0.8, 0.35, 0.003, 60)
larch = surface("larch", "a07449", "6f4a2b", 0.65, 2.2, 0.4, 0.002, 30, (6, 6, 0.35))
boards = surface("boards", "9c7552", "6b4a31", 0.6, 1.8, 0.35, 0.0015, 14, (12, 0.35, 6))
dark = surface("frame", "23211f", "191817", 0.45, 2, 0.1)
soil = surface("soil", *pick(("4a3a2b", "2d2219"), ("453627", "2a2018"), ("4d3a28", "2e2117"), ("4a3f36", "2e2722")), 1, 5, 1, 0.03, 40)
steel = surface("corten", "7a4526", "4a2817", 0.75, 3, 0.4, 0.002, 60)

# --- Земля, настил, клумбы ---
plane(-30, -14, 30, 40, -0.03, soil)
turf = surface("turf", *pick(("6b823a", "52632f"), ("5c7635", "48602a"), ("6b6a34", "55502c"), ("7a7552", "5e5840")), 1, 4, 1, 0.02, 60)
plane(5.5, -14, 30, 9.0, -0.02, turf)
plane(-30, -14, 5.5, -1.75, -0.02, turf)
plane(-1.65, -1.75, 3.05, -0.02, -0.02, turf)
DECK = -1.9
island = lambda x, y: 0.75 < x < 3.03 and -0.02 < y < 1.78
for row in range(10):
    for k in range(-1, 7):
        x = -4.05 + k * 1.2 + (0.6 if row % 2 else 0)
        a, b = max(DECK + 0.01, x), min(3.0, x + 1.2)
        if row < 3:
            b = min(b, 0.75)
        if b - a > 0.05:
            box((b - a - 0.005, 0.595, 0.06), ((a + b) / 2, 0.3 + row * 0.6, 0.03 + rnd.uniform(-0.0012, 0.0012)), stone, 0.003, 0)
for k in range(15):
    y = 0.0
    while y < 6.0:
        long = min(rnd.choice((1.8, 2.4, 3.0)), 6.0 - y)
        box((0.139, long - 0.004, 0.028), (-3.98 + k * 0.147, y + long / 2, 0.046 + rnd.uniform(-0.0008, 0.0008)), boards, 0.003, 0)
        y += long
box((2.2, 0.03, 0.13), (-2.98, -0.018, 0.0), larch, 0.003, 0)
for size, at in (((2.3, 0.008, 0.16), (1.9, 1.79, 0.05)), ((0.008, 1.8, 0.16), (0.745, 0.89, 0.05)), ((0.008, 6.1, 0.16), (3.03, 3.0, 0.05)), ((7.1, 0.008, 0.16), (-0.5, 6.03, 0.05)), ((0.008, 9.6, 0.13), (5.5, 4.4, 0.03))):
    box(size, at, steel, 0)

# --- Дом ---
wall_x = -4.1
box((0.4, 4.2, 3.1), (wall_x - 0.2, 9.4, 1.55), render_wall, 0.01)
box((0.4, 2.6, 3.1), (wall_x - 0.2, -0.9, 1.55), render_wall, 0.01)
box((0.4, 6.9, 0.55), (wall_x - 0.2, 3.85, 2.83), render_wall, 0.01)
for k in range(62):
    y = -2.15 + k * 0.042
    box((0.03, 0.034, 3.02), (wall_x + 0.016, y, 1.55), larch, 0.003, 0)
box((7.0, 14.6, 0.2), (wall_x - 2.9, 4.2, 3.2), dark, 0.01)
plane(wall_x - 6.4, -3.0, wall_x + 0.5, 11.4, 3.31, surface("roof", "8d897f", "5f5c54", 1, 12, 1, 0.02, 60))
for y in (0.42, 2.7, 4.98, 7.28):
    box((0.09, 0.06, 2.5), (wall_x - 0.12, y, 1.3), dark, 0.004, 0)
for z in (0.08, 2.52):
    box((0.09, 6.9, 0.07), (wall_x - 0.12, 3.85, z), dark, 0.004, 0)
glass = Nodes.new("glass")
glass.b.inputs["Base Color"].default_value = (0.9, 0.96, 0.95, 1)
glass.b.inputs["Roughness"].default_value, glass.b.inputs["Transmission Weight"].default_value, glass.b.inputs["IOR"].default_value = 0.0, 1, 1.45
pane = box((0.012, 6.8, 2.4), (wall_x - 0.12, 3.85, 1.3), glass.m, 0)
pane.visible_shadow = False
# комната за стеклом
inside = surface("inside", "cfc6b6", "bdb3a2", 0.9)
floor = surface("floor", "8a6240", "5e4028", 0.4, 2, 0.1, stretch=(0.4, 5, 1))
box((5.5, 7.4, 0.05), (wall_x - 3.0, 3.85, 0.03), floor, 0)
box((0.1, 7.4, 3), (wall_x - 5.6, 3.85, 1.5), inside, 0)
for y in (0.15, 7.55):
    box((5.5, 0.1, 3), (wall_x - 3.0, y, 1.5), inside, 0)
sofa = surface("sofa", "6f7a66", "59634f", 0.95, 6, 0.4)
box((0.9, 2.5, 0.42), (wall_x - 3.9, 4.6, 0.25), sofa, 0.06)
box((0.25, 2.5, 0.85), (wall_x - 4.3, 4.6, 0.45), sofa, 0.07)
for y in (1.9, 5.4):
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = pick(30, 15, 95, 130), (1, 0.62, 0.3), 0.16
    lamp.location = (wall_x - 2.6, y, 1.9)
    scene.collection.objects.link(lamp)
    bulb = Nodes.new("bulb")
    bulb.b.inputs["Emission Color"].default_value, bulb.b.inputs["Emission Strength"].default_value = (1, 0.66, 0.34, 1), pick(2, 1.5, 7, 8)
    lathe([(0.0001, 0.2), (0.12, 0.17), (0.17, 0.05), (0.15, -0.08), (0.0001, -0.12)], bulb.m, (wall_x - 2.6, y, 2.2), 40)

# --- Мебель и чаша с водой ---
linen = surface("linen", "e4dccb", "cfc5b2", 0.95, 8, 0.2)
folds = Sheet()
for k in range(90):
    x0, x1 = (0.05 * math.sin(q * 0.55) + 0.02 * math.sin(q * 1.3) for q in (k, k + 1))
    first = len(folds.v)
    folds.v += [Vector((x0, k * 0.013, 0)), Vector((x1, (k + 1) * 0.013, 0)), Vector((x1, (k + 1) * 0.013, 2.45)), Vector((x0, k * 0.013, 2.45))]
    folds.f.append((first, first + 1, first + 2, first + 3))
    folds.uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    folds.m.append(0)
curtain = folds.mesh("curtain", linen)
for y in (0.45, 6.05):
    put(curtain, (wall_x - 0.4, y, 0.06), 0)
rocks = sorted(scan("rock_moss_set_01", "rock_moss_set_01"), key=lambda d: d.name)
if WINTER:
    powder(rocks)
# --- Стриженое: купола и изгородь ---
domes = [(3.75, 2.5, 0.52), (4.55, 3.35, 0.4), (3.6, 5.6, 0.45), (-3.2, 6.8, 0.55), (-2.35, 7.3, 0.4), (0.75, 6.95, 0.5), (4.9, 7.6, 0.6), (-3.35, -1.0, 0.4), (2.35, 1.1, 0.42)]
made = {}
hedge(-4.2, 12.2, 9.6, 1.95)

if WINTER:
    snow(-3.56, -3.2, 8.2, 9.22, 0.032, 0.075)
    snow(-6.0, -3.2, -3.5, -0.02, 0.04, 0.075, top=2.9)
    ridge(-4.1, 12.2, 9.6, 1.95, 0.72)
    snow(-10.6, -3.1, -3.5, 11.5, 0.08, 0.09, 3)

rnd.seed(3)
for x, y, s, z in ((-2.5, -0.45, 0.34, 0), (3.45, 0.75, 0.4, 0), (3.95, 0.35, 0.28, 0), (2.6, 6.5, 0.36, 0)):
    put(rnd.choice(rocks), (x, y, z), None, s)

for x, y, r in domes:
    leaves, inner = made.setdefault(r, dome(r)) if r not in made else made[r]
    put(leaves, (x, y, r * 0.3), 0)
    put(inner, (x, y, r * 0.3), 0)
    if WINTER:
        cap(x, y, r * 0.3, r)

bowl = [(0.0001, 0.1), (0.3, 0.1), (0.52, 0.24), (0.6, 0.42), (0.585, 0.42), (0.5, 0.26), (0.0001, 0.2)]
lathe(bowl, steel, (1.85, 4.6, 0.03))
water = Nodes.new("water")
water.b.inputs["Base Color"].default_value = (0.5, 0.56, 0.6, 1) if WINTER else (0.008, 0.012, 0.01, 1)
water.b.inputs["Roughness"].default_value = 0.35 if WINTER else 0.02
ripple = water.add("Bump", Strength=0.08, Distance=0.01)
water.link(water.noise(6, 2), ripple.inputs["Height"])
water.link(ripple.outputs[0], water.b.inputs["Normal"])
lathe([(0.0001, 0.385), (0.578, 0.385)], water.m, (1.85, 4.6, 0.03))

if WINTER:
    lathe([(0.0001, 0.405), (0.3, 0.412), (0.5, 0.4), (0.56, 0.38)], snow_look(), (1.85, 4.6, 0.03))
    lathe([(0.578, 0.415), (0.584, 0.432), (0.592, 0.438), (0.6, 0.432), (0.604, 0.415)], snow_look(), (1.85, 4.6, 0.03))
for x, y, s in ((-3.6, 5.5, 1.25), (-3.05, 5.62, 0.85)):
    for mesh in scan("potted_plant_01", "potted_plant_01"):
        if WINTER:
            print("POT", mesh.name, [m.name for m in mesh.materials])
            bare(mesh)
        put(mesh, (x, y, 0.06), None, s)

for mesh in scan("outdoor_table_chair_set_01", "outdoor_table_chair_set_01"):
    o = put(mesh, (-0.7, 2.9, 0.06), 0.5)
if WINTER:
    snow(-1.6, 1.9, 0.3, 3.9, 0.015, 0.045, 0.4)

# --- Посадка: крупное сзади, низкое к краю ---
in_bed = lambda x, y: island(x, y) or (3.08 < x < 5.45 and -1.3 < y < 9.0) or (-4.0 < x < 3.1 and 6.1 < y < 9.0) or (-3.95 < x < -1.7 and -1.7 < y < -0.08)
near_dome = lambda x, y, gap=0.12: any(math.hypot(x - a, y - b) < r + gap for a, b, r in domes)
drop = 0.0
taken = []


def sow(shapes, spots, size=(0.85, 1.15), gap=0.0, tilt=0.06):
    rnd.seed(len(taken))
    for x, y in spots:
        if near_dome(x, y) or any(math.hypot(x - a, y - b) < gap for a, b in taken):
            continue
        taken.append((x, y))
        put(rnd.choice(shapes), (x, y, drop), None, rnd.uniform(*size), tilt)


def drift(cx, cy, rx, ry, count):
    """Пятно посадки: растения одного вида растут группой"""
    rnd.seed(f"{cx} {cy} {count}")
    out = []
    while len(out) < count:
        x, y = cx + rnd.gauss(0, rx), cy + rnd.gauss(0, ry)
        if in_bed(x, y):
            out.append((x, y))
    return out


misc, calam, low = tall_grass(), tall_grass("calamagrostis"), low_grass()
sow(misc, [(-3.6, 8.2), (-1.5, 8.0), (-0.8, 8.3), (1.7, 8.1), (2.4, 7.9), (3.2, 8.3), (5.0, 4.6), (5.1, 3.7), (4.9, 0.9), (4.5, -0.6)], (0.95, 1.2), 0.4)
sow(calam, drift(-0.6, 7.4, 0.7, 0.3, 7) + drift(4.6, 4.2, 0.35, 0.6, 6) + drift(2.0, 7.4, 0.5, 0.3, 5) + drift(4.4, 1.5, 0.3, 0.3, 4) + drift(-3.6, -0.5, 0.2, 0.3, 2) + drift(1.75, 1.3, 0.3, 0.2, 3), gap=0.3)
sow(spikes(), drift(-1.2, 6.6, 0.7, 0.2, 18) + drift(3.6, 4.0, 0.25, 0.5, 13) + drift(1.7, 6.6, 0.4, 0.2, 9) + drift(3.7, -0.3, 0.35, 0.4, 15) + drift(-2.5, -0.9, 0.35, 0.3, 12) + drift(1.3, 0.8, 0.3, 0.4, 14) + drift(4.6, 2.6, 0.4, 0.5, 14), gap=0.22)
sow(cones(), drift(0.0, 6.9, 0.8, 0.35, 13) + drift(4.2, 4.6, 0.4, 0.6, 9) + drift(3.9, 1.2, 0.35, 0.3, 7) + drift(4.2, -0.7, 0.4, 0.3, 8) + drift(1.9, 0.45, 0.4, 0.25, 10) + drift(4.5, 3.3, 0.4, 0.5, 9), gap=0.2)
sow(alliums(), drift(-0.8, 6.9, 1.3, 0.35, 30) + drift(4.0, 3.0, 0.45, 1.4, 28) + drift(2.2, 6.9, 0.5, 0.3, 10) + drift(-2.9, -0.7, 0.4, 0.3, 7) + drift(1.7, 0.9, 0.5, 0.45, 14), gap=0.09)
rnd.seed(7)
edge = [(3.22 + rnd.uniform(-0.04, 0.08), -1.1 + k * 0.27) for k in range(27)] + [(-3.8 + k * 0.29, 6.25 + rnd.uniform(-0.05, 0.08)) for k in range(24)]
sow(low, edge + drift(4.4, 6.4, 0.6, 0.9, 30) + drift(0.5, 7.9, 2.0, 0.4, 26) + drift(4.4, -0.2, 0.6, 0.7, 18) + drift(-2.7, -0.9, 0.7, 0.4, 24) + drift(1.8, 0.8, 0.6, 0.5, 26) + drift(4.3, 2.2, 0.6, 1.6, 70) + drift(-0.8, 7.0, 1.6, 0.6, 50), (0.75, 1.1), 0.17)

fern = ferns()
rnd.seed(8)
shade = [(-3.8 + rnd.random() * 1.0, -0.25 - rnd.random() * 1.4) for _ in range(12)]
sow(fern, shade + [(4.35, 6.1), (3.4, 6.5), (3.6, 7.4), (4.2, 7.1), (3.35, 5.0), (3.4, 1.5), (4.0, 6.7), (2.8, 0.4), (2.75, 1.5), (4.6, 5.4), (5.0, 6.4)], (0.85, 1.25) if not WINTER else (0.6, 0.85), 0.24, 0.12)

if SEASON == "spring":
    sow(tulips(), drift(-1.6, 6.5, 0.9, 0.22, 24) + drift(3.5, 2.4, 0.25, 1.2, 26) + drift(1.3, 6.5, 0.7, 0.2, 14) + drift(-2.5, -0.6, 0.4, 0.3, 12) + drift(1.7, 0.6, 0.5, 0.35, 22), gap=0.13)

# --- Дерево на террасе и деревья за изгородью ---
main = tree("jacaranda_tree", "jacaranda_tree_LOD0")
put(main, (4.2, 6.4, -0.02), 2.1, 0.3)
far = tree("tree_small_02", "tree_small_02_LOD0")
for x, y, s in ((-5.5, 16, 1.9), (-1.6, 18.5, 2.3), (1.9, 15.5, 1.7), (5.2, 19, 2.4), (9.5, 15, 1.9), (13.5, 18, 2.4), (-10, 19, 2.4), (17, 24, 2.8), (2.5, 25, 2.9), (-6, 27, 3.0), (10, 28, 3.1)):
    put(far, (x, y, 0), None, s)

lawn(-4.2, -4.6, 10.5, 9.2, 0.085, lambda x, y: in_bed(x, y) or (x < 5.5 and y > -0.04) or (y > 4 and x > 9))
if SEASON == "autumn":
    def litter():
        while True:
            x, y = 3.4 - abs(rnd.gauss(0, 2.6)), rnd.uniform(0, 6) if rnd.random() < 0.6 else 6 - abs(rnd.gauss(0, 1.2))
            if -4 < x < 3 and 0 < y < 6:
                return x, y, 0.062
    fallen(650, litter)
    fallen(900, lambda: (rnd.uniform(3.1, 9.5), rnd.uniform(-3, 9), 0.07))

light(pick(0.6, 1.2, 0.3, 2.0))
if VIEW == "side":
    render("home", (-0.55, -3.3, 1.6), (0.1, 4.4, 0.92), 25, 6.4, 4.0)
else:
    render("home", (1.0, 3.6, 16.5), (1.0, 3.6, 0), 43)
