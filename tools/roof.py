"""Городская крыша. blender --background --python tools/roof.py -- <папка> <сезон> <side|top> <выборки> [масштаб]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora import *  # noqa: F403

start()
boards = surface("boards", "8f8375", "665b50", 0.65, 1.8, 0.35, 0.0015, 14, (0.35, 12, 6))
seat = surface("seat", "a5794f", "74502f", 0.6, 1.8, 0.3, 0.0015, 14, (0.35, 12, 12))
steel = surface("planter", "2f3a33", "232b26", 0.5, 2, 0.12, 0.001, 90)
clay = surface("clay", "b06a48", "8a4d33", 0.85, 4, 0.4, 0.002, 50)
soil = surface("soil", *pick(("4a3a2b", "2d2219"), ("453627", "2a2018"), ("4d3a28", "2e2117"), ("4a3f36", "2e2722")), 1, 5, 1, 0.03, 40)
gravel = surface("gravel", "a7a196", "5d5952", 1, 14, 1, 0.02, 70)
concrete = surface("concrete", "b3aea4", "8d887e", 0.7, 1.6, 0.35, 0.002, 120, photo="brushed_concrete_03")
black = surface("black", "1f2120", "151716", 0.45, 2, 0.1)

# --- Настил ---
box((9.6, 10.4, 0.3), (0, 1.7, -0.22), gravel, 0.01)
for row in range(56):
    x = -3.6
    while x < 3.6:
        long = min(rnd.choice((1.8, 2.4, 3.0)), 3.6 - x)
        box((long - 0.004, 0.139, 0.028), (x + long / 2, -2.4 + row * 0.147, 0.016 + rnd.uniform(-0.0008, 0.0008)), boards, 0.003, 0)
        x += long

# --- Кашпо: ящик без верха, внутри земля ---
planters = []


def planter(x0, y0, x1, y1, h):
    w, cx, cy = 0.012, (x0 + x1) / 2, (y0 + y1) / 2
    for size, at in (((x1 - x0, w, h), (cx, y0, 0)), ((x1 - x0, w, h), (cx, y1, 0)), ((w, y1 - y0, h), (x0, cy, 0)), ((w, y1 - y0, h), (x1, cy, 0))):
        box(size, (at[0], at[1], 0.03 + h / 2), steel, 0.003, 0)
    box((x1 - x0 - 0.02, y1 - y0 - 0.02, 0.05), (cx, cy, h - 0.045), soil, 0)
    planters.append((x0, y0, x1, y1, h - 0.02))


planter(-3.55, 4.95, -0.95, 5.65, 0.6)
planter(1.0, 4.95, 3.55, 5.65, 0.6)
planter(2.85, 1.5, 3.55, 4.85, 0.6)
planter(2.35, -1.2, 3.55, 0.35, 0.42)
planter(-3.55, 2.6, -2.75, 4.85, 0.75)

# --- Скамья между кашпо ---
for k in range(5):
    box((1.88, 0.105, 0.04), (0.025, 5.0 + k * 0.115, 0.45), seat, 0.006, 0)
for k in range(3):
    box((1.88, 0.03, 0.105), (0.025, 5.6 + k * 0.012, 0.58 + k * 0.125), seat, 0.006, 0)
for x in (-0.8, 0.85):
    box((0.05, 0.55, 0.4), (x, 5.25, 0.23), black, 0.004, 0)

# --- Кирпичная надстройка слева ---
brick = Nodes.new("brick")
where = brick.add("SeparateXYZ")
brick.link(brick.add("NewGeometry").outputs["Position"], where.inputs[0])
flat = brick.add("CombineXYZ")
brick.link(brick.math("ADD", where.outputs["X"], where.outputs["Y"]), flat.inputs["X"])
brick.link(where.outputs["Z"], flat.inputs["Y"])
wall = brick.add("TexBrick", **{"Scale": 1.0, "Brick Width": 0.25, "Row Height": 0.075, "Mortar Size": 0.005, "Mortar Smooth": 0.3, "Color1": lin("8f5a42"), "Color2": lin("6d4433"), "Mortar": lin("a39a8c")})
brick.link(flat.outputs[0], wall.inputs["Vector"])
brick.link(brick.mix(brick.math("MULTIPLY", brick.noise(24, 5), 0.5), wall.outputs["Color"], lin("4d3228")), brick.b.inputs["Base Color"])
brick.b.inputs["Roughness"].default_value = 0.9
rough = brick.add("Bump", Strength=0.6, Distance=0.006)
brick.link(brick.math("SUBTRACT", brick.math("MULTIPLY", brick.noise(90, 4), 0.35), wall.outputs["Fac"]), rough.inputs["Height"])
brick.link(rough.outputs[0], brick.b.inputs["Normal"])
box((2.4, 4.9, 3.0), (-4.85, 0.0, 1.5), brick.m, 0.004, 0)
box((2.6, 5.1, 0.1), (-4.85, 0.0, 3.05), concrete, 0.006, 0)

# --- Город: дома с окнами, свет в окнах осенью и зимой ---
def facade(base, dark, wide, tall):
    n = Nodes.new("facade")
    at = n.add("TexCoord").outputs["Object"]
    s = n.add("SeparateXYZ")
    n.link(at, s.inputs[0])
    side = n.add("SeparateXYZ")
    n.link(n.add("NewGeometry").outputs["Normal"], side.inputs[0])
    along = n.mix(n.math("GREATER_THAN", n.math("ABSOLUTE", side.outputs["X"]), 0.5), s.outputs["X"], s.outputs["Y"])
    u, v = n.math("DIVIDE", along, wide), n.math("DIVIDE", s.outputs["Z"], tall)
    fu, fv = n.math("FRACT", n.math("ADD", u, 100)), n.math("FRACT", n.math("ADD", v, 100))
    inside = lambda f, a, b: n.math("MULTIPLY", n.math("GREATER_THAN", f, a), n.math("LESS_THAN", f, b))
    hole = n.math("MULTIPLY", inside(fu, 0.27, 0.73), inside(fv, 0.24, 0.82))
    hole = n.math("MULTIPLY", hole, n.math("LESS_THAN", n.math("ABSOLUTE", side.outputs["Z"]), 0.5))
    frame = n.math("MULTIPLY", hole, n.math("SUBTRACT", 1, n.math("MAXIMUM", inside(fu, 0.485, 0.515), n.math("MAXIMUM", inside(fv, 0.55, 0.575), n.math("SUBTRACT", 1, n.math("MULTIPLY", inside(fu, 0.29, 0.71), inside(fv, 0.26, 0.8)))))))
    cell = n.add("CombineXYZ")
    n.link(n.math("FLOOR", n.math("ADD", u, 100)), cell.inputs["X"])
    n.link(n.math("FLOOR", n.math("ADD", v, 100)), cell.inputs["Y"])
    n.link(n.add("ObjectInfo").outputs["Random"], cell.inputs["Z"])
    luck = n.add("TexWhiteNoise")
    n.link(cell.outputs[0], luck.inputs["Vector"])
    skin = n.mix(n.noise(0.5, 6), lin(base), lin(dark))
    skin = n.mix(hole, skin, lin("d8d4ca"))
    n.link(n.mix(frame, skin, n.mix(luck.outputs[0], lin("1a2124"), lin("4a5355"))), n.b.inputs["Base Color"])
    n.link(n.math("SUBTRACT", 0.9, n.math("MULTIPLY", frame, 0.82)), n.b.inputs["Roughness"])
    n.b.inputs["Emission Color"].default_value = (1, 0.42, 0.13, 1)
    lit = n.math("GREATER_THAN", luck.outputs[0], pick(2, 2, 0.86, 0.7))
    n.link(n.math("MULTIPLY", n.math("MULTIPLY", frame, lit), pick(0, 0, 0.4, 0.5)), n.b.inputs["Emission Strength"])
    b = n.add("Bump", Strength=1, Distance=0.12)
    n.link(n.math("SUBTRACT", 1, hole), b.inputs["Height"])
    n.link(b.outputs[0], n.b.inputs["Normal"])
    return n.m


skins = [facade(*c) for c in (("94705f", "6f5246", 2.6, 3.3), ("cdbfa6", "a89a82", 2.9, 3.6), ("7f5a4c", "5c4137", 2.4, 3.2), ("d9d3c6", "b5aea0", 3.1, 3.4), ("9c9384", "777063", 2.7, 3.5))]
top = snow_look() if WINTER else surface("tar", "77736b", "4f4c47", 1, 0.6, 0.6, 0.02, 12)
stone = surface("ledge", "c9c0af", "a2998a", 0.85, 1, 0.2)
plane(-300, -200, 300, 500, -21, surface("asphalt", *(("d5d8dc", "b4b8bd") if WINTER else ("5a5a58", "444442")), 1, 0.3))


def house(x, y, w, d, z):
    """z — высота крыши относительно нашей террасы"""
    h = z + 21
    box((w, d, h), (x, y, z - h / 2), rnd.choice(skins), 0, 0)
    box((w + 0.7, d + 0.7, 0.45), (x, y, z), stone, 0.05, 0)
    box((w - 0.6, d - 0.6, 0.1), (x, y, z + 0.2), top, 0, 0)
    for _ in range(rnd.randint(1, 3)):
        a, b = x + rnd.uniform(-0.3, 0.3) * w, y + rnd.uniform(-0.3, 0.3) * d
        s = rnd.uniform(1.2, 3)
        box((s, s * 0.8, s * 0.9), (a, b, z + s * 0.45), rnd.choice((stone, skins[0], black)), 0.03, 0)
    for _ in range(rnd.randint(1, 4)):
        a, b = x + rnd.uniform(-0.42, 0.42) * w, y + rnd.uniform(-0.42, 0.42) * d
        box((0.7, 0.45, 1.6), (a, b, z + 0.8), rnd.choice((skins[2], stone)), 0.02, 0)


y = 24.0
while y < 190:
    x = -y * 1.1 - 20 + rnd.uniform(0, 8)
    while x < y * 1.1 + 20:
        w, d = rnd.uniform(9, 19), rnd.uniform(9, 14)
        house(x + w / 2, y + d / 2, w, d, rnd.uniform(-8, 0.5) + max(0, y - 40) * 0.05 + (rnd.uniform(4, 16) if rnd.random() < 0.14 and y > 45 else 0))
        x += w + (rnd.uniform(6, 9) if rnd.random() < 0.25 else 0.3)
    y += rnd.uniform(17, 23)
for x, y, w, d, z in ((-12.4, 9.6, 13, 9.6, -3.2), (12.6, 6.5, 13, 14, -4.2), (12.6, -8.5, 13, 14, -3), (-13.4, -3.4, 13, 14, -3.6)):
    house(x, y, w, d, z)
box((9.6, 10.4, 21), (0, 1.7, -10.9), skins[0], 0, 0)

if WINTER:
    snow(-3.62, -2.5, 4.7, 6.8, 0.03, 0.07)
    snow(-6.2, -2.6, -3.55, 2.6, 0.07, 0.09, 2)

# --- Ограждение: стекло и поручень ---
glass = Nodes.new("glass")
glass.b.inputs["Base Color"].default_value = (0.93, 0.98, 0.96, 1)
glass.b.inputs["Roughness"].default_value, glass.b.inputs["Transmission Weight"].default_value, glass.b.inputs["IOR"].default_value = 0.0, 1, 1.45
for k in range(6):
    box((1.36, 0.012, 1.05), (-3.55 + 0.7 + k * 1.42, 5.95, 0.6), glass.m, 0, 0).visible_shadow = False
    box((0.012, 1.36, 1.05), (3.85, -1.8 + k * 1.42, 0.6), glass.m, 0, 0).visible_shadow = False
for size, at in (((8.6, 0.045, 0.045), (-0.4, 5.95, 1.15)), ((0.045, 8.5, 0.045), (3.85, 1.7, 1.15))):
    box(size, at, black, 0.008, 0)
    if WINTER:
        box(tuple(s * (0.9 if s < 1 else 1) for s in size), (at[0], at[1], at[2] + 0.032), snow_look(), 0.015, 0)
for k in range(7):
    box((0.04, 0.04, 1.2), (-3.57 + k * 1.42, 5.95, 0.56), black, 0.004, 0)
    box((0.04, 0.04, 1.2), (3.85, -2.5 + k * 1.42, 0.56), black, 0.004, 0)

# --- Стол, подушки, глиняные вазоны ---
TABLE = (0.35, 3.35, 0.03)
lathe([(0.0001, 0.0), (0.2, 0.0), (0.17, 0.05), (0.13, 0.2), (0.17, 0.33), (0.42, 0.36), (0.43, 0.372), (0.43, 0.4), (0.42, 0.41), (0.0001, 0.41)], concrete, TABLE)
if WINTER:
    lathe([(0.0001, 0.47), (0.25, 0.468), (0.37, 0.455), (0.415, 0.43), (0.425, 0.405)], snow_look(), TABLE)
else:
    linen = surface("linen", "d8cdb8", "bfb39c", 0.95, 8, 0.3, 0.001, 300)
    rust = surface("rust", "a4583a", "864630", 0.95, 8, 0.3, 0.001, 300)
    box((1.8, 0.52, 0.09), (0.025, 5.22, 0.515), linen, 0.04, 0)
    for x, m in ((-0.6, rust), (-0.18, linen), (0.68, rust)):
        o = box((0.42, 0.13, 0.4), (x, 5.45, 0.74), m, 0.06, rnd.uniform(-0.12, 0.12))
        o.rotation_euler[0] = -0.25
    for x, y, r in ((0.2, 3.3, 0.04), (0.5, 3.45, 0.036)):
        lathe([(0.0001, 0.0), (r * 0.8, 0.0), (r, 0.03), (r, 0.09), (r * 0.92, 0.09), (r * 0.9, 0.02), (0.0001, 0.015)], clay, (x, y, 0.44), 40)

pot = [(0.0001, 0.0), (0.2, 0.0), (0.3, 0.2), (0.34, 0.42), (0.36, 0.43), (0.36, 0.47), (0.31, 0.47), (0.3, 0.38), (0.0001, 0.38)]
domes = [(-2.35, 1.95, 1.0, 0.3), (-3.05, 1.2, 1.25, 0.36), (-3.0, 0.2, 0.85, 0.26)]
for x, y, s, r in domes:
    o = lathe(pot, clay, (x, y, 0.03))
    o.scale = (s,) * 3
    leaves, inner = dome(r)
    z = 0.03 + 0.47 * s + r * 0.35
    put(leaves, (x, y, z), 0)
    put(inner, (x, y, z), 0)
    if WINTER:
        cap(x, y, z, r)

# --- Гирлянда ---
bulb = Nodes.new("bulb")
bulb.b.inputs["Emission Color"].default_value, bulb.b.inputs["Emission Strength"].default_value = (1, 0.5, 0.18, 1), pick(2, 1.5, 5, 6)
wire, ball = Sheet(), None
posts = [(-3.68, 2.3, 2.75), (-3.45, 5.75, 2.7), (3.7, 5.75, 2.7), (3.7, 1.2, 2.7)]
for x, y, z in posts[1:]:
    box((0.05, 0.05, z), (x, y, z / 2), black, 0.005, 0)
for a, b in ((0, 2), (1, 3), (1, 2)):
    a, b = Vector(posts[a]), Vector(posts[b])
    line = [a.lerp(b, k / 40) - Vector((0, 0, 0.42 * 4 * (k / 40) * (1 - k / 40))) for k in range(41)]
    for k in range(40):
        wire.rod(line[k], line[k + 1], 0.004, 0, 5)
    for k in range(3, 40, 4):
        ball = lathe([(0.0001, 0.0), (0.014, -0.004), (0.016, -0.03), (0.03, -0.06), (0.032, -0.08), (0.02, -0.105), (0.0001, -0.112)], bulb.m, line[k], 16)
        ball.visible_shadow = False
put(wire.mesh("wire", black), (0, 0, 0), 0)

# --- Посадка ---
def sow(shapes, box_at, count, size=(0.8, 1.1), gap=0.12, inset=0.12, tilt=0.06):
    x0, y0, x1, y1, z = planters[box_at]
    rnd.seed(f"{box_at} {count}")
    placed, tries = [], 0
    while len(placed) < count and tries < 3000:
        tries += 1
        x, y = rnd.uniform(x0 + inset, x1 - inset), rnd.uniform(y0 + inset, y1 - inset)
        if all(math.hypot(x - a, y - b) >= gap for a, b in placed):
            placed.append((x, y))
            put(rnd.choice(shapes), (x, y, z), None, rnd.uniform(*size), tilt)


misc, calam, low, sage, cone, onion, fern = tall_grass(), tall_grass("calamagrostis"), low_grass(), spikes(), cones(), alliums(), ferns()
sow(calam, 0, 7, (0.9, 1.15), 0.3)
sow(misc, 1, 4, (0.75, 0.9), 0.45)
sow(calam, 2, 7, (0.85, 1.05), 0.35)
for k, (s, c, o, l) in enumerate(((9, 5, 9, 16), (9, 6, 8, 16), (12, 8, 12, 22), (12, 7, 12, 18))):
    sow(sage, k, s, gap=0.2)
    sow(cone, k, c, gap=0.25)
    sow(onion, k, o, (0.75, 1.0), 0.14)
    sow(low, k, l, (0.75, 1.05), 0.16, 0.05)
sow(calam, 3, 2, (0.8, 0.9), 0.4)
sow(fern, 4, 9, (0.75, 1.05) if not WINTER else (0.5, 0.7), 0.24, 0.15, 0.12)
sow(low, 4, 10, (0.8, 1.1), 0.18, 0.06)
if SEASON == "spring":
    bulbs = tulips()
    for k, c in enumerate((16, 16, 20, 20)):
        sow(bulbs, k, c, gap=0.13)

small = tree("tree_small_02", "tree_small_02_LOD0")
put(small, (-3.15, 3.7, 0.7), 0.6, 0.62)
put(small, (2.95, 5.3, 0.55), 2.6, 0.52)
if SEASON == "autumn":
    fallen(320, lambda: (rnd.uniform(-3.5, 3.4) if rnd.random() < 0.4 else max(-2.7, -2.7 + abs(rnd.gauss(0, 1.3))), rnd.uniform(0, 4.9), 0.034))

light(pick(0.6, 1.2, 0.3, 2.0))
if VIEW == "side":
    render("roof", (-0.7, -1.75, 1.6), (0.12, 4.0, 1.0), 23, 5.6, 4.0)
else:
    render("roof", (0, 1.9, 35.7), (0, 1.9, 0), 86)
