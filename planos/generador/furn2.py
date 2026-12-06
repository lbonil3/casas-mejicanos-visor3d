"""Rev. K: mobiliario y artefactos sanitarios dibujados con detalle de presentación (planta 1:50 / 1:75).

Cada pieza se dibuja en un marco local (s a lo largo del respaldo, t desde el respaldo hacia el frente)
y se lleva a la planta según el lado del respaldo (N, S, E, O). Las piezas ocupan exactamente el mismo
rectángulo que en m.FURN, así que no cambian cotas, rótulos ni verificaciones.
"""
import math
from matplotlib.patches import Polygon as MPoly, Circle, Ellipse

GREY = "#7d7d7d"
SOFT = "#f4f2ee"        # tela / colchón
WOOD = "#efe6d8"        # madera clara
GLASS = "#dbe9f2"


class Frame:
    def __init__(self, x0, y0, x1, y1, back):
        self.x0, self.y0, self.x1, self.y1, self.back = x0, y0, x1, y1, back
        if back in ("N", "S"): self.W, self.D = x1 - x0, y1 - y0
        else: self.W, self.D = y1 - y0, x1 - x0

    def p(self, s, t):
        b = self.back
        if b == "N": return (self.x0 + s, self.y1 - t)
        if b == "S": return (self.x1 - s, self.y0 + t)
        if b == "E": return (self.x1 - t, self.y0 + s)
        return (self.x0 + t, self.y1 - s)                  # W

    def pts(self, ls): return [self.p(s, t) for s, t in ls]


def rr(s0, t0, s1, t1, r=0.05, n=5):
    """Rectángulo redondeado en coordenadas locales."""
    r = max(0.0, min(r, (s1 - s0) / 2 - 1e-4, (t1 - t0) / 2 - 1e-4))
    out = []
    for cs, ct, a0 in ((s1 - r, t0 + r, -90), (s1 - r, t1 - r, 0), (s0 + r, t1 - r, 90), (s0 + r, t0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); out.append((cs + r * math.cos(a), ct + r * math.sin(a)))
    return out


def poly(ax, F, pts_, fc="white", ec="#222", lw=0.3, z=6, **kw):
    ax.add_patch(MPoly(F.pts(pts_), closed=True, fc=fc, ec=ec, lw=lw, zorder=z, joinstyle="round", **kw))


def ln(ax, F, ls, c, lw=0.25, z=6, ls_="-"):
    xy = F.pts(ls); ax.plot([q[0] for q in xy], [q[1] for q in xy], color=c, lw=lw, zorder=z, ls=ls_, solid_capstyle="round")


def circ(ax, F, s, t, r, fc="white", ec="#222", lw=0.25, z=7):
    ax.add_patch(Circle(F.p(s, t), r, fc=fc, ec=ec, lw=lw, zorder=z))


# ------------------------------------------------------------------ dormitorio
def bed(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f["head"]); W, D = F.W, F.D
    poly(ax, F, rr(0, 0, W, 0.07, 0.02), fc="#cfc6b8", ec=c, lw=lw, z=6)                      # cabecera
    poly(ax, F, rr(0.02, 0.07, W - 0.02, D, 0.06), fc=SOFT, ec=c, lw=lw, z=6)                # colchón
    n = 2 if W > 1.1 else 1
    pw = (W - 0.16 - 0.06 * (n - 1)) / n
    for k in range(n):                                                                       # almohadas
        s0 = 0.08 + k * (pw + 0.06)
        poly(ax, F, rr(s0, 0.12, s0 + pw, 0.42, 0.07), fc="white", ec=c, lw=0.25, z=7)
        ln(ax, F, [(s0 + 0.06, 0.27), (s0 + pw - 0.06, 0.27)], c="#bbb", lw=0.15, z=7)
    td = 0.55                                                                                # edredón doblado
    poly(ax, F, [(0.02, td), (W - 0.02, td), (W - 0.02, D - 0.06), (W - 0.08, D), (0.08, D), (0.02, D - 0.06)], fc="#e6ddd0", ec=c, lw=0.25, z=7)
    poly(ax, F, [(0.02, td), (W - 0.02, td), (W - 0.02, td + 0.16), (0.02, td + 0.16)], fc="white", ec=c, lw=0.25, z=7)
    poly(ax, F, [(W * 0.62, td + 0.16), (W - 0.02, td + 0.16), (W - 0.02, td + 0.16 + (W * 0.38))], fc="white", ec=c, lw=0.22, z=7)   # esquina vuelta
    ln(ax, F, [(0.25, D - 0.30), (W * 0.45, D - 0.22)], c="#c9bfb0", lw=0.15, z=7)            # pliegues
    ln(ax, F, [(W * 0.30, D - 0.55), (W * 0.55, D - 0.48)], c="#c9bfb0", lw=0.15, z=7)


def nightstand(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, "N")
    poly(ax, F, rr(0, 0, F.W, F.D, 0.03), fc=WOOD, ec=c, lw=lw)
    cs, ct = F.W / 2, F.D / 2; r = min(F.W, F.D) * 0.30
    circ(ax, F, cs, ct, r, fc="#fffbe9", ec=c, lw=0.25); circ(ax, F, cs, ct, r * 0.35, fc="white", ec=c, lw=0.2, z=8)


def closet(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]
    along_y = f["rod"] == "y"
    F = Frame(x0, y0, x1, y1, "E" if along_y else "N")
    poly(ax, F, [(0, 0), (F.W, 0), (F.W, F.D), (0, F.D)], fc="white", ec=c, lw=lw)
    tm = F.D / 2
    ln(ax, F, [(0.04, tm), (F.W - 0.04, tm)], c=c, lw=0.3, z=7)                               # barra
    k = 0.10
    while k < F.W - 0.06:                                                                    # ganchos
        ln(ax, F, [(k - 0.035, tm - F.D * 0.36), (k + 0.035, tm + F.D * 0.36)], c="#999", lw=0.2, z=7); k += 0.09
    ln(ax, F, [(0, F.D - 0.03), (F.W / 2 + 0.05, F.D - 0.03)], c=c, lw=0.25, z=7)            # puertas corredizas
    ln(ax, F, [(F.W / 2 - 0.05, F.D - 0.07), (F.W, F.D - 0.07)], c=c, lw=0.25, z=7)


def desk(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; back = "E" if (y1 - y0) > (x1 - x0) else "N"
    F = Frame(x0, y0, x1, y1, back)
    poly(ax, F, rr(0, 0, F.W, F.D, 0.02), fc=WOOD, ec=c, lw=lw)
    poly(ax, F, rr(F.W * 0.30, 0.04, F.W * 0.62, 0.10, 0.01), fc="#555", ec="#555", lw=0.2, z=7)    # monitor
    poly(ax, F, rr(F.W * 0.08, 0.06, F.W * 0.20, 0.18, 0.06), fc="#fffbe9", ec=c, lw=0.2, z=7)      # lámpara
    # silla frente al escritorio
    G = Frame(*_ext(F, F.W * 0.5 - 0.23, F.D + 0.05, F.W * 0.5 + 0.23, F.D + 0.50), back)
    chair(ax, G, c, back_side_far=True)


def _ext(F, s0, t0, s1, t1):
    a, b = F.p(s0, t0), F.p(s1, t1)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


# ------------------------------------------------------------------ sala y comedor
def sofa(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f["back"]); W, D = F.W, F.D
    poly(ax, F, rr(0, 0, W, D, 0.08), fc=SOFT, ec=c, lw=lw)
    poly(ax, F, rr(0.16, 0.0, W - 0.16, 0.22, 0.05), fc="#e8e2d8", ec=c, lw=0.25, z=7)           # respaldo
    for s0 in (0.0, W - 0.16): poly(ax, F, rr(s0, 0.0, s0 + 0.16, D, 0.07), fc="#e8e2d8", ec=c, lw=0.25, z=7)   # brazos
    n = 3 if W > 1.8 else 2; cw = (W - 0.32 - 0.02 * (n - 1)) / n
    for k in range(n):
        s0 = 0.16 + k * (cw + 0.02)
        poly(ax, F, rr(s0 + 0.01, 0.23, s0 + cw - 0.01, D - 0.03, 0.07), fc="white", ec=c, lw=0.25, z=7)
    for s in (0.45, W - 0.45):                                                                   # cojines
        poly(ax, F, [(s - 0.17, 0.14), (s + 0.17, 0.12), (s + 0.14, 0.34), (s - 0.15, 0.33)], fc="#d9cbb5", ec=c, lw=0.2, z=8)


def armchair(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f.get("back", "N")); W, D = F.W, F.D
    poly(ax, F, rr(0, 0, W, D, 0.08), fc=SOFT, ec=c, lw=lw)
    poly(ax, F, rr(0.12, 0.0, W - 0.12, 0.18, 0.05), fc="#e8e2d8", ec=c, lw=0.25, z=7)
    for s0 in (0.0, W - 0.12): poly(ax, F, rr(s0, 0.0, s0 + 0.12, D, 0.06), fc="#e8e2d8", ec=c, lw=0.25, z=7)
    poly(ax, F, rr(0.13, 0.19, W - 0.13, D - 0.03, 0.07), fc="white", ec=c, lw=0.25, z=7)


def coffee_table(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, "N")
    poly(ax, F, rr(-0.36, -0.45, F.W + 0.36, F.D + 0.45, 0.10), fc="#f7f4ef", ec="#bbb", lw=0.2, z=5, linestyle=(0, (3, 2)))   # alfombra
    poly(ax, F, rr(0, 0, F.W, F.D, 0.10), fc=WOOD, ec=c, lw=lw, z=6)
    poly(ax, F, rr(0.06, 0.06, F.W - 0.06, F.D - 0.06, 0.07), fc="none", ec="#b9a98f", lw=0.2, z=7)
    circ(ax, F, F.W * 0.5, F.D * 0.35, 0.07, fc="#cfe0c8", ec=c, lw=0.2, z=8)                    # florero


def tv(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; back = "W" if (y1 - y0) > (x1 - x0) else "S"
    if x0 > 13.0 and back == "W": back = "E"
    F = Frame(x0, y0, x1, y1, back)
    poly(ax, F, rr(0, 0, F.W, F.D, 0.02), fc=WOOD, ec=c, lw=lw)
    poly(ax, F, rr(F.W * 0.18, F.D * 0.30, F.W * 0.82, F.D * 0.42, 0.01), fc="#333", ec="#333", lw=0.2, z=7)   # pantalla
    poly(ax, F, rr(F.W * 0.44, F.D * 0.42, F.W * 0.56, F.D * 0.60, 0.01), fc="#666", ec="#666", lw=0.2, z=7)   # base


def chair(ax, F, c, back_side_far=False):
    """Silla en un marco local; el respaldo va en t = 0 (o en t = D si back_side_far)."""
    W, D = F.W, F.D
    if back_side_far:
        poly(ax, F, rr(0.03, 0.0, W - 0.03, D - 0.07, 0.06), fc="white", ec=c, lw=0.25, z=6)
        poly(ax, F, rr(0.0, D - 0.09, W, D, 0.03), fc="#d9cbb5", ec=c, lw=0.25, z=7)
    else:
        poly(ax, F, rr(0.03, 0.07, W - 0.03, D, 0.06), fc="white", ec=c, lw=0.25, z=6)
        poly(ax, F, rr(0.0, 0.0, W, 0.09, 0.03), fc="#d9cbb5", ec=c, lw=0.25, z=7)


def dining(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]
    L_ = x1 - x0; n = max(2, round(L_ / 0.62))
    for k in range(n):
        cx = x0 + L_ * (k + 0.5) / n
        chair(ax, Frame(cx - 0.21, y0 - 0.44, cx + 0.21, y0 - 0.04, "S"), c)
        chair(ax, Frame(cx - 0.21, y1 + 0.04, cx + 0.21, y1 + 0.44, "N"), c)
    F = Frame(x0, y0, x1, y1, "N")
    poly(ax, F, rr(0, 0, F.W, F.D, 0.04), fc=WOOD, ec=c, lw=lw, z=7)
    ln(ax, F, [(0.25, F.D / 2), (F.W - 0.25, F.D / 2)], c="#c9b79a", lw=0.6, z=8)                 # camino de mesa
    circ(ax, F, F.W / 2, F.D / 2, 0.07, fc="#cfe0c8", ec=c, lw=0.2, z=9)


# ------------------------------------------------------------------ cocina y lavandería
def stove(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]
    ax.add_patch(MPoly([(x0 + 0.02, y0 + 0.02), (x1 - 0.02, y0 + 0.02), (x1 - 0.02, y1 - 0.02), (x0 + 0.02, y1 - 0.02)], fc="#3a3a3a", ec=c, lw=0.3, zorder=7))
    for dx, rr_ in ((0.3, 0.085), (0.7, 0.07)):
        for dy in (0.27, 0.73):
            cx, cy = x0 + (x1 - x0) * dx, y0 + (y1 - y0) * dy
            ax.add_patch(Circle((cx, cy), rr_, fill=False, ec="#ddd", lw=0.3, zorder=8))
            ax.add_patch(Circle((cx, cy), rr_ * 0.45, fill=False, ec="#ddd", lw=0.25, zorder=8))


def sink(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, "N")
    poly(ax, F, rr(0, 0, F.W, F.D, 0.02), fc="#e9ecee", ec=c, lw=0.35, z=7)
    bw = (F.W - 0.14) / 2
    for k in range(2):
        s0 = 0.05 + k * (bw + 0.04)
        poly(ax, F, rr(s0, 0.10, s0 + bw, F.D - 0.05, 0.05), fc="white", ec=c, lw=0.25, z=8)
        circ(ax, F, s0 + bw / 2, (0.10 + F.D - 0.05) / 2, 0.022, fc="#999", ec=c, lw=0.15, z=9)
    circ(ax, F, F.W / 2, 0.05, 0.025, fc="#bbb", ec=c, lw=0.2, z=9)                                # grifo


def washer(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax.add_patch(MPoly([(x0 + 0.02, y0 + 0.02), (x1 - 0.02, y0 + 0.02), (x1 - 0.02, y1 - 0.02), (x0 + 0.02, y1 - 0.02)], fc="white", ec=c, lw=0.35, zorder=7))
    ax.add_patch(Circle((cx, cy - 0.02), 0.19, fc=GLASS, ec=c, lw=0.3, zorder=8))
    ax.add_patch(Circle((cx, cy - 0.02), 0.12, fill=False, ec="#8aa", lw=0.2, zorder=8))
    ax.plot([x0 + 0.06, x1 - 0.06], [y1 - 0.08, y1 - 0.08], color=c, lw=0.2, zorder=8)


def fridge(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]
    ax.add_patch(MPoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fc="#f3f5f6", ec=c, lw=lw, zorder=7))
    ax.add_patch(MPoly([(x0 + 0.04, y0 + 0.04), (x1 - 0.04, y0 + 0.04), (x1 - 0.04, y1 - 0.04), (x0 + 0.04, y1 - 0.04)], fill=False, ec="#aaa", lw=0.2, zorder=7))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, "REF", fontsize=3.3, ha="center", va="center", color=c, zorder=8)


# ------------------------------------------------------------------ baños
def wc(ax, cx, cy, face, c):
    """'face' = hacia dónde mira el inodoro; el tanque queda contra el muro opuesto."""
    ux, uy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[face]
    bx, by = cx - ux * 0.35, cy - uy * 0.35
    px, py = -uy, ux
    def P(s, t): return (bx + px * s + ux * t, by + py * s + uy * t)
    ax.add_patch(MPoly([P(s, t) for s, t in rr(-0.22, 0.0, 0.22, 0.18, 0.03)], fc="white", ec=c, lw=0.4, zorder=8))
    ax.add_patch(Circle(P(0.0, 0.09), 0.025, fc="#ccc", ec=c, lw=0.2, zorder=9))
    bowl = [P(0.19 * math.cos(math.pi * k / 30), 0.19 + 0.48 * math.sin(math.pi * k / 30)) for k in range(31)]
    ax.add_patch(MPoly(bowl, fc="white", ec=c, lw=0.4, zorder=8))
    inner = [P(0.12 * math.cos(math.pi * k / 30), 0.25 + 0.36 * math.sin(math.pi * k / 30)) for k in range(31)]
    ax.add_patch(MPoly(inner, fc="#eef3f6", ec=c, lw=0.25, zorder=9))


def lav(ax, cx, cy, face, c, w=0.55, d=0.45):
    ux, uy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[face]
    # 'face' = hacia dónde mira el lavamanos; t crece desde el muro hacia el frente
    px, py = -uy, ux
    def P(s, t): return (cx + px * s + ux * (t - d / 2), cy + py * s + uy * (t - d / 2))
    ax.add_patch(MPoly([P(s, t) for s, t in rr(-w / 2, 0, w / 2, d, 0.04)], fc=WOOD, ec=c, lw=0.4, zorder=8))
    basin = [P(w * 0.30 * math.cos(2 * math.pi * k / 40), d * 0.56 + d * 0.30 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    ax.add_patch(MPoly(basin, fc="white", ec=c, lw=0.35, zorder=9))
    inner = [P(w * 0.22 * math.cos(2 * math.pi * k / 40), d * 0.58 + d * 0.21 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    ax.add_patch(MPoly(inner, fc="#eef3f6", ec="#999", lw=0.2, zorder=9))
    ax.add_patch(Circle(P(0, d * 0.58), 0.018, fc="#888", ec="none", zorder=10))
    ax.add_patch(Circle(P(0, d * 0.14), 0.025, fc="#bbb", ec=c, lw=0.2, zorder=10))     # grifo
    ax.plot(*zip(P(0, d * 0.14), P(0, d * 0.26)), color=c, lw=0.35, zorder=10, solid_capstyle="round")


def shower(ax, g, c, shp, line):
    """Plato de ducha: piso antideslizante, rejilla y mampara."""
    shp(ax, g, fc="#eef3f6", ec=c, lw=0.4, z=7)
    b = g.bounds
    gi = g.buffer(-0.05, join_style=2)
    if not gi.is_empty: shp(ax, gi, fc="none", ec="#9fb3c0", lw=0.2, z=7)
    step = 0.15
    x = b[0] + step
    from shapely.geometry import LineString
    while x < b[2]:
        seg = LineString([(x, b[1]), (x, b[3])]).intersection(gi)
        if not seg.is_empty and seg.geom_type == "LineString":
            line(ax, list(seg.coords), c="#cddae3", lw=0.12, z=7)
        x += step
    y = b[1] + step
    while y < b[3]:
        seg = LineString([(b[0], y), (b[2], y)]).intersection(gi)
        if not seg.is_empty and seg.geom_type == "LineString":
            line(ax, list(seg.coords), c="#cddae3", lw=0.12, z=7)
        y += step
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    ax.add_patch(MPoly([(cx - 0.05, cy - 0.05), (cx + 0.05, cy - 0.05), (cx + 0.05, cy + 0.05), (cx - 0.05, cy + 0.05)], fc="white", ec=c, lw=0.3, zorder=8))
    for d_ in (-0.025, 0.0, 0.025): line(ax, [(cx - 0.035, cy + d_), (cx + 0.035, cy + d_)], c=c, lw=0.15, z=9)


# ------------------------------------------------------------------ estacionamiento
def car(ax, cx, cy, L, W, c, color=None, zb=0.0):
    hw, hl = W / 2, L / 2
    def rp(pts): return [(cx + s, cy + t) for s, t in pts]
    for s_ in (-1, 1):                                                                  # ruedas
        for v in (-hl + 0.80, hl - 0.80):
            ax.add_patch(MPoly(rp(rr(s_ * hw - 0.12, v - 0.31, s_ * hw + 0.12, v + 0.31, 0.05)) if s_ < 0 else rp(rr(hw - 0.12, v - 0.31, hw + 0.12, v + 0.31, 0.05)), fc="#555", ec=c, lw=0.3, zorder=5.9 + zb))
    body = rr(-hw, -hl, hw, hl, 0.35, n=8)
    ax.add_patch(MPoly(rp(body), fc=color or "#f2f2f2", ec=c, lw=0.4, zorder=6 + zb))
    for v in (hl - 1.80, -hl + 1.10, (hl - 1.80 - hl + 1.10) / 2):                         # puertas
        for s_ in (-1, 1): ax.plot([cx + s_ * hw, cx + s_ * (hw - 0.10)], [cy + v, cy + v], color="#999", lw=0.25, zorder=7 + zb)
    ax.add_patch(MPoly(rp(rr(-0.22, -hl - 0.02, 0.22, -hl + 0.06, 0.01)), fc="white", ec=c, lw=0.25, zorder=7 + zb))   # placa
    # parabrisas (frente hacia +y, el auto entra de frente) y luneta
    ax.add_patch(MPoly(rp([(-hw + 0.17, hl - 1.15), (hw - 0.17, hl - 1.15), (hw - 0.27, hl - 1.70), (-hw + 0.27, hl - 1.70)]), fc="#2a3440" if color else GLASS, ec=c, lw=0.3, zorder=7 + zb))
    ax.add_patch(MPoly(rp([(-hw + 0.22, -hl + 0.75), (hw - 0.22, -hl + 0.75), (hw - 0.28, -hl + 1.15), (-hw + 0.28, -hl + 1.15)]), fc="#2a3440" if color else GLASS, ec=c, lw=0.3, zorder=7 + zb))
    ax.add_patch(MPoly(rp(rr(-hw + 0.25, -hl + 1.15, hw - 0.25, hl - 1.70, 0.08)), fc=color or "#e4e4e4", ec=c, lw=0.3, zorder=7 + zb))      # techo
    for s in (-1, 1):
        ax.add_patch(MPoly(rp([(s * hw, hl - 1.30), (s * (hw + 0.12), hl - 1.25), (s * (hw + 0.12), hl - 1.40), (s * hw, hl - 1.42)]), fc="#ccc", ec=c, lw=0.25, zorder=7 + zb))   # espejos
        ax.plot([cx + s * (hw - 0.17), cx + s * (hw - 0.27)], [cy + hl - 1.15, cy - hl + 1.15], color="#bbb", lw=0.2, zorder=7 + zb)
    ax.plot([cx - hw + 0.3, cx + hw - 0.3], [cy + hl - 0.45, cy + hl - 0.45], color="#ccc", lw=0.2, zorder=7 + zb)   # capó


# ------------------------------------------------------------------ Rev. K: exteriores (azotea y jardín)
def planter(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, "N")
    poly(ax, F, rr(0, 0, F.W, F.D, 0.03), fc="#c9b8a3", ec=c, lw=lw, z=6)
    poly(ax, F, rr(0.04, 0.04, F.W - 0.04, F.D - 0.04, 0.02), fc="#b9cfa8", ec="#7f9a6e", lw=0.2, z=6)
    k = 0.18
    while k < F.W - 0.1:
        circ(ax, F, k, F.D / 2, 0.11, fc="#8fb27a", ec="#5f7f4f", lw=0.2, z=7); k += 0.27


def pot(ax, f, c, lw):
    x, y = f["a"][0], f["a"][1]; r = f.get("r", 0.25)
    ax.add_patch(Circle((x, y), r, fc="#d9a27e", ec=c, lw=lw, zorder=6))
    for a_ in range(7):
        t = 2 * math.pi * a_ / 7
        ax.add_patch(Circle((x + r * 0.45 * math.cos(t), y + r * 0.45 * math.sin(t)), r * 0.42, fc="#8fb27a", ec="#5f7f4f", lw=0.2, zorder=7))
    ax.add_patch(Circle((x, y), r * 0.35, fc="#a5c48f", ec="#5f7f4f", lw=0.2, zorder=7.1))


def grill(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f.get("back", "N"))
    poly(ax, F, rr(0, 0, F.W, F.D, 0.02), fc="#e4e1dc", ec=c, lw=lw, z=6)
    poly(ax, F, rr(0.08, 0.08, 0.68, F.D - 0.06, 0.03), fc="#3a3a3a", ec=c, lw=0.3, z=7)        # parrilla
    for k in range(5): ln(ax, F, [(0.14 + k * 0.11, 0.12), (0.14 + k * 0.11, F.D - 0.10)], c="#888", lw=0.2, z=8)
    poly(ax, F, rr(0.90, 0.10, 1.40, F.D - 0.08, 0.04), fc="white", ec=c, lw=0.3, z=7)         # lavadero
    circ(ax, F, 1.15, 0.30, 0.02, fc="#999", ec=c, lw=0.15, z=8)


def lounger(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f.get("head", "N"))
    poly(ax, F, rr(0, 0, F.W, F.D, 0.06), fc="#efe6d8", ec=c, lw=lw, z=6)
    poly(ax, F, rr(0.04, 0.04, F.W - 0.04, 0.60, 0.05), fc="white", ec=c, lw=0.25, z=7)
    poly(ax, F, rr(0.04, 0.64, F.W - 0.04, F.D - 0.04, 0.05), fc="white", ec=c, lw=0.25, z=7)
    poly(ax, F, rr(0.12, 0.08, F.W - 0.12, 0.26, 0.06), fc="#e8dcc8", ec=c, lw=0.2, z=8)


def bench(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; F = Frame(x0, y0, x1, y1, f.get("back", "W"))
    poly(ax, F, rr(0, 0, F.W, F.D, 0.03), fc=WOOD, ec=c, lw=lw, z=6)
    poly(ax, F, rr(0, 0, F.W, 0.08, 0.02), fc="#cdb58f", ec=c, lw=0.25, z=7)
    t = 0.14
    while t < F.D - 0.04: ln(ax, F, [(0.03, t), (F.W - 0.03, t)], c="#b9a07a", lw=0.2, z=7); t += 0.08


def stone(ax, f, c, lw):
    x, y = f["a"][0], f["a"][1]
    F = Frame(x - 0.22, y - 0.16, x + 0.22, y + 0.16, "N")
    poly(ax, F, rr(0, 0, F.W, F.D, 0.08), fc="#e2ded6", ec="#9a958c", lw=0.3, z=4)


def shrub(ax, f, c, lw):
    x, y = f["a"][0], f["a"][1]; r = f.get("r", 0.35)
    from matplotlib.patches import Ellipse
    ax.add_patch(Ellipse((x + r * 0.25, y - r * 0.25), 2 * r, 1.8 * r, fc="#000", alpha=0.08, ec="none", zorder=4.5))
    for k in range(8):
        t = 2 * math.pi * k / 8 + 0.3
        ax.add_patch(Circle((x + r * 0.5 * math.cos(t), y + r * 0.5 * math.sin(t)), r * 0.52, fc="#7fa86a", ec="#5a7f4a", lw=0.2, zorder=5))
    ax.add_patch(Circle((x, y), r * 0.55, fc="#93bb7c", ec="#5a7f4a", lw=0.2, zorder=5.1))


def tree_plan(ax, x, y, r, seed=1):
    """Árbol en planta: sombra, copa con lóbulos y nervaduras, tronco."""
    import random
    from matplotlib.patches import Ellipse
    rnd = random.Random(seed)
    ax.add_patch(Ellipse((x + r * 0.35, y - r * 0.35), 2.1 * r, 1.9 * r, fc="#000", alpha=0.08, ec="none", zorder=7.8))
    for k in range(11):
        t = 2 * math.pi * k / 11 + rnd.uniform(-0.15, 0.15)
        ax.add_patch(Circle((x + r * 0.62 * math.cos(t), y + r * 0.62 * math.sin(t)), r * rnd.uniform(0.40, 0.48), fc="#9cc184", ec="#5f8a4c", lw=0.25, alpha=0.92, zorder=8))
    ax.add_patch(Circle((x, y), r * 0.72, fc="#a9cc90", ec="none", alpha=0.95, zorder=8.1))
    for k in range(7):
        t = 2 * math.pi * k / 7 + rnd.uniform(0, 0.4)
        ax.plot([x, x + r * 0.75 * math.cos(t)], [y, y + r * 0.75 * math.sin(t)], color="#6f9a5a", lw=0.25, zorder=8.2)
    ax.add_patch(Circle((x, y), 0.07, fc="#6b4a34", ec="none", zorder=8.3))


def moto2d(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; cx = (x0 + x1) / 2
    F = Frame(cx - 0.40, y0, cx + 0.40, y1, "S")          # s a lo ancho, t de atrás (y0) hacia adelante
    def R(s0, t0, s1, t1, r, fc, ec=c, lw_=0.3, z=6.5): poly(ax, F, rr(s0, t0, s1, t1, r), fc=fc, ec=ec, lw=lw_, z=z)
    R(0.34, 0.05, 0.46, 0.60, 0.05, "#555")                 # rueda trasera
    R(0.34, F.D - 0.62, 0.46, F.D - 0.05, 0.05, "#555")     # rueda delantera
    R(0.28, 0.35, 0.52, 1.30, 0.10, "#e6e6e6")              # cuerpo
    R(0.30, 0.45, 0.50, 1.00, 0.08, "#3a3a3a")              # asiento
    R(0.27, 1.05, 0.53, 1.40, 0.12, "#b3191c")              # tanque
    R(0.06, 1.48, 0.74, 1.54, 0.02, "#3a3a3a")              # manubrio
    for s_ in (0.06, 0.74): circ(ax, F, s_, 1.51, 0.035, fc="#ccc", ec=c, lw=0.2, z=7)


def bikes2d(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; xc = (x0 + x1) / 2
    if f.get("wall"):                                         # Rev. L: 3 bicicletas colgadas de la rueda delantera en el muro del fondo (y1)
        for k in range(3):
            xx = x0 + 0.25 + k * (x1 - x0 - 0.5) / 2
            ax.add_patch(MPoly([(xx - 0.03, y0 + 0.05), (xx + 0.03, y0 + 0.05), (xx + 0.03, y1 - 0.04), (xx - 0.03, y1 - 0.04)], fc="#555", ec="none", zorder=6.5))
            ax.plot([xx, xx], [y0 + 0.15, y1 - 0.20], color="#1f6fb5", lw=0.7, zorder=6.6)
            ax.plot([xx - 0.27, xx + 0.27], [y1 - 0.35, y1 - 0.35], color="#333", lw=0.6, zorder=6.7)      # manubrio
            ax.add_patch(MPoly([(xx - 0.06, y0 + 0.30), (xx + 0.06, y0 + 0.30), (xx + 0.05, y0 + 0.48), (xx - 0.05, y0 + 0.48)], fc="#333", ec="none", zorder=6.7))
        ax.plot([x0 + 0.05, x1 - 0.05], [y1 - 0.02, y1 - 0.02], color=c, lw=0.6, zorder=6.4)               # riel de ganchos
        return
    for k in range(3):
        yc = y0 + 0.3 + k * 0.6
        for xx in (xc - 0.51, xc + 0.51):
            ax.add_patch(MPoly([(xx - 0.33, yc - 0.02), (xx + 0.33, yc - 0.02), (xx + 0.33, yc + 0.02), (xx - 0.33, yc + 0.02)], fc="#555", ec="none", zorder=6.5))
        ax.plot([xc - 0.51, xc + 0.51], [yc, yc], color="#1f6fb5", lw=0.7, zorder=6.6)
        ax.plot([xc + 0.36, xc + 0.36], [yc - 0.27, yc + 0.27], color="#333", lw=0.6, zorder=6.7)      # manubrio
        ax.add_patch(MPoly([(xc - 0.24, yc - 0.06), (xc - 0.06, yc - 0.05), (xc - 0.06, yc + 0.05), (xc - 0.24, yc + 0.06)], fc="#333", ec="none", zorder=6.7))
    ax.plot([xc - 0.75, xc - 0.75], [y0 + 0.1, y1 - 0.1], color=c, lw=0.6, zorder=6.4)                    # bicicletero


def stack2d(ax, f, c, lw):
    """Torre lavadora (abajo) + secadora (arriba), vista en planta: se ve la secadora con su puerta."""
    x0, y0, x1, y1 = f["a"]; back = {"E": "W", "W": "E"}[f.get("face", "E")]
    F = Frame(x0, y0, x1, y1, back)
    poly(ax, F, rr(0, 0, F.W, F.D, 0.03), fc="white", ec=c, lw=0.4, z=7)
    poly(ax, F, rr(0.04, 0.03, F.W - 0.04, 0.12, 0.01), fc="#e6e6e6", ec=c, lw=0.25, z=7.1)
    circ(ax, F, F.W / 2, F.D * 0.58, min(F.W, F.D) * 0.30, fc=GLASS, ec=c, lw=0.3, z=7.2)
    circ(ax, F, F.W / 2, F.D * 0.58, min(F.W, F.D) * 0.18, fc="none", ec="#8aa", lw=0.2, z=7.3)
    x, y = F.p(F.W / 2, F.D + 0.10)
    ax.text(x, y, "L/S", fontsize=3.2, ha="center", va="center", color=c, zorder=7.4)


def island(ax, f, c, lw):
    """Isla de cocina con cubierta volada y bancos del lado de la sala."""
    x0, y0, x1, y1 = f["a"]; side = f.get("seats", "W")
    ax.add_patch(MPoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fc="#f0f0f0", ec=c, lw=lw, zorder=6))
    ax.add_patch(MPoly([(x0 + 0.04, y0 + 0.04), (x1 - 0.04, y0 + 0.04), (x1 - 0.04, y1 - 0.04), (x0 + 0.04, y1 - 0.04)], fill=False, ec="#999", lw=0.2, zorder=6.1, ls=(0, (3, 2))))
    if side in ("S", "N"):                                    # Rev. L: barra con bancos a lo largo (apto. C)
        ys = y0 - 0.30 if side == "S" else y1 + 0.30; n = max(2, int((x1 - x0) / 0.45))
        pts = [(x0 + (x1 - x0) * (k + 0.5) / n, ys) for k in range(n)]
    else:
        xs = x0 - 0.30 if side == "W" else x1 + 0.30
        pts = [(xs, yy) for yy in (y0 + 0.40, y1 - 0.40)]
    for (xx, yy) in pts:
        ax.add_patch(Circle((xx, yy), 0.17, fc=WOOD, ec=c, lw=0.3, zorder=6.2)); ax.add_patch(Circle((xx, yy), 0.10, fc="#d9cbb5", ec=c, lw=0.2, zorder=6.3))


def glass(ax, p, q, c="#4a8fc0"):
    ax.plot([p[0], q[0]], [p[1], q[1]], color="#bcd9ec", lw=2.2, zorder=8.5, solid_capstyle="butt")
    ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=0.6, zorder=8.6)


def cs_doors(ax, side, c, door):
    """Puertas de 2 hojas del clóset de servicio (abren hacia el pasillo)."""
    (dx, y0), (_, y1) = door; s = 1 if side == "A" else -1        # A abre hacia +x, B hacia -x
    w = (y1 - y0) / 2
    for (yh, d) in ((y0, 1), (y1, -1)):
        ax.plot([dx, dx + s * w], [yh, yh], color=c, lw=0.6, zorder=8)
        ts = [i / 16 for i in range(17)]
        ax.plot([dx + s * w * math.cos(t * math.pi / 2) for t in ts], [yh + d * w * math.sin(t * math.pi / 2) for t in ts], color=c, lw=0.25, zorder=8)
