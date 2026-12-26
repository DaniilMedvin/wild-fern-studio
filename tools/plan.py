"""Эскизы патио для сайта: план и вид сбоку теми же камерами, что в patio.py. python3 tools/plan.py"""
import math
import os

import patio_layout as L

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "img")
W, H = 1920, 1080
INK, PAPER = "#24382c", "#fbfaf6"


def camera(at, to, lens, up):
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    unit = lambda a: [x / math.sqrt(dot(a, a)) for x in a]
    f = unit(sub(to, at))
    r = unit(cross(f, up))
    u = cross(r, f)

    def project(x, y, z=0.0):
        d = sub((x, y, z), at)
        k = lens / 36 * W / max(0.05, dot(d, f))
        return W / 2 + dot(d, r) * k, H / 2 - dot(d, u) * k
    return project


class Sheet:
    def __init__(self, project):
        self.p, self.out = project, []

    def raw(self, d, fill="none", w=3.0, extra=""):
        self.out.append(f'<path d="{d}" fill="{fill}" stroke-width="{w}" {extra}/>')

    def poly(self, points, fill="none", w=3.0, close=True, extra=""):
        self.raw("M" + "L".join("%.1f %.1f" % self.p(*q) for q in points) + ("Z" if close else ""), fill, w, extra)

    def line(self, a, b, w=1.6, extra=""):
        self.poly([a, b], "none", w, False, extra)

    def ring(self, x, y, r, z=0.0, fill="none", w=2.6, extra=""):
        self.poly([(x + r * math.cos(k * math.tau / 40), y + r * math.sin(k * math.tau / 40), z) for k in range(40)], fill, w, True, extra)

    def save(self, name):
        with open(os.path.join(OUT, name), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
                    f'<g stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">{"".join(self.out)}</g></svg>\n')


def rect(s, r, z=0.0, fill=PAPER, w=3.0):
    x0, y0, x1, y1 = r
    s.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], fill, w)


T = L.WALL
d0, d1 = L.DOOR
CORNERS = [(L.X0, L.Y0), (L.EDGE, L.Y0), (L.EDGE, L.Y1), (L.X0, L.Y1)]

# ---------- План ----------
s = Sheet(camera(*L.TOP, (0, 1, 0)))
rect(s, (L.EDGE, L.Y0, L.X1, L.Y1), w=2)
rect(s, (L.X1, L.Y0, 5.9, L.Y1), w=2)
rect(s, L.BED, w=2)
s.poly(CORNERS, PAPER, 3)
for k in range(1, 7):
    s.line((L.X0, L.Y0 + k), (L.EDGE, L.Y0 + k), 0.9)
    s.line((L.X0 + k, L.Y0), (L.X0 + k, L.Y1), 0.9)
for wall in ((L.X0 - T, L.Y1, 5.9, L.Y1 + T), (L.X0 - T, L.Y0, L.X0, d0), (L.X0 - T, d1, L.X0, L.Y1 + T)):
    rect(s, wall, L.HIGH, INK, 2)
s.line((L.X0, d0), (L.X0 + d1 - d0, d0), 5)
s.poly([(L.X0 + (d1 - d0) * math.cos(q * math.pi / 48), d0 + (d1 - d0) * math.sin(q * math.pi / 48)) for q in range(25)], "none", 2, False)
x0, y0, x1, y1 = L.SOFA
rect(s, L.SOFA)
s.line((x0, y1 - .22), (x1, y1 - .22), 2)
s.line(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1 - .22), 2)
x0, y0, x1, y1 = L.ARMCHAIR
rect(s, L.ARMCHAIR)
s.line((x0 + .21, y0), (x0 + .21, y1), 2)
s.ring(*L.ROUND, 0, PAPER, 3)
c = L.CHAIR / 2
for x, y in L.CHAIRS:
    rect(s, (x - c, y - c, x + c, y + c), w=2.4)
rect(s, L.TABLE)
x0, y0, x1, y1 = L.BOX
rect(s, L.BOX)
x0, y0, x1, y1 = L.POOL
rect(s, (x0 - .3, y0 - .3, x1 + .3, y1 + .3), w=2)
rect(s, L.POOL)
for q in (.25, .5, .75):
    y = y0 + (y1 - y0) * q
    s.poly([(x0 + .5 + k * .1, y + .05 * math.sin(k * 1.05)) for k in range(13)], "none", 1.6, False)
for x, y in L.GRASS:
    s.ring(x, y, .2, 0, PAPER, 2)
for x, y, r in [*L.BUSHES, ((L.BOX[0] + L.BOX[2]) / 2, (L.BOX[1] + L.BOX[3]) / 2, .42)]:
    s.ring(x, y, r, 0, PAPER, 2.4)
    s.line((x - .07, y), (x + .07, y), 2)
    s.line((x, y - .07), (x, y + .07), 2)
x, y, r = L.TREE
s.ring(x, y, r, 0, "none", 3)
for q in range(4):
    a = q * math.pi / 4
    s.line((x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), 1.2)
s.ring(x, y, .1, 0, INK)
for a, b in (((L.X0, L.Y0 + .3), (L.EDGE, L.Y0 + .3)), ((1.1, L.Y0), (1.1, 2.0))):
    s.line(a, b, 1.8)
    for q in (a, b):
        s.line((q[0] - .08, q[1] - .08), (q[0] + .08, q[1] + .08), 3.4)
s.save("plan-top.svg")

# ---------- Вид сбоку ----------
s = Sheet(camera(*L.SIDE, (0, 0, 1)))
Z = .06


def disc(x, y, z, r, w=2.4, fill=PAPER):
    cx, cy = s.p(x, y, z)
    q = abs(s.p(x + r, y, z)[0] - cx)
    s.raw(f"M{cx - q:.0f} {cy:.0f}a{q:.0f} {q:.0f} 0 1 0 {2 * q:.0f} 0a{q:.0f} {q:.0f} 0 1 0 {-2 * q:.0f} 0", fill, w)


def block(r, z0, z1, w=2.6):
    """Ящик в перспективе: правый или левый бок, перед, верх"""
    x0, y0, x1, y1 = r
    side = x1 if x1 < L.SIDE[0][0] else x0
    if not x0 < L.SIDE[0][0] < x1:
        s.poly([(side, y0, z0), (side, y1, z0), (side, y1, z1), (side, y0, z1)], PAPER, w)
    if z1 < L.SIDE[0][2]:
        rect(s, r, z1, PAPER, w)
    s.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], PAPER, w)


def arch(x, y, r, h, z=0.0):
    s.poly([(x + r * math.cos(q * math.pi / 24), y, z + h * math.sin(q * math.pi / 24)) for q in range(25)], PAPER, 2.4)


def chair(x, y):
    far = -1 if y < L.TABLE[1] else 1
    for a in (-c, c):
        for b in (-c, c):
            s.line((x + a, y + b, Z), (x + a, y + b, .9 if b * far > 0 else .5), 2.2)
    rect(s, (x - c, y - c, x + c, y + c), .5, PAPER, 2.2)
    s.poly([(x - c, y + far * c, .62), (x + c, y + far * c, .62), (x + c, y + far * c, .92), (x - c, y + far * c, .92)], PAPER, 2.4)


def table():
    x0, y0, x1, y1 = L.TABLE
    for x in (x0 + .1, x1 - .1):
        for y in (y0 + .08, y1 - .08):
            s.line((x, y, Z), (x, y, .78), 2.6)
    rect(s, L.TABLE, .79, PAPER, 3)


def sofa():
    x0, y0, x1, y1 = L.SOFA
    s.poly([(x0, y1, .2), (x1, y1, .2), (x1, y1, .84), (x0, y1, .84)], PAPER)
    block((x0, y0, x1, y1 - .22), .14, .44)
    s.line(((x0 + x1) / 2, y0, .24), ((x0 + x1) / 2, y0, .44), 2)


def armchair():
    x0, y0, x1, y1 = L.ARMCHAIR
    block((x0, y0, x0 + .21, y1), .14, .8)
    block((x0 + .21, y0, x1, y1), .14, .44)


def coffee():
    x, y, r = L.ROUND
    s.line((x, y, Z), (x, y, .42), 9)
    s.ring(x, y, r, .43, PAPER, 2.8)


def planter():
    x, y = (L.BOX[0] + L.BOX[2]) / 2, (L.BOX[1] + L.BOX[3]) / 2
    arch(x, y, .46, .56, .62)
    s.poly([(L.BOX[0], L.BOX[1], Z), (L.BOX[2], L.BOX[1], Z), (L.BOX[2], L.BOX[1], .66), (L.BOX[0], L.BOX[1], .66)], PAPER)


def tree():
    (x, y), (cx, cy, r) = L.TRUNK, L.TREE
    disc(cx - .3, cy, 3.5, r, 3.2, "none")
    s.poly([(x, y, 0), (x + .4, y, 3.7)], "none", 5, False)
    s.poly([(x + .2, y, 2.1), (x - .55, y, 3.2)], "none", 4, False)
    s.poly([(x + .25, y, 2.5), (x + 1.4, y, 3.6)], "none", 4, False)


for x, y, z, r in ((-5.2, 11.5, 6.4, 2.0), (-1.6, 9.5, 5.2, 1.6), (2.2, 12, 6.8, 2.1), (6.2, 9.6, 5.4, 1.7)):
    disc(x, y, z, r, 1.8)
    s.line((x, y, L.HEDGE - .4), (x, y, z), 1.8)
s.poly([(-20, 6.05, 0), (20, 6.05, 0), (20, 6.05, L.HEDGE), (-20, 6.05, L.HEDGE)], PAPER, 1.8)
s.poly([(-20, L.Y1, 0), (20, L.Y1, 0), (20, -9, 0), (-20, -9, 0)], PAPER, 1.4)
s.poly([(L.X0, L.Y1, 0), (5.9, L.Y1, 0), (5.9, L.Y1, L.HIGH), (L.X0, L.Y1, L.HIGH)], PAPER, 3.6)
s.poly([(*q, Z) for q in CORNERS], PAPER, 3.6)
for k in range(1, 7):
    s.line((L.X0, L.Y0 + k, Z), (L.EDGE, L.Y0 + k, Z), 1)
    if L.X0 + k < L.EDGE:
        s.line((L.X0 + k, L.Y0, Z), (L.X0 + k, L.Y1, Z), 1)
s.poly([(L.X0, L.Y0, 0), (L.X0, L.Y1, 0), (L.X0, L.Y1, L.HIGH), (L.X0, L.Y0, L.HIGH)], PAPER, 3.6)
s.poly([(L.X0 - T, L.Y0, 0), (L.X0, L.Y0, 0), (L.X0, L.Y0, L.HIGH), (L.X0 - T, L.Y0, L.HIGH)], INK, 3)
s.poly([(L.X0, d0, Z), (L.X0, d1, Z), (L.X0, d1, 2.1), (L.X0, d0, 2.1)], PAPER, 3)
s.line((L.EDGE, L.BED[1], 0), (L.X1, L.BED[1], 0), 2)
x0, y0, x1, y1 = L.POOL
rect(s, (x0 - .3, y0 - .3, x1 + .3, y1 + .3), .07, PAPER, 2)
rect(s, L.POOL, .04, PAPER, 3)


def door():
    x = L.X0 + d1 - d0
    s.poly([(L.X0, d0, Z), (x, d0, Z), (x, d0, 2.08), (L.X0, d0, 2.08)], PAPER, 3.4)
    disc(x - .1, d0, 1.05, .025, 2, INK)


things = [(y, arch, (x, y, .2, .8)) for x, y in L.GRASS] + [(y, arch, (x, y, r, r * 1.2)) for x, y, r in L.BUSHES]
things += [(y, chair, (x, y)) for x, y in L.CHAIRS] + [(L.TABLE[1] + .4, table, ()), (L.SOFA[1], sofa, ()), (L.ARMCHAIR[1], armchair, ())]
things += [(L.ROUND[1], coffee, ()), (L.BOX[1], planter, ()), (L.TREE[1], tree, ()), (d0, door, ())]
for _, draw, args in sorted(things, key=lambda t: -t[0]):
    draw(*args)
s.save("plan-side.svg")
