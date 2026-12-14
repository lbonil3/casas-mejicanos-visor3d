"""Rev. K: mobiliario 3D detallado para el visor y la realidad aumentada.

Usa las mismas huellas de m.FURN que los planos (furn2.Frame para orientar cada pieza) y emite
primitivas 'rbox' (caja redondeada) y 'ell' (elipsoide) además de 'box' y 'cyl'.
"""
import math
from furn2 import Frame


def _r(v): return round(v, 4)
FRONT = {"N": (0, -1), "S": (0, 1), "E": (-1, 0), "W": (1, 0)}       # lado del respaldo → hacia dónde mira el frente
FACE = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}


class Emit:
    def __init__(self, OUT, grp, z0, U):
        self.OUT, self.g, self.z0, self.U = OUT, grp, z0, U

    def _add(self, d):
        d.update(self.U); self.OUT[self.g].append(d)

    def box(self, x0, y0, z0, x1, y1, z1, m):
        self._add(dict(t="box", a=[_r(min(x0, x1)), _r(min(y0, y1)), _r(self.z0 + min(z0, z1)), _r(max(x0, x1)), _r(max(y0, y1)), _r(self.z0 + max(z0, z1))], m=m))

    def rbox(self, x0, y0, z0, x1, y1, z1, m, r=0.03):
        self._add(dict(t="rbox", a=[_r(min(x0, x1)), _r(min(y0, y1)), _r(self.z0 + min(z0, z1)), _r(max(x0, x1)), _r(max(y0, y1)), _r(self.z0 + max(z0, z1))], r=r, m=m))

    def ell(self, x, y, z, rx, ry, rz, m):
        self._add(dict(t="ell", c=[_r(x), _r(y), _r(self.z0 + z)], s=[_r(rx), _r(ry), _r(rz)], m=m))

    def cyl(self, x, y, z0, r, h, m, r2=None):
        d = dict(t="cyl", c=[_r(x), _r(y)], z0=_r(self.z0 + z0), r=r, h=h, m=m)
        if r2 is not None: d["r2"] = r2
        self._add(d)

    # dic-2026: pieza de dibujo modelada en el visor (muebles.js): centro, ancho W, fondo D y frente f (vector en planta)
    def kit(self, kind, cx, cy, W=None, D=None, f=(0, -1), dz=0.0, **kw):
        d = dict(t="kit", kind=kind, c=[_r(cx), _r(cy)], z=_r(self.z0 + dz), f=[_r(f[0]), _r(f[1])])
        if W is not None: d["W"] = _r(W)
        if D is not None: d["D"] = _r(D)
        d.update(kw); self._add(d)

    def kitF(self, kind, F, **kw):
        (ax, ay), (bx, by) = F.p(0, 0), F.p(F.W, F.D)
        self.kit(kind, (ax + bx) / 2, (ay + by) / 2, F.W, F.D, FRONT[F.back], **kw)

    # ---- en marco local (s a lo largo del respaldo, t hacia el frente)
    def lb(self, F, s0, t0, s1, t1, z0, z1, m, r=None):
        a, b = F.p(s0, t0), F.p(s1, t1)
        (self.rbox if r else self.box)(a[0], a[1], z0, b[0], b[1], z1, m, **({"r": r} if r else {}))

    def le(self, F, s, t, z, rs, rt, rz, m):
        x, y = F.p(s, t)
        rx, ry = (rs, rt) if F.back in ("N", "S") else (rt, rs)
        self.ell(x, y, z, rx, ry, rz, m)

    def lc(self, F, s, t, z0, r, h, m, r2=None):
        x, y = F.p(s, t); self.cyl(x, y, z0, r, h, m, r2)


def legs(E, F, s0, t0, s1, t1, h, m="steel", r=0.018, inset=0.05):
    for s in (s0 + inset, s1 - inset):
        for t in (t0 + inset, t1 - inset): E.lc(F, s, t, 0.0, r, h, m)


def chair(E, F, back_far=False):
    W, D = F.W, F.D
    legs(E, F, 0, 0, W, D, 0.43, "woodDark", r=0.016, inset=0.04)
    E.lb(F, 0.0, 0.0, W, D, 0.43, 0.47, "woodDark", r=0.015)
    E.lb(F, 0.02, 0.03, W - 0.02, D - 0.03, 0.47, 0.50, "fabricBeige", r=0.02)
    tb = (D - 0.05, D) if back_far else (0.0, 0.05)
    E.lb(F, 0.0, tb[0], W, tb[1], 0.47, 0.90, "woodDark", r=0.015)


def plant(E, x, y, h=1.1):
    E.cyl(x, y, 0.0, 0.16, 0.34, "pot", r2=0.19)
    E.cyl(x, y, 0.30, 0.17, 0.03, "earth")
    E.ell(x, y, 0.30 + h * 0.45, 0.28, 0.28, h * 0.42, "leaves")
    E.ell(x + 0.10, y - 0.06, 0.30 + h * 0.75, 0.20, 0.20, h * 0.25, "leaves")


def draw_kit(E, f):
    """Dic-2026: muebles y objetos de dibujo (el visor los modela en muebles.js). Devuelve False si el tipo no tiene modelo."""
    t, a = f["t"], f["a"]
    if t == "bed":
        E.kitF("bed", Frame(*a, f["head"]))
    elif t == "ns":
        E.kitF("ns", Frame(*a, f.get("back", "N")))
    elif t == "closet":
        E.kitF("closet", Frame(*a, f.get("back") or ("E" if f["rod"] == "y" else "N")))
    elif t == "desk":
        x0, y0, x1, y1 = a; back = "E" if (y1 - y0) > (x1 - x0) else "N"; F = Frame(x0, y0, x1, y1, back)
        E.kitF("desk", F)
        cx, cy = F.p(F.W * 0.5, F.D + 0.30); fx, fy = FRONT[back]
        E.kit("ochair", cx, cy, f=(-fx, -fy))
    elif t in ("sofa", "arm"):
        F = Frame(*a, f.get("back", "N"))
        E.kitF(t, F, **({"col": "cfbf9f"} if t == "arm" else {}))
    elif t == "ctable":
        E.kitF("ctable", Frame(*a, "N"))
    elif t == "tv":
        x0, y0, x1, y1 = a; back = "W" if (y1 - y0) > (x1 - x0) else "S"
        if x0 > 13.0 and back == "W": back = "E"
        F = Frame(x0, y0, x1, y1, f.get("back") or back); E.kitF("tv", F)
        px, py = F.p(F.W + 0.25, 0.20); E.kit("plant", px, py, h=1.2)
    elif t == "dtable":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, "N")
        E.kitF("dtable", F, pendant=False)                   # la lámpara colgante ya sale de las luminarias (tipo C)
        n = max(2, round((x1 - x0) / 0.62))
        for k in range(n):
            cx = x0 + (x1 - x0) * (k + 0.5) / n
            E.kit("chair", cx, y0 - 0.24, 0.44, 0.42, (0, 1)); E.kit("chair", cx, y1 + 0.24, 0.44, 0.42, (0, -1))
    elif t == "stove":
        x0, y0, x1, y1 = a; wide = (x1 - x0) >= (y1 - y0)
        E.kit("cooktop", (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0), (0, -1) if wide else (1, 0))
    elif t == "sink":
        E.kitF("sink", Frame(*a, "N"))
    elif t == "fridge":
        x0, y0, x1, y1 = a; E.kitF("fridge", Frame(x0, y0, x1, y1, f.get("back") or ("E" if x0 < 13 else "W")))
    elif t == "wc":
        ux, uy = FACE[f["face"]]; E.kit("wc", a[0] - ux * 0.07, a[1] - uy * 0.07, f=(ux, uy))
    elif t == "lav":
        E.kit("lav", a[0], a[1], 0.55, 0.45, FACE[f["face"]])
    elif t == "planter":
        x0, y0, x1, y1 = a; E.kit("planter", (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
    elif t == "pot":
        E.kit("pot", a[0], a[1], r=f.get("r", 0.25))
    elif t == "grill":
        E.kitF("grill", Frame(*a, f.get("back", "N")))
    elif t == "lounger":
        E.kitF("lounger", Frame(*a, f.get("head", "N")))
    elif t == "bench":
        E.kitF("bench", Frame(*a, f.get("back", "W")))
    elif t == "stone":
        E.kit("stone", a[0], a[1], seed=int(a[0] * 7 + a[1] * 13) % 97)
    elif t == "shrub":
        E.kit("shrub", a[0], a[1], r=f.get("r", 0.35), seed=int(a[0] * 11 + a[1] * 5) % 89)
    elif t == "bollard":
        E.kit("bollard", a[0], a[1])
    elif t == "island":                                                 # isla de madera + cubierta (piezas simples) y bancos de dibujo
        x0, y0, x1, y1 = a; side = f.get("seats", "W")
        E.box(x0 + 0.05, y0 + 0.03, 0.0, x1 - 0.05, y1 - 0.03, 0.10, "black")
        E.rbox(x0, y0, 0.10, x1, y1, 0.88, "woodLight", r=0.01)
        if side in ("S", "N"):
            sg = -1 if side == "S" else 1
            E.rbox(x0 - 0.02, y0 - 0.25 if sg < 0 else y0, 0.88, x1 + 0.02, y1 if sg < 0 else y1 + 0.25, 0.92, "counter", r=0.01)
            ys = (y0 - 0.30) if sg < 0 else (y1 + 0.30); n = max(2, round((x1 - x0) / 0.50))
            for k in range(n): E.kit("stool", x0 + (x1 - x0) * (k + 0.5) / n, ys, f=(0, -sg), col=["cda35a", "3d6f72", "b9674f"][k % 3])
        else:
            ov = -0.25 if side == "W" else 0.25
            E.rbox(x0 + ov if side == "W" else x0, y0 - 0.02, 0.88, x1 if side == "W" else x1 + 0.25, y1 + 0.02, 0.92, "counter", r=0.01)
            xs = x0 - 0.30 if side == "W" else x1 + 0.30
            for k, yy in enumerate((y0 + 0.40, y1 - 0.40)): E.kit("stool", xs, yy, f=(1 if side == "W" else -1, 0), col=["cda35a", "3d6f72"][k])
    else:
        return False
    return True


def draw(E, f, level_rooms=None):
    if draw_kit(E, f): return True
    t, a = f["t"], f["a"]
    if t == "bed":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f["head"]); W, D = F.W, F.D
        E.lb(F, 0.02, 0.07, W - 0.02, D - 0.02, 0.10, 0.28, "woodDark", r=0.02)              # base
        legs(E, F, 0.02, 0.07, W - 0.02, D - 0.02, 0.10, "woodDark", r=0.025, inset=0.08)
        E.lb(F, 0.0, 0.0, W, 0.07, 0.05, 1.05, "woodDark", r=0.025)                           # cabecera
        E.lb(F, 0.06, 0.02, W - 0.06, 0.09, 0.32, 0.98, "fabricBeige", r=0.03)               # panel tapizado
        E.lb(F, 0.03, 0.08, W - 0.03, D - 0.03, 0.28, 0.52, "linen", r=0.06)                 # colchón
        E.lb(F, 0.0, 0.62, W, D, 0.40, 0.56, "blanket", r=0.05)                               # edredón
        E.lb(F, 0.0, 0.52, W, 0.76, 0.47, 0.59, "linen", r=0.05)                              # doblez
        E.lb(F, 0.02, D - 0.45, W - 0.02, D - 0.05, 0.56, 0.585, "fabricBeige", r=0.01)      # pie de cama
        n = 2 if W > 1.1 else 1; pw = (W - 0.18 - 0.06 * (n - 1)) / n
        for k in range(n):
            s0 = 0.09 + k * (pw + 0.06)
            E.le(F, s0 + pw / 2, 0.30, 0.62, pw / 2, 0.17, 0.07, "linen")
    elif t == "ns":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, "N")
        E.lb(F, 0, 0, F.W, F.D, 0.0, 0.50, "wood", r=0.015)
        cs, ct = F.W / 2, F.D / 2
        E.lc(F, cs, ct, 0.50, 0.06, 0.03, "steel"); E.lc(F, cs, ct, 0.53, 0.012, 0.26, "steel")
        E.lc(F, cs, ct, 0.70, 0.13, 0.17, "lampshade", r2=0.09)
    elif t == "closet":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("back") or ("E" if f["rod"] == "y" else "N"))
        E.lb(F, 0, 0, F.W, F.D - 0.02, 0.0, 2.20, "wood", r=0.01)
        n = max(2, round(F.W / 0.55))
        for k in range(n):                                                                    # puertas
            s0 = k * F.W / n
            E.lb(F, s0 + 0.004, F.D - 0.03, s0 + F.W / n - 0.004, F.D, 0.04, 2.18, "woodLight", r=0.006)
            sh = s0 + (F.W / n - 0.06 if k % 2 == 0 else 0.06)
            E.lb(F, sh - 0.01, F.D, sh + 0.01, F.D + 0.025, 0.95, 1.25, "steel")
    elif t == "desk":
        x0, y0, x1, y1 = a; back = "E" if (y1 - y0) > (x1 - x0) else "N"; F = Frame(x0, y0, x1, y1, back)
        legs(E, F, 0, 0, F.W, F.D, 0.72, "steel", r=0.015, inset=0.04)
        E.lb(F, 0, 0, F.W, F.D, 0.72, 0.75, "wood", r=0.01)
        E.lb(F, F.W * 0.32, 0.06, F.W * 0.62, 0.08, 0.80, 1.10, "black")                     # monitor
        E.lc(F, F.W * 0.47, 0.10, 0.75, 0.05, 0.05, "black")
        E.lc(F, F.W * 0.14, 0.12, 0.75, 0.05, 0.02, "steel"); E.lc(F, F.W * 0.14, 0.12, 0.77, 0.01, 0.32, "steel")
        E.lc(F, F.W * 0.14, 0.12, 1.06, 0.08, 0.10, "lampshade", r2=0.05)
        a2, b2 = F.p(F.W * 0.5 - 0.23, F.D + 0.05), F.p(F.W * 0.5 + 0.23, F.D + 0.50)
        chair(E, Frame(min(a2[0], b2[0]), min(a2[1], b2[1]), max(a2[0], b2[0]), max(a2[1], b2[1]), back), back_far=True)
    elif t in ("sofa", "arm"):
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("back", "N")); W, D = F.W, F.D
        ar = 0.16 if t == "sofa" else 0.12
        legs(E, F, 0, 0, W, D, 0.10, "woodDark", r=0.02, inset=0.06)
        E.lb(F, 0, 0, W, D, 0.10, 0.40, "fabricGray", r=0.04)
        E.lb(F, 0, 0, W, 0.22, 0.10, 0.86, "fabricGray", r=0.06)                              # respaldo
        for s0 in (0.0, W - ar): E.lb(F, s0, 0, s0 + ar, D, 0.10, 0.62, "fabricGray", r=0.06)   # brazos
        n = (3 if W > 1.8 else 2) if t == "sofa" else 1; cw = (W - 2 * ar - 0.02 * (n - 1)) / n
        for k in range(n):
            s0 = ar + k * (cw + 0.02)
            E.lb(F, s0, 0.22, s0 + cw, D - 0.02, 0.40, 0.52, "fabricGray", r=0.05)            # asiento
            E.lb(F, s0, 0.16, s0 + cw, 0.34, 0.52, 0.84, "fabricGray", r=0.06)                # cojín de respaldo
        if t == "sofa":
            for s in (ar + 0.22, W - ar - 0.22): E.le(F, s, 0.38, 0.70, 0.18, 0.07, 0.17, "fabricBeige")
    elif t == "ctable":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, "N")
        E.lb(F, -0.36, -0.45, F.W + 0.36, F.D + 0.45, 0.0, 0.012, "rug", r=0.005)
        legs(E, F, 0, 0, F.W, F.D, 0.38, "woodDark", r=0.02, inset=0.06)
        E.lb(F, 0, 0, F.W, F.D, 0.36, 0.40, "wood", r=0.03)
        E.lb(F, 0.05, 0.05, F.W - 0.05, F.D - 0.05, 0.12, 0.14, "wood", r=0.02)
        E.lc(F, F.W * 0.5, F.D * 0.35, 0.40, 0.05, 0.16, "glass", r2=0.035)
        E.le(F, F.W * 0.5, F.D * 0.35, 0.62, 0.10, 0.10, 0.08, "leaves")
        E.lb(F, F.W * 0.20, F.D * 0.60, F.W * 0.55, F.D * 0.85, 0.40, 0.43, "fabricBeige", r=0.005)   # libros
    elif t == "tv":
        x0, y0, x1, y1 = a; back = "W" if (y1 - y0) > (x1 - x0) else "S"
        if x0 > 13.0 and back == "W": back = "E"
        F = Frame(x0, y0, x1, y1, f.get("back") or back)
        E.lb(F, 0, 0, F.W, F.D, 0.06, 0.50, "woodDark", r=0.015)
        legs(E, F, 0, 0, F.W, F.D, 0.06, "steel", r=0.012, inset=0.05)
        E.lb(F, F.W * 0.12, 0.06, F.W * 0.88, 0.09, 0.62, 1.38, "black", r=0.01)             # pantalla 55"
        E.lb(F, F.W * 0.45, 0.09, F.W * 0.55, 0.20, 0.50, 0.64, "black")
        plant(E, *F.p(F.W + 0.25, 0.20), h=1.2)
    elif t == "dtable":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, "N")
        n = max(2, round((x1 - x0) / 0.62))
        for k in range(n):
            cx = x0 + (x1 - x0) * (k + 0.5) / n
            chair(E, Frame(cx - 0.21, y0 - 0.44, cx + 0.21, y0 - 0.04, "S"))
            chair(E, Frame(cx - 0.21, y1 + 0.04, cx + 0.21, y1 + 0.44, "N"))
        legs(E, F, 0, 0, F.W, F.D, 0.72, "woodDark", r=0.025, inset=0.07)
        E.lb(F, 0, 0, F.W, F.D, 0.72, 0.76, "wood", r=0.02)
        E.lb(F, 0.25, F.D / 2 - 0.12, F.W - 0.25, F.D / 2 + 0.12, 0.76, 0.765, "linen")
        E.lc(F, F.W / 2, F.D / 2, 0.765, 0.06, 0.18, "glass", r2=0.04)
        E.le(F, F.W / 2, F.D / 2, 1.0, 0.11, 0.11, 0.09, "leaves")
        E.lc(F, F.W / 2, F.D / 2, 1.55, 0.006, 1.00, "black")                                # lámpara colgante
        E.lc(F, F.W / 2, F.D / 2, 1.40, 0.22, 0.16, "lampshade", r2=0.05)
    elif t == "stove":
        x0, y0, x1, y1 = a
        E.box(x0 + 0.02, y0 + 0.02, 0.90, x1 - 0.02, y1 - 0.02, 0.92, "black")
        for dx in (0.3, 0.7):
            for dy in (0.27, 0.73): E.cyl(x0 + (x1 - x0) * dx, y0 + (y1 - y0) * dy, 0.92, 0.075, 0.006, "steel")
    elif t == "sink":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, "N")
        E.lb(F, 0, 0, F.W, F.D, 0.86, 0.91, "steel")
        bw = (F.W - 0.14) / 2
        for k in range(2):
            s0 = 0.05 + k * (bw + 0.04); E.lb(F, s0, 0.10, s0 + bw, F.D - 0.05, 0.905, 0.912, "black")
        E.lc(F, F.W / 2, 0.05, 0.91, 0.02, 0.32, "steel")                                    # grifo
        E.lb(F, F.W / 2 - 0.015, 0.05, F.W / 2 + 0.015, 0.24, 1.20, 1.23, "steel")
    elif t == "fridge":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("back") or ("E" if x0 < 13 else "W"))
        E.lb(F, 0, 0, F.W, F.D, 0.0, 1.80, "steel", r=0.03)
        E.lb(F, 0.02, F.D, F.W - 0.02, F.D + 0.005, 1.15, 1.152, "black")
        for z0, z1 in ((0.55, 1.05), (1.25, 1.60)): E.lb(F, F.W - 0.10, F.D, F.W - 0.08, F.D + 0.04, z0, z1, "alu")
    elif t == "washer":
        x0, y0, x1, y1 = a
        d = dict(t="appl", kind="top", a=[_r(x0), _r(y0), _r(x1), _r(y1)], z=_r(E.z0), f=[0, -1]); d.update(E.U); E.OUT[E.g].append(d)
    elif t == "wc":
        ux, uy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[f["face"]]
        cx, cy = a; bx_, by_ = cx - ux * 0.35, cy - uy * 0.35; px, py = -uy, ux
        P = lambda s, t: (bx_ + px * s + ux * t, by_ + py * s + uy * t)
        def rb(s0, t0, s1, t1, z0, z1, m, r):
            p, q = P(s0, t0), P(s1, t1); E.rbox(p[0], p[1], z0, q[0], q[1], z1, m, r=r)
        rb(-0.21, 0.0, 0.21, 0.18, 0.38, 0.80, "ceramic", 0.03)                          # tanque
        rb(-0.22, -0.005, 0.22, 0.19, 0.80, 0.83, "ceramic", 0.015)
        x, y = P(0, 0.09); E.cyl(x, y, 0.83, 0.022, 0.008, "steel")
        x, y = P(0, 0.34); E.cyl(x, y, 0.0, 0.11, 0.30, "ceramic", r2=0.15)                 # pedestal
        rxy = (0.19, 0.25) if ux == 0 else (0.25, 0.19)
        x, y = P(0, 0.42); E.ell(x, y, 0.33, rxy[0], rxy[1], 0.09, "ceramic")              # taza
        E.ell(x, y, 0.41, rxy[0] * 1.02, rxy[1] * 1.02, 0.018, "white")                    # asiento
    elif t == "lav":
        w, d = 0.55, 0.45
        ux, uy = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[f["face"]]
        cx, cy = a; px, py = -uy, ux
        P = lambda s, t: (cx + px * s + ux * (t - d / 2), cy + py * s + uy * (t - d / 2))
        def rb(s0, t0, s1, t1, z0, z1, m, r):
            p, q = P(s0, t0), P(s1, t1); E.rbox(p[0], p[1], z0, q[0], q[1], z1, m, r=r)
        rb(-w / 2, 0.0, w / 2, d, 0.12, 0.80, "wood", 0.015)                                # mueble
        rb(-w / 2 + 0.01, d - 0.005, -0.005, d + 0.01, 0.16, 0.76, "woodLight", 0.006)
        rb(0.005, d - 0.005, w / 2 - 0.01, d + 0.01, 0.16, 0.76, "woodLight", 0.006)
        rb(-w / 2 - 0.01, -0.005, w / 2 + 0.01, d + 0.015, 0.80, 0.83, "white", 0.01)      # cubierta
        x, y = P(0, d * 0.56); rxy = (w * 0.24, d * 0.30) if ux == 0 else (d * 0.30, w * 0.24)
        E.ell(x, y, 0.86, rxy[0], rxy[1], 0.06, "ceramic")                                 # ovalín de sobreponer
        x, y = P(0, 0.07); E.cyl(x, y, 0.83, 0.02, 0.20, "steel")
        p, q = P(-0.012, 0.07), P(0.012, 0.20); E.box(p[0], p[1], 1.00, q[0], q[1], 1.02, "steel")
        p, q = P(-0.30, -0.01), P(0.30, 0.012); E.box(p[0], p[1], 1.05, q[0], q[1], 1.85, "mirror")   # espejo
        p, q = P(-0.12, 0.012), P(0.12, 0.05); E.box(p[0], p[1], 1.92, q[0], q[1], 1.96, "lampshade")  # aplique V
    elif t == "car":
        cx, cy = a; Lc, Wc = f["L"], f["W"]
        if not f.get("show"): return True                               # Rev. L: solo se modelan los autos marcados en el modelo (E-1, E-2 y E-4)
        car3d(E, cx, cy, Lc - 0.15, Wc, f["show"], sedan=bool(f.get("sedan")))
    elif t == "planter":
        x0, y0, x1, y1 = a
        E.rbox(x0, y0, 0.0, x1, y1, 0.55, "concrete", r=0.03)
        E.box(x0 + 0.04, y0 + 0.04, 0.50, x1 - 0.04, y1 - 0.04, 0.52, "earth")
        k = x0 + 0.18
        while k < x1 - 0.1:
            E.ell(k, (y0 + y1) / 2, 0.68, 0.17, 0.15, 0.20, "leaves"); k += 0.27
    elif t == "pot":
        x, y = a[0], a[1]; r = f.get("r", 0.25)
        E.cyl(x, y, 0.0, r * 0.75, 0.55, "pot", r2=r)
        E.ell(x, y, 0.95, r * 1.1, r * 1.1, 0.45, "leaves"); E.ell(x + 0.08, y - 0.05, 1.30, r * 0.8, r * 0.8, 0.30, "leaves")
    elif t == "grill":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("back", "N"))
        E.lb(F, 0, 0, F.W, F.D, 0.0, 0.88, "concrete", r=0.02)
        E.lb(F, -0.01, -0.01, F.W + 0.01, F.D + 0.01, 0.88, 0.92, "counter", r=0.01)
        E.lb(F, 0.08, 0.06, 0.68, F.D - 0.06, 0.92, 1.02, "black", r=0.02)
        E.lb(F, 0.08, 0.00, 0.68, 0.06, 0.92, 1.30, "steel", r=0.01)                         # tapa abierta
        E.lb(F, 0.90, 0.10, 1.40, F.D - 0.08, 0.905, 0.925, "steel")
        E.lc(F, 1.15, 0.08, 0.92, 0.02, 0.30, "steel")
    elif t == "lounger":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("head", "N"))
        legs(E, F, 0, 0, F.W, F.D, 0.22, "alu", r=0.015, inset=0.05)
        E.lb(F, 0, 0.62, F.W, F.D, 0.22, 0.32, "fabricBeige", r=0.04)
        E.lb(F, 0, 0.05, F.W, 0.66, 0.30, 0.42, "fabricBeige", r=0.04)                       # respaldo reclinado (escalón)
        E.lb(F, 0, 0.05, F.W, 0.36, 0.40, 0.60, "fabricBeige", r=0.05)
        E.lb(F, 0.12, 0.08, F.W - 0.12, 0.30, 0.58, 0.68, "linen", r=0.05)
    elif t == "bench":
        x0, y0, x1, y1 = a; F = Frame(x0, y0, x1, y1, f.get("back", "W"))
        for s_ in (0.15, F.W - 0.15): E.lb(F, s_ - 0.04, 0.05, s_ + 0.04, F.D - 0.02, 0.0, 0.42, "concrete", r=0.01)
        k = 0.12
        while k < F.D - 0.02: E.lb(F, 0.0, k - 0.035, F.W, k + 0.035, 0.42, 0.46, "wood", r=0.008); k += 0.085
        E.lb(F, 0.0, 0.0, F.W, 0.06, 0.46, 0.85, "wood", r=0.01)
    elif t == "stone":
        x, y = a[0], a[1]; E.rbox(x - 0.22, y - 0.16, -0.06, x + 0.22, y + 0.16, -0.025, "concrete", r=0.03)
    elif t == "shrub":
        x, y = a[0], a[1]; r = f.get("r", 0.35)
        E.ell(x, y, r * 0.55, r, r, r * 0.75, "leaves"); E.ell(x + r * 0.3, y - r * 0.2, r * 0.9, r * 0.6, r * 0.6, r * 0.5, "leaves")
    elif t == "stack":                                                  # torre lavadora + secadora
        x0, y0, x1, y1 = a; back = {"E": "W", "W": "E"}[f.get("face", "E")]; F = Frame(x0, y0, x1, y1, back)
        if True:                                                        # dic-2026: torre lavadora-secadora detallada
            fr = {"E": (1, 0), "W": (-1, 0)}[f.get("face", "E")]
            d = dict(t="appl", kind="stack", a=[_r(x0), _r(y0), _r(x1), _r(y1)], z=_r(E.z0), f=list(fr)); d.update(E.U); E.OUT[E.g].append(d); return True
        for z0_, z1_ in ((0.02, 0.86), (0.90, 1.74)):
            E.lb(F, 0, 0, F.W, F.D, z0_, z1_, "white", r=0.03)
            fx_, fy_ = F.p(F.W / 2, F.D)
            dz = (z0_ + z1_) / 2 - 0.05
            if F.back in ("E", "W"):
                xa, xb = (fx_ - 0.01, fx_ + 0.012) if F.back == "W" else (fx_ - 0.012, fx_ + 0.01)
                E._add(dict(t="cylx", x0=_r(xa), x1=_r(xb), y=_r(fy_), z=_r(E.z0 + dz), r=0.20, m="glassDark"))
            E.lb(F, 0.04, F.D - 0.005, F.W - 0.04, F.D + 0.005, z1_ - 0.12, z1_ - 0.03, "steel")
        E.lb(F, 0.0, 0.0, F.W, F.D, 0.86, 0.90, "steel")
    elif t == "island":                                                 # isla de cocina + bancos
        x0, y0, x1, y1 = a; side = f.get("seats", "W")
        E.box(x0 + 0.05, y0 + 0.03, 0.0, x1 - 0.05, y1 - 0.03, 0.10, "black")
        E.rbox(x0, y0, 0.10, x1, y1, 0.88, "woodLight", r=0.01)
        if side in ("S", "N"):                                           # Rev. L: barra con bancos a lo largo (apto. C)
            sg = -1 if side == "S" else 1
            E.rbox(x0 - 0.02, min(y0, y0 + sg * 0.25) if sg < 0 else y0, 0.88, x1 + 0.02, y1 if sg < 0 else y1 + 0.25, 0.92, "counter", r=0.01)
            ys = (y0 - 0.30) if sg < 0 else (y1 + 0.30); n = max(2, round((x1 - x0) / 0.50))
            for k in range(n):
                xx = x0 + (x1 - x0) * (k + 0.5) / n
                E.cyl(xx, ys, 0.0, 0.18, 0.02, "steel"); E.cyl(xx, ys, 0.02, 0.025, 0.62, "steel")
                E.cyl(xx, ys, 0.60, 0.19, 0.06, "woodDark"); E.cyl(xx, ys, 0.30, 0.16, 0.012, "steel")
            return True
        ov = -0.25 if side == "W" else 0.25
        E.rbox(min(x0, x0 + ov) if side == "W" else x0, y0 - 0.02, 0.88, x1 if side == "W" else x1 + 0.25, y1 + 0.02, 0.92, "counter", r=0.01)
        xs = x0 - 0.30 if side == "W" else x1 + 0.30
        for yy in (y0 + 0.40, y1 - 0.40):
            E.cyl(xs, yy, 0.0, 0.18, 0.02, "steel"); E.cyl(xs, yy, 0.02, 0.025, 0.62, "steel")
            E.cyl(xs, yy, 0.60, 0.19, 0.06, "woodDark"); E.cyl(xs, yy, 0.30, 0.16, 0.012, "steel")
    elif t == "bollard":
        x, y = a[0], a[1]; E.cyl(x, y, -0.05, 0.06, 0.62, "alu"); E.cyl(x, y, 0.45, 0.065, 0.10, "lampshade"); E.cyl(x, y, 0.55, 0.075, 0.03, "alu")
    else:
        return False
    return True


def extras(E_for, level, E_people=None):
    """Plantas decorativas en salas y personas de escala (solo 3D)."""
    if E_people is not None:
        for (lv, x, y, fc, h, kind, walk) in PEOPLE:
            if lv == level:
                n = math.hypot(*fc); zb_ = E_people.z0
                if level == "PB":
                    import m as _m; E_people.z0 = zb_ + _m.ground_z(x, y)          # sobre la acera / el jardín con pendiente
                person3d(E_people, x, y, (fc[0] / n, fc[1] / n), h, kind, walk); E_people.z0 = zb_
    if level == "PB": return
    for (x, y) in ((6.45, 4.55), (19.45, 4.55)):
        E_for(x, y).kit("plant", x, y, h=1.3)


# ------------------------------------------------------------------ autos
def car3d(E, cx, cy, L, W, col, sedan=True):
    """Auto de calle (frente hacia +y). Dic-2026: se emite como una sola pieza 'car' que el visor modela en detalle."""
    rot = -90 if isinstance(E, Emit90) else 0
    d = dict(t="car", c=[_r(cx), _r(cy)], z=_r(E.z0), L=_r(L), W=_r(W), col=col, sedan=bool(sedan), rot=rot); d.update(E.U); E.OUT[E.g].append(d); return
    hw, hl = W / 2, L / 2
    Y = lambda v: cy + v
    E.rbox(cx - hw, Y(-hl), 0.22, cx + hw, Y(hl), 0.70, col, r=0.14)                       # carrocería baja
    E.rbox(cx - hw + 0.03, Y(hl - 1.05), 0.66, cx + hw - 0.03, Y(hl - 0.05), 0.80, col, r=0.10)   # capó
    rear0 = -hl + (0.95 if sedan else 0.35)
    E.rbox(cx - hw + 0.03, Y(-hl + 0.05), 0.66, cx + hw - 0.03, Y(rear0 + 0.1), 0.86, col, r=0.10)   # maletero
    # cabina: tres planos (parabrisas, ventanas y luneta) aproximados con cajas redondeadas escalonadas
    c0, c1 = rear0, hl - 1.05
    E.rbox(cx - hw + 0.08, Y(c0), 0.78, cx + hw - 0.08, Y(c1), 1.10, "glassDark", r=0.10)
    E.rbox(cx - hw + 0.13, Y(c0 + 0.18), 1.08, cx + hw - 0.13, Y(c1 - 0.30), 1.30, "glassDark", r=0.08)
    E.rbox(cx - hw + 0.15, Y(c0 + 0.30), 1.28, cx + hw - 0.15, Y(c1 - 0.45), 1.36, col, r=0.05)   # techo
    for s_ in (-1, 1):                                                                        # parantes
        x = cx + s_ * (hw - 0.115)
        E.box(x - 0.03, Y(c1 - 0.05), 0.80, x + 0.03, Y(c1), 1.30, col)
        E.box(x - 0.03, Y((c0 + c1) / 2 - 0.04), 0.80, x + 0.03, Y((c0 + c1) / 2 + 0.04), 1.32, col)
    # defensas, faros, placa, retrovisores, manijas
    E.rbox(cx - hw + 0.02, Y(hl - 0.08), 0.22, cx + hw - 0.02, Y(hl + 0.04), 0.45, "black", r=0.05)
    E.rbox(cx - hw + 0.02, Y(-hl - 0.04), 0.22, cx + hw - 0.02, Y(-hl + 0.08), 0.45, "black", r=0.05)
    for s_ in (-1, 1):
        E.rbox(cx + s_ * (hw - 0.30) - 0.17, Y(hl - 0.04), 0.58, cx + s_ * (hw - 0.30) + 0.17, Y(hl + 0.015), 0.68, "lampshade", r=0.02)
        E.rbox(cx + s_ * (hw - 0.22) - 0.14, Y(-hl - 0.015), 0.62, cx + s_ * (hw - 0.22) + 0.14, Y(-hl + 0.04), 0.72, "tail", r=0.02)
        E.rbox(cx + s_ * (hw + 0.02) - 0.06, Y(c1 - 0.10), 0.88, cx + s_ * (hw + 0.02) + 0.06, Y(c1 + 0.04), 0.98, col, r=0.03)
        for v in (c1 - 0.55, (c0 + c1) / 2 - 0.40):
            E.box(cx + s_ * (hw + 0.005) - 0.01, Y(v - 0.08), 0.68, cx + s_ * (hw + 0.005) + 0.01, Y(v + 0.08), 0.70, "alu")
    E.box(cx - 0.26, Y(-hl - 0.05), 0.47, cx + 0.26, Y(-hl - 0.035), 0.60, "white")
    E.box(cx - 0.40, Y(hl + 0.04), 0.48, cx + 0.40, Y(hl + 0.055), 0.56, "black")            # parrilla
    # ruedas con aro
    for s_ in (-1, 1):
        for v in (-hl + 0.80, hl - 0.78):
            xa, xb = (cx + hw - 0.22, cx + hw + 0.005) if s_ > 0 else (cx - hw - 0.005, cx - hw + 0.22)
            E._add(dict(t="cylx", x0=_r(xa), x1=_r(xb), y=_r(Y(v)), z=_r(E.z0 + 0.31), r=0.31, m="tire"))
            xr = (xb, xb + 0.008) if s_ > 0 else (xa - 0.008, xa)
            E._add(dict(t="cylx", x0=_r(xr[0]), x1=_r(xr[1]), y=_r(Y(v)), z=_r(E.z0 + 0.31), r=0.19, m="alu"))


# ------------------------------------------------------------------ personas
OUTFITS = [  # (camisa, pantalón, piel, pelo, vestido)
    ("shirtW", "jeans", "skin", "hair", False), ("shirtR", "pantsK", "skinL", "hair", False), ("dress", None, "skinL", "hairB", True),
    ("shirt", "pantsK", "skin", "hair", False), ("shirtY", "jeans", "skinL", "hairB", False), ("dressB", None, "skin", "hair", True),
]
WORKERS = [("vest", "jeans", "skin", "hair", False), ("shirt", "jeans", "skinL", "hair", False)]

def person3d(E, x, y, face=(0, -1), h=1.70, kind=0, walk=False, worker=None):
    """Persona de escala (estilo maqueta): zapatos, piernas, torso, brazos, cuello, cabeza y pelo. worker = índice → obrero con casco."""
    sh, pa, sk, ha, dress = OUTFITS[kind % len(OUTFITS)] if worker is None else WORKERS[worker % 2]
    if worker is None:                                                  # dic-2026: figura detallada (el visor la modela); los obreros de la animación siguen por piezas
        d = dict(t="person", c=[_r(x), _r(y)], z=_r(E.z0), f=[_r(face[0]), _r(face[1])], h=h, sh=sh, pa=pa, sk=sk, ha=ha, dress=bool(dress), walk=bool(walk)); d.update(E.U); E.OUT[E.g].append(d); return
    k = h / 1.70; ux, uy = face; px, py = -uy, ux
    P = lambda s, t: (x + px * s + ux * t, y + py * s + uy * t)
    def rb(s0, t0, s1, t1, z0, z1, m, r):
        a, b = P(s0, t0), P(s1, t1); E.rbox(a[0], a[1], z0 * k, b[0], b[1], z1 * k, m, r=r * k)
    st = 0.12 if walk else 0.0
    for side, sgn in ((-1, 1), (1, -1)):
        tt = sgn * st * side
        rb(side * 0.09 - 0.05, tt - 0.09, side * 0.09 + 0.05, tt + 0.17, 0.0, 0.08, "black", 0.03)   # zapato
        a = P(side * 0.09, tt * 0.5); E.cyl(a[0], a[1], 0.06 * k, 0.062 * k, (0.80 if not dress else 0.50) * k, pa or sk, r2=0.075 * k)
    if dress:
        a = P(0, 0); E.cyl(a[0], a[1], 0.45 * k, 0.25 * k, 0.55 * k, sh, r2=0.16 * k)               # falda
    else:
        rb(-0.17, -0.10, 0.17, 0.10, 0.78, 0.98, pa, 0.06)                                        # cadera
    rb(-0.19, -0.11, 0.19, 0.11, 0.94, 1.42, sh, 0.08)                                            # torso
    for side in (-1, 1):
        sw = (side * 0.10) if walk else 0.0
        a = P(side * 0.235, sw * 0.5); E.cyl(a[0], a[1], 0.86 * k, 0.045 * k, 0.54 * k, sh if not dress else sk, r2=0.055 * k)
        a = P(side * 0.235, sw * 0.6); E.ell(a[0], a[1], 0.83 * k, 0.045 * k, 0.045 * k, 0.06 * k, sk)   # mano
    a = P(0, 0); E.cyl(a[0], a[1], 1.40 * k, 0.05 * k, 0.09 * k, sk)
    a = P(0, 0.01); E.ell(a[0], a[1], 1.585 * k, 0.092 * k, 0.092 * k, 0.115 * k, sk)               # cabeza
    a = P(0, -0.02); E.ell(a[0], a[1], 1.63 * k, 0.098 * k, 0.098 * k, 0.085 * k, ha)               # pelo
    if dress:
        a = P(0, -0.07); E.ell(a[0], a[1], 1.50 * k, 0.09 * k, 0.05 * k, 0.12 * k, ha)              # pelo largo
    if worker is not None:
        a = P(0, 0); E.cyl(a[0], a[1], 1.62 * k, 0.15 * k, 0.025 * k, "helmet" if worker % 3 else "helmetw")    # ala del casco
        E.ell(a[0], a[1], 1.645 * k, 0.115 * k, 0.12 * k, 0.10 * k, "helmet" if worker % 3 else "helmetw")
        if sh == "vest":
            for side in (-1, 1): rb(side * 0.19 - 0.005, -0.115, side * 0.19 + 0.005, 0.115, 1.10, 1.16, "white", 0.002)
            rb(-0.195, -0.116, 0.195, 0.116, 1.10, 1.14, "drumstripe", 0.01)


PEOPLE = [  # (nivel, x, y, frente, altura, tipo, caminando)
    ("PB", 8.6, 0.45, (1, 0), 1.72, 0, True), ("PB", 9.35, 0.50, (1, 0), 1.62, 2, True), ("PB", 9.95, 0.55, (1, 0), 1.10, 4, True),
    ("PB", 17.6, 0.45, (-1, 0), 1.75, 1, False), ("PB", 18.2, 0.45, (-1, 0), 1.64, 5, False),
    ("PB", 9.30, 10.05, (0.6, -0.8), 1.66, 3, False), ("PB", 11.0, 10.2, (-0.8, -0.6), 1.12, 4, True),
    ("N1", 8.10, 4.75, (0, -1), 1.68, 1, False), ("N1", 18.6, 4.75, (0, -1), 1.62, 2, False),
    ("N2", 7.6, 4.70, (-1, 0), 1.74, 3, False), ("N2", 18.3, 4.80, (1, 0), 1.60, 5, False),
]


# ------------------------------------------------------------------ cocinas
def _fronts(poly_pts, rooms, depth_test=0.25):
    """Aristas del contorno que dan a un ambiente (frentes de gabinete) y las que dan a muro."""
    from shapely.geometry import Point
    out, walls = [], []
    n = len(poly_pts)
    for i in range(n):
        a, b = poly_pts[i], poly_pts[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.2: continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        from shapely.geometry import Polygon
        P = Polygon(poly_pts)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for nx, ny in ((uy, -ux), (-uy, ux)):
            q = Point(mx + nx * 0.05, my + ny * 0.05)
            if not P.contains(q):
                t = Point(mx + nx * depth_test, my + ny * depth_test)
                (out if rooms.contains(t) else walls).append((a, b, (nx, ny), L)); break
    return out, walls


def kitchen(E, f, rooms, skip):
    """Frentes de gabinetes bajos con puertas, zócalo y jaladeras; salpicadero en los muros."""
    pts = f["poly"]
    fronts, walls = _fronts(pts, rooms, 0.08)
    for (a, b, (nx, ny), L) in fronts:
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        n = max(1, round(L / 0.55)); w = L / n
        for k in range(n):
            s0, s1 = k * w + 0.004, (k + 1) * w - 0.004
            cxm, cym = a[0] + ux * (s0 + s1) / 2, a[1] + uy * (s0 + s1) / 2
            if any(x0 - 0.02 <= cxm <= x1 + 0.02 and y0 - 0.02 <= cym <= y1 + 0.02 for (x0, y0, x1, y1) in skip): continue
            sx = 1 if ux * -ny + uy * nx > 0 else -1                        # dic-2026: puerta de dibujo (marco, tablero, gaveta y jaladera)
            E.kit("cabdoor", cxm, cym, s1 - s0, 0.02, (nx, ny), y0=0.11, y1=0.84, hand=(1 if k % 2 == 0 else -1) * sx, drawer=True); continue
            p0 = (a[0] + ux * s0, a[1] + uy * s0); p1 = (a[0] + ux * s1 + nx * 0.018, a[1] + uy * s1 + ny * 0.018)
            E.box(p0[0], p0[1], 0.11, p1[0], p1[1], 0.84, "woodLight")
            hs = s1 - 0.06 if k % 2 == 0 else s0 + 0.06
            h0 = (a[0] + ux * hs + nx * 0.018, a[1] + uy * hs + ny * 0.018)
            E.box(h0[0] - 0.008 * abs(uy) - 0.008 * abs(ux), h0[1] - 0.008 * abs(ux) - 0.008 * abs(uy), 0.60,
                  h0[0] + 0.008 * abs(uy) + nx * 0.025 + 0.008 * abs(ux), h0[1] + 0.008 * abs(ux) + ny * 0.025 + 0.008 * abs(uy), 0.78, "steel")
        q0 = (a[0] - nx * 0.06, a[1] - ny * 0.06); q1 = (b[0] + nx * 0.005, b[1] + ny * 0.005)
        E.box(q0[0], q0[1], 0.0, q1[0], q1[1], 0.10, "black")                                   # zócalo
    for (a, b, (nx, ny), L) in walls:                                                            # salpicadero
        q0 = a; q1 = (b[0] - nx * 0.012, b[1] - ny * 0.012)
        q1 = (b[0] + nx * -0.012, b[1] + ny * -0.012)
        E.box(min(a[0], q1[0]), min(a[1], q1[1]), 0.90, max(a[0], q1[0]), max(a[1], q1[1]), 1.50, "tile")


def upper(E, f, rooms):
    x0, y0, x1, y1 = f["a"]
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fronts, _ = _fronts(pts, rooms, 0.5)
    for (a, b, (nx, ny), L) in fronts[:1] if fronts else []:
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        n = max(1, round(L / 0.45)); w = L / n
        for k in range(n):
            s0, s1 = k * w + 0.004, (k + 1) * w - 0.004
            sx = 1 if ux * -ny + uy * nx > 0 else -1
            E.kit("cabdoor", a[0] + ux * (s0 + s1) / 2, a[1] + uy * (s0 + s1) / 2, s1 - s0, 0.02, (nx, ny), y0=1.51, y1=2.19, hand=(1 if k % 2 == 0 else -1) * sx, upper=True); continue
            p0 = (a[0] + ux * s0, a[1] + uy * s0); p1 = (a[0] + ux * s1 + nx * 0.018, a[1] + uy * s1 + ny * 0.018)
            E.box(p0[0], p0[1], 1.51, p1[0], p1[1], 2.19, "woodLight")
            hs = s1 - 0.05 if k % 2 == 0 else s0 + 0.05
            h0 = (a[0] + ux * hs + nx * 0.02, a[1] + uy * hs + ny * 0.02)
            E.box(h0[0] - 0.01, h0[1] - 0.01, 1.54, h0[0] + 0.01 + nx * 0.02, h0[1] + 0.01 + ny * 0.02, 1.70, "steel")


# ------------------------------------------------------------------ motos y bicicletas
def moto(E, x0, y0, x1, y1, col="paint:2b2b2b"):
    """Moto (frente hacia +y). Dic-2026: se emite como una sola pieza 'moto' que el visor modela en detalle."""
    rot = -90 if isinstance(E, Emit90) else 0
    d = dict(t="moto", c=[_r((x0 + x1) / 2), _r((y0 + y1) / 2)], z=_r(E.z0), L=_r(y1 - y0), col=col, rot=rot); d.update(E.U); E.OUT[E.g].append(d)


def bike(E, xc, yc, L=1.70):
    """Bicicleta en el bicicletero, a lo largo de x."""
    E.kit("bike", xc, yc, f=(0, -1), col="1f6fb5"); return
    for xx in (xc - L / 2 + 0.34, xc + L / 2 - 0.34):
        E._add(dict(t="cyly", x=_r(xx), y0=_r(yc - 0.02), y1=_r(yc + 0.02), z=_r(E.z0 + 0.34), r=0.34, m="tire"))
        E._add(dict(t="cyly", x=_r(xx), y0=_r(yc - 0.025), y1=_r(yc + 0.025), z=_r(E.z0 + 0.34), r=0.30, m="glass"))
    a, b = xc - L / 2 + 0.34, xc + L / 2 - 0.34
    seat = (xc - 0.18, 0.88); bb = (xc - 0.05, 0.32); head = (b - 0.18, 0.90)
    for p, q in (((a, 0.34), bb), ((a, 0.34), seat), (bb, seat), (seat, head), (bb, head), (head, (b, 0.34))):
        E._add(dict(t="beam", p=[_r(p[0]), _r(yc), _r(E.z0 + p[1])], q=[_r(q[0]), _r(yc), _r(E.z0 + q[1])], w=0.03, h=0.03, m="paint:1f6fb5"))
    E.rbox(seat[0] - 0.12, yc - 0.06, 0.88, seat[0] + 0.10, yc + 0.06, 0.94, "black", r=0.02)
    E._add(dict(t="cyly", x=_r(head[0]), y0=_r(yc - 0.28), y1=_r(yc + 0.28), z=_r(E.z0 + 0.98), r=0.015, m="black"))


def bike_wall(E, xc, yw, dz=0.0, col="paint:1f6fb5"):
    """Rev. L: bicicleta colgada en vertical de un gancho en el muro (rueda delantera arriba); yw = cara del muro, la bici queda hacia −y."""
    z0 = 0.50 + dz
    E.kit("bike", xc, yw - 0.36, f=(1, 0), dz=z0 + 0.51, col=col.split(":")[1], hang=True); return
    P = lambda u, v: (yw - 0.02 - v, E.z0 + z0 + u)                      # (a lo largo, alto) de la bici en reposo → (y, z) colgada
    for u in (0.0, 1.02):
        y_, z_ = P(u, 0.34)
        E._add(dict(t="cylx", x0=_r(xc - 0.02), x1=_r(xc + 0.02), y=_r(y_), z=_r(z_), r=0.34, m="tire"))
        E._add(dict(t="cylx", x0=_r(xc - 0.025), x1=_r(xc + 0.025), y=_r(y_), z=_r(z_), r=0.30, m="glass"))
    rear, front, bb, seat, head = (0.0, 0.34), (1.02, 0.34), (0.42, 0.32), (0.30, 0.88), (0.84, 0.90)
    for p, q in ((rear, bb), (rear, seat), (bb, seat), (seat, head), (bb, head), (head, front)):
        (ya, za), (yb, zb) = P(*p), P(*q)
        E._add(dict(t="beam", p=[_r(xc), _r(ya), _r(za)], q=[_r(xc), _r(yb), _r(zb)], w=0.03, h=0.03, m=col))
    ys, zs = P(*seat); E.rbox(xc - 0.06, ys - 0.06, zs - E.z0 - 0.12, xc + 0.06, ys, zs - E.z0 + 0.10, "black", r=0.02)
    yh, zh = P(head[0] + 0.06, head[1] + 0.08)
    E._add(dict(t="cylx", x0=_r(xc - 0.26), x1=_r(xc + 0.26), y=_r(yh), z=_r(zh), r=0.015, m="black"))
    E.box(xc - 0.02, yw - 0.10, z0 + 1.02 + 0.30, xc + 0.02, yw, z0 + 1.02 + 0.36, "steel")          # gancho


class Emit90(Emit):
    """Gira 90° (sentido horario visto desde arriba) alrededor de (cx, cy): el frente +y pasa a +x."""
    def __init__(self, base, cx, cy):
        super().__init__(base.OUT, base.g, base.z0, base.U); self.cx, self.cy = cx, cy
    def _p(self, x, y): return (self.cx + (y - self.cy), self.cy - (x - self.cx))
    def box(self, x0, y0, z0, x1, y1, z1, m):
        a, b = self._p(x0, y0), self._p(x1, y1); Emit.box(self, a[0], a[1], z0, b[0], b[1], z1, m)
    def rbox(self, x0, y0, z0, x1, y1, z1, m, r=0.03):
        a, b = self._p(x0, y0), self._p(x1, y1); Emit.rbox(self, a[0], a[1], z0, b[0], b[1], z1, m, r)
    def ell(self, x, y, z, rx, ry, rz, m):
        p = self._p(x, y); Emit.ell(self, p[0], p[1], z, ry, rx, rz, m)
    def cyl(self, x, y, z0, r, h, m, r2=None):
        p = self._p(x, y); Emit.cyl(self, p[0], p[1], z0, r, h, m, r2)
    def _add(self, d):
        if d.get("t") == "cylx":
            a, b = self._p(d["x0"], d["y"]), self._p(d["x1"], d["y"])
            d = dict(t="cyly", x=_r(a[0]), y0=_r(min(a[1], b[1])), y1=_r(max(a[1], b[1])), z=d["z"], r=d["r"], m=d["m"])
        Emit._add(self, d)


def fan3d(E, x, y, zc, r=0.66):
    """Ventilador de techo con luz (estático; el visor web lo hace girar)."""
    E._add(dict(t="fan", c=[_r(x), _r(y)], z=_r(E.z0 + zc + 0.30), r=r, m="woodDark"))   # dic-2026: z = cielo (el modelo cuelga)


def lum3d(E, x, y, t, zc):
    """Luminaria en el cielo o losa: plafones, downlights, regletas, colgantes. Dic-2026: pieza de dibujo colgada del cielo."""
    if t in ("P", "H", "Q", "D", "R", "C", "E"): E.kit("lum", x, y, dz=zc, type=t); return
    if t in ("P", "H"): E.cyl(x, y, zc - 0.05, 0.16, 0.05, "lampshade", r2=0.15)
    elif t == "Q": E.cyl(x, y, zc - 0.06, 0.22, 0.06, "lampshade", r2=0.20)
    elif t == "D": E.cyl(x, y, zc - 0.02, 0.085, 0.02, "lampshade")
    elif t == "R": E.rbox(x - 0.60, y - 0.06, zc - 0.07, x + 0.60, y + 0.06, zc - 0.01, "lampshade", r=0.02)
    elif t == "C":
        E.cyl(x, y, zc - 0.85, 0.005, 0.85, "black"); E.cyl(x, y, zc - 1.0, 0.16, 0.15, "lampshade", r2=0.04)
    elif t == "E": E.box(x - 0.18, y - 0.05, zc - 0.35, x + 0.18, y + 0.05, zc - 0.20, "white")
