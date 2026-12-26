"""Дворик небольшого отеля. blender --background --python tools/court.py -- <папка> <сезон> <side|top> <выборки> [масштаб]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora import *  # noqa: F403

start()
stone = surface("stone", "b5a88f", "85795f", 0.7, 1.4, 0.45, 0.003, 90, photo="brushed_concrete_03")
trim = surface("trim", "cabda4", "a4977d", 0.8, 1.2, 0.3, 0.002, 90)
lime = surface("lime", "d8cbb4", "bba98c", 0.92, 0.7, 0.4, 0.003, 50, vary=0)
soil = surface("soil", *pick(("40342a", "261d16"), ("3b2f25", "231a14"), ("44352a", "281d15"), ("4a3f36", "2e2722")), 1, 5, 1, 0.03, 40)
moss = surface("moss", *pick(("6d8a34", "3f5722"), ("56742c", "33491d"), ("6a7434", "3f4a20"), ("5c6438", "3d4526")), 1, 6, 1, 0.02, 90)
paint = surface("paint", "35463b", "2a392f", 0.5, 2, 0.12, 0.001, 60)
black = surface("black", "1f2120", "151716", 0.45, 2, 0.1)

# --- Мощение и канал с водой ---
WEST, EAST, NORTH = -3.9, 3.9, 7.4
RILL = (0.35, 1.25, 0.72, 5.48)
in_bed = lambda x, y: x < -2.0 or x > 2.35 or y > 6.05
plane(-12, -8, 12, 16, -0.05, soil)
for row in range(18):
    y = -2.9 + row * 0.5
    x = -2.0 - (0.35 if row % 2 else 0)
    while x < 2.35:
        long = rnd.choice((0.6, 0.75, 0.9))
        a, b = max(-2.0, x), min(2.35, x + long)
        x += long
        for p, q in (((a, min(b, RILL[0])), (max(a, RILL[1]), b)) if 0.55 < y < 5.55 else ((a, b),)):
            if q - p > 0.06:
                box((q - p - 0.009, 0.491, 0.06), ((p + q) / 2, y + 0.25, 0.0 + rnd.uniform(-0.002, 0.002)), stone, 0.006, 0)
plane(-2.0, -2.9, 2.35, 6.1, -0.012, moss)
rx, ry = (RILL[0] + RILL[1]) / 2, (RILL[2] + RILL[3]) / 2
for size, at in (((0.12, 4.76, 0.1), (RILL[0] + 0.06, ry, 0.025)), ((0.12, 4.76, 0.1), (RILL[1] - 0.06, ry, 0.025)), ((0.9, 0.12, 0.1), (rx, RILL[2] - 0.06, 0.025)), ((0.9, 0.12, 0.1), (rx, RILL[3] + 0.06, 0.025))):
    box(size, at, trim, 0.008, 0)
plane(RILL[0], RILL[2], RILL[1], RILL[3], -0.011, black)
water = Nodes.new("water")
water.b.inputs["Base Color"].default_value = (0.42, 0.48, 0.52, 1) if WINTER else (0.006, 0.01, 0.008, 1)
water.b.inputs["Roughness"].default_value = 0.3 if WINTER else 0.015
ripple = water.add("Bump", Strength=0.1, Distance=0.01)
water.link(water.noise(9, 2), ripple.inputs["Height"])
water.link(ripple.outputs[0], water.b.inputs["Normal"])
plane(RILL[0] + 0.1, RILL[2], RILL[1] - 0.1, RILL[3], 0.03, water.m)

# --- Стены отеля: окна с настоящими откосами ---
glow = Nodes.new("glow")
glow.b.inputs["Base Color"].default_value = lin("241c14")
glow.b.inputs["Roughness"].default_value = 0.06
glow.b.inputs["Emission Color"].default_value = (1, 0.42, 0.13, 1)
glow.link(glow.math("MULTIPLY", glow.band(glow.noise(0.9, 2), 0.3, 0.7), pick(0.05, 0.03, 0.4, 0.55)), glow.b.inputs["Emission Strength"])


def wall(length, height, holes, at, turn):
    """Стена вдоль x лицом к −y; holes: (центр, низ, ширина, высота, дверь)"""
    parts, root = [], bpy.data.objects.new("wall", None)
    scene.collection.objects.link(root)
    xs = sorted({-length / 2, length / 2, *(c + s * w / 2 for c, _, w, _, _ in holes for s in (-1, 1))})
    zs = sorted({0, height, *(z for _, b, _, h, _ in holes for z in (b, b + h))})
    for i in range(len(xs) - 1):
        run = None
        for k in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
            solid = not any(abs(cx - c) < w / 2 and b < cz < b + h for c, b, w, h, _ in holes)
            if solid:
                run = (run[0] if run else zs[k], zs[k + 1])
            if run and (not solid or k == len(zs) - 2):
                parts.append(box((xs[i + 1] - xs[i], 0.35, run[1] - run[0]), (cx, 0.175, (run[0] + run[1]) / 2), lime, 0, 0))
                run = None
    for c, b, w, h, door in holes:
        parts.append(box((w, 0.02, h), (c, 0.24, b + h / 2), glow.m, 0, 0))
        for x in (c - w / 2 + 0.03, c, c + w / 2 - 0.03):
            parts.append(box((0.06, 0.05, h), (x, 0.21, b + h / 2), paint, 0.005, 0))
        for k in range(4 if door else 3):
            z = b + 0.03 + (h - 0.06) * k / (3 if door else 2)
            parts.append(box((w, 0.045, 0.05), (c, 0.21, z), paint, 0.005, 0))
        parts.append(box((w + 0.24, 0.42, 0.1), (c, 0.16, b - 0.05 if not door else 0.03), trim, 0.012, 0))
        parts.append(box((w + 0.3, 0.38, 0.2), (c, 0.16, b + h + 0.1), trim, 0.012, 0))
        if not door:
            for s in (-1, 1):
                parts.append(box((w / 2, 0.035, h), (c + s * (w * 0.76), -0.03, b + h / 2), paint, 0.006, 0))
                for k in range(int(h / 0.075) - 2):
                    parts.append(box((w / 2 - 0.12, 0.02, 0.05), (c + s * (w * 0.76), -0.052, b + 0.12 + k * 0.075), paint, 0.004, 0))
    parts.append(box((length, 0.5, 0.16), (0, 0.1, height + 0.05), trim, 0.02, 0))
    for p in parts:
        p.parent = root
    root.location, root.rotation_euler = at, (0, 0, turn)


wall(8.6, 6.4, [(-0.0, 0.05, 1.3, 2.5, True), (-2.4, 3.6, 1.0, 1.6, False), (0.0, 3.6, 1.0, 1.6, False), (2.4, 3.6, 1.0, 1.6, False)], (0, NORTH, 0), 0)
wall(11.0, 6.4, [(-3.6, 0.9, 1.0, 1.7, False), (-0.9, 0.9, 1.0, 1.7, False), (-3.6, 3.6, 1.0, 1.6, False), (-0.9, 3.6, 1.0, 1.6, False), (1.9, 3.6, 1.0, 1.6, False)], (WEST, 2.0, 0), math.pi / 2)
# справа низкая ограда, через неё приходит солнце
box((0.35, 11.0, 2.3), (EAST + 0.18, 2.0, 1.15), lime, 0.01, 0)
box((0.5, 11.0, 0.12), (EAST + 0.18, 2.0, 2.36), trim, 0.02, 0)
for x in (-0.95, 0.95):
    box((0.12, 0.14, 0.3), (x, NORTH - 0.09, 2.05), black, 0.01, 0)
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "POINT"))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = pick(6, 4, 26, 34), (1, 0.6, 0.3), 0.06
    lamp.location = (x, NORTH - 0.28, 2.05)
    scene.collection.objects.link(lamp)

# крыша отеля и дорожка за оградой: видны только сверху
tiles = surface("tiles", "98705c", "6f5042", 0.85, 2.5, 0.6, 0.01, 20)
for k in range(28):
    row = box((0.3, 13, 0.06), (-4.4 - k * 0.26, 2, 6.52 + k * 0.05), tiles, 0.015, 0)
    row.rotation_euler[1] = -0.32
plane(EAST + 0.3, -8, 14, 16, -0.03, surface("path", "b3aa99", "7d7567", 1, 12, 1, 0.015, 60))
rocks = sorted(scan("rock_moss_set_01", "rock_moss_set_01"), key=lambda d: d.name)
if WINTER:
    powder(rocks)
if WINTER:
    snow(-3.95, -2.9, 4.4, 7.4, 0.03, 0.06)
    snow(4.4, -3, 9, 9, 0.06, 0.07)
    snow(-12, -4, -4.3, 8.5, 0.06, 0.09, 5)

rnd.seed(3)
for x, y, s in ((-2.35, 0.9, 0.3), (-2.45, 3.6, 0.36), (2.65, 0.2, 0.32), (2.65, 5.0, 0.3), (-1.0, 6.5, 0.36), (-2.4, -0.9, 0.4)):
    put(rnd.choice(rocks), (x, y, -0.04), None, s)

for mesh in scan("outdoor_table_chair_set_01", "outdoor_table_chair_set_01"):
    put(mesh, (-0.95, 3.7, 0.03), 0.35)
if WINTER:
    snow(-1.9, 2.8, 0.1, 4.7, 0.015, 0.04, 0.4)

domes = [(-2.65, 2.3, 0.42), (2.85, 1.7, 0.45), (3.2, 5.7, 0.4), (-2.75, 5.9, 0.5)] + [(5.6, -2 + k * 1.25, 0.48) for k in range(9)]
for x, y, r in domes:
    leaves, inner = dome(r)
    put(leaves, (x, y, r * 0.25), 0)
    put(inner, (x, y, r * 0.25), 0)
    if WINTER:
        cap(x, y, r * 0.25, r)

# --- Посадка в тени: папоротники главные ---
taken = [(x, y, r + 0.1) for x, y, r in domes]


def sow(shapes, count, zone, size=(0.85, 1.15), gap=0.2, tilt=0.08):
    x0, y0, x1, y1 = zone
    rnd.seed(f"{zone} {count}")
    done, tries = 0, 0
    while done < count and tries < 4000:
        tries += 1
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if in_bed(x, y) and all(math.hypot(x - a, y - b) > max(gap, r) for a, b, r in taken):
            taken.append((x, y, 0))
            done += 1
            put(rnd.choice(shapes), (x, y, -0.03), None, rnd.uniform(*size), tilt)


left, right = (-3.75, -2.6, -2.12, 6.9), (2.45, -2.0, 3.75, 6.9)
fern, low, onion, sage, calam = ferns(), low_grass(), alliums(), spikes(), tall_grass("calamagrostis")
big, small = (1.25, 1.8) if not WINTER else (0.8, 1.1), (0.7, 1.1) if not WINTER else (0.45, 0.65)
back_l, back_r = (-2.0, 6.15, -0.85, 7.1), (0.85, 6.15, 2.3, 7.1)
for zone, n in ((left, 24), (right, 18), (back_l, 4), (back_r, 5)):
    sow(fern[:2], n, zone, big, 0.42, 0.14)
sow(calam, 5, (3.0, -1.5, 3.7, 6.5), (0.9, 1.1), 0.5)
sow(calam, 4, (-3.7, 0.0, -3.2, 6.5), (0.9, 1.1), 0.5)
for zone, n in ((left, 30), (right, 26), (back_l, 5), (back_r, 7)):
    sow(fern[2:], n, zone, small, 0.2, 0.14)
    sow(onion, n // 2, zone, (0.8, 1.05), 0.12)
    sow(low, n + 10, zone, (0.55, 0.9), 0.14)
sow(sage, 9, (2.45, 2.2, 3.1, 4.6), gap=0.22)
if SEASON == "spring":
    bulbs = tulips()
    for zone, n in ((left, 20), (right, 22), (back_l, 5), (back_r, 7)):
        sow(bulbs, n, zone, gap=0.13)

put(tree("tree_small_02", "tree_small_02_LOD0"), (-3.0, 4.75, -0.03), 1.1, 1.05)
if SEASON == "autumn":
    fallen(620, lambda: (min(2.3, -2.6 + abs(rnd.gauss(0, 2.2))), rnd.uniform(-2.5, 6.6), 0.04))

light(pick(0.6, 1.2, 0.3, 2.0))
if VIEW == "side":
    render("court", (0.55, -3.3, 1.6), (-0.12, 4.0, 1.18), 25, 6.6, 4.0)
else:
    render("court", (0, 2.95, 35.6), (0, 2.95, 0), 88)
