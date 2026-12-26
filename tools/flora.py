"""Общее для террас: сезон, растения, снег, свет. Единица — метр, z вверх"""
import math
import os
import random
import sys
import bpy
from mathutils import Euler, Matrix, Vector, noise

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SEASON, VIEW, SAMPLES = argv[0], argv[1], argv[2], int(argv[3])
SCALE = float(argv[4]) if len(argv) > 4 else 1
rnd = random.Random(11)
scene = bpy.context.scene


def pick(spring, summer, autumn, winter):
    return {"spring": spring, "summer": summer, "autumn": autumn, "winter": winter}[SEASON]


WINTER = SEASON == "winter"


def lin(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*(f(int(h[k:k + 2], 16) / 255) for k in (0, 2, 4)), 1)


def start():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r, c = scene.render, scene.cycles
    r.engine = "CYCLES"
    c.samples, c.use_denoising, c.use_adaptive_sampling, c.adaptive_threshold = SAMPLES, True, True, 0.02
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 8, 3, 3, 6, 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = pick(0.75, 0.75, 1.05, 0.7)
    r.image_settings.file_format = "PNG"


# ---------- Узлы ----------
class Nodes:
    def __init__(self, material):
        self.m, self.t = material, material.node_tree
        self.b = next((n for n in self.t.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)

    @classmethod
    def new(cls, name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        return cls(m)

    def add(self, kind, **props):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            if k in n.inputs:
                n.inputs[k].default_value = v
            else:
                setattr(n, k, v)
        return n

    def link(self, a, b):
        self.t.links.new(a, b)

    def put(self, value, socket):
        if hasattr(value, "is_linked"):
            self.link(value, socket)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0):
        n = self.add("Math", operation=op)
        self.put(a, n.inputs[0])
        self.put(b, n.inputs[1])
        return n.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.add("MixRGB", blend_type=blend)
        for v, k in ((fac, "Fac"), (a, "Color1"), (b, "Color2")):
            self.put(v, n.inputs[k])
        return n.outputs[0]

    def band(self, v, a, b):
        n = self.add("MapRange", **{"From Min": a, "From Max": b})
        self.link(v, n.inputs["Value"])
        return n.outputs[0]

    def noise(self, scale, detail=4, at=None):
        n = self.add("TexNoise", Scale=scale, Detail=detail)
        self.link(at or self.add("NewGeometry").outputs["Position"], n.inputs["Vector"])
        return n.outputs[0]

    def up(self):
        s = self.add("SeparateXYZ")
        self.link(self.add("NewGeometry").outputs["Normal"], s.inputs[0])
        return self.math("ABSOLUTE", s.outputs["Z"])

    def frost(self, color, amount):
        """Иней и снежная пыль: гуще на том, что смотрит вверх"""
        fac = self.math("MULTIPLY", self.band(self.math("ADD", self.math("MULTIPLY", self.up(), 0.6), self.noise(26, 3)), 0.55, 1.05), amount)
        return self.mix(fac, color, (0.86, 0.9, 0.95, 1))


def leafy(name, base, tip, rough=0.55, through=0.35, vary=0.12, frost=0.0):
    """Лист: от основания к кончику по UV, у каждого свой оттенок, на просвет светится"""
    n = Nodes.new(name)
    uv = n.add("SeparateXYZ")
    n.link(n.add("TexCoord").outputs["UV"], uv.inputs[0])
    color = n.mix(uv.outputs["Y"], lin(base), lin(tip))
    hue = n.add("HueSaturation")
    geo = n.add("NewGeometry").outputs["Random Per Island"]
    obj = n.add("ObjectInfo").outputs["Random"]
    n.link(n.math("ADD", 0.5 - vary * 0.16, n.math("MULTIPLY", obj, vary * 0.32)), hue.inputs["Hue"])
    n.link(n.math("ADD", 1 - vary * 2, n.math("MULTIPLY", geo, vary * 4)), hue.inputs["Value"])
    n.link(color, hue.inputs["Color"])
    color = hue.outputs[0]
    if frost:
        color = n.frost(color, frost)
    n.link(color, n.b.inputs["Base Color"])
    n.b.inputs["Roughness"].default_value = rough
    glow = n.add("BsdfTranslucent")
    n.link(color, glow.inputs["Color"])
    mix = n.add("MixShader")
    mix.inputs[0].default_value = through
    n.link(n.b.outputs[0], mix.inputs[1])
    n.link(glow.outputs[0], mix.inputs[2])
    n.link(mix.outputs[0], n.t.nodes["Material Output"].inputs["Surface"])
    return n.m


def surface(name, base, dark, rough=0.7, scale=3.0, bump=0.3, depth=0.004, fine=70.0, stretch=(1, 1, 1), metal=0.0, frost=0.0, world=True, photo=None, vary=1.0):
    n = Nodes.new(name)
    at = n.add("NewGeometry").outputs["Position"] if world else n.add("TexCoord").outputs["Object"]
    m = n.add("Mapping")
    m.inputs["Scale"].default_value = stretch
    n.link(at, m.inputs["Vector"])
    shift = n.add("VectorMath", operation="ADD")
    n.link(m.outputs[0], shift.inputs[0])
    n.link(n.math("MULTIPLY", n.add("ObjectInfo").outputs["Random"], vary), shift.inputs[1])
    big, small = n.noise(scale, 6, shift.outputs[0]), n.noise(fine, 4, shift.outputs[0])
    tone = n.add("HueSaturation")
    n.link(n.math("ADD", 1 - 0.14 * vary, n.math("MULTIPLY", n.add("ObjectInfo").outputs["Random"], 0.28 * vary)), tone.inputs["Value"])
    n.link(n.mix(n.band(big, 0.35, 0.68), lin(dark), lin(base)), tone.inputs["Color"])
    color = n.mix(n.math("MULTIPLY", n.band(small, 0.4, 0.75), 0.25), tone.outputs[0], lin(dark))
    if photo:
        # скан даёт поры и пятна, цвет остаётся наш
        path = next(f"{ASSETS}/{photo}/textures/{f}" for f in os.listdir(f"{ASSETS}/{photo}/textures") if "_diff_" in f)
        image = n.add("TexImage", image=bpy.data.images.load(path, check_existing=True), projection="BOX")
        n.link(shift.outputs[0], image.inputs[0])
        grey = n.add("RGBToBW")
        n.link(image.outputs[0], grey.inputs[0])
        color = n.mix(0.75, color, n.math("ADD", 0.25, n.math("MULTIPLY", grey.outputs[0], 2.4)), "MULTIPLY")
        small = n.math("ADD", small, grey.outputs[0])
    n.link(n.frost(color, frost) if frost else color, n.b.inputs["Base Color"])
    b = n.add("Bump", Strength=bump, Distance=depth)
    n.link(n.math("ADD", n.math("MULTIPLY", big, 0.6), small), b.inputs["Height"])
    n.link(b.outputs[0], n.b.inputs["Normal"])
    n.b.inputs["Roughness"].default_value, n.b.inputs["Metallic"].default_value = rough, metal
    return n.m


# ---------- Геометрия ----------
class Sheet:
    """Копит полоски и лепестки в одну сетку с UV"""

    def __init__(self):
        self.v, self.f, self.uv, self.m = [], [], [], []

    def strip(self, at, heading, length, lean, droop, width, seg=6, slot=0, taper=1.0):
        """Лист злака: растёт вверх, к кончику клонится"""
        side = Vector((-math.sin(heading), math.cos(heading), 0))
        out = Vector((math.cos(heading), math.sin(heading), 0))
        p, pitch, first = Vector(at), lean, len(self.v)
        for k in range(seg + 1):
            t = k / seg
            w = width * (min(1, 0.45 + t * 3) * (1 - t ** 2.2 * taper)) / 2 + 0.0002
            self.v += [p - side * w, p + side * w]
            if k < seg:
                a = first + 2 * k
                self.f.append((a, a + 1, a + 3, a + 2))
                self.uv += [(0, t), (1, t), (1, t + 1 / seg), (0, t + 1 / seg)]
                self.m.append(slot)
            pitch += droop / seg * (0.4 + 1.2 * t)
            p = p + (out * math.sin(pitch) + Vector((0, 0, math.cos(pitch)))) * (length / seg)
        return p, out * math.sin(pitch) + Vector((0, 0, math.cos(pitch)))

    def leaf(self, at, along, normal, length, width, slot=0, cup=0.18, v0=0.0, v1=1.0):
        along = Vector(along).normalized()
        side = along.cross(Vector(normal))
        side = side.normalized() if side.length > 1e-4 else along.orthogonal().normalized()
        up = side.cross(along)
        at, first = Vector(at), len(self.v)
        for t, w, z in ((0, 0.08, 0), (0.32, 0.88, 0.5), (0.66, 0.8, 0.5), (1, 0.03, -0.3)):
            c = at + along * (length * t) + up * (z * cup * length * 0.4)
            self.v += [c - side * (w * width / 2) + up * (cup * width * 0.4), c, c + side * (w * width / 2) + up * (cup * width * 0.4)]
        for k in range(3):
            a = first + 3 * k
            for j in (0, 1):
                self.f.append((a + j, a + j + 1, a + j + 4, a + j + 3))
                q = lambda s, t: (s / 2, v0 + (v1 - v0) * t / 3)
                self.uv += [q(j, k), q(j + 1, k), q(j + 1, k + 1), q(j, k + 1)]
                self.m.append(slot)

    def rod(self, a, b, r, slot=0, sides=5):
        a, b, first = Vector(a), Vector(b), len(self.v)
        z = (b - a).normalized()
        x = z.orthogonal().normalized()
        y = z.cross(x)
        for p, rr in ((a, r), (b, r * 0.8)):
            self.v += [p + (x * math.cos(k * math.tau / sides) + y * math.sin(k * math.tau / sides)) * rr for k in range(sides)]
        for k in range(sides):
            j = (k + 1) % sides
            self.f.append((first + k, first + j, first + sides + j, first + sides + k))
            self.uv += [(0, 0.1), (1, 0.1), (1, 0.6), (0, 0.6)]
            self.m.append(slot)

    def mesh(self, name, *materials):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", [c for p in self.uv for c in p])
        for m in materials:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.update()
        return me


def put(mesh, at, turn=None, size=1.0, tilt=0.0):
    o = bpy.data.objects.new(mesh.name, mesh)
    o.location = at
    # поворот зависит только от места: растение не сдвинется при смене сезона
    own = random.Random(f"{at[0]:.3f} {at[1]:.3f}")
    o.rotation_euler = (own.uniform(-tilt, tilt), own.uniform(-tilt, tilt), own.uniform(0, math.tau) if turn is None else turn)
    o.scale = (size,) * 3 if isinstance(size, (int, float)) else size
    scene.collection.objects.link(o)
    return o


def box(size, at, material, bevel=0.004, turn=0.0):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.6, affect="EDGES")
    me = bpy.data.meshes.new("box")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    return put(me, at, turn)


def lathe(points, material, at, segs=96):
    n, verts, faces = len(points), [], []
    for s in range(segs):
        a = math.tau * s / segs
        verts += [(r * math.cos(a), r * math.sin(a), z) for r, z in points]
        faces += [(s * n + k, ((s + 1) % segs) * n + k, ((s + 1) % segs) * n + k + 1, s * n + k + 1) for k in range(n - 1)]
    me = bpy.data.meshes.new("lathe")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.materials.append(material)
    return put(me, at, 0)


def plane(x0, y0, x1, y1, z, material, tile=1.0):
    me = bpy.data.meshes.new("plane")
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [c / tile for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)) for c in p])
    me.materials.append(material)
    return put(me, (0, 0, 0), 0)


# ---------- Сканы ----------
def scan(name, *wanted):
    """Сетки из файла Poly Haven; wanted — начала имён"""
    with bpy.data.libraries.load(f"{ASSETS}/{name}/{name}.blend") as (src, dst):
        dst.objects = [o for o in src.objects if o.startswith(wanted)]
    found = [o.data for o in dst.objects if o and o.type == "MESH"]
    for o in dst.objects:
        bpy.data.objects.remove(o)
    return found


def texture(name):
    with bpy.data.libraries.load(f"{ASSETS}/{name}/{name}.blend") as (src, dst):
        dst.materials = [name]
    return dst.materials[0]


def recolor(material, hue=0.5, sat=1.0, val=1.0, toward=None, amount=0.0, keep=1.0, vary=0.0, frost=0.0):
    """Перекрашивает скан под сезон; keep — доля оставшихся листьев"""
    n = Nodes(material)
    island = n.add("NewGeometry").outputs["Random Per Island"]
    for link in list(n.t.links):
        if link.from_node.bl_idname == "ShaderNodeTexImage" and link.to_socket.name in ("Base Color", "Diffuse"):
            source, target = link.from_socket, link.to_socket
            h = n.add("HueSaturation", Saturation=sat, Value=val)
            n.link(source, h.inputs["Color"])
            n.put(n.math("ADD", hue - vary / 2, n.math("MULTIPLY", island, vary)) if vary else hue, h.inputs["Hue"])
            color = h.outputs[0]
            if toward:
                grey = n.add("RGBToBW")
                n.link(color, grey.inputs[0])
                light = n.math("MULTIPLY", grey.outputs[0], 3.2)
                paint = n.mix(1.0, lin(toward[0]) if len(toward) == 1 else n.mix(island, lin(toward[0]), lin(toward[1])), light, "MULTIPLY")
                color = n.mix(amount, color, paint)
            if frost:
                color = n.frost(color, frost)
            n.link(color, target)
    if keep < 1:
        out = next(x for x in n.t.nodes if x.bl_idname == "ShaderNodeOutputMaterial" and x.is_active_output)
        old = out.inputs["Surface"].links[0].from_socket
        mix = n.add("MixShader")
        n.link(n.math("GREATER_THAN", island, keep), mix.inputs[0])
        n.link(old, mix.inputs[1])
        n.link(n.add("BsdfTransparent").outputs[0], mix.inputs[2])
        n.link(mix.outputs[0], out.inputs["Surface"])


def bare(mesh, word="leaves"):
    """Убирает листья вместе с их гранями"""
    import bmesh
    slot = [i for i, m in enumerate(mesh.materials) if m and word in m.name]
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in slot], context="FACES")
    bm.to_mesh(mesh)
    bm.free()


# ---------- Растения ----------
def tall_grass(kind="miscanthus"):
    """Высокий злак: весной короткая щётка, летом метёлки, осенью золото, зимой солома"""
    h = pick(0.42, 1.12, 1.3, 1.18) * (1 if kind == "miscanthus" else 0.72)
    base, tip = pick(("5f7a2c", "9bb04a"), ("3f5a26", "7f9350"), ("8a7a34", "d0a24c"), ("a48653", "d9bf8b"))
    blade = leafy("blade", base, tip, 0.5, 0.4, 0.1, 0.55 if WINTER else 0)
    plume = leafy("plume", *pick(("9bb04a", "b9c56a"), ("8d6f63", "c9a58f"), ("c79a62", "f0d9ae"), ("cdb083", "efe0c0")), 0.8, 0.5, 0.08, 0.7 if WINTER else 0)
    clumps = []
    for _ in range(4):
        s = Sheet()
        for _ in range(pick(210, 330, 310, 230)):
            a, r = rnd.uniform(0, math.tau), 0.11 * math.sqrt(rnd.random())
            s.strip((r * math.cos(a), r * math.sin(a), 0), a + rnd.gauss(0, 0.5), h * rnd.uniform(0.55, 1.05), rnd.uniform(0.02, 0.24), rnd.uniform(0.5, 1.7) * pick(0.5, 1, 1.1, 1.2), rnd.uniform(0.005, 0.009), 8)
        for _ in range(pick(0, 16, 26, 20)):
            a, r = rnd.uniform(0, math.tau), 0.08 * math.sqrt(rnd.random())
            length = h * rnd.uniform(1.12, 1.45)
            top, way = s.strip((r * math.cos(a), r * math.sin(a), 0), a, length, rnd.uniform(0.0, 0.12), rnd.uniform(0.05, 0.4), 0.0032, 6, 0, 0.2)
            size = rnd.uniform(0.2, 0.3) * (1 if kind == "miscanthus" else 0.75)
            for k in range(64):
                t = k / 64
                b = rnd.uniform(0, math.tau)
                s.strip(top - way * (size * (1 - t) * 0.92), b, size * rnd.uniform(0.2, 0.42) * (1 - t * 0.55), rnd.uniform(0.15, 0.5), rnd.uniform(0.3, 1.1), 0.0034, 3, 1)
        clumps.append(s.mesh("tall", blade, plume))
    return clumps


def low_grass():
    """Низкий злак подушкой: сеслерия"""
    base, tip = pick(("5d7d2f", "a5b956"), ("4a6a2c", "8fa552"), ("7d7a36", "c3a755"), ("8d8250", "cbbd88"))
    blade = leafy("low", base, tip, 0.5, 0.4, 0.12, 0.6 if WINTER else 0)
    out = []
    for _ in range(4):
        s = Sheet()
        for _ in range(380):
            a, r = rnd.uniform(0, math.tau), 0.09 * math.sqrt(rnd.random())
            s.strip((r * math.cos(a), r * math.sin(a), 0), a + rnd.gauss(0, 0.6), rnd.uniform(0.2, 0.42) * pick(0.8, 1, 1, 0.9), rnd.uniform(0.1, 0.5), rnd.uniform(0.7, 1.9), 0.0042, 6)
        out.append(s.mesh("low", blade))
    return out


def spikes():
    """Шалфей: летом фиолетовые свечи, потом тёмные сухие колосья"""
    leaf = leafy("sage", *pick(("4c6b35", "7f9c57"), ("48633a", "7c9360"), ("6a6338", "8f7d48"), ("4b3a29", "6b553c")), 0.7, 0.25, 0.12, 0.6 if WINTER else 0)
    bloom = leafy("sagebloom", *pick(("5a7a3c", "86a05a"), ("4b2a86", "8d6ad0"), ("5c4433", "7d5f45"), ("33251c", "54402f")), 0.7, 0.3, 0.12, 0.7 if WINTER else 0)
    out = []
    for _ in range(4):
        s = Sheet()
        for _ in range(pick(24, 40, 38, 26)):
            a, r = rnd.uniform(0, math.tau), 0.15 * math.sqrt(rnd.random())
            h, lean = rnd.uniform(0.34, 0.56) * pick(0.5, 1, 1, 0.9), r * 1.5
            foot = Vector((r * math.cos(a), r * math.sin(a), 0))
            way = Vector((math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)))
            s.rod(foot, foot + way * h, 0.0016, 0, 4)
            for k in range(pick(16, 12, 8, 3)):
                b, t = rnd.uniform(0, math.tau), rnd.uniform(0.02, 0.55)
                s.leaf(foot + way * h * t, (math.cos(b), math.sin(b), 0.5), (0, 0, 1), rnd.uniform(0.045, 0.08), 0.02, 0)
            for k in range(pick(0, 70, 60, 44)):
                t, b = 0.45 + 0.55 * k / 70, k * 2.4
                s.leaf(foot + way * h * t, (math.cos(b), math.sin(b), 0.45), (0, 0, 1), 0.0135 * (1.15 - 0.6 * (t - 0.45) / 0.55), 0.0065, 1)
        out.append(s.mesh("sage", leaf, bloom))
    return out


def alliums():
    """Декоративный лук: шары весной, сухие звёзды летом и осенью"""
    stem = leafy("alliumstem", *pick(("6f8f45", "86a35a"), ("8f8a55", "a99c66"), ("9a8353", "b39b69"), ("8b7650", "a8926a")), 0.6, 0.1, 0.05, 0.4 if WINTER else 0)
    star = leafy("alliumstar", *pick(("6d3f9e", "b48fdc"), ("a08d5e", "cbb887"), ("a98c5b", "cfb584"), ("a48d68", "d8c6a0")), 0.7, 0.35, 0.1, 0.7 if WINTER else 0)
    out = []
    for _ in range(4):
        s = Sheet()
        h, r = rnd.uniform(0.62, 0.86), rnd.uniform(0.045, 0.062)
        top = Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), h))
        s.rod((0, 0, 0), top, 0.0036, 0, 6)
        for k in range(190):
            z = 1 - 2 * (k + 0.5) / 190
            a = k * 2.39996
            d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            if k % 2:
                s.rod(top, top + d * r * 0.95, 0.0005, 0, 3)
            x, y = d.orthogonal().normalized(), None
            y = d.cross(x)
            for j in range(5):
                b = j * math.tau / 5 + k
                s.leaf(top + d * r, x * math.cos(b) + y * math.sin(b) + d * 0.35, d, 0.0105, 0.0042, 1)
        if SEASON == "spring":
            for k in range(5):
                s.strip((0, 0, 0), k * 1.26, 0.34, 0.25, 1.6, 0.03, 7, 0)
        out.append(s.mesh("allium", stem, star))
    return out


def cones():
    """Эхинацея: летом и осенью цветёт, зимой стоят чёрные шишки"""
    green = leafy("conestem", *pick(("5a7a3a", "7f9c55"), ("4d6b35", "728c4c"), ("6d6a38", "8c7a45"), ("3d2f22", "57442f")), 0.65, 0.2, 0.12, 0.5 if WINTER else 0)
    petal = leafy("conepetal", *pick(("c98aa8", "e0b4c8"), ("c4688f", "e7a9c0"), ("a8607c", "cf98a6"), ("4a3a2c", "5c4a38")), 0.6, 0.4, 0.08)
    heart = leafy("coneheart", *pick(("5a7a3a", "7f9c55"), ("5b2f14", "c06a22"), ("3f2413", "7d4a20"), ("1d1511", "3a2a20")), 0.8, 0.05, 0.1, 0.8 if WINTER else 0)
    out = []
    for _ in range(4):
        s = Sheet()
        for _ in range(pick(7, 9, 9, 8)):
            a, r = rnd.uniform(0, math.tau), 0.11 * math.sqrt(rnd.random())
            h = rnd.uniform(0.5, 0.82) * pick(0.35, 1, 1, 0.95)
            foot = Vector((r * math.cos(a), r * math.sin(a), 0))
            top = foot + Vector((math.cos(a) * r, math.sin(a) * r, h))
            s.rod(foot, top, 0.0024, 0, 5)
            for k in range(pick(9, 7, 6, 2)):
                b, t = rnd.uniform(0, math.tau), rnd.uniform(0.02, 0.7)
                s.leaf(foot.lerp(top, t), (math.cos(b), math.sin(b), 0.5), (0, 0, 1), rnd.uniform(0.08, 0.13), 0.03, 0)
            if SEASON == "spring":
                continue
            for k in range(90):
                t = (k + 0.5) / 90
                b, rr = k * 2.39996, 0.0165 * math.sqrt(1 - (1 - t) ** 2)
                d = Vector((math.cos(b) * rr, math.sin(b) * rr, 0.02 * (1 - t)))
                s.leaf(top + d, d.normalized() + Vector((0, 0, 0.8)), (0, 0, 1), 0.007, 0.0028, 2)
            for k in range(pick(0, 15, 12, 0)):
                b = k * math.tau / 15 + rnd.uniform(-0.1, 0.1)
                s.leaf(top + Vector((math.cos(b), math.sin(b), 0)) * 0.014, (math.cos(b), math.sin(b), rnd.uniform(-0.75, -0.25)), (0, 0, 1), rnd.uniform(0.036, 0.046), 0.0125, 1, 0.1)
        out.append(s.mesh("cone", green, petal, heart))
    return out


def tulips():
    """Белые тюльпаны, только весной"""
    green = leafy("tulipleaf", "55733f", "86a067", 0.5, 0.3, 0.08)
    white = leafy("tulippetal", "dfe3c4", "fbf8ef", 0.45, 0.5, 0.03)
    out = []
    for _ in range(4):
        s = Sheet()
        for _ in range(5):
            a, r = rnd.uniform(0, math.tau), 0.1 * math.sqrt(rnd.random())
            foot = Vector((r * math.cos(a), r * math.sin(a), 0))
            top = foot + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0.34, 0.46)))
            s.rod(foot, top, 0.0034, 0, 6)
            for k in range(3):
                s.strip(foot, a + k * 2.1, rnd.uniform(0.22, 0.32), 0.2, rnd.uniform(0.3, 0.9), 0.036, 6, 0)
            for k in range(6):
                b = k * math.tau / 6 + a
                d = Vector((math.cos(b), math.sin(b), 0))
                s.leaf(top + d * 0.008, d * (0.3 if k % 2 else 0.22) + Vector((0, 0, 1)), -d, 0.062, 0.04, 1, -0.5)
        out.append(s.mesh("tulip", green, white))
    return out


def clipped(points, look, length, width, core):
    """Стриженая зелень: листья по поверхности и тёмная середина"""
    s = Sheet()
    for p, n in points:
        d = (n + Vector((rnd.gauss(0, 0.55), rnd.gauss(0, 0.55), rnd.gauss(0.15, 0.5)))).normalized()
        s.leaf(p + n * rnd.uniform(-0.03, 0.014), d, n + Vector((rnd.gauss(0, 0.5), rnd.gauss(0, 0.5), 0.6)), length * rnd.uniform(0.7, 1.2), width * rnd.uniform(0.8, 1.15), 0)
    return s.mesh("clipped", look)


def dome(r, frost=0.35):
    look = leafy("box", *pick(("3f6126", "86a84a"), ("2c4a20", "58793a"), ("2f4a22", "5b7638"), ("2b4024", "4d6438")), 0.42, 0.2, 0.14, frost if WINTER else 0)
    core = surface("core", "141c0e", "0a0f07", 1)
    points = []
    for k in range(int(9500 * (r / 0.5) ** 2)):
        z, a = rnd.uniform(-0.35, 1), rnd.uniform(0, math.tau)
        q = math.sqrt(1 - z * z)
        n = Vector((q * math.cos(a), q * math.sin(a), z))
        points.append((Vector((n.x * r, n.y * r, n.z * r * 0.86)) * (1 + 0.025 * noise.noise(n * 3 + Vector((r * 9, 0, 0)))), n))
    leaves = clipped(points, look, 0.022, 0.012, core)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r * 0.965)
    bmesh.ops.scale(bm, vec=(1, 1, 0.86), verts=bm.verts)
    inner = bpy.data.meshes.new("core")
    bm.to_mesh(inner)
    bm.free()
    inner.materials.append(core)
    return leaves, inner


def hedge(x0, x1, y, height, deep=0.7):
    """Бук: зимой держит медный сухой лист"""
    look = leafy("beech", *pick(("5f8a2e", "a4c25a"), ("33551f", "5f8238"), ("8a5a22", "cf8f3a"), ("6b3f22", "a86c3e")), 0.5, 0.4, 0.18, 0.4 if WINTER else 0)
    core = surface("hedgecore", *pick(("1c2810", "10180a"), ("121c0c", "0a1006"), ("2a1c0e", "170f08"), ("2a1a10", "160e09")), 1)
    long = 2.0
    points = []
    for _ in range(int(pick(1150, 1500, 1350, 1100) * long * (height + deep))):
        u = rnd.uniform(-long / 2, long / 2)
        k = rnd.uniform(0, height + deep)
        p, n = (Vector((u, -deep / 2, k)), Vector((0, -1, 0))) if k < height else (Vector((u, k - height - deep / 2, height)), Vector((0, 0, 1)))
        points.append((p + n * 0.06 * noise.noise(p * 2.2), n))
    mesh = clipped(points, look, 0.062, 0.038, core)
    x = x0
    while x < x1:
        put(mesh, (x + long / 2, y, 0), 0, (rnd.choice((-1, 1)), 1, 1))
        x += long * 0.985
    # середина чуть выше листвы переднего края: иначе под верхним рядом просвечивает небо
    return box((x - x0, deep - 0.08, height + 0.02), ((x0 + x) / 2, y, height / 2 + 0.01), core, 0)


def ferns():
    found = scan("fern_02", "fern_02_")
    kw = pick(dict(hue=0.47, sat=1.05, val=1.5), dict(val=1.15), dict(toward=("b06a24", "d79a3c"), amount=0.75, val=1.2), dict(toward=("7a4a26", "9c6a3a"), amount=0.9, frost=0.55))
    for m in {m for d in found for m in d.materials}:
        recolor(m, vary=0.02, **kw)
    return sorted(found, key=lambda d: -len(d.polygons))


def tree(name, prefix, **over):
    """Дерево из скана: весной редкий светлый лист, осенью золото, зимой голые ветки"""
    mesh = scan(name, prefix)[0]
    if WINTER:
        bare(mesh)
    for m in mesh.materials:
        if m and "leaves" in m.name and not WINTER:
            recolor(m, **{**pick(dict(hue=0.515, sat=0.95, val=2.0, keep=0.4, vary=0.03), dict(hue=0.49, val=1.2, vary=0.03), dict(toward=("c9801f", "e6b93a"), amount=0.88, val=1.25, keep=0.72), {}), **over})
        elif m and WINTER:
            recolor(m, frost=0.5)
    return mesh


def lawn(x0, y0, x1, y1, gap=0.13, skip=lambda x, y: False):
    clumps = scan("grass_medium_01", *(f"grass_medium_01_{k}_LOD1" for k in ("large_a", "large_b", "large_c", "mid_a", "mid_b")))
    for m in {m for d in clumps for m in d.materials}:
        recolor(m, **pick(dict(hue=0.48, sat=1.1, val=1.6), dict(hue=0.485, val=3.0), dict(hue=0.47, sat=0.8, val=2.8), dict(toward=("8c8a58",), amount=0.5, frost=0.9)))
    rnd.seed(5)
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            px, py = x + rnd.uniform(-0.07, 0.07), y + rnd.uniform(-0.07, 0.07)
            if not skip(px, py):
                put(rnd.choice(clumps), (px, py, -0.01), None, (rnd.uniform(0.8, 1.1), rnd.uniform(0.8, 1.1), rnd.uniform(0.4, 0.62)), 0.1)
            x += gap
        y += gap


def fallen(count, where, colors=("b8741f", "dfae3c")):
    """Опавшие листья"""
    look = leafy("fallen", *colors, 0.7, 0.25, 0.22)
    shapes = []
    for _ in range(6):
        s = Sheet()
        s.leaf((0, 0, 0.004), (1, 0, rnd.uniform(0, 0.15)), (0, 0, 1), rnd.uniform(0.045, 0.07), rnd.uniform(0.022, 0.034), 0, rnd.uniform(0.3, 1.1))
        shapes.append(s.mesh("fallen", look))
    for _ in range(count):
        x, y, z = where()
        put(rnd.choice(shapes), (x, y, z), None, rnd.uniform(0.8, 1.2), 0.25)


# ---------- Снег ----------
def snow_look():
    look = Nodes.new("snow")
    look.b.inputs["Base Color"].default_value = (0.9, 0.93, 0.97, 1)
    look.b.inputs["Roughness"].default_value = 0.55
    look.b.inputs["Subsurface Weight"].default_value, look.b.inputs["Subsurface Scale"].default_value = 0.35, 0.05
    b = look.add("Bump", Strength=0.35, Distance=0.008)
    look.link(look.math("ADD", look.noise(9, 6), look.math("MULTIPLY", look.noise(160, 3), 0.25)), b.inputs["Height"])
    look.link(b.outputs[0], look.b.inputs["Normal"])
    return look.m


def ridge(x0, x1, y, z, deep):
    """Снег на изгороди: валик, края уходят в листву"""
    nx, ny, verts, faces = int((x1 - x0) / 0.04), 16, [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, x = j / ny * 2 - 1, x0 + i * 0.04
            n = noise.noise(Vector((x * 1.6, u, 1))) * 0.035 + noise.noise(Vector((x * 7, u * 3, 2))) * 0.02
            verts.append((x, y + u * deep / 2 * (1.04 + n), z + 0.1 * math.sqrt(max(0, 1 - u ** 4)) - 0.035 + n))
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j
            faces.append((a, a + ny + 1, a + ny + 2, a + 1))
    me = bpy.data.meshes.new("ridge")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.materials.append(snow_look())
    return put(me, (0, 0, 0), 0)


def powder(meshes):
    """Снег на камнях: белое там, где поверхность смотрит вверх"""
    for m in {m for d in meshes for m in d.materials}:
        n = Nodes(m)
        s = n.add("SeparateXYZ")
        n.link(n.add("NewGeometry").outputs["Normal"], s.inputs[0])
        fac = n.band(n.math("ADD", s.outputs["Z"], n.math("MULTIPLY", n.noise(9, 3), 0.25)), 0.55, 0.85)
        old = n.b.inputs["Base Color"].links[0].from_socket
        n.link(n.mix(fac, old, (0.9, 0.93, 0.97, 1)), n.b.inputs["Base Color"])


def cap(x, y, z, r, flat=0.86):
    """Шапка снега на куполе: к краю уходит под листья, поэтому край рваный и живой"""
    rings, segs, verts, faces = 40, 120, [], []
    for i in range(rings + 1):
        t = i / rings * 1.35
        for k in range(segs):
            a = k * math.tau / segs
            n = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            wave = noise.noise(n * 2.3 + Vector((x, y, 0))) * 0.05 + noise.noise(n * 9 + Vector((x, y, 4))) * 0.018
            q = r * (1.1 - 0.17 * (t / 1.35) ** 2 + wave)
            verts.append((n.x * q, n.y * q, n.z * q * flat))
    for i in range(rings):
        for k in range(segs):
            j = (k + 1) % segs
            faces.append((i * segs + k, (i + 1) * segs + k, (i + 1) * segs + j, i * segs + j))
    me = bpy.data.meshes.new("cap")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.materials.append(snow_look())
    return put(me, (x, y, z), 0)


def snow(x0, y0, x1, y1, step=0.03, deep=0.07, low=-1.0, top=9):
    """Снег ложится на всё твёрдое, что уже стоит в сцене: луч сверху находит поверхность. Звать до посадки растений"""
    graph = bpy.context.evaluated_depsgraph_get()
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    z = [[None] * nx for _ in range(ny)]
    for j in range(ny):
        for i in range(nx):
            hit, at, normal, *_ = scene.ray_cast(graph, Vector((x0 + i * step, y0 + j * step, top)), Vector((0, 0, -1)))
            if hit and normal.z > 0.35 and at.z > low:
                z[j][i] = at.z
    # узкие швы между плитами и досками снег закрывает: сначала расширяем верх, потом сужаем обратно
    def spread(src, best, reach=2):
        out = [row[:] for row in src]
        for j in range(ny):
            for i in range(nx):
                near = [src[b][a] for b in range(max(0, j - reach), min(ny, j + reach + 1)) for a in range(max(0, i - reach), min(nx, i + reach + 1))]
                near = [q for q in near if q is not None]
                if near:
                    out[j][i] = best(near)
        return out
    z = spread(spread(z, max), min)
    def edge(j, i, reach):
        """Сколько шагов до края, 0–1: у края снег скругляется"""
        here = z[j][i]
        near = reach
        for dj in range(-reach, reach + 1):
            for di in range(-reach, reach + 1):
                q = z[j + dj][i + di] if 0 <= j + dj < ny and 0 <= i + di < nx else here
                if q is None or q < here - 0.12:
                    near = min(near, math.hypot(dj, di))
        return near / reach
    verts, index = [], {}
    for j in range(ny):
        for i in range(nx):
            if z[j][i] is None:
                continue
            x, y = x0 + i * step, y0 + j * step
            e = min(1, edge(j, i, 3))
            thick = deep * math.sqrt(1 - (1 - e) ** 2) * (1 + 0.35 * noise.noise(Vector((x * 1.4, y * 1.4, 3))) + 0.12 * noise.noise(Vector((x * 7, y * 7, 5))))
            index[j, i] = len(verts)
            verts.append((x, y, z[j][i] + thick - 0.004))
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            if all(k in index for k in q):
                h = [z[a][b] for a, b in q]
                if max(h) - min(h) < 0.12:
                    faces.append(tuple(index[k] for k in q))
    me = bpy.data.meshes.new("snow")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.materials.append(snow_look())
    return put(me, (0, 0, 0), 0)


# ---------- Свет и камера ----------
def light(turn=0.0):
    """Небо сезона без своего солнца и отдельное солнце на нужной высоте"""
    sky, power, high, side, sun, color = pick(
        ("kloofendal_48d_partly_cloudy_puresky", 0.85, 40, 112, 4.2, (1, 0.93, 0.82)),
        ("syferfontein_18d_clear_puresky", 0.75, 52, 108, 5.2, (1, 0.95, 0.86)),
        ("autumn_field_puresky", 0.8, 24, 104, 5.0, (1, 0.74, 0.45)),
        ("qwantani_late_afternoon_puresky", 0.8, 16, 106, 3.8, (1, 0.76, 0.56)))
    world = scene.world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    n = Nodes(world)
    image = n.add("TexEnvironment", image=bpy.data.images.load(f"{ASSETS}/{sky}.hdr"))
    m = n.add("Mapping")
    n.link(n.add("TexCoord").outputs["Generated"], m.inputs["Vector"])
    m.inputs["Rotation"].default_value[2] = turn
    n.link(m.outputs[0], image.inputs[0])
    n.link(n.mix(1.0, image.outputs[0], (2.2, 2.2, 2.2, 1), "DARKEN"), n.t.nodes["Background"].inputs[0])
    n.t.nodes["Background"].inputs[1].default_value = power
    l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    l.data.energy, l.data.color, l.data.angle = sun, color, math.radians(pick(1.2, 0.6, 1.0, 1.8))
    e, a = math.radians(high), math.radians(side)
    l.rotation_euler = Vector((math.cos(e) * -math.sin(a), math.cos(e) * -math.cos(a), -math.sin(e))).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(l)


def render(name, at, to, lens, focus=None, stop=5.6, w=2400, h=1350):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location, cam.data.lens = at, lens
    way = Vector(to) - Vector(at)
    cam.rotation_euler = way.to_track_quat("-Z", "Y").to_euler() if abs(way.normalized().z) < 0.999 else (0, 0, 0)
    if focus:
        cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, focus, stop
    r = scene.render
    r.resolution_x, r.resolution_y = int(w * SCALE), int(h * SCALE)
    r.filepath = os.path.join(OUT, f"{name}-{VIEW}-{SEASON}.png")
    bpy.ops.render.render(write_still=True)
