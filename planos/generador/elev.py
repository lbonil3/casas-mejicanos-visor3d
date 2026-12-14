"""Secciones y elevaciones generadas desde el modelo (m.py)."""
from matplotlib.patches import Polygon as MplPoly
import math
import m
from dr import *
from shapely.geometry import LineString, Polygon, box, Point
from shapely.ops import unary_union
import ent

POCHE, CONC = "#8c8c8c", "#262626"     # Rev. J: concreto cortado en poché negro; bloque cortado achurado
LV = [("PB", 0.0), ("N1", 3.0), ("N2", 6.0)]
CIELO = {"PB": m.Z_CIELO_PB, "N1": m.Z_CIELO_N1, "N2": m.Z_CIELO_N2}

def zr(y): return m.zr(y)

# ------------------------------------------------------------------ utilidades de corte
def intervals(g, cut, c0):
    """Intervalos en s de la intersección de la geometría g con la recta de corte ('y', y0) o ('x', x0)."""
    ax_, v = cut
    L_ = LineString([(-50, v), (80, v)]) if ax_ == "y" else LineString([(v, -50), (v, 80)])
    I = g.intersection(L_)
    out = []
    for s in getattr(I, "geoms", [I]):
        if s.is_empty or s.geom_type not in ("LineString",): continue
        cs = list(s.coords); k = 0 if ax_ == "y" else 1
        a, b = cs[0][k], cs[-1][k]; out.append((min(a, b), max(a, b)))
    return sorted(out)

def wall_top(level, ext):
    if level == "PB": return 2.75
    if level == "N1": return 5.75
    return m.Z_PRETIL if ext else 8.75

def sxy(cut, s):
    return (s, cut[1]) if cut[0] == "y" else (cut[1], s)

# ------------------------------------------------------------------ sección genérica
def section(ax, cut, look, s_range, show_far=True, labels=True, footing=True):
    """cut = ('y', y0) mira +y / ('x', x0) mira +x (look = +1) o en sentido contrario (look = -1)."""
    ax_, v = cut
    s0, s1 = s_range
    # terreno
    P_ = (lambda s_: (s_, v)) if ax_ == "y" else (lambda s_: (v, s_))
    from shapely.geometry import Point as _Pt
    def gz(s_):   # Rev. K: terreno / piso con la pendiente de la calle
        x_, y_ = P_(s_); z_ = m.ground_z(x_, y_)
        return z_ - 0.10 if m.FLOOR.contains(_Pt(x_, y_)) else z_
    lot_iv = intervals(m.LOTP, cut, 0)
    for a, b in lot_iv:
        A_, B_ = max(a, s0) - 0.6, min(b, s1) + 0.6; n_ = max(2, int((B_ - A_) / 0.05))
        ent.earth_profile(ax, [(A_ + (B_ - A_) * i / n_, gz(A_ + (B_ - A_) * i / n_)) for i in range(n_ + 1)], d=1.8)
    # losas de entrepiso y de PB
    fl = intervals(m.FLOOR, cut, 0)
    for a, b in fl:
        n_ = max(2, int((b - a) / 0.02)); ss = [a + (b - a) * i / n_ for i in range(n_ + 1)]
        zt = [m.zfloor(*P_(s_)) for s_ in ss]                                     # piso PB (firme sobre terreno, con pendiente)
        ax.add_patch(MplPoly([(s_, z_) for s_, z_ in zip(ss, zt)] + [(s_, z_ - 0.10) for s_, z_ in zip(ss[::-1], zt[::-1])], closed=True, fc=CONC, ec="k", lw=0.3, zorder=5))
        for z in (3.0, 6.0): rect(ax, a, z - 0.25, b, z, fc=CONC, ec="k", lw=0.4, z=5)
    # muros por nivel (sin vanos), luego vanos
    for lv, z0 in LV:
        ext = intervals(m.EXTRING, cut, 0)
        intw = intervals(m.int_walls(lv, with_doors=False), cut, 0)
        for (a, b), is_ext in [(i, True) for i in ext] + [(i, False) for i in intw]:
            top = wall_top(lv, is_ext)
            if lv == "N2" and is_ext:
                ym = v if ax_ == "y" else (a + b) / 2
                rect(ax, a, z0, b, top, fc="white", ec="k", lw=0.5, z=4, hatch="////")
                zt = zr(ym)
                rect(ax, a, m.Z_PRETIL - 0.10, b, m.Z_PRETIL, fc=CONC, ec="k", lw=0.3, z=5)
                rect(ax, a - 0.03, m.Z_PRETIL, b + 0.03, m.Z_PRETIL + 0.02, fc="#bbb", ec="k", lw=0.3, z=6)
            else:
                zb_ = z0 if lv != "PB" else min(0.0, m.zfloor(*P_(a - 0.15)), m.zfloor(*P_(b + 0.15)), m.ground_z(*P_(a - 0.15)), m.ground_z(*P_(b + 0.15))) - 0.10   # Rev. L: el sobrecimiento baja hasta el terreno exterior
                rect(ax, a, zb_, b, top, fc="white", ec="k", lw=0.5, z=4, hatch="////")
        # vanos que corta el plano
        for o in m.openings(lv):
            if o["kind"] == "RJ" and lv != "PB": continue
            g = m.open_cut(o)
            for a, b in intervals(g, cut, 0):
                zs, zh = (m.zb_open(o) if lv == "PB" else (z0 + o["sill"], z0 + o["head"]))
                rect(ax, a - 0.005, zs, b + 0.005, zh, fc="white", ec="none", z=4.5)
                if o["kind"] == "V":
                    line(ax, [(a, zs), (b, zs)], lw=0.5, z=6); line(ax, [(a, zh), (b, zh)], lw=0.5, z=6)
                    mid = (a + b) / 2; line(ax, [(mid - 0.02, zs), (mid - 0.02, zh)], lw=0.35, z=6); line(ax, [(mid + 0.02, zs), (mid + 0.02, zh)], lw=0.35, z=6)
                elif o["kind"] in ("P",):
                    line(ax, [(a, zh), (b, zh)], lw=0.5, z=6)
                elif o["kind"] == "CORT":
                    ax.add_patch(Circle(((a + b) / 2, zh + 0.18), 0.17, fc="white", ec="k", lw=0.4, zorder=6))
                elif o["kind"] == "RJ":
                    for k in range(5): line(ax, [(a, zs + k * 0.1), (b, zs + k * 0.1 + 0.05)], lw=0.3, z=6)
    if ax_ == "x":                                                      # Rev. M: gradas de la puerta P-9 (frente al ochave), si el corte las toca
        from shapely.geometry import LineString as _LS
        for gp_, zt_ in m.gradas_c():
            iv_ = gp_.intersection(_LS([(v, -5.0), (v, 20.0)]))
            if not iv_.is_empty and iv_.length > 0.02:
                ax.add_patch(MplPoly([(iv_.bounds[1], m.GRADAS_Z[0] - 0.15), (iv_.bounds[1], zt_), (iv_.bounds[3], zt_), (iv_.bounds[3], m.GRADAS_Z[0] - 0.15)], closed=True, fc=CONC, ec="k", lw=0.4, zorder=5.2))
    # vigas cortadas (perpendiculares al plano) y columnas cortadas
    for (na, nb, pa, pb) in m.beam_lines():
        Lb = LineString([pa, pb])
        bw_, hb_ = m.beam_sec(na, nb)
        for z in (3.0, 6.0, 9.0):
            for a, b in intervals(Lb.buffer(bw_ / 2, cap_style=2), cut, 0):
                if b - a < 0.6: rect(ax, a, z - hb_, b, z, fc=CONC, ec="k", lw=0.4, z=5)
    for c in m.COLUMNS + m.ST_COLS:
        for a, b in intervals(m.col_poly(c), cut, 0):
            top = 9.00 if not c["id"].startswith("E") else 7.60
            rect(ax, a, -1.0, b, top, fc=CONC, ec="k", lw=0.4, z=5.5)
    # azotea: losa, mortero de pendiente + impermeabilización + piso, pérgolas
    for a, b in intervals(m.FLOOR, cut, 0):
        rect(ax, a, 8.75, b, 9.00, fc=CONC, ec="k", lw=0.4, z=6)
    for a, b in intervals(m.INT, cut, 0):
        rect(ax, a, 9.00, b, 9.05, fc="#d9c7a7", ec="k", lw=0.25, z=6)
    for (px0, py0, px1, py1) in m.PERGOLAS:
        for a, b in intervals(box(px0, py0, px1, py1), cut, 0):
            rect(ax, a, m.Z_PERG - 0.20, b, m.Z_PERG, fc="#d8c4a4", ec="#7a5230", lw=0.4, z=7)
            for s_ in (a, b): rect(ax, s_ - 0.06, 9.05, s_ + 0.06, m.Z_PERG - 0.20, fc="#d8c4a4", ec="#7a5230", lw=0.4, z=7)
    if ax_ == "y":
        fl_all = intervals(m.FLOOR, cut, 0)
        if fl_all: line(ax, [(fl_all[0][0], m.Z_PRETIL), (fl_all[-1][1], m.Z_PRETIL)], lw=0.4, c="#555", z=3)
        stair_section_y(ax, v)
    # cielos falsos
    for lv, z0 in LV:
        rp = m.room_polys(lv)
        for r in rp:
            zc = m.ceiling(lv, r["code"])
            for a, b in intervals(r["poly"], cut, 0):
                if zc is not None: line(ax, [(a, zc), (b, zc)], lw=0.5, c="#333", z=6, ls=(0, (6, 2)))
                if labels and b - a > 0.9:
                    nm = r["name"] if (b - a) > 2.2 else r["code"]
                    rot_ = 0 if (b - a) > 1.2 else 90
                    if lv == "PB" and nm == r["code"]:                    # Rev. L: en planta baja va el nombre (girado si no cabe)
                        nm = r["name"]
                        if len(nm) * 0.09 > (b - a) - 0.15: rot_ = 90
                    txt(ax, (a + b) / 2, z0 + 1.25, nm, fs=4.4 if (b - a) > 1.5 else 3.8, color="#222", rot=rot_)
    # zapatas (cortadas o vistas en línea de trazos)
    if footing:
        for f in m.footings():
            iv = intervals(f["poly"], cut, 0)
            zd_ = m.zdesp(f["poly"])
            for a, b in iv: rect(ax, a, zd_, b, zd_ + 0.40, fc=CONC, ec="k", lw=0.4, z=5)
            if not iv:                                   # Rev. J: zapatas detrás del plano de corte, en línea oculta
                bx0, by0, bx1, by1 = f["poly"].bounds
                lo, hi = (by0, by1) if ax_ == "y" else (bx0, bx1)
                d_ = (lo - v) if look > 0 else (v - hi)
                if 0 < d_ < 4.5:
                    a, b = (bx0, bx1) if ax_ == "y" else (by0, by1)
                    rect(ax, a, zd_, b, zd_ + 0.40, fc="none", ec="#555", lw=0.4, ls=(0, (3, 2)), z=2)
    entourage(ax, cut, s_range)
    ax._cut = cut

def entourage(ax, cut, s_range):
    """Rev. J: escala humana en la sección: personas en los ambientes amplios, autos en estacionamientos y árboles fuera del edificio."""
    s0, s1 = s_range
    k = 0
    for lv, z0 in LV:
        rooms = []
        for r in m.room_polys(lv):
            for a, b in intervals(r["poly"], cut, 0):
                if b - a >= 2.4: rooms.append((b - a, a, b, r))
        rooms.sort(key=lambda t: -t[0])
        for w_, a, b, r in rooms[:3]:
            k += 1
            P_ = (lambda s_: (s_, cut[1])) if cut[0] == "y" else (lambda s_: (cut[1], s_))
            zf = (lambda s_: m.zfloor(*P_(s_))) if lv == "PB" else (lambda s_: z0)   # Rev. K: piso de PB con pendiente
            if "Estacionamiento" in r.get("name", ""):
                if cut[0] == "y": ent.car_rear(ax, (a + b) / 2, zf((a + b) / 2))
                else: ent.car_side(ax, (a + b) / 2, zf((a + b) / 2), L=min(4.3, w_ - 0.4), face=1)
                continue
            x_ = a + 0.75 if k % 2 else b - 0.75
            ent.person(ax, x_, zf(x_), kind=k % 3 if lv != "PB" else 1)
    fl = intervals(m.FLOOR, cut, 0)
    if cut[0] == "x" and m.ST["x0"] - 0.2 < cut[1] < m.ST["x1"] + 0.2: fl = []      # corte por la escalera: sin árboles
    if fl:                                   # árboles solo donde caben sin tocar el edificio cortado
        lo, hi = fl[0][0], fl[-1][1]
        if lo - s0 > 2.2: r_ = min(2.0, (lo - s0) / 2 - 0.1); ent.tree(ax, (s0 + lo) / 2, 0.0, h=3.2 * r_, r=r_, seed=5)
        if s1 - hi > 2.2: r_ = min(1.8, (s1 - hi) / 2 - 0.1); ent.tree(ax, (hi + s1) / 2, 0.0, h=3.2 * r_, r=r_, seed=9)

def Polygon_patch(pts, fc): return MPoly(pts, fc=fc, ec="k", lw=0.4, zorder=6)

def level_marks(ax, s, side="R", extra=()):
    for z, t in [(0.0, "NPT ±0.00"), (3.0, "NPT +3.00"), (6.0, "NPT +6.00"), (m.Z_PRETIL, "Pretil +10.30")] + list(extra):
        lvl_elev(ax, s, z, t, side=side, fs=4.6)

def vdims(ax, s, zs, fs=4.2):
    zs = sorted(zs)
    for a, b in zip(zs[:-1], zs[1:]): dim(ax, (s, a), (s, b), 0, fs=fs, ext=False)

# ------------------------------------------------------------------ escalera en sección (corte x por el tramo poniente)
def stair_section(ax, x_cut):
    S = m.ST; r = m.R_ESC; t = m.H_ESC
    west = S["x0"] < x_cut < S["xm0"]
    for base in (0.0, 3.0, 6.0):
        # tramo 1 (poniente): de y0 a y1 subiendo hacia el norte
        pts = [(S["y0"], base)]
        for i in range(9):
            y = S["y0"] + i * t; pts += [(y, base + (i + 1) * r), (y + t if i < 8 else S["y1"], base + (i + 1) * r)]
        zL = base + 9 * r
        if west:
            poly = pts + [(S["y1"], zL - 0.30), (S["y0"], base - 0.15)]
            ax.add_patch(MPoly(poly, fc=CONC, ec="k", lw=0.4, zorder=6))
        # descanso
        rect(ax, S["y1"], zL - 0.15, S["y2"], zL, fc=CONC, ec="k", lw=0.4, z=6)
        rect(ax, S["y2"] - 0.25, zL - 0.40, S["y2"], zL - 0.15, fc=CONC, ec="k", lw=0.4, z=6)      # viga de descanso
        # baranda del descanso
        line(ax, [(S["y2"] - 0.05, zL), (S["y2"] - 0.05, zL + 1.0)], lw=0.6, z=7); line(ax, [(S["y1"], zL + 1.0), (S["y2"] - 0.05, zL + 1.0)], lw=0.6, z=7)
        # muro central visto
        rect(ax, S["y0"], base, S["y1"], base + 3.0, fc="none", ec="#555", lw=0.35, z=3)
        # pasamanos
        line(ax, [(S["y0"], base + 0.90), (S["y1"], zL + 0.90)], lw=0.5, c="#333", z=7)



def stair_section_y(ax, y_cut):
    """Escalera cortada transversalmente (corte y = cte, mirando al norte)."""
    S = m.ST; r = m.R_ESC; t = m.H_ESC
    if not (S["y0"] < y_cut < S["y2"]): return
    for base in (0.0, 3.0, 6.0):
        if y_cut < S["y1"]:
            i = int((y_cut - S["y0"]) / t); z1 = base + (i + 1) * r
            rect(ax, S["x0"], z1 - 0.32, S["xm0"], z1, fc=CONC, ec="k", lw=0.4, z=6)            # tramo poniente
            j = int((S["y1"] - y_cut) / t); z2 = base + 9 * r + (j + 1) * r
            rect(ax, S["xm1"], z2 - 0.32, S["x1"], z2, fc=CONC, ec="k", lw=0.4, z=6)            # tramo oriente
        else:
            zl = base + 9 * r; rect(ax, S["x0"], zl - 0.15, S["x1"], zl, fc=CONC, ec="k", lw=0.4, z=6)
    if y_cut < S["y1"]: rect(ax, S["xm0"], 0.0, S["xm1"], 9.00, fc=POCHE, ec="k", lw=0.4, z=6)
    for x in (S["x0"], S["x1"]):
        for base in (0.0, 3.0, 6.0):
            line(ax, [(x, base + 1.0 if base < 6 else 7.0), (x, base + 2.6 if base < 6 else 7.0)], lw=0.0, z=1)
    for c in m.ST_COLS: rect(ax, c["x"] - 0.15, 0.0, c["x"] + 0.15, 7.60, fc="none", ec="#555", lw=0.35, z=3)

# ------------------------------------------------------------------ elevaciones exteriores
def wall_face(ax, s0, s1, z0, z1, fc="white", lw=0.6):
    rect(ax, s0, z0, s1, z1, fc=fc, ec="k", lw=lw, z=3)

def shade(ax, s0, z0, s1, z1, a=0.13, z=6.5):
    """Rev. M: sombra proyectada (luz desde arriba a la izquierda), translúcida para no tapar el dibujo."""
    from matplotlib.patches import Rectangle as _R
    ax.add_patch(_R((min(s0, s1), z0), abs(s1 - s0), z1 - z0, fc="#0f1418", ec="none", alpha=a, zorder=z))

def win_elev(ax, s0, s1, zs, zh, kind="V", frost=False, rail=False, z=6):
    if s1 < s0: s0, s1 = s1, s0
    rect(ax, s0, zs, s1, zh, fc="#d3e2ec" if not frost else "#eaeff2", ec="k", lw=0.6, z=z)
    n = max(2, round((s1 - s0) / 0.9)); w = (s1 - s0) / n
    if not frost and w > 0.35:                                # Rev. M: reflejo diagonal en cada hoja
        for k in range(n):
            a_ = s0 + k * w
            ax.add_patch(MplPoly([(a_ + 0.12 * w, zs), (a_ + 0.40 * w, zs), (a_ + 0.86 * w, zh), (a_ + 0.58 * w, zh)], closed=True, fc="white", ec="none", alpha=0.42, zorder=z + 0.02))
    shade(ax, s0, zh - 0.09, s1, zh, a=0.24, z=z + 0.04); shade(ax, s0, zs, s0 + 0.05, zh - 0.09, a=0.16, z=z + 0.04)   # sombra del rehundido
    for k in range(1, n): line(ax, [(s0 + k * w, zs), (s0 + k * w, zh)], lw=0.4, z=z + 0.05)
    rect(ax, s0, zs, s1, zh, fc="none", ec="k", lw=0.6, z=z + 0.06)
    rect(ax, s0 - 0.04, zs - 0.05, s1 + 0.04, zs, fc="#cfcfcf", ec="k", lw=0.3, z=z)
    shade(ax, s0 - 0.04, zs - 0.11, s1 + 0.04, zs - 0.05, a=0.14, z=z - 0.1)                  # sombra del alféizar
    if rail: line(ax, [(s0, zs + 0.40), (s1, zs + 0.40)], lw=0.4, c="#555", z=z + 0.1)

def door_elev(ax, s0, s1, z0, zh, dbl=False, z=6, fc="#e9e2d6"):
    if s1 < s0: s0, s1 = s1, s0
    rect(ax, s0, z0, s1, zh, fc=fc, ec="k", lw=0.6, z=z)
    if fc == "#e9e2d6" and s1 - s0 > 0.5:                     # Rev. M: tablero rehundido y manija
        rect(ax, s0 + 0.10, z0 + 0.12, s1 - 0.10, zh - 0.12, fc="none", ec="#8d8375", lw=0.25, z=z + 0.02)
        line(ax, [(s1 - 0.16, z0 + 0.98), (s1 - 0.16, z0 + 1.12)], lw=0.9, c="#444", z=z + 0.05)
    shade(ax, s0, zh - 0.10, s1, zh, a=0.22, z=z + 0.04)
    if dbl:
        line(ax, [((s0 + s1) / 2, z0), ((s0 + s1) / 2, zh)], lw=0.4, z=z + 0.05)
        for xx in ((s0 + s1) / 2 - 0.07, (s0 + s1) / 2 + 0.07): line(ax, [(xx, z0 + 0.95), (xx, z0 + 1.30)], lw=0.8, c="#333", z=z + 0.05)

def cort_elev(ax, s0, s1, z0, zh, z=6):
    rect(ax, s0, z0, s1, zh, fc="#d2d2d0", ec="k", lw=0.6, z=z)
    k = z0 + 0.10
    while k < zh: line(ax, [(s0, k), (s1, k)], lw=0.15, c="#6c6c6c", z=z); k += 0.10
    shade(ax, s0, zh - 0.22, s1, zh, a=0.26, z=z + 0.04); shade(ax, s0, z0, s0 + 0.07, zh - 0.22, a=0.14, z=z + 0.04)
    rect(ax, s0, z0, s1, z0 + 0.08, fc="#8c8c8c", ec="k", lw=0.25, z=z + 0.05)

def brick(ax, s0, s1, z0, z1, z=5):
    rect(ax, s0, z0, s1, z1, fc="#c98b6f", ec="k", lw=0.4, z=z)
    k = z0; row = 0
    while k < z1:
        line(ax, [(s0, k), (s1, k)], lw=0.12, c="#7b4a35", z=z); k += 0.075 * 1.0; row += 1

CM_Z = (0.15, 1.35)          # centro de medición, alturas sobre NPT ±0.00 (0.60 a 1.80 m sobre el terreno del retiro oriente)
def reja(ax, s0, s1, z0, z1, z=6.6):
    """Reja de protección de las ventanas de planta baja (barrotes verticales @ 0.12 y dos pletinas)."""
    if s1 < s0: s0, s1 = s1, s0
    n = max(2, int(round((s1 - s0) / 0.12)))
    for k in range(n + 1): line(ax, [(s0 + (s1 - s0) * k / n, z0), (s0 + (s1 - s0) * k / n, z1)], lw=0.25, c="#333", z=z)
    for zz in (z0 + 0.12, z1 - 0.12): line(ax, [(s0, zz), (s1, zz)], lw=0.45, c="#333", z=z)

def facade_south(ax):
    zt = m.Z_PRETIL
    x0 = m.xw(1.0)
    xa, xb, xc = m.OCH_A[0], m.OCH_B[0], m.NE[0]
    zbf = -0.80                                                           # Rev. K: base visible con la pendiente de la calle
    wall_face(ax, x0, xa, zbf, zt)
    wall_face(ax, xa, xb, zbf, zt, fc="#f4f4f4")                       # ochave (en escorzo)
    wall_face(ax, xb, xc, zbf, zt, fc="#e9e9e9")                       # fachada oriente (Rev. E, muy en escorzo)
    # zócalo gris (sigue el piso de cada local) y bandas de entrepiso
    xs_ = [x0 + (xc - x0) * i / 400 for i in range(401)]
    ax.add_patch(MplPoly([(x_, m.zin(x_) - 0.30) for x_ in xs_] + [(x_, m.zin(x_)) for x_ in xs_[::-1]], closed=True, fc="#777", ec="k", lw=0.3, zorder=4))
    for z in (2.75, 5.75): rect(ax, x0, z, xc, z + 0.25, fc="#e6e6e6", ec="k", lw=0.35, z=4); shade(ax, x0, z - 0.09, xc, z, a=0.12, z=4.1)
    rect(ax, x0, zt - 0.12, xc, zt, fc="#d0d0d0", ec="k", lw=0.4, z=4); shade(ax, x0, zt - 0.20, xc, zt - 0.12, a=0.12, z=4.1)
    for x in (3.95, 7.95, 18.05, 21.70): shade(ax, x + 0.20, -0.80, x + 0.34, zt - 0.12, a=0.12, z=6.9)          # Rev. M: sombra de pilastras y núcleo
    for a, b in ((11.25, 11.85), (14.15, 14.75)): shade(ax, b, -0.80, b + 0.20, zt - 0.12, a=0.14, z=6.9)
    # vanos
    for lv, z0 in LV:
        for o in m.openings(lv):
            h = o["host"][0]
            if h not in ("S", "OCH", "E"): continue
            if h == "S": s0, s1 = o["a"], o["b"]
            elif h == "E": s0, s1 = m.xe(o["a"]), m.xe(o["b"])
            else: s0, s1 = m.edge_point("OCH", o["a"])[0], m.edge_point("OCH", o["b"])[0]
            if o["kind"] == "V":
                win_elev(ax, s0, s1, z0 + o["sill"], z0 + o["head"], rail=o["tag"] in ("V-2", "V-5"))
                if lv == "PB": reja(ax, s0, s1, z0 + o["sill"], z0 + o["head"])
            elif o["kind"] == "P":
                zb_, zh_ = m.zb_open(o) if lv == "PB" else (z0, z0 + o["head"])
                door_elev(ax, s0, s1, zb_, zh_, dbl=o.get("dbl", False), fc="#dfe7ec" if o["tag"] == "P-1" else "#e9e2d6")          # Rev. L: P-1 es de aluminio y vidrio
            elif o["kind"] == "CORT": cort_elev(ax, s0, s1, *m.zb_open(o))
    # pilastras con bajante
    for x in (3.95, 7.95, 18.05, 21.70): rect(ax, x - 0.20, -0.80, x + 0.20, zt + 0.05, fc="#ededed", ec="k", lw=0.5, z=7)
    for a, b in ((11.25, 11.85), (14.15, 14.75)): brick(ax, a, b, -0.80, zt + 0.10, z=7)
    # franja de acceso entre la acera y el piso de cada local (vista de frente)
    xs_ = [m.XW_SW - 0.2 + (26.11 - m.XW_SW + 0.2) * i / 400 for i in range(401)]
    ax.add_patch(MplPoly([(x_, m.acera(x_)) for x_ in xs_] + [(x_, max(m.zin(x_), m.acera(x_))) for x_ in xs_[::-1]], closed=True, fc="#e4e1da", ec="#555", lw=0.3, zorder=7.5))
    # rebalses
    for x, y in __import__("mep").GARG: rect(ax, x - 0.03, 9.10, x + 0.03, 9.16, fc="#333", ec="k", lw=0.3, z=8)
    # Rev. L: gradas de la puerta P-9 (vistas de frente)
    for k, (gp_, zt_) in enumerate(m.gradas_c()): rect(ax, gp_.bounds[0], m.GRADAS_Z[k], gp_.bounds[2], zt_, fc="#d6d2c8", ec="k", lw=0.35, z=8)

def facade_east(ax, far=True):
    zt = m.Z_PRETIL; yb_ = m.NE[1]; yo = m.OCH_B[1]
    if far:
        # ala A (cara x 8.10) y escalera, vistas detrás
        ya, yb2 = yb_, m.yb(8.10)
        rect(ax, yb_, 0.0, yb2, zt, fc="#f7f7f7", ec="#777", lw=0.4, z=1)
        rect(ax, 9.94, 0.0, 10.24, 7.60, fc="#e9e9e9", ec="#777", lw=0.4, z=2)
        for base in (0.0, 3.0, 6.0):
            line(ax, [(m.ST["y1"], base + 1.588), (m.ST["y2"], base + 1.588)], lw=0.5, c="#777", z=2)
            line(ax, [(m.ST["y2"], base + 1.588), (m.ST["y2"], base + 2.588)], lw=0.4, c="#777", z=2)
    zav = lambda y_: m.terrain(m.xac(y_), y_)                            # Rev. K: acera de la Av. Santiago (sube 3 % al norte)
    ze = zav(0.0)
    if far:   # terreno del lote detrás de la esquina NE (jardín ≈ ±0.00) bajando hacia la avenida
        y2_ = m.yb(8.10) + 0.3
        ax.add_patch(MplPoly([(yb_, zav(yb_)), (y2_, zav(y2_)), (y2_, -0.05), (yb_ + 0.6, -0.05)], closed=True, fc="#d9d6cc", ec="#777", lw=0.3, zorder=1.5))
    wall_face(ax, 1.0, yo, ze - 0.10, zt, fc="#f4f4f4"); wall_face(ax, yo, yb_, ze - 0.10, zt)
    ys_ = [1.0 + (yb_ - 1.0) * i / 40 for i in range(41)]
    ax.add_patch(MplPoly([(y_, zav(y_) - 0.10) for y_ in ys_] + [(y_, zav(y_) + 0.30) for y_ in ys_[::-1]], closed=True, fc="#777", ec="k", lw=0.3, zorder=4))
    for z in (2.75, 5.75): rect(ax, 1.0, z, yb_, z + 0.25, fc="#e6e6e6", ec="k", lw=0.35, z=4); shade(ax, 1.0, z - 0.09, yb_, z, a=0.12, z=4.1)
    rect(ax, 1.0, zt - 0.12, yb_, zt, fc="#d0d0d0", ec="k", lw=0.4, z=4); shade(ax, 1.0, zt - 0.20, yb_, zt - 0.12, a=0.12, z=4.1)
    for lv, z0 in LV:
        for o in m.openings(lv):
            h = o["host"][0]
            if h == "E":
                if o["kind"] == "V":
                    win_elev(ax, o["a"], o["b"], z0 + o["sill"], z0 + o["head"])
                    if lv == "PB" and o["tag"] != "V-9": reja(ax, o["a"], o["b"], z0 + o["sill"], z0 + o["head"])
                elif o["kind"] == "RJ": rect(ax, o["a"], z0 + o["sill"], o["b"], z0 + o["head"], fc="#bbb", ec="k", lw=0.4, z=6, hatch="----")
            elif h == "OCH":
                s0, s1 = m.edge_point("OCH", o["a"])[1], m.edge_point("OCH", o["b"])[1]
                if o["kind"] == "V":
                    win_elev(ax, s0, s1, z0 + o["sill"], z0 + o["head"])
                    if lv == "PB": reja(ax, s0, s1, z0 + o["sill"], z0 + o["head"])
                elif o["kind"] == "P": door_elev(ax, s0, s1, *(m.zb_open(o) if lv == "PB" else (z0, z0 + o["head"])))          # Rev. M: P-9 en el ochave
    # Rev. M: centro de medición (5 + 1) en la fachada oriente, bajo la V-9
    c0_, c1_ = m.CM_E
    rect(ax, c0_, CM_Z[0], c1_, CM_Z[1], fc="#9a9a9a", ec="k", lw=0.4, z=6.2)
    for k in range(1, 3): line(ax, [(c0_ + k * (c1_ - c0_) / 3, CM_Z[0]), (c0_ + k * (c1_ - c0_) / 3, CM_Z[1])], lw=0.3, z=6.3)
    line(ax, [(c0_, (CM_Z[0] + CM_Z[1]) / 2), (c1_, (CM_Z[0] + CM_Z[1]) / 2)], lw=0.3, z=6.3)

def facade_west(ax):
    zt = m.Z_PRETIL; y1 = m.yb(2.92)
    zw = m.acera(0.0)                                                     # Rev. K: terreno vecino al poniente (sube al norte con la avenida)
    wall_face(ax, 1.0, y1, -0.05, zt)
    rect(ax, 1.0, -0.05, y1, 0.0, fc="#777", ec="k", lw=0.3, z=4)
    for z in (2.75, 5.75): rect(ax, 1.0, z, y1, z + 0.25, fc="#e6e6e6", ec="k", lw=0.35, z=4)
    rect(ax, 1.0, zt - 0.12, y1, zt, fc="#d0d0d0", ec="k", lw=0.4, z=4)
    # tapia poniente (en el lindero) delante, h 2.50 sobre el terreno vecino
    zl = lambda y_: m.terrain(m.xl(y_), y_)
    _y0, _y1 = m.XW_K, m.LOT_NW[1]                                       # Rev. M: tapia solo al norte del quiebre de la fachada
    line(ax, [(_y0, zl(_y0) + 2.50), (_y1, zl(_y1) + 2.50)], lw=0.4, c="#555", z=6)
    for y_ in (_y0, _y1): line(ax, [(y_, zl(y_)), (y_, zl(y_) + 2.50)], lw=0.4, c="#555", z=6)

def facade_north(ax):
    """Fachada norte (mirando al sur): alas A y B en primer plano, patio con escalera al centro."""
    zt = m.Z_PRETIL
    # fondo: cara sur del patio (y 6.75) con V-11 y vano a escalera
    rect(ax, 8.10, 0.0, 17.90, zt, fc="#f4f4f4", ec="k", lw=0.4, z=1)
    for lv, z0 in LV:
        for o in m.openings(lv):
            if o["host"][0] != "PS": continue
            if o["kind"] == "V": win_elev(ax, o["a"], o["b"], z0 + o["sill"], z0 + o["head"], frost=True, z=2)
            elif o["kind"] == "VANO": rect(ax, o["a"], z0, o["b"], z0 + 2.75, fc="#d9d9d9", ec="k", lw=0.3, z=2)
            elif o["kind"] == "P": door_elev(ax, o["a"], o["b"], z0, z0 + o["head"], z=2)
    # escalera (vista desde el norte)
    S = m.ST
    for xc in m.CEL["xs"]: rect(ax, xc - 0.075, m.CEL["z0"], xc + 0.075, m.CEL["z1"], fc="#9a9a9a", ec="k", lw=0.3, z=3.5)   # Rev. K: celosías (de canto)
    for base in (0.0, 3.0, 6.0):
        zl = base + 1.588
        rect(ax, S["x0"], zl - 0.15, S["x1"], zl, fc="#bdbdbd", ec="k", lw=0.4, z=3)
        line(ax, [(S["x0"], zl + 1.0), (S["x1"], zl + 1.0)], lw=0.6, z=3)
        for k in range(12): line(ax, [(S["x0"] + k * 0.24, zl), (S["x0"] + k * 0.24, zl + 1.0)], lw=0.15, z=3)
        for k in range(9): rect(ax, S["x0"], base + k * m.R_ESC, S["xm0"], base + (k + 1) * m.R_ESC, fc="#e2e2e2", ec="#555", lw=0.2, z=2.5)
    rect(ax, S["xm0"], 0.0, S["xm1"], 9.0, fc="#9a9a9a", ec="k", lw=0.3, z=2.6)
    for c in m.ST_COLS: rect(ax, c["x"] - 0.15, 0.0, c["x"] + 0.15, 7.60, fc="#cfcfcf", ec="k", lw=0.4, z=4)
    # alas A y B (primer plano)
    for a, b in ((2.92, 8.10), (17.90, m.NE[0])):
        wall_face(ax, a, b, -0.05, zt, fc="white", lw=0.7)
        rect(ax, a, -0.05, b, 0.0, fc="#777", ec="k", lw=0.3, z=4)
        for z in (2.75, 5.75): rect(ax, a, z, b, z + 0.25, fc="#e6e6e6", ec="k", lw=0.35, z=4)
        rect(ax, a, zt - 0.12, b, zt, fc="#d0d0d0", ec="k", lw=0.4, z=4)
    # tapia norte (lindero) en primer plano, h 2.50, en línea de trazos
    rect(ax, m.PATIO_X0, 0.0, m.PATIO_X1, 2.50, fc="none", ec="#555", lw=0.4, ls=(0, (5, 2)), z=6)          # Rev. M: tapia solo frente al patio

def patio_south_elev(ax):
    """Elevación interior del patio: cara sur (y 6.75) vista desde el norte."""
    zt = m.Z_PRETIL
    rect(ax, 8.10, -0.05, 17.90, zt, fc="white", ec="k", lw=0.6, z=1)
    for z in (2.75, 5.75): rect(ax, 8.10, z, 17.90, z + 0.25, fc="#e6e6e6", ec="k", lw=0.35, z=2)
    rect(ax, 8.10, zt - 0.12, 17.90, zt, fc="#d0d0d0", ec="k", lw=0.4, z=2)
    for lv, z0 in LV:
        for o in m.openings(lv):
            if o["host"][0] != "PS": continue
            if o["kind"] == "V": win_elev(ax, o["a"], o["b"], z0 + o["sill"], z0 + o["head"], frost=True, z=3)
            elif o["kind"] == "VANO": rect(ax, o["a"], z0, o["b"], z0 + 2.75, fc="#d9d9d9", ec="k", lw=0.3, z=3)
