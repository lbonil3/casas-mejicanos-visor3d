# -*- coding: utf-8 -*-
"""Opción D — dibujo: formato de hoja, plantas, mobiliario, cotas y símbolos.

Reutiliza las primitivas del juego Rev. M (planos/generador: dr.py, furn2.py, fig2d.py y las fuentes),
con cajetín y plano llave propios de esta opción.
"""
import os, sys, math, textwrap
AQUI = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.normpath(os.path.join(AQUI, "..", "..", "generador"))
if GEN not in sys.path: sys.path.append(GEN)
import dr, furn2
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle, RegularPolygon
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from dr import shp, line, rect, txt, dim, table, notes, heading, dtitle, sax, PW, PH, K, INK, MUTE, ACCENT, BRAND
import md
from md import YT, B, Yn

PROJ = "EDIFICIO MIXTO DE ESQUINA · OPCIÓN D — MEJICANOS, SAN SALVADOR"
OWNER = "Propietario: Luis Bonilla"
DATE = "26/12/2026"
SUB = "Lote 262.4 m² · local de esquina y 4 estacionamientos en PB · 6 apartamentos de 2 dormitorios en 2 niveles · azotea común"
REVS = [("A", "26/12/26", "Anteproyecto de distribución, Opción D")]
KEY = {}                 # código de hoja -> ('lvl', texto) | ('cut', [(eje, valor, letra)]) | ('fac', 'S'|'E'|'N') | ('area', polígono)
WALL = "#33383e"
TINT = {"liv": "white", "bed": "white", "wet": "#edf4f3", "circ": "white", "gal": "#f5f3ee", "stair": "#f5f3ee", "void": "white",
        "park": "#f1f2f3", "serv": "#f4f2ef", "green": "#e3efda", "com": "#fcf4ef", "terr": "#f8f5e9"}

# ------------------------------------------------------------------ hoja y cajetín
def keyplan(fr, code, x0, y0, w):
    sc = w / 27.5; Tf = lambda p: (x0 + (p[0] + 0.6) * sc, y0 + (p[1] + 0.2) * sc)
    spec = KEY.get(code)
    fr.add_patch(MPoly([Tf(p) for p in md.RING], closed=True, fc="#f3d9d6" if spec and spec[0] == "lvl" else "#e9e9e9", ec="#333", lw=0.45))
    c = md.COURT.exterior.coords
    fr.add_patch(MPoly([Tf(p) for p in c], closed=True, fc="white", ec="#333", lw=0.3))
    if not spec: return
    k, v = spec
    if k == "lvl":
        fr.text(x0 + w * 0.5, y0 + 13.4 * sc + 0.02, v, fontsize=4.2, ha="center", va="bottom", color=ACCENT, fontweight="bold")
    elif k == "cut":
        for (axn, val, letter) in v:
            a, b = (Tf((-0.8, Yn(val))), Tf((27.2, Yn(val)))) if axn == "ys" else (Tf((val, -0.4)), Tf((val, 13.1)))
            fr.plot([a[0], b[0]], [a[1], b[1]], color=ACCENT, lw=0.8, ls=(0, (4, 1.5, 1, 1.5)))
            for p in (a, b): fr.text(p[0], p[1], letter, fontsize=4.6, color=ACCENT, fontweight="bold", ha="center", va="center",
                                     bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec=ACCENT, lw=0.4))
    elif k == "fac":
        segs = {"S": [md.P_F, md.P_E, md.P_D], "E": list(md.RING[1:14]), "N": [(md.CT[0], Yn(md.CT[3])), (md.CT[2], Yn(md.CT[3]))], "O": list(md.RING[2:14])}
        for f in v:
            P_ = [Tf(p) for p in segs[f]]
            fr.plot([p[0] for p in P_], [p[1] for p in P_], color=ACCENT, lw=2.0, solid_capstyle="butt")
    elif k == "area":
        g = v if hasattr(v, "exterior") else v.convex_hull
        fr.add_patch(MPoly([Tf(p) for p in g.exterior.coords], closed=True, fc=ACCENT, ec=ACCENT, lw=0.3, alpha=0.55))

def page(code, title, scale="Indicada"):
    fig = plt.figure(figsize=(PW, PH)); fig._code = code; fig._title = title
    fr = fig.add_axes([0, 0, 1, 1]); fr.axis("off"); fr.set_xlim(0, PW); fr.set_ylim(0, PH); fr._frame = True
    fr.set_zorder(5); fr.patch.set_alpha(0.0)          # títulos y cuadros de la hoja por encima de los dibujos
    y0, h = 0.3, 1.0
    xs = [0.35, 5.3, 8.6, 10.55, 14.5, PW - 0.35]
    fr.add_patch(Rectangle((0.35, y0), 0.86, h, fc=BRAND, ec="none"))
    fr.add_patch(Rectangle((xs[4], y0 + h - 0.045), xs[5] - xs[4], 0.045, fc=ACCENT, ec="none"))
    fr.add_patch(Rectangle((0.35, 0.3), PW - 0.7, PH - 0.6, fill=False, lw=1.3, ec=INK))
    fr.plot([0.35, PW - 0.35], [y0 + h, y0 + h], color=INK, lw=0.9)
    for x in xs[1:-1]: fr.plot([x, x], [y0, y0 + h], color=INK, lw=0.45)
    dr.brand_mark(fr, 0.47, 0.49, 0.62)
    fr.text(1.36, 1.10, PROJ, fontsize=8.0, fontweight="bold", va="center", color=INK); fr.text(1.36, 0.91, OWNER, fontsize=6.8, va="center", color="#333")
    fr.text(1.36, 0.745, "\n".join(textwrap.wrap(SUB, 92)), fontsize=5.3, va="center", color="#333", linespacing=1.1)
    fr.plot([1.36, 5.16], [0.615, 0.615], color="#cfcfcf", lw=0.35)
    fr.text(1.36, 0.475, "ANTEPROYECTO — no apto para construcción sin levantamiento, cálculo y firma de\narquitecto e ingenieros responsables, y sin aprobación de OPAMSS.", fontsize=5.4, color=ACCENT, va="center", linespacing=1.15)
    dr._cap(fr, 5.45, 1.16, "CONTENIDO")
    fr.text(5.45, 0.74, "\n".join(textwrap.wrap(title, 34)), fontsize=8.0, fontweight="semibold", va="center", linespacing=1.15, color=INK)
    dr._cap(fr, 8.75, 1.16, "ESCALA"); t_ = fr.text(8.75, 0.84, scale, fontsize=9, va="center", fontweight="semibold", color=INK); t_._scale_txt = True
    t_ = fr.text(8.75, 0.50, "Formato 11 × 17 in (tabloide).\nCotas en metros.", fontsize=5.4, color="#555", va="center", linespacing=1.15); t_._fmt_txt = True
    dr._cap(fr, 10.7, 1.16, "REVISIONES"); fr.text(14.38, 1.16, f"FECHA  {DATE}", fontsize=5.4, color="#333", ha="right", va="center", fontweight="medium")
    for k, (r, f, t) in enumerate(REVS):
        x = 10.7; y = 1.00 - k * 0.102
        fr.add_patch(Rectangle((x - 0.04, y - 0.046), 3.76, 0.092, fc="#f6e7e5", ec="none"))
        fr.text(x, y, r, fontsize=4.9, fontweight="bold", va="center", color=ACCENT)
        fr.text(x + 0.13, y, f"{f} · {t}", fontsize=4.6, va="center", color=INK, fontweight="semibold")
    fr.text(10.7, 0.62, "Lindero según la parcela catastral 0608U180097 (CNR): referencial,\na confirmar con levantamiento topográfico. Alternativa a la Rev. M.", fontsize=4.6, va="center", color="#555", linespacing=1.2)
    dr._cap(fr, 14.65, 1.16, "HOJA")
    keyplan(fr, code, 14.62, 0.37, 0.92)
    fr.text(16.5, 0.63, code, fontsize=18, fontweight="bold", ha="right", va="center", color=INK)
    codes = [s[0] for s in dr.SHEETS]
    n = codes.index(code) + 1 if code in codes else 0
    fr.text(16.5, 1.16, f"{n} / {len(dr.SHEETS)}", fontsize=6.6, ha="right", va="center", color="#333", fontweight="medium")
    return fig, fr

# ------------------------------------------------------------------ utilidades de planta
def clear_of(lv): return unary_union([r["g"] for r in md.rooms[lv]])
def solid_walls(lv): return md.LOT.difference(clear_of(lv).buffer(0.001))
def gaps_of(lv):
    g = [d["gap"].buffer(0.011, join_style=2) for d in md.DOORS if d["lv"] == lv] + [w["gap"] for w in md.WINDOWS if w["lv"] == lv]
    g += [o.buffer(0.011, join_style=2) for l2, o, k in md.OPENINGS if l2 == lv]
    return unary_union(g) if g else Polygon()
_WCACHE = {}
def walls_of(lv):
    if lv not in _WCACHE: _WCACHE[lv] = solid_walls(lv).difference(gaps_of(lv))
    return _WCACHE[lv]

SIDEWALK = md.FRONT.buffer(1.5, cap_style=2).difference(md.LOT)
_c1 = md.FRONT.parallel_offset(1.5, "left"); _c2 = md.FRONT.parallel_offset(1.5, "right")
CURB = _c1 if (not _c1.is_empty and md.LOT.distance(_c1) > 1.0) else _c2
ROAD = md.FRONT.buffer(4.6, cap_style=2).difference(md.FRONT.buffer(1.5, cap_style=2)).difference(md.LOT.buffer(1.4))

def fz(z): return "±0.00" if abs(z) < 0.005 else (f"+{z:.2f}" if z > 0 else f"−{-z:.2f}")

def north_rot(ax, x, y, r=0.5):
    a = math.radians(md.AZ_NORTE)          # el norte verdadero queda girado a la izquierda del +Y del plano
    ux, uy = -math.sin(a), math.cos(a); px, py = uy, -ux
    P_ = lambda s, t: (x + px * s + ux * t, y + py * s + uy * t)
    ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=0.45, zorder=12))
    tip, tail, wl, wr = P_(0, r * 0.92), P_(0, -r * 0.30), P_(-r * 0.42, -r * 0.62), P_(r * 0.42, -r * 0.62)
    ax.add_patch(MPoly([tip, wl, tail], fc=INK, ec=INK, lw=0.35, zorder=12.1, joinstyle="miter"))
    ax.add_patch(MPoly([tip, wr, tail], fc="white", ec=INK, lw=0.35, zorder=12.1, joinstyle="miter"))
    q = P_(0, r + 0.22); ax.text(q[0], q[1], "N", fontsize=7, ha="center", va="center", fontweight="bold", zorder=12, color=INK)

def context(ax, names=True, road=True, fs=6.0):
    shp(ax, SIDEWALK, fc="#e9e9e6", ec="none", z=0.4)
    if CURB.geom_type == "LineString": line(ax, list(CURB.coords), c="#9a9a9a", lw=0.5, z=0.5)
    if names:
        txt(ax, 8.6, -1.62, "PASAJE QUINTA AMALIA", fs=fs, bold=True, color="#555")
        txt(ax, 8.6, -1.98, "sube ≈ 5 % hacia el poniente ←", fs=fs - 2, color="#777", style="italic")
        txt(ax, 27.55, 10.2, "AV. SANTIAGO", fs=fs, bold=True, color="#555", rot=-81.6)
        txt(ax, 13.0, YT + 0.42, "COLINDANTE NORTE · muro ciego en el lindero", fs=fs - 2, color="#777")
        txt(ax, -0.62, 6.4, "COLINDANTE PONIENTE · muro ciego", fs=fs - 2, color="#777", rot=88)

def ramp_line(xa, xb, off=0.14):
    """Tramo del cordón rebajado frente a las plazas: sigue el lindero (con su quiebre), desplazado hacia la calle."""
    from shapely.ops import substring
    da, db = md.ring.project(Point(md.pt_at_x(xa))), md.ring.project(Point(md.pt_at_x(xb)))
    sub = substring(md.ring, min(da, db), max(da, db))
    a, b = sub.parallel_offset(off, "left"), sub.parallel_offset(off, "right")
    return a if md.LOT.distance(a) > md.LOT.distance(b) else b

def lot_line(ax, lw=0.7):
    x, y = md.LOT.exterior.xy
    ax.plot(x, y, color=ACCENT, lw=lw, ls=(0, (9, 2.5, 1.5, 2.5)), zorder=11)

# ------------------------------------------------------------------ mobiliario
def _tv(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc=furn2.WOOD, ec=c, lw=lw, z=6)
    b = f.get("back", "N")
    if b in ("E", "W"):
        xs = x1 - 0.07 if b == "E" else x0 + 0.03; rect(ax, xs, y0 + (y1 - y0) * 0.18, xs + 0.04, y1 - (y1 - y0) * 0.18, fc="#333", ec="#333", lw=0.2, z=7)
    else:
        ys = y1 - 0.07 if b == "N" else y0 + 0.03; rect(ax, x0 + (x1 - x0) * 0.18, ys, x1 - (x1 - x0) * 0.18, ys + 0.04, fc="#333", ec="#333", lw=0.2, z=7)
def _box(ax, f, c, lw, fc="white", label=None, fs=3.2, ls="-"):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc=fc, ec=c, lw=lw, z=6, ls=ls)
    if label: txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, label, fs=fs, color=c, z=8, rot=90 if (y1 - y0) > 1.6 * (x1 - x0) else 0)
def _shelf(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
    if (x1 - x0) > (y1 - y0): line(ax, [(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], c=c, lw=0.2, ls=(0, (3, 2)), z=6)
    else: line(ax, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], c=c, lw=0.2, ls=(0, (3, 2)), z=6)
def _pila(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc="#e9ecee", ec=c, lw=lw, z=7)
    rect(ax, x0 + 0.06, y0 + 0.06, x1 - 0.06, y1 - 0.10, fc="white", ec=c, lw=0.25, z=8); ax.add_patch(Circle(((x0 + x1) / 2, y1 - 0.05), 0.025, fc="#bbb", ec=c, lw=0.2, zorder=9))
def _duct(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.4, z=7); line(ax, [(x0, y0), (x1, y1)], c=c, lw=0.25, z=8); line(ax, [(x0, y1), (x1, y0)], c=c, lw=0.25, z=8)
def _round(ax, f, c, lw, label=None, fc="white", fs=3.2):
    x0, y0, x1, y1 = f["a"]; cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2
    ax.add_patch(Circle((cx, cy), r, fc=fc, ec=c, lw=lw, zorder=6))
    if label: txt(ax, cx, cy, label, fs=fs, color=c, z=8)
def _rtable(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    for a in (30, 150, 270):
        ax.add_patch(Circle((cx + (r + 0.16) * math.cos(math.radians(a)), cy + (r + 0.16) * math.sin(math.radians(a))), 0.17, fc="white", ec=c, lw=0.25, zorder=6))
    ax.add_patch(Circle((cx, cy), r, fc=furn2.WOOD, ec=c, lw=lw, zorder=7))
def _solar(ax, f, c, lw):
    x0, y0, x1, y1 = f["a"]; rect(ax, x0, y0, x1, y1, fc="#dfe6ee", ec=c, lw=lw, z=6)
    for k in range(1, 4): line(ax, [(x0 + (x1 - x0) * k / 4, y0), (x0 + (x1 - x0) * k / 4, y1)], c="#8c9aa8", lw=0.2, z=6)
    line(ax, [(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], c="#8c9aa8", lw=0.2, z=6)

def furniture(ax, lv, only_fixed=False, fade=False):
    for f in md.FURN[lv]:
        t = f["t"]; fx = t in md.FIXED
        if only_fixed and not fx: continue
        c = "#aaa" if fade else ("#222" if fx else "#7d7d7d"); lw = 0.35 if fx else 0.28
        if t == "bed": furn2.bed(ax, f, c, lw)
        elif t == "ns": furn2.nightstand(ax, f, c, lw)
        elif t == "closet": furn2.closet(ax, f, c, lw)
        elif t == "sofa": furn2.sofa(ax, f, c, lw)
        elif t == "arm": furn2.armchair(ax, f, c, lw)
        elif t == "ctable": furn2.coffee_table(ax, f, c, lw)
        elif t == "tv": _tv(ax, f, c, lw)
        elif t == "dtable": furn2.dining(ax, f, c, lw)
        elif t == "rtable": _rtable(ax, f, c, lw)
        elif t == "counter": _box(ax, f, c, lw, fc="#f0f0f0")
        elif t == "sink": furn2.sink(ax, f, c, lw)
        elif t == "stove": furn2.stove(ax, f, c, lw)
        elif t == "fridge": furn2.fridge(ax, f, c, lw)
        elif t == "stack": furn2.stack2d(ax, f, c, lw)
        elif t == "pila": _pila(ax, f, c, lw)
        elif t == "heater": _box(ax, f, c, 0.3, fc="white", label="CAL", fs=2.8)
        elif t == "wc": furn2.wc(ax, f["c"][0], f["c"][1], f["face"], c)
        elif t == "lav": furn2.lav(ax, f["c"][0], f["c"][1], f["face"], c, w=f["w"], d=f["d"])
        elif t == "shower": furn2.shower(ax, f["g"], c, shp, line)
        elif t == "duct": _duct(ax, f, c, lw)
        elif t == "shelf": _shelf(ax, f, c, lw)
        elif t == "cistern":
            _box(ax, f, c, 0.5, fc="none", ls=(0, (5, 2)))
            x0, y0, x1, y1 = f["a"]; txt(ax, (x0 + x1) / 2, (y0 + y1) / 2 + 0.55, "CISTERNA 12 m³", fs=4.2, bold=True, color=c); txt(ax, (x0 + x1) / 2, (y0 + y1) / 2 + 0.28, "bajo piso · tapa 0.60 × 0.60", fs=3.4, color=c)
            rect(ax, x0 + 0.15, y1 - 0.75, x0 + 0.75, y1 - 0.15, fc="white", ec=c, lw=0.35, z=6, hatch="xx")
        elif t == "pump": _box(ax, f, c, lw, fc="#e6e6e6", label="BOMBA", fs=2.9)
        elif t == "hyd": _round(ax, f, c, lw, label="TH", fc="#e9ecee")
        elif t == "bin": _round(ax, f, c, lw, fc="#dfe5dc")
        elif t == "meters": _box(ax, f, c, lw, fc="#e6e6e6", label="MEDIDORES", fs=2.6)
        elif t == "mail": _box(ax, f, c, lw, fc="#efe6d8", label="BUZONES", fs=2.6)
        elif t == "moto": furn2.moto2d(ax, f, c, lw)
        elif t == "bikes": furn2.bikes2d(ax, f, c, lw)
        elif t == "grill": furn2.grill(ax, f, c, lw)
        elif t == "lounger": furn2.lounger(ax, f, c, lw)
        elif t == "tank": _round(ax, f, c, 0.45, label="TANQUE\n2 500 L", fc="#eef3f6", fs=3.2)
        elif t == "solar": _solar(ax, f, c, lw)
        elif t == "line":
            x0, y0, x1, y1 = f["a"]; line(ax, [(x0, y0), (x1, y0)], c="#888", lw=0.3, z=6)
            for xx in (x0, x1): ax.add_patch(Circle((xx, y0), 0.04, fc="#555", ec="none", zorder=6))

def garden(ax):
    for k, (x, ys, r) in enumerate([(6.85, 1.15, 0.68), (10.55, 1.25, 0.62)]): furn2.tree_plan(ax, x, Yn(ys), r, seed=k + 3)
    for (x, ys, r) in [(8.2, 0.7, 0.28), (8.95, 0.72, 0.3), (5.35, 3.4, 0.28), (11.55, 0.7, 0.26), (8.7, 3.45, 0.26), (11.5, 3.45, 0.26)]:
        furn2.shrub(ax, dict(a=(x, Yn(ys)), r=r), "#222", 0.3)
    for (x, ys) in [(5.45, 1.75), (5.95, 2.2), (6.6, 2.55), (7.35, 2.6), (8.1, 2.6), (8.85, 2.6), (9.6, 2.6), (10.35, 2.6), (11.1, 2.6), (11.75, 2.6)]: furn2.stone(ax, dict(a=(x, Yn(ys))), "#222", 0.3)

# ------------------------------------------------------------------ escalera
def stair(ax, lv, fade=False, text=True):
    c = "#999" if fade else INK
    yn0, yn1, ys0, ys1 = Yn(md.ST[1]), Yn(md.ST[1] + md.FLIGHT_W), Yn(md.ST[3] - md.FLIGHT_W), Yn(md.ST[3])
    s = md.STAIR["PB" if lv == "PB" else "T"]; xe = md.X_LAND_E
    n1, n2 = s["r1"] - 1, s["r2"] - 1
    for i in range(n1 + 1):                                   # carril norte: tramo que sube
        x = s["x1a"] + i * md.TREAD
        if lv != "AZ": line(ax, [(x, yn0), (x, yn1)], c=c, lw=0.3, z=5)
    for i in range(n2 + 1):                                   # carril sur: llega desde abajo (en PB queda arriba, punteado)
        x = s["x2b"] + i * md.TREAD
        line(ax, [(x, ys0), (x, ys1)], c=c if lv != "PB" else "#999", lw=0.3 if lv != "PB" else 0.25, z=5, ls="-" if lv != "PB" else (0, (3, 2)))
    if lv == "AZ":
        for i in range(n1 + 1):
            x = s["x1a"] + i * md.TREAD; line(ax, [(x, yn0), (x, yn1)], c="#bbb", lw=0.2, z=5)
    line(ax, [(min(s["x1a"], s["x2b"]), (yn1 + ys0) / 2), (xe, (yn1 + ys0) / 2)], c=c, lw=0.9, z=6)          # baranda central
    ym = (yn0 + yn1) / 2; y2 = (ys0 + ys1) / 2
    if lv != "AZ":
        xb = s["x1a"] + min(5, n1) * md.TREAD + 0.1
        line(ax, [(xb - 0.08, yn0), (xb + 0.08, ym), (xb - 0.08, ym), (xb + 0.08, yn1)], c=c, lw=0.35, z=6)   # línea de corte
        dr.arrow(ax, (s["x1a"] - 0.35, ym), (xb - 0.25, ym), lw=0.45, c=c, hw=0.10)
        if text: txt(ax, s["x1a"] - 0.55, ym, "S", fs=4.6, bold=True, color=c)
    if lv != "PB":
        dr.arrow(ax, (s["x2b"] - 0.35, y2), (xe - 0.15, y2), lw=0.45, c=c, hw=0.10)
        if text: txt(ax, s["x2b"] - 0.55, y2, "B", fs=4.6, bold=True, color=c)
    if text:
        tt = f"{s['r1'] + s['r2']} CH de 0.17 · H 0.29" if lv != "AZ" else "llegada a azotea"
        txt(ax, (s["x2b"] + xe) / 2, Yn(md.ST[3]) - 0.16, tt, fs=3.4, color=c, style="italic")

# ------------------------------------------------------------------ puertas y ventanas
def doors(ax, lv, fade=False, tags=False):
    c = "#999" if fade else INK
    for d in md.DOORS:
        if d["lv"] != lv: continue
        a = d["arc"]; h = d["hinge"]
        line(ax, [h, a[0]], c=c, lw=0.6, z=8); line(ax, a, c=c, lw=0.22, z=8)
        if tags:
            mx, my = d["mid"]; ex, ey = (a[0][0] + a[-1][0]) / 2, (a[0][1] + a[-1][1]) / 2
            L_ = math.hypot(ex - mx, ey - my) or 1; k = 0.42
            dr.tagp(ax, mx + (ex - mx) / L_ * k, my + (ey - my) / L_ * k, d["tipo"], r=0.16, fs=3.2)
    for l2, g, k in md.OPENINGS:
        if l2 == lv and k == "corrediza":
            x0, y0, x1, y1 = g.bounds
            if (x1 - x0) > (y1 - y0): line(ax, [(x0, y0 + 0.03), ((x0 + x1) / 2 + 0.05, y0 + 0.03)], c=c, lw=0.5, z=8); line(ax, [((x0 + x1) / 2 - 0.05, y1 - 0.03), (x1, y1 - 0.03)], c=c, lw=0.5, z=8)
            else: line(ax, [(x0 + 0.03, y0), (x0 + 0.03, (y0 + y1) / 2 + 0.05)], c=c, lw=0.5, z=8); line(ax, [(x1 - 0.03, (y0 + y1) / 2 - 0.05), (x1 - 0.03, y1)], c=c, lw=0.5, z=8)
    if lv == "PB":
        g, tag = md.PORTON; (xa, ya), (xb, yb) = g.coords
        line(ax, [(xa, ya), (xb, yb)], c=c, lw=0.9, z=8, ls=(0, (2, 1)))
        if tags: dr.tagp(ax, (xa + xb) / 2, (ya + yb) / 2 - 0.45, "PT1", r=0.17, fs=3.0)

def windows(ax, lv, fade=False, tags=False):
    c = "#999" if fade else INK
    for w in md.WINDOWS:
        if w["lv"] != lv: continue
        shp(ax, w["gap"], fc="white", ec=c, lw=0.3, z=7)
        col = "#3f7fb0" if not fade else "#aac"
        if w["kind"] == "pv": line(ax, w["mid"], c=ACCENT, lw=0.7, z=8, ls=(0, (4, 1.5)))
        else: line(ax, w["mid"], c=col, lw=0.7 if w["kind"] != "a" else 0.5, z=8, ls="-" if w["kind"] != "a" else (0, (3, 1.2)))
        if tags:
            sub = w["sub"]; p = sub.interpolate(0.5, normalized=True)
            q = sub.interpolate(min(sub.length, sub.length / 2 + 0.05)); ux, uy = q.x - p.x, q.y - p.y; L_ = math.hypot(ux, uy) or 1
            nx, ny = -uy / L_, ux / L_
            out = 0.50 if w["host"] in ("calle", "terraza") else 0.42
            cand = [(p.x + nx * out, p.y + ny * out), (p.x - nx * out, p.y - ny * out)]
            if w["host"] in ("calle",): pt = min(cand, key=lambda t: md.LOT.contains(Point(t)))          # hacia afuera del lote
            elif w["host"] == "terraza": pt = min(cand, key=lambda t: md.TERR.contains(Point(t)))                  # del lado del local
            else: pt = max(cand, key=lambda t: md.COURT.contains(Point(t)))                               # hacia el patio
            dr.tagv(ax, pt[0], pt[1], w["tag"], r=0.19, fs=2.9)

# ------------------------------------------------------------------ planta
def plan(ax, lv, furn=True, labels="full", tags=True, fade=False, cols=True, npt=True, ctx=True, names=True, cars=False, fs=5.0, only_fixed=False, areas=True):
    if ctx: context(ax, names=names)
    for r in md.rooms[lv]:
        shp(ax, r["g"], fc=TINT[r["cls"]] if not fade else "white", ec="none", z=1)
    if lv in ("T", "AZ"):
        shp(ax, md.VOID, fc="none", ec="#b9b9b9", lw=0.0, hatch="////", z=1.2)
        x0, y0, x1, y1 = md.VOID.bounds
    if lv == "AZ":
        for g in md.PERG:
            shp(ax, g, fc="none", ec="#555", lw=0.5, z=5, ls=(0, (6, 2)))
            x0, y0, x1, y1 = g.bounds; x = x0 + 0.3
            while x < x1: line(ax, [(x, y0), (x, y1)], c="#a8946f", lw=0.6, z=5); x += 0.45
    if lv == "PB":
        garden(ax)
        shp(ax, md.AISLE, fc="none", ec="#aaa", lw=0.0, hatch="////", z=1.3)
        for nm, g, acc in md.STALLS: shp(ax, g, fc="none", ec="#666", lw=0.45, ls=(0, (5, 2.5)), z=3)
        shp(ax, md.MOTOS, fc="none", ec="#888", lw=0.35, ls=(0, (5, 2.5)), z=3)
        if cars:
            for (nm, g, acc), col in zip(md.STALLS, ("#d9dde2", "#c9b9a6", "#e6e2d6", "#b9c7d6")):
                x0, y0, x1, y1 = g.bounds; cx = (x0 + (x1 - (1.0 if acc else 0))) / 2
                furn2.car(ax, cx, (y0 + y1) / 2 - 0.1, 4.3, 1.78, "#555", color=col)
        for (xa, xb, lab) in md.RAMPAS:
            g = ramp_line(xa, xb)
            line(ax, list(g.coords), c=ACCENT, lw=1.6, z=6)
    if furn or only_fixed: furniture(ax, lv, only_fixed=only_fixed and not furn, fade=fade)
    shp(ax, walls_of(lv), fc=WALL if not fade else "#cfcfcf", ec=INK if not fade else "#aaa", lw=0.35, z=7)
    if cols and lv != "AZ":
        for c_ in md.COLS: shp(ax, c_["g"], fc="#111" if not fade else "#999", ec="white", lw=0.25, z=7.5)
    doors(ax, lv, fade=fade, tags=tags); windows(ax, lv, fade=fade, tags=tags)
    stair(ax, lv, fade=fade)
    cg = "#999" if fade else INK
    if lv in ("T", "AZ"):
        line(ax, [(md.GA[0], Yn(md.GA[3])), (md.GA[0], Yn(md.GA[1])), (md.ST[0], Yn(md.GA[1]))], c=cg, lw=0.8, z=6, ls=(0, (1.2, 1.2)))
    if lv == "PB":
        (ax_, ay_), (bx_, by_) = md.TA, md.TB
    lot_line(ax)
    if labels: room_labels(ax, lv, mode=labels, fade=fade, fs=fs, areas=areas)
    if npt and not fade: npt_marks(ax, lv)

LAB2 = {"Sala · comedor · cocina": "SALA · COMEDOR\nCOCINA", "Patio (vacío a cielo abierto)": "PATIO\nvacío a cielo abierto", "Jardín (suelo permeable)": "JARDÍN\nsuelo permeable",
        "Tendederos y lavaderos": "TENDEDEROS\nY LAVADEROS", "Estacionamiento cubierto": "ESTACIONAMIENTO CUBIERTO", "Cisterna y bombas": "CISTERNA\nY BOMBAS",
        "Escalera abierta": "ESCALERA\nABIERTA", "Galería de acceso": "GALERÍA DE ACCESO", "Cuarto de basura": "BASURA", "Baño del local": "BAÑO"}
SMALL = {"A3", "A5", "A7", "A8", "B6", "B3", "S1", "S2", "S3", "S4", "S5", "S6", "L2", "G2", "G3", "P3", "Z6", "Z5", "P2", "A4", "B7", "C3", "B2"}
def room_labels(ax, lv, mode="full", fade=False, fs=5.0, areas=True):
    c = "#888" if fade else "k"
    for r in md.rooms[lv]:
        g = r["g"]
        if r["lab"]: x, y = r["lab"]
        else:
            ce = g.centroid; rp = g.representative_point(); x, y = (ce.x, ce.y) if g.contains(ce) else (rp.x, rp.y)
        s = r["code"] in SMALL
        if mode == "code":
            txt(ax, x, y, r["code"], fs=fs - 0.6, bold=True, color=c, bg="white"); continue
        nm = LAB2.get(r["name"], r["name"].upper())
        if lv == "PB" and r["name"].startswith("Bodega"): nm = r["short"]
        f_ = fs - 1.1 if s else fs
        txt(ax, x, y + (0.13 if areas else 0), nm, fs=f_, bold=True, color=c, bg=None if fade else "white")
        if areas and r["cls"] not in ("stair",):
            nl = nm.count("\n")
            txt(ax, x, y - 0.13 - 0.14 * nl - (0 if s else 0.03), f"{r['code']} · {g.area:.2f} m²", fs=f_ - 1.3, color=c, bg=None if fade else "white")

NPT_AT = {"PB": [(15.15, 9.3, 0.0), (16.6, 3.3, 0.0), (17.35, 8.95, md.NPT_LOCAL), (8.4, 3.3, md.NPT_JARDIN), (4.0, 3.5, 0.0)],
          "T": [(5.75, 11.0, None), (12.5, 10.45, None), (23.25, 6.5, None), (9.4, 2.95, None)], "AZ": [(14.4, 8.75, None), (2.6, 9.5, None)]}
def npt_marks(ax, lv):
    for (x, ys, z) in NPT_AT[lv]:
        if lv == "T": t = "NPT +3.40 / +6.46"
        elif lv == "AZ": t = "NPT +9.52"
        else: t = "NPT " + fz(z)
        w = 0.05 * len(t) + 0.12
        ax.add_patch(Rectangle((x - w, Yn(ys) - 0.12), 2 * w, 0.24, fc="white", ec="k", lw=0.35, zorder=9)); ax.text(x, Yn(ys), t, fontsize=3.9, ha="center", va="center", zorder=10)
    if lv == "PB":
        for x in (1.6, 5.2, 9.1, 12.1):
            z0, z1 = md.z_parq(x, 11.6), md.z_parq(x, 6.7)
            txt(ax, x + (0.55 if x < 12 else 0.0), Yn(7.05), fz(round(z1, 2)), fs=3.5, color="#333", bg="white"); txt(ax, x + (0.55 if x < 12 else 0.0), Yn(11.35 if x < 10.4 else 10.35), fz(round(z0, 2)), fs=3.5, color="#333", bg="white")
        for x in (1.5, 9.0, 15.15, 19.0): txt(ax, x, md.pt_at_x(x)[1] - 0.75, "acera " + fz(round(md.z_acera_x(x), 2)), fs=3.5, color="#666", style="italic")

# ------------------------------------------------------------------ cotas
def _intervals(geom, axis):
    out = []
    gs = [geom] if geom.geom_type == "LineString" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "LineString"]
    for g in gs:
        if g.is_empty: continue
        c = list(g.coords); v = [p[0] if axis == "h" else p[1] for p in c]; out.append((min(v), max(v)))
    return sorted(out)
def chain(ax, lv, axis, val, lo, hi, fs=4.0, minspan=0.42, walls=False):
    """Cadena de cotas libres (entre caras de muro) sobre una línea de barrido. axis 'h': a lo largo de x en ys = val; 'v': a lo largo de ys en x = val."""
    ln = LineString([(lo, Yn(val)), (hi, Yn(val))]) if axis == "h" else LineString([(val, Yn(hi)), (val, Yn(lo))])
    wi = _intervals(ln.intersection(solid_walls(lv)), axis)
    ext = _intervals(ln.intersection(md.LOT), axis)
    if not ext: return
    e0, e1 = ext[0][0], ext[-1][1]
    cuts = [e0] + [v for iv in wi for v in iv] + [e1]
    spans = [(cuts[i], cuts[i + 1]) for i in range(0, len(cuts) - 1, 2)]
    for a, b in spans:
        if b - a < minspan: continue
        p, q = ((a, Yn(val)), (b, Yn(val))) if axis == "h" else ((val, a), (val, b))
        dim(ax, p, q, 0, fs=fs, ext=False, z=8.5)
    if walls:
        for a, b in wi:
            if 0.05 < b - a < 0.6:
                p = ((a + b) / 2, Yn(val) - 0.16) if axis == "h" else (val + 0.16, (a + b) / 2)
                ax.text(p[0], p[1], f"{b - a:.2f}", fontsize=fs - 1.2, ha="center", va="center", color="#555", zorder=9, rotation=0 if axis == "h" else 90)

def lot_dims(ax, off=0.75, fs=4.6, col="k"):
    S = md.SIDES
    dim(ax, md.P_NW, md.P_NE, off, f"{S['norte']:.2f}", fs=fs, col=col)
    dim(ax, md.P_F, md.P_NW, off, f"{S['poniente']:.2f}", fs=fs, col=col)
    dim(ax, md.P_E, md.P_F, off + 1.3, f"{S['sur1']:.2f}", fs=fs, col=col)
    dim(ax, md.P_D, md.P_E, off + 1.3, f"{S['sur2']:.2f}", fs=fs, col=col)
    dim(ax, md.P_NE, md.P_C, off + 1.3, f"{S['oriente']:.2f}", fs=fs, col=col)
    pm = md.RING[8]
    ax.text(pm[0] + 1.75, pm[1] - 1.75, f"ochave, desarrollo {S['ochave']:.2f}", fontsize=fs, ha="center", va="center", rotation=48, color=col, zorder=7)

def ejes(ax, top=YT + 1.35, left=-1.25, fs=5.0, r=0.22, bottom=None):
    for t, x in md.EJES_X:
        ax.plot([x, x], [Yn(12.3) if bottom is None else bottom, top - r], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1.5)
        ax.add_patch(Circle((x, top), r, fc="white", ec="k", lw=0.5, zorder=12)); ax.text(x, top, t, fontsize=fs, ha="center", va="center", zorder=13)
    for t, ys in md.EJES_Y:
        if t == "D":
            xs = [c["x"] for c in md.COLS if c["eje"] == "D"]; ys_ = [Yn(c["ys"]) for c in md.COLS if c["eje"] == "D"]
            ax.plot([left + r] + xs, [ys_[0]] + ys_, color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1.5)
            ax.add_patch(Circle((left, ys_[0]), r, fc="white", ec="k", lw=0.5, zorder=12)); ax.text(left, ys_[0], t, fontsize=fs, ha="center", va="center", zorder=13); continue
        ax.plot([left + r, 26.4], [Yn(ys), Yn(ys)], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1.5)
        ax.add_patch(Circle((left, Yn(ys)), r, fc="white", ec="k", lw=0.5, zorder=12)); ax.text(left, Yn(ys), t, fontsize=fs, ha="center", va="center", zorder=13)

# ------------------------------------------------------------------ marcos de planta
XLIM, YLIM = (-1.55, 28.05), (-2.55, 14.25)            # planta completa a 1:75: 15.54 × 8.82 in
def plan_axes(fig, scale=75, x0=0.72, y0=1.52, xlim=XLIM, ylim=YLIM):
    return sax(fig, x0, y0, xlim, ylim, scale)
def finish(ax, north=(26.9, -1.55), bar=(19.6, -2.2), L=5.0):
    if north: north_rot(ax, north[0], north[1], r=0.48)
    if bar: dr.scalebar(ax, bar[0], bar[1], L=L)

# ------------------------------------------------------------------ marcas de corte sobre las plantas generales
CORTES = [("x", 5.60, "A", "A-14"), ("x", 21.30, "B", "A-14"), ("ys", 9.00, "C", "A-15")]
def cortes(ax, r=0.26, fs=5.2):
    for (axn, v, L, sh) in CORTES:
        if axn == "x": dr.cutmark(ax, (v, YT + 0.38), (v, md.pt_at_x(v)[1] - 1.75), L, sh, look=(1, 0), r=r, fs=fs, ends=0.7)
        else: dr.cutmark(ax, (-0.8, Yn(v)), (md.pt_at_ys(v)[0] + 1.9, Yn(v)), L, sh, look=(0, 1), r=r, fs=fs, ends=0.7)

def clip_view(ax):
    """Recorta al marco del eje las flechas (anotaciones) de una vista parcial; dr.save recorta el resto."""
    ax._clip = True
    for t in ax.texts:
        ap = getattr(t, "arrow_patch", None)
        if ap is not None: ap.set_clip_on(True); ap.set_clip_box(ax.bbox)
