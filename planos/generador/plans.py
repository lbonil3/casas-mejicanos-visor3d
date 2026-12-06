"""Plantas (arquitectónica, acotada, base para estructura/MEP, cielos) generadas desde m.py."""
import math
import m
from dr import *
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union

WALL_FC, COL_FC = "#4a4a4a", "#111111"
FADE_FC = "#c9c9c9"
CUT = {"PB": 1.20, "N1": 4.20, "N2": 7.20}
XLIM, YLIM = (-1.6, 29.0), (-1.9, 14.4)
GX_ORDER = [("2", 3.95), ("3", 7.95), ("4", 11.55), ("5", 14.45), ("6", 18.05), ("7", 21.70), ("8", 24.85)]

def lvk(level): return "PB" if level == "PB" else "T"

# ------------------------------------------------------------------ geometría auxiliar
def edge_pts(edge, u, off):
    e = m.EDGES[edge]; p = m.edge_point(edge, u); n = e["n"]
    return (p[0] + n[0] * off, p[1] + n[1] * off)

def host_frame(o):
    """Devuelve (P(u, off), n, t_wall, off_in, off_out) para el muro anfitrión de un vano."""
    h = o["host"]
    if h[0] in m.EDGES:
        n = m.EDGES[h[0]]["n"]
        return (lambda u, off: edge_pts(h[0], u, off)), n, m.T_EXT, m.T_EXT, 0.0
    if h[0] == "X":
        x0 = h[1]; return (lambda u, off: (x0 + off, u)), (1.0, 0.0), m.T_INT, m.T_INT / 2, -m.T_INT / 2
    y0 = h[1]; return (lambda u, off: (u, y0 + off)), (0.0, 1.0), m.T_INT, m.T_INT / 2, -m.T_INT / 2

def lot_side_labels(ax):
    txt(ax, 3.4, -1.55, "PJE. QUINTA AMALIA", fs=6.5, style="italic")
    txt(ax, 28.05, 3.0, "AV. SANTIAGO", fs=6.5, rot=77.3, style="italic")
    line(ax, [(-1.2, -0.30), (26.0, -0.30)], lw=0.35, c="#555")          # cordón de acera pública (referencial)
    txt(ax, 2.0, -0.62, "acera pública (referencial)", fs=4.2, color="#555")

def draw_lot(ax, fade=False):
    lp = m.LOT + [m.LOT[0]]
    line(ax, lp, c="#333" if not fade else "#999", lw=0.6, ls=(0, (10, 3, 2, 3)), z=2)
    txt(ax, 26.95, 1.15, "LINDERO", fs=4.0, rot=77.3, color="#555")

def tapias(ax, fade=False):
    """Tapias de bloque 0.15 en colindancias poniente y norte (PB)."""
    c = "#8a8a8a" if not fade else "#d0d0d0"
    w = Polygon([(0.0, 0.0), (2.95, 13.36), (28.08, 8.72)])
    lw_ = LineString([(0.0, 0.0), (2.95, 13.36), (28.08, 8.72)]).buffer(0.075, cap_style=2, join_style=2)
    g = lw_.intersection(m.LOTP).difference(m.FLOOR.buffer(0.02))
    shp(ax, g, fc=c, ec="none", z=3)

# ------------------------------------------------------------------ muros, columnas, vanos
def draw_walls(ax, level, fade=False):
    fc = FADE_FC if fade else WALL_FC
    # Rev. J: muros cortados como una sola mancha con contorno grueso; columnas negras con contorno
    shp(ax, unary_union([m.ext_walls(level), m.int_walls(level)]), fc=fc, ec=("none" if fade else "k"), lw=0.55, z=4)
    for c in m.COLUMNS + m.ST_COLS:
        shp(ax, m.col_poly(c), fc=("#9a9a9a" if fade else COL_FC), ec=("none" if fade else "k"), lw=0.6, z=5)
    # pilastras de fachada sur (repelladas con bajante BALL y de ladrillo en el núcleo)
    for x in (3.95, 7.95, 18.05, 21.70):
        rect(ax, x - 0.20, 0.80, x + 0.20, 1.00, fc=("#e0e0e0" if not fade else "#f0f0f0"), ec=("k" if not fade else "#aaa"), lw=0.35, z=5)
        ax.add_patch(Circle((x, 0.90), 0.055, fc="white", ec=("k" if not fade else "#aaa"), lw=0.3, zorder=6))
    for a, b in ((11.25, 11.85), (14.15, 14.75)):
        rect(ax, a, 0.80, b, 1.00, fc=("#c98b6f" if not fade else "#e8cfc4"), ec=("k" if not fade else "#aaa"), lw=0.35, z=5)

def door(ax, o, fade=False, lwl=0.55):
    P, n, t, off_in, off_out = host_frame(o)
    sgn = 1 if o["side"] == "+" else -1
    off = off_in if sgn > 0 else off_out
    ua, ub = o["a"], o["b"]
    if o.get("dbl"):
        um = (ua + ub) / 2
        for h_, e_ in ((ua, um), (ub, um)):
            H = P(h_, off); C = P(e_, off); w = abs(e_ - h_); O = (H[0] + n[0] * sgn * w, H[1] + n[1] * sgn * w)
            c = "#999" if fade else "k"; line(ax, [H, O], c=c, lw=lwl, z=7)
            a0 = math.degrees(math.atan2(C[1] - H[1], C[0] - H[0])); a1 = math.degrees(math.atan2(O[1] - H[1], O[0] - H[0]))
            da = (a1 - a0 + 540) % 360 - 180; st, en = (a0, a0 + da) if da > 0 else (a0 + da, a0)
            ax.add_patch(Arc(H, 2 * w, 2 * w, theta1=st, theta2=en, lw=0.3, color=c, zorder=7))
        return
    uh, uo = (ua, ub) if o["hinge"] == "a" else (ub, ua)
    H = P(uh, off); C = P(uo, off); w = abs(ub - ua)
    O = (H[0] + n[0] * sgn * w, H[1] + n[1] * sgn * w)
    c = "#999" if fade else "k"
    line(ax, [H, O], c=c, lw=lwl, z=7)
    a0 = math.degrees(math.atan2(C[1] - H[1], C[0] - H[0])); a1 = math.degrees(math.atan2(O[1] - H[1], O[0] - H[0]))
    da = (a1 - a0 + 540) % 360 - 180
    st, en = (a0, a0 + da) if da > 0 else (a0 + da, a0)
    ax.add_patch(Arc(H, 2 * w, 2 * w, theta1=st, theta2=en, lw=0.3, color=c, zorder=7))
    # umbral
    line(ax, [P(ua, 0 if o["host"][0] in m.EDGES else -t / 2), P(ub, 0 if o["host"][0] in m.EDGES else -t / 2)], c="#888", lw=0.2, z=6)
    line(ax, [P(ua, off_in if o["host"][0] in m.EDGES else t / 2), P(ub, off_in if o["host"][0] in m.EDGES else t / 2)], c="#888", lw=0.2, z=6)

def window(ax, o, fade=False):
    P, n, t, off_in, off_out = host_frame(o)
    c = "#999" if fade else "k"
    a, b = o["a"], o["b"]
    for off in (t * 0.30, t * 0.70):
        line(ax, [P(a, off), P(b, off)], c=c, lw=0.35, z=7)
    line(ax, [P(a, t * 0.5), P(b, t * 0.5)], c=c, lw=0.2, z=7)
    line(ax, [P(a, -0.04), P(b, -0.04)], c=c, lw=0.25, z=7)          # alféizar exterior
    for u in (a, b): line(ax, [P(u, 0), P(u, t)], c=c, lw=0.35, z=7)

def cortina(ax, o, fade=False):
    P, n, t, off_in, off_out = host_frame(o)
    c = "#999" if fade else "k"
    line(ax, [P(o["a"], t * 0.55), P(o["b"], t * 0.55)], c=c, lw=0.45, ls=(0, (3, 1.5)), z=7)
    for u in (o["a"], o["b"]): line(ax, [P(u, t * 0.35), P(u, t * 0.75)], c=c, lw=0.7, z=7)     # guías

def rejilla(ax, o, fade=False):
    P, n, t, off_in, off_out = host_frame(o)
    c = "#999" if fade else "k"
    pts = [P(o["a"], 0), P(o["b"], 0), P(o["b"], t), P(o["a"], t), P(o["a"], 0)]
    line(ax, pts, c=c, lw=0.3, ls=(0, (2, 1.2)), z=8)
    k = max(2, int((o["b"] - o["a"]) / 0.12))
    for i in range(k):
        u = o["a"] + (o["b"] - o["a"]) * (i + 0.5) / k; line(ax, [P(u, t * 0.2), P(u, t * 0.8)], c=c, lw=0.2, z=8)

def draw_openings(ax, level, fade=False, tags=True, ext_tags=True):
    for o in m.openings(level):
        if o["kind"] == "P": door(ax, o, fade)
        elif o["kind"] == "V": window(ax, o, fade)
        elif o["kind"] == "CORT": cortina(ax, o, fade)
        elif o["kind"] == "RJ": rejilla(ax, o, fade)
        if tags and o["kind"] != "VANO" and (ext_tags or o["host"][0] not in m.EDGES):
            P, n, t, oi, oo = host_frame(o)
            u = (o["a"] + o["b"]) / 2
            ext = o["host"][0] in m.EDGES
            d = (-0.42 if ext else 0.34) if o["kind"] in ("V", "RJ", "CORT") or (ext) else 0.34
            if not ext and o["kind"] == "P":
                d = -0.30 if o["side"] == "+" else 0.30
                d = d + (0.0)
            q = P(u, d if not ext else (-0.45 if o["kind"] != "CORT" else -0.40))
            if o["kind"] == "V": tagv(ax, *q, o["tag"])
            else: tagp(ax, *q, o["tag"])

# ------------------------------------------------------------------ escalera
def stair(ax, level, fade=False):
    orig = level; level = {"N2": "N1", "AZ": "N2"}.get(level, level)     # Rev. D: N2 sigue subiendo; AZ = llegada a la azotea
    S = m.ST; c = "#999" if fade else "k"
    x0, x1, xm0, xm1, y0, y1, y2 = S["x0"], S["x1"], S["xm0"], S["xm1"], S["y0"], S["y1"], S["y2"]
    tw = m.H_ESC
    cut = {"PB": 8.30, "N1": 8.30, "N2": None}[level]
    # contornos
    line(ax, [(x0, y0), (x0, y2), (x1, y2), (x1, y0)], c=c, lw=0.5, z=6)
    if level in ("N1", "N2") and not fade:                                # Rev. K: celosías de lamas (privacidad hacia V-10 / V-12)
        C = m.CEL
        for xc in C["xs"]:
            k = C["y0"]
            while k <= C["y1"] + 1e-6: line(ax, [(xc - 0.07, k - 0.03), (xc + 0.07, k + 0.03)], c="#8a5a2b", lw=0.5, z=7); k += C["paso"]
    # muro central (cortado en PB y N1; visto en N2)
    shp(ax, box(xm0, y0, xm1, y1), fc=(WALL_FC if level != "N2" else "white") if not fade else FADE_FC, ec=c, lw=0.4, z=6)
    # tramo 1 (poniente, sube hacia el norte)
    up_west = level in ("PB", "N1")
    for i in range(9):
        y = y0 + i * tw
        if up_west and cut and y > cut:
            line(ax, [(x0, y), (xm0, y)], c=c, lw=0.3, ls=(0, (3, 2)), z=6)
        else:
            line(ax, [(x0, y), (xm0, y)], c=c, lw=0.35, z=6)
    # tramo 2 (oriente, sube hacia el sur)
    for j in range(8):
        y = y1 - j * tw
        if level == "PB": line(ax, [(xm1, y), (x1, y)], c=c, lw=0.3, ls=(0, (3, 2)), z=6)
        else: line(ax, [(xm1, y), (x1, y)], c=c, lw=0.35, z=6)
    # descanso
    line(ax, [(x0, y1), (x1, y1)], c=c, lw=0.35, ls=((0, (3, 2)) if level == "PB" else "-"), z=6)
    # franja de llegada (losa a nivel en el lado oriente)
    if level in ("N1", "N2"):
        shp(ax, box(xm1, y0, x1, y0 + tw), fc="#efefef", ec=c, lw=0.3, z=5)
    # línea de corte
    if cut and up_west:
        line(ax, [(x0 - 0.1, cut - 0.25), (xm0 + 0.1, cut + 0.25)], c=c, lw=0.6, z=8)
        line(ax, [(x0 - 0.1, cut - 0.15), (xm0 + 0.1, cut + 0.35)], c=c, lw=0.3, z=8)
    # barandas
    rail_c = "#777" if fade else "#333"
    for pts in ([(x0, y0), (x0, y2)], [(x0, y2), (x1, y2)], [(x1, y2), (x1, y0 + (tw if level != "PB" else 0))]):
        line(ax, pts, c=rail_c, lw=1.1, z=7)
    if level == "N2": line(ax, [(x0, y0), (xm0, y0)], c=rail_c, lw=1.1, z=7)
    # flechas
    xa, xb = (x0 + xm0) / 2, (xm1 + x1) / 2
    if level in ("PB", "N1"):
        arrow(ax, (xa, y0 + 0.12), (xa, (cut or y1) - 0.15), lw=0.5, c=c)
        txt(ax, xa, y0 + 0.40, "SUBE", fs=4.4, bg="white", color=c)
    if level in ("N1", "N2"):
        arrow(ax, (xb, y0 + tw + 0.10), (xb, y1 - 0.10), lw=0.5, c=c)
        txt(ax, xb, y0 + 0.60, "BAJA", fs=4.4, bg="white", color=c)
    if level == "N2":
        arrow(ax, (xa, y1 - 0.15), (xa, y0 + 0.30), lw=0.4, c="#777")
    txt(ax, (x0 + x1) / 2, (y1 + y2) / 2 + 0.05, "DESCANSO", fs=4.0, color=c)
    txt(ax, (x0 + x1) / 2, (y1 + y2) / 2 - 0.25, {"PB": "N +1.59", "N1": "N +1.59 / +4.59", "N2": "N +4.59 / +7.59", "AZ": "N +7.59"}[orig], fs=3.8, color=c)

def pergolas(ax, fade=False, labels=True):
    c = "#b08a5a" if not fade else "#d8c8b0"
    for (x0, y0, x1, y1) in m.PERGOLAS:
        line(ax, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], c=c, lw=0.6, ls=(0, (6, 3)), z=8)
        xx = x0 + 0.20
        while xx < x1: line(ax, [(xx, y0), (xx, y1)], c=c, lw=0.25, ls=(0, (3, 3)), z=8); xx += 0.40
        for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): rect(ax, px - 0.06, py - 0.06, px + 0.06, py + 0.06, fc=c, ec="k", lw=0.3, z=9)
        if labels: txt(ax, (x0 + x1) / 2, y1 - 0.35, "PÉRGOLA", fs=4.2, color="#7a5230", bg="white")

def canopy(ax, solid=False, fade=False):
    if not m.CANOPY: return
    x0, y0, x1, y1 = m.CANOPY
    c = "#999" if fade else "#333"
    line(ax, [(x0, y0), (x0, y1), (x1, y1), (x1, y0)], c=c, lw=0.4, ls=("-" if solid else (0, (6, 3))), z=8)

# ------------------------------------------------------------------ patio (PB)
def patio_pb(ax, fade=False):
    P = m.PATIO.difference(m.stair_poly().buffer(0.02))
    garden = P.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
    if not fade:
        shp(ax, garden, fc="#eef4ea", ec="none", z=1)
        shp(ax, garden, fc="none", ec="#9bb48f", lw=0.0, hatch="..", z=1)
        # andadores de concreto
        shp(ax, box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60).difference(m.stair_poly()), fc="#f2f2f2", ec="#999", lw=0.25, z=1)
        shp(ax, box(11.0, 7.60, 11.675, 12.0).intersection(m.PATIO), fc="#f2f2f2", ec="#999", lw=0.25, z=1)
        shp(ax, box(14.325, 7.60, 15.0, 12.0).intersection(m.PATIO), fc="#f2f2f2", ec="#999", lw=0.25, z=1)
        shp(ax, box(11.0, m.ST["y2"], 15.0, 12.0).intersection(m.PATIO), fc="#f2f2f2", ec="#999", lw=0.25, z=1)
        # jardineras bajo la escalera (altura libre < 2.10 m)
        shp(ax, box(m.ST["xm1"] + 0.05, 7.95, m.ST["x1"] - 0.05, m.ST["y2"] - 0.05), fc="none", ec="#6d8f5f", lw=0.35, ls=(0, (2, 1.5)), z=6)
        txt(ax, (m.ST["xm1"] + m.ST["x1"]) / 2, 7.80, "paso libre\n≥ 2.10", fs=3.4, color="#555", z=9)
        for f in m.GARDEN_ITEMS: FX2[f["t"]](ax, f, "#555", 0.3)            # Rev. K: bancas, pasos y arbustos
        for i, (x, y, r) in enumerate(m.TREES_PLAN): furn2.tree_plan(ax, x, y, r, seed=i)

# ------------------------------------------------------------------ mobiliario y artefactos
def _wc(ax, cx, cy, face, c):
    v = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[face]
    ux, uy = v; px, py = -uy, ux
    back = (cx - ux * 0.35, cy - uy * 0.35)
    tank = [(back[0] + px * 0.22, back[1] + py * 0.22), (back[0] - px * 0.22, back[1] - py * 0.22),
            (back[0] - px * 0.22 + ux * 0.18, back[1] - py * 0.22 + uy * 0.18), (back[0] + px * 0.22 + ux * 0.18, back[1] + py * 0.22 + uy * 0.18)]
    ax.add_patch(MPoly(tank, fc="white", ec=c, lw=0.4, zorder=8))
    bc = (cx + ux * 0.08, cy + uy * 0.08)
    ax.add_patch(Ellipse(bc, 0.36 if ux == 0 else 0.48, 0.48 if ux == 0 else 0.36, fc="white", ec=c, lw=0.4, zorder=8))

def _lav(ax, cx, cy, face, c, w=0.55, d=0.45):
    if face in ("N", "S"): rect(ax, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, fc="white", ec=c, lw=0.4, z=8); ax.add_patch(Ellipse((cx, cy + (0.03 if face == "N" else -0.03)), w * 0.65, d * 0.6, fc="white", ec=c, lw=0.35, zorder=8))
    else: rect(ax, cx - d / 2, cy - w / 2, cx + d / 2, cy + w / 2, fc="white", ec=c, lw=0.4, z=8); ax.add_patch(Ellipse((cx + (0.03 if face == "E" else -0.03), cy), d * 0.6, w * 0.65, fc="white", ec=c, lw=0.35, zorder=8))

def room_poly(level, code):
    for r in m.room_polys(level):
        if r["code"] == code: return r["poly"]

import furn2
FX2 = {"bed": furn2.bed, "ns": furn2.nightstand, "closet": furn2.closet, "desk": furn2.desk, "sofa": furn2.sofa, "arm": furn2.armchair,
       "ctable": furn2.coffee_table, "tv": furn2.tv, "dtable": furn2.dining, "stove": furn2.stove, "sink": furn2.sink, "washer": furn2.washer,
       "fridge": furn2.fridge, "planter": furn2.planter, "pot": furn2.pot, "grill": furn2.grill, "lounger": furn2.lounger,
       "bench": furn2.bench, "stone": furn2.stone, "shrub": furn2.shrub,
       "screen": lambda ax, f, c, lw: (rect(ax, f["a"][0] - 0.01, f["a"][1], f["a"][2] + 0.01, f["a"][3], fc="#c9a57a", ec=c, lw=lw, z=7), [line(ax, [(f["a"][0] - 0.05, f["a"][1] + k * 0.10), (f["a"][2] + 0.05, f["a"][1] + k * 0.10)], c=c, lw=0.25, z=7) for k in range(1, int((f["a"][3] - f["a"][1]) / 0.10))]),
       "moto": furn2.moto2d, "bikes": furn2.bikes2d, "stack": furn2.stack2d, "island": furn2.island}

def draw_furniture(ax, level, fade=False, only_fixtures=False):
    c0 = "#aaa" if fade else "#222"
    for f in m.FURN[lvk(level)]:
        t, a = f["t"], f["a"]
        fx = t in ("wc", "lav", "shower", "sink", "washer", "stack", "island", "stove", "chase", "duct", "heater", "counter", "cistern", "pump", "hyd", "pbase", "panel")
        if only_fixtures and not fx: continue
        # Rev. J: mobiliario suelto en gris medio y más delgado; artefactos fijos en negro
        c = c0 if (fx or fade) else "#7d7d7d"
        lw = 0.35 if (fx or fade) else 0.28
        if not fade and t in FX2:
            FX2[t](ax, f, c, lw); continue
        if t == "bed":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
            hd = f["head"]
            if hd in ("E", "W"):
                xp = x1 - 0.35 if hd == "E" else x0 + 0.05; w_ = (y1 - y0)
                for k in range(2): rect(ax, xp, y0 + 0.08 + k * w_ / 2, xp + 0.30, y0 + w_ / 2 - 0.04 + k * w_ / 2, fc="white", ec=c, lw=0.3, z=6)
                xf = x0 + (x1 - x0) * (0.38 if hd == "E" else 0.62); line(ax, [(xf, y0), (xf, y1)], c=c, lw=0.3, z=6)
            else:
                yp = y1 - 0.35 if hd == "N" else y0 + 0.05; w_ = (x1 - x0)
                for k in range(2): rect(ax, x0 + 0.08 + k * w_ / 2, yp, x0 + w_ / 2 - 0.04 + k * w_ / 2, yp + 0.30, fc="white", ec=c, lw=0.3, z=6)
        elif t in ("ns", "ctable", "desk", "tv", "arm"):
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
            if t == "tv": txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, "TV", fs=3.4, rot=90 if (y1 - y0) > (x1 - x0) else 0, color=c)
            if t == "arm": rect(ax, x0, y1 - 0.18, x1, y1, fc="white", ec=c, lw=0.3, z=6)
        elif t == "sofa":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
            if f["back"] in ("E", "W"):
                xb = x1 - 0.2 if f["back"] == "E" else x0; rect(ax, xb, y0, xb + 0.2, y1, fc="white", ec=c, lw=0.3, z=6)
                for k in range(1, 3): line(ax, [(x0, y0 + k * (y1 - y0) / 3), (x1, y0 + k * (y1 - y0) / 3)], c=c, lw=0.2, z=6)
        elif t == "dtable":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
            n = 2; L_ = x1 - x0
            for k in range(n):
                cx = x0 + L_ * (k + 0.5) / n
                rect(ax, cx - 0.2, y0 - 0.42, cx + 0.2, y0 - 0.04, fc="white", ec=c, lw=0.3, z=6)
                rect(ax, cx - 0.2, y1 + 0.04, cx + 0.2, y1 + 0.42, fc="white", ec=c, lw=0.3, z=6)
        elif t == "closet":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=6)
            if f["rod"] == "y": line(ax, [((x0 + x1) / 2, y0 + 0.05), ((x0 + x1) / 2, y1 - 0.05)], c=c, lw=0.3, ls=(0, (3, 2)), z=6)
            else: line(ax, [(x0 + 0.05, (y0 + y1) / 2), (x1 - 0.05, (y0 + y1) / 2)], c=c, lw=0.3, ls=(0, (3, 2)), z=6)
        elif t == "counter":
            ax.add_patch(MPoly(f["poly"], fc="#f0f0f0" if not fade else "#f7f7f7", ec=c, lw=lw, zorder=6))
        elif t == "stove":
            x0, y0, x1, y1 = a; rect(ax, x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, fc="white", ec=c, lw=0.3, z=7)
            for dx in (0.3, 0.7):
                for dy in (0.27, 0.73): ax.add_patch(Circle((x0 + (x1 - x0) * dx, y0 + (y1 - y0) * dy), 0.08, fill=False, ec=c, lw=0.3, zorder=7))
        elif t == "hood": x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, ec=c, lw=0.3, ls=(0, (2, 1.5)), z=7)
        elif t == "upper": x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, ec=c, lw=0.25, ls=(0, (4, 2)), z=7)
        elif t == "fridge":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=lw, z=7); line(ax, [(x0, y0), (x1, y1)], c=c, lw=0.2, z=7)
            txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, "REF", fs=3.3, bg="white", color=c)
        elif t == "sink":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.35, z=7)
            rect(ax, x0 + 0.05, y0 + 0.05, (x0 + x1) / 2 - 0.02, y1 - 0.05, fc="white", ec=c, lw=0.25, z=7); rect(ax, (x0 + x1) / 2 + 0.02, y0 + 0.05, x1 - 0.05, y1 - 0.05, fc="white", ec=c, lw=0.25, z=7)
        elif t == "washer":
            x0, y0, x1, y1 = a; rect(ax, x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, fc="white", ec=c, lw=0.35, ls=(0, (2, 1)), z=7)
            ax.add_patch(Circle(((x0 + x1) / 2, (y0 + y1) / 2), 0.18, fill=False, ec=c, lw=0.3, zorder=7)); txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, "LAV", fs=3.0, color=c)
        elif t == "heater":                                   # Rev. K: calentador instantáneo eléctrico de muro
            x0, y0, x1, y1 = f["unit"]
            rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.45, z=8)
            line(ax, [(x0 + 0.04, (y0 + y1) / 2), (x1 - 0.04, (y0 + y1) / 2)], c=c, lw=0.25, z=8.1)
            txt(ax, (x0 + x1) / 2, (y1 + f["lab"]) if f.get("lab") else (y0 - 0.16), "CI", fs=3.4, color=c, bg="white")
        elif t == "cs":
            g = m.cs_poly(f["poly"]); shp(ax, g, fc="none", ec=c, lw=0.35, ls=(0, (3, 1.5)), z=6)
            b = g.bounds; txt(ax, (b[0] + b[2]) / 2 + (0.0 if f["poly"] == "B" else 0.08), b[1] + 0.22, "C.S.", fs=3.4, color=c)
            (dx, dy0), (_, dy1) = m.CS_DOOR[f["poly"]]
            inward = -1 if f["poly"] == "A" else 1                  # hacia dentro del clóset
            furn2.cs_doors(ax, f["poly"], c, m.CS_DOOR[f["poly"]])  # Rev. K: puertas de 2 hojas hacia el pasillo
            line(ax, [(dx, dy0), (dx, dy1)], c=c, lw=0.2, ls=(0, (2, 1.5)), z=7.9)
            yb_ = b[3] - 0.30
            line(ax, [(b[0] + 0.05 if f["poly"] == "B" else m.wx(yb_) + 0.05, yb_), (dx - 0.05 * inward * -1 if False else dx + inward * 0.12, yb_)], c=c, lw=0.25, ls=(0, (4, 2)), z=7.5)   # repisas
        elif t == "walkin":
            rp = room_poly(level, f["room"])
            if rp is not None:
                west = LineString([(m.wx(10.0), 10.0), (m.wx(13.0), 13.0)]).buffer(0.58, cap_style=2)
                north = LineString([(2.0, m.nface(2.0)), (4.5, m.nface(4.5))]).buffer(0.58, cap_style=2)
                g = rp.intersection(unary_union([west, north]))
                shp(ax, g, fc="none", ec=c, lw=0.3, z=6, hatch="////" if not fade else None)
        elif t == "wc": (furn2.wc if not fade else _wc)(ax, a[0], a[1], f["face"], c)
        elif t == "lav": (furn2.lav if not fade else _lav)(ax, a[0], a[1], f["face"], c)
        elif t == "shower":
            g = box(*a)
            if f.get("room"):
                rp = room_poly(level, f["room"]); g = g.intersection(rp) if rp is not None else g
            if not fade:
                furn2.shower(ax, g, c, shp, line)
                for (p_, q_) in m.shower_glass(level):
                    if g.buffer(0.05).contains(Point(p_)) and g.buffer(0.05).contains(Point(q_)): furn2.glass(ax, p_, q_)
                continue
            shp(ax, g, fc="white", ec=c, lw=0.4, z=7)
            b = g.bounds; line(ax, [(b[0], b[1]), (b[2], b[3])], c=c, lw=0.2, z=7); line(ax, [(b[0], b[3]), (b[2], b[1])], c=c, lw=0.2, z=7)
            ce = g.representative_point(); ax.add_patch(Circle((((b[0] + b[2]) / 2), (b[1] + b[3]) / 2), 0.05, fc="white", ec=c, lw=0.3, zorder=8))
        elif t == "chase":
            if f.get("hidden") and not fade: continue
            x0, y0, x1, y1 = a; g = box(x0, y0, x1, y1)
            if f["tag"] == "BAN-1": g = g.difference(Polygon([(-5, 0), (m.wx(0) + 0.15, 0), (m.wx(20) + 0.15, 20), (-5, 20)]).buffer(0.0))
            shp(ax, g, fc="#dcdcdc", ec=c, lw=0.35, hatch="xxxx", z=7)
        elif t == "duct":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.45, z=7); line(ax, [(x0, y0), (x1, y1)], c=c, lw=0.25, z=7); line(ax, [(x0, y1), (x1, y0)], c=c, lw=0.25, z=7)
            txt(ax, (x0 + x1) / 2 + (0.32 if x0 < 12 else -0.32), (y0 + y1) / 2, f["tag"], fs=3.6, color=c, bg="white")
        elif t == "ext":
            x, y = a; ax.add_patch(RegularPolygon((x + 0.10, y), 3, radius=0.13, fc="#d33" if not fade else "#e99", ec="k", lw=0.3, zorder=9)); txt(ax, x + 0.40, y, "EXT", fs=3.2, color=c)
        elif t == "car":
            cx, cy = a; L_, W_ = f["L"], f["W"]
            if not fade: furn2.car(ax, cx, cy, L_, W_, c); continue
            ax.add_patch(FancyBboxPatch((cx - W_ / 2, cy - L_ / 2), W_, L_, boxstyle="round,pad=0,rounding_size=0.25", fc="none", ec=c, lw=0.4, ls=(0, (4, 2)), zorder=6))
            line(ax, [(cx - W_ / 2 + 0.15, cy + L_ / 2 - 1.2), (cx + W_ / 2 - 0.15, cy + L_ / 2 - 1.2)], c=c, lw=0.3, ls=(0, (4, 2)), z=6)
            line(ax, [(cx - W_ / 2 + 0.15, cy - L_ / 2 + 0.9), (cx + W_ / 2 - 0.15, cy - L_ / 2 + 0.9)], c=c, lw=0.3, ls=(0, (4, 2)), z=6)
        elif t == "moto":
            x0, y0, x1, y1 = a; ax.add_patch(Ellipse(((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) * 0.55, y1 - y0, fc="none", ec=c, lw=0.35, ls=(0, (3, 1.5)), zorder=6))
            line(ax, [(x0 + 0.05, y1 - 0.45), (x1 - 0.05, y1 - 0.45)], c=c, lw=0.3, z=6)
        elif t == "bikes" and f.get("wall"):
            x0, y0, x1, y1 = a
            for k in range(3): line(ax, [(x0 + 0.25 + k * (x1 - x0 - 0.5) / 2, y0), (x0 + 0.25 + k * (x1 - x0 - 0.5) / 2, y1)], c=c, lw=0.35, ls=(0, (3, 1.5)), z=6)
        elif t == "bikes":
            x0, y0, x1, y1 = a
            for k in range(3): ax.add_patch(Ellipse(((x0 + x1) / 2, y0 + 0.3 + k * 0.6), 0.9 * (x1 - x0) * 1.6, 0.10, fc="none", ec=c, lw=0.35, zorder=6))
            txt(ax, x1 + 0.45, (y0 + y1) / 2, "bicicletas", fs=3.4, rot=90, color=c)
        elif t == "shelf":
            x0, y0, x1, y1 = a
            g = box(x0, 6.8, x1, 13.5).intersection(m.INT)
            g = g.difference(Polygon([(x0 - 1, 0), (x1 + 1, 0), (x1 + 1, m.nface(x1 + 1) - 0.50), (x0 - 1, m.nface(x0 - 1) - 0.50)]))
            shp(ax, g, fc="none", ec=c, lw=0.3, hatch="||||" if not fade else None, z=6)
        elif t == "bin":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.35, z=6); txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, "BS", fs=3.2, color=c)
        elif t == "panel":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="#333", ec="k", lw=0.4, z=8); txt(ax, (x0 + x1) / 2 - (0.42 if (y1 - y0) > (x1 - x0) else 0), y0 - 0.22 + (0.52 if (y1 - y0) > (x1 - x0) else 0), f["tag"], fs=3.6, color=c)
        elif t == "cistern":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, ec=c, lw=0.45, ls=(0, (6, 2)), z=6); rect(ax, x0 + 0.15, y0 + 0.15, x1 - 0.15, y1 - 0.15, ec=c, lw=0.3, ls=(0, (6, 2)), z=6)
            rect(ax, x0 + 0.45, y1 - 0.85, x0 + 1.05, y1 - 0.25, fc="white", ec=c, lw=0.4, z=7)
            txt(ax, (x0 + x1) / 2 + 0.25, y0 + 0.55, "CISTERNA\n6.5 m³ útil\n(bajo jardín)", fs=3.4, color=c)
        elif t == "pbase": x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, ec=c, lw=0.35, z=6)
        elif t == "pump": ax.add_patch(Circle((a[0], a[1]), f["r"], fc="white", ec=c, lw=0.4, zorder=7)); txt(ax, a[0], a[1], "B", fs=3.4, color=c)
        elif t == "hyd": ax.add_patch(Circle((a[0], a[1]), f["r"], fc="white", ec=c, lw=0.4, zorder=7)); txt(ax, a[0], a[1], "TH", fs=3.4, color=c)
        elif t == "mail":
            x0, y0, x1, y1 = a; rect(ax, x0, y0, x1, y1, fc="white", ec=c, lw=0.35, z=7)
            for k in range(1, 4): line(ax, [(x0, y0 + k * (y1 - y0) / 4), (x1, y0 + k * (y1 - y0) / 4)], c=c, lw=0.2, z=7)
            txt(ax, x1 + 0.32, (y0 + y1) / 2, "buzones", fs=3.4, rot=90, color=c)

# ------------------------------------------------------------------ rótulos de ambientes
LABEL_AT = {
    "PB-01": (2.55, 2.45), "PB-02": (6.55, 2.6), "PB-03": (9.75, 2.6), "PB-04": (13.0, 4.15), "PB-05": (16.25, 2.6), "PB-06": (19.85, 2.6),
    "PB-07": (2.75, 7.75), "PB-08": (2.95, 9.20), "PB-09": (3.15, 10.70), "PB-10": (3.85, 11.92), "PB-11": (5.90, 11.20), "PB-12": (4.60, 8.33),
    "PB-13": (5.60, 7.20), "PB-14": (7.28, 11.25), "C-01": (23.70, 4.25), "C-02": (19.95, 9.05), "C-03": (22.37, 8.75), "C-04": (24.55, 7.55),
    "H": (13.0, 4.6), "A-01": (1.85, 4.40), "A-02": (6.15, 1.62), "A-03": (9.95, 2.55), "A-04": (5.20, 5.78), "A-05": (3.05, 7.22), "A-06": (3.45, 10.45),
    "A-08": (6.50, 10.75), "B-01": (16.05, 2.55), "B-02": (19.30, 1.62), "B-03": (23.30, 4.10), "B-04": (20.20, 6.05),
    "B-05": (19.60, 9.30), "B-06": (22.62, 7.80), "B-07": (25.10, 7.45),
}
SUB_AT = {"B-05": (19.30, 7.12), "A-08": None}
SMALL = {"B-05", "A-05", "A-06", "B-06", "B-07", "PB-07", "PB-08", "PB-09", "PB-10", "PB-11", "PB-12", "PB-13", "PB-14", "C-02", "C-03", "C-04", "A-04", "B-04"}
PB_NAMES = {"PB-12": "Pasillo de\nbodegas", "PB-13": "Basura", "PB-14": "Cuarto de\nbombas", "C-04": "Baño y\nlavandería", "PB-01": "Estacionamiento E-1\n(compacto)", "C-01": "Sala-comedor\ncocina"}

def clear_of_lights(level, r, x, y, dy=0.0, half=0.62, hv=0.20):
    """Rev. M: en las plantas de cielos e instalaciones, corre el rótulo para que no caiga bajo una luminaria."""
    import mep
    from shapely.geometry import Point as _P
    L = [(lx, ly) for (lx, ly, *_r) in mep.LUM["PB" if level == "PB" else "T"]]
    for ox, oy in ((0, 0), (0, 0.32), (0, -0.32), (0, 0.55), (0, -0.55), (0.45, 0), (-0.45, 0), (0.45, 0.32), (-0.45, 0.32), (0.45, -0.32), (-0.45, -0.32), (0, 0.8), (0, -0.8)):
        px, py = x + ox, y + oy
        if (ox or oy) and not r["poly"].buffer(-0.12).contains(_P(px, py + dy)): continue
        if all(abs(lx - px) > half or abs(ly - (py + dy)) > hv for lx, ly in L): return px, py
    return x, y

def room_labels(ax, level, area=True, fade=False, codes=True, npt=True, fs=5.3):
    c = "#888" if fade else "k"
    z0 = m.LEVELS[level]
    for r in m.room_polys(level):
        x, y = LABEL_AT.get(r["code"], (r["poly"].representative_point().x, r["poly"].representative_point().y))
        if fade or (not codes and not area): x, y = clear_of_lights(level, r, x, y, dy=0.16, hv=0.26)
        s = r["code"] in SMALL
        nm = r["name"]
        if level == "PB" and nm.startswith("Bodega "): nm = nm.replace("Bodega ", "Bod. ")
        if level == "PB": nm = PB_NAMES.get(r["code"], nm)
        txt(ax, x, y + 0.16, nm.upper() if not s else nm, fs=(fs - 1.0 if s else fs), bold=not s, color=c, bg=None if fade else "white")
        sub = (r["code"] + ("  ·  " if area else "")) if codes else ""
        if area: sub += f"{r['area']:.2f} m²"
        if sub:
            sx, sy = SUB_AT.get(r["code"]) or (x, y - 0.12 - (0.12 if "\n" in nm else 0))
            txt(ax, sx, sy, sub, fs=fs - 1.4, color=c, bg=None if fade else "white")
    if npt:
        if level == "PB":     # Rev. K: piso de PB con la pendiente de la calle
            f_ = lambda z: "±0.00" if abs(z) < 0.005 else (f"+{z:.2f}" if z > 0 else f"−{-z:.2f}")
            for (x, y, t) in [(2.65, 4.95, f"{f_(m.zpq(0.6))} / {f_(m.zpq(3.95))}"), (6.55, 5.35, f"{f_(m.zpq(3.95))} / {f_(m.zpq(7.95))}"),
                              (9.75, 5.35, f"{f_(m.zpq(7.95))} / {f_(m.zpq(11.55))}"), (13.0, 3.45, "NPT ±0.00"),
                              (16.25, 5.35, f"{f_(m.zpq(14.45))} / {f_(m.zpq(18.05))}"), (19.85, 5.35, f"{f_(m.zpq(18.05))} / {f_(m.zpq(21.70))}"),
                              (22.85, 5.55, "NPT ±0.00"), (19.5, 9.55, "NPT ±0.00"), (16.3, 8.6, "NPT −0.05")]:
                lvl_plan(ax, x, y, t, fs=4.0)
            for (x0, x1, t) in ((0.9, 11.2, "pend. 3 % (E-1 al 5 %)"), (14.8, 21.4, "pend. 5 % (sigue la calle)")):   # flechas: bajan hacia la esquina
                ax.annotate("", xy=(x1, 1.75), xytext=(x0, 1.75), arrowprops=dict(arrowstyle="->", lw=0.6, color="#333"), zorder=9)
                txt(ax, (x0 + x1) / 2, 1.92, t, fs=3.8, color="#333")
            for c_, (x, y) in (("PB-12", (4.62, 9.60)), ("PB-13", (5.62, 8.10)), ("PB-14", (7.28, 7.60))):
                txt(ax, x, y, "NPT " + f_(m.NPT_PB[c_]), fs=3.4, color="#333")
            for x_ in (1.0, 13.0, 25.0): txt(ax, x_, -0.55, "acera " + f_(round(m.acera(x_), 2)), fs=3.8, color="#555", style="italic")
        else:
            for (x, y) in NPT_AT[level]:
                lvl_plan(ax, x, y, ("NPT " + ("±0.00" if z0 == 0 else f"+{z0:.2f}")), fs=4.2)

NPT_AT = {"PB": [(6.55, 5.35), (13.0, 3.45), (19.85, 5.35), (16.3, 8.6), (22.85, 5.55)],
          "N1": [(7.55, 4.75), (13.0, 3.85), (17.95, 4.75), (6.05, 10.15)], "N2": [(7.55, 4.75), (13.0, 3.85), (17.95, 4.75), (6.05, 10.15)]}

# ------------------------------------------------------------------ ejes
def axes(ax, level, fs=5.5, r=0.24, top=13.85, bottom=None):
    xs = [x for _, x in GX_ORDER]
    for lab, x in GX_ORDER:
        ytop = min(top, m.yn(x) + 0.75)
        if lab == "8":        # Rev. E: eje 8 inclinado, paralelo a la fachada oriente (0.22 m dentro)
            ytop = min(top, m.yn(m.xe(9.5)) + 0.75)
            x0_, x1_ = m.xe(0.35) - 0.22, m.xe(ytop) - 0.22
            ax.plot([x0_, x1_], [0.35, ytop], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
            ax.add_patch(Circle((x1_, ytop + r), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(x1_, ytop + r, lab, fontsize=fs, ha="center", va="center", zorder=9)
            continue
        ax.plot([x, x], [0.35, ytop], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
        ax.add_patch(Circle((x, ytop + r), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(x, ytop + r, lab, fontsize=fs, ha="center", va="center", zorder=9)
    # ejes A y B
    for lab, y in (("A", 1.15), ("B", 6.60)):
        ax.plot([-0.6, m.xe(y) + 0.5], [y, y], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
        ax.add_patch(Circle((-0.6 - r, y), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(-0.6 - r, y, lab, fontsize=fs, ha="center", va="center", zorder=9)
    # eje 1 (inclinado, paralelo al lindero poniente, 0.19 m dentro de la fachada)
    p0 = (m.xw(0.4) + 0.19, 0.4); p1 = (m.xw(13.2) + 0.19, 13.2)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
    ax.add_patch(Circle((p1[0], p1[1] + r), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(p1[0], p1[1] + r, "1", fontsize=fs, ha="center", va="center", zorder=9)
    # eje C (inclinado, paralelo a la fachada norte, 0.18 m dentro)
    q0 = (2.3, m.yb(2.3) - 0.18); q1 = (m.NE[0] + 0.25, m.yb(m.NE[0] + 0.25) - 0.18)
    ax.plot([q0[0], q1[0]], [q0[1], q1[1]], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
    ax.add_patch(Circle((q1[0] + r, q1[1]), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(q1[0] + r, q1[1], "C", fontsize=fs, ha="center", va="center", zorder=9)

# ------------------------------------------------------------------ cotas
def dims_exterior(ax, level, fs=4.3):
    tipo = level != "PB"
    # sur: vanos
    pts = [m.xw(1.0), m.OCH_A[0], m.xe(1.0)]
    for o in m.openings(level):
        if o["host"][0] == "S": pts += [o["a"], o["b"]]
    if not tipo: pts += []
    chainx(ax, pts, 0.40, fs=fs)
    # sur: ejes
    chainx(ax, [m.xw(1.0), 3.95, 7.95, 11.55, 14.45, 18.05, 21.70, m.xe(1.0)], -0.85, fs=fs)
    for x in (3.95, 7.95, 11.55, 14.45, 18.05, 21.70): line(ax, [(x, -0.95), (x, -0.75)], c="k", lw=0.25, z=5)
    dim(ax, (m.xw(1.0), -0.42), (m.xe(1.0), -0.42), 0, fs=fs + 0.4, ext=False)
    for x in (m.xw(1.0), m.xe(1.0)): line(ax, [(x, -0.5), (x, 0.95)], c="k", lw=0.2, z=5)
    # oriente (inclinada, paralela al lindero): tramos sobre la fachada y largo total
    us = [m.OCH_B[1], m.NE[1]]
    for o in m.openings(level):
        if o["host"][0] == "E": us += [o["a"], o["b"]]
    us = sorted(set(round(u, 3) for u in us))
    P = [(m.xe(u), u) for u in us]
    for p_, q_ in zip(P[:-1], P[1:]): dim(ax, p_, q_, -0.45, fs=fs)
    dim(ax, P[0], P[-1], -0.95, fs=fs + 0.4)
    # poniente (inclinada) — largo de fachada y posición de columnas
    pA, pB = (m.xw(1.0), 1.0), (m.xw(m.yb(2.92)), m.yb(2.92))
    dim(ax, pA, pB, 0.75, fs=fs + 0.4)
    cols = [(m.xw(y), y) for y in (1.0, 6.75, 8.95, m.yb(2.92))]
    for p, q in zip(cols[:-1], cols[1:]): dim(ax, p, q, 0.38, fs=fs)
    # norte (inclinada)
    pts_n = [(2.92, m.yb(2.92)), (8.10, m.yb(8.10)), (17.90, m.yb(17.90)), m.NE]
    for p, q in zip(pts_n[:-1], pts_n[1:]):
        if q[0] - p[0] > 1: dim(ax, p, q, 0.55 if p[0] < 8 or p[0] > 17 else 1.25, fs=fs)
    # patio
    dim(ax, (8.10, 6.75), (17.90, 6.75), 4.6 if not tipo else 4.1, fs=fs, ext=False)

def dims_interior(ax, level, fs=4.2):
    if level == "PB":
        chainx(ax, [m.wx(5.6), 3.80, 4.10, 7.80, 8.10, 11.40, 11.61, 14.39, 14.60, 17.90, 18.20, 21.55, 21.78, round(m.xe_in(5.6), 2)], 5.60, fs=3.6)
        chainy(ax, [1.15, 6.45, 6.69], 9.75, fs=fs)
        chainy(ax, [1.15, 6.45, 6.69], 16.25, fs=fs)
        chainy(ax, [6.81] + [round(v, 2) for y_ in m.BOD_Y for v in (y_ - 0.06, y_ + 0.06)] + [round(m.nface(3.45), 2)], 3.45, fs=3.4)          # Rev. L: bodegas
        chainy(ax, [6.81, round(m.Y_BAS - 0.06, 2), round(m.Y_BAS + 0.06, 2), round(m.nface(6.2), 2)], 6.20, fs=3.4)
        for a_, b_ in ((m.wx(9.48), 3.89), (4.01, 5.19), (5.31, 6.49), (6.61, 7.95)): dim(ax, (a_, 9.48), (b_, 9.48), 0, fs=3.6, ext=False)
        chainy(ax, [6.81, round(m.nface(22.37), 2)], 22.37, fs=3.6)          # Rev. L: apto. C
        chainx(ax, [18.05, 21.64, 21.76, 22.99, 23.11, round(m.xe_in(8.05), 2)], 8.05, fs=3.4)
        chainy(ax, [1.15, 6.69], 23.35, fs=3.6); chainx(ax, [21.78, round(m.xe_in(4.05), 2)], 4.05, fs=3.6)
    else:
        chainx(ax, [m.wx(3.0), 3.89, 4.01, 11.49, 11.61, 14.39, 14.51, 21.64, 21.76, round(m.xe_in(4.95), 2)], 4.95, fs=3.8)
        chainy(ax, [1.15, 5.34, 5.46, 6.69, 6.81, 8.89], 3.75, fs=3.6)
        chainy(ax, [m.OCH_B[1], 5.34, 5.46, 6.45], 23.95, fs=3.6)
        chainy(ax, [6.81, m.nface(19.4)], 19.4, fs=fs)
        chainy(ax, [6.81, m.nface(6.0)], 6.95, fs=fs)
        chainx(ax, [4.01, 7.95], 11.2, fs=fs)
        chainx(ax, [18.05, 21.34, 21.46, 23.24, 23.36, round(m.xe_in(8.0), 2)], 8.0, fs=3.6)
        chainy(ax, [1.15, 6.60], 12.45, fs=fs)
        chainx(ax, [11.61, 14.39], 5.65, fs=fs)


def pb_front(ax, fade=False):
    c = "#999" if fade else "#333"
    strip = Polygon([(m.xl(0.0), 0.0), (26.11, 0.0), (26.11 + 1.97 * 1.0 / 8.72, 1.0), (m.xl(1.0), 1.0)]).difference(m.FLOOR.buffer(0.0))
    if not fade: shp(ax, strip, fc="#f5f5f5", ec="none", z=0.5)
    for x0, x1 in ((0.69, 3.80), (4.10, 7.80), (8.10, 11.40), (14.60, 17.90), (18.20, 21.55)):
        line(ax, [(x0, -0.30), (x0 - 0.35, -0.52)], c=c, lw=0.3, z=3); line(ax, [(x1, -0.30), (x1 + 0.35, -0.52)], c=c, lw=0.3, z=3)
        if not fade:
            arrow(ax, ((x0 + x1) / 2, -0.95), ((x0 + x1) / 2, 0.55), lw=0.4, c="#666", hw=0.10)
    if not fade:
        txt(ax, 5.95, -0.72, "rampa en cordón (típ.)", fs=3.6, color="#555")
        arrow(ax, (13.0, -0.95), (13.0, 0.55), lw=0.5, c="#1f5fa8", hw=0.12); txt(ax, 13.0, -1.12, "ACCESO PEATONAL", fs=3.8, color="#1f5fa8", bold=True)
        txt(ax, 13.0, 0.25, "N° —", fs=3.2, color="#555")
        txt(ax, 2.25, 0.25, "franja de concreto escobillado, pend. ≤ 10 % hacia la calle", fs=3.4, color="#555", ha="left")
    # Rev. L: centro de medición en la fachada oriente (Av. Santiago), medidor ANDA junto al eje 3 y gradas de la puerta del apto. C
    p0 = (m.CM_N[0], m.yb(m.CM_N[0])); p1 = (m.CM_N[1], m.yb(m.CM_N[1]))
    g = LineString([p0, p1]).buffer(0.09, cap_style=2).difference(m.FLOOR)
    shp(ax, g, fc="#333" if not fade else "#bbb", ec="k", lw=0.3, z=8)
    if not fade: leader(ax, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 0.09), (25.3, 9.75), "Centro de medición\n(5 + 1 medidores)", fs=3.6)
    x0_, y0_, x1_, y1_ = m.ANDA_BOX
    rect(ax, x0_, y0_, x1_, y1_, fc="white", ec=c, lw=0.4, z=8); txt(ax, (x0_ + x1_) / 2, (y0_ + y1_) / 2, "ANDA", fs=3.0, color=c)
    o9 = next(o for o in m.openings("PB") if o["tag"] == "P-9"); n9 = m.N_GRADAS_C - 1
    rect(ax, o9["a"] - 0.05, 1.0 - 0.30 * n9, o9["b"] + 0.05, 1.0, fc="white" if not fade else "none", ec=c, lw=0.35, z=3)
    for k in range(1, n9): line(ax, [(o9["a"] - 0.05, 1.0 - 0.30 * k), (o9["b"] + 0.05, 1.0 - 0.30 * k)], c=c, lw=0.3, z=3.1)
    if not fade: txt(ax, (o9["a"] + o9["b"]) / 2, 1.0 - 0.30 * n9 - 0.14, f"{m.N_GRADAS_C} gradas", fs=3.2, color="#555")

# ------------------------------------------------------------------ plano compuesto
def floor_finish(ax, level):
    """Rev. M: textura de piso por ambiente en la planta arquitectónica (tono madera en dormitorios, cerámica en áreas sociales y baños)."""
    from shapely.geometry import LineString as _LS
    def grid_(poly, step, c, lw, only=None):
        x0, y0, x1, y1 = poly.bounds
        segs = []
        if only in (None, "x"):
            x = math.floor(x0 / step) * step
            while x <= x1: segs.append(_LS([(x, y0 - 1), (x, y1 + 1)])); x += step
        if only in (None, "y"):
            y = math.floor(y0 / step) * step
            while y <= y1: segs.append(_LS([(x0 - 1, y), (x1 + 1, y)])); y += step
        for sg in segs:
            g = sg.intersection(poly)
            for l_ in (getattr(g, "geoms", [g]) if not g.is_empty else []):
                if l_.geom_type == "LineString": line(ax, list(l_.coords), c=c, lw=lw, z=0.95)
    for r in m.room_polys(level):
        nm, p = r["name"], r["poly"].buffer(-0.01)
        if p.is_empty: continue
        if nm.startswith("Dormitorio"):
            shp(ax, p, fc="#f8f2e7", ec="none", z=0.9); x0, y0, x1, y1 = p.bounds
            grid_(p, 0.20, "#e7dcc8", 0.18, only=("y" if (x1 - x0) >= (y1 - y0) else "x"))
        elif nm.startswith("Baño"):
            shp(ax, p, fc="#f1f6f8", ec="none", z=0.9); grid_(p, 0.30, "#d3e0e7", 0.18)
        elif nm.startswith(("Sala", "Cocina", "Pasillo", "Hall", "Vestíbulo")):
            shp(ax, p, fc="#fcfbf9", ec="none", z=0.9); grid_(p, 0.60, "#e6e4df", 0.18)
        elif nm.startswith(("Bodega", "Cuarto")):
            shp(ax, p, fc="#f4f3f0", ec="none", z=0.9)

def plan(ax, level, mode="arq"):
    fade = mode in ("base",)
    draw_lot(ax, fade); lot_side_labels(ax)
    if level == "PB": tapias(ax, fade); patio_pb(ax, fade=(mode != "arq")); (pb_front(ax) if mode == "arq" else None)
    else:
        g = m.PATIO.difference(m.stair_poly().buffer(0.02))
        txt(ax, 9.75, 10.2, "VACÍO SOBRE\nJARDÍN", fs=4.6, color="#888")
        txt(ax, 16.25, 9.3, "VACÍO SOBRE\nJARDÍN", fs=4.6, color="#888")
    if mode == "arq": floor_finish(ax, level)
    draw_walls(ax, level, fade)
    draw_openings(ax, level, fade, tags=(mode in ("arq", "dim")), ext_tags=(mode == "arq"))
    stair(ax, level, fade)
    canopy(ax, solid=False, fade=fade)
    if mode == "arq": draw_furniture(ax, level)
    elif mode in ("base", "ceil"): draw_furniture(ax, level, fade=True, only_fixtures=True)
    elif mode == "dim": draw_furniture(ax, level, fade=True, only_fixtures=True)
    if mode in ("arq", "dim"):
        room_labels(ax, level, area=(mode == "arq"), npt=(mode == "arq"))
    if mode == "base": room_labels(ax, level, area=False, fade=True, codes=False, npt=False, fs=4.6)
