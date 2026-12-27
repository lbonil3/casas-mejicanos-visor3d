# -*- coding: utf-8 -*-
"""Opción D — secciones y fachadas generadas del modelo (md.py)."""
import math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import dr, dd, md, fig2d
from dr import shp, line, rect, txt, dim
from md import YT, Yn, B, NPT, LOSA, VIGA, PRETIL

WALL = dd.WALL; CONC = "#c9c9c7"; GLASS = "#cfe3f0"
PISOS = [("PB", "PB", 0.0, 3.40), ("N2", "T", 3.40, 6.46), ("N3", "T", 6.46, 9.52)]
STAIR_HOLE = B(md.ST[0] + md.LAND, md.ST[1], md.ST[2], md.ST[3])
_FLOOR = md.LOT.difference(md.VOID).difference(STAIR_HOLE)          # el descanso oriente queda a medio nivel: a nivel de piso no hay losa
PLATE = {3.40: _FLOOR, 6.46: _FLOOR, 9.52: _FLOOR}

def zfloor(x, ys):
    """Nivel de piso terminado de planta baja en un punto (dentro del lote)."""
    if ys >= 5.6:
        if x <= 14.3: return md.z_parq(x, ys)
        return 0.0 if x <= md.X_LOC - 0.1 else md.NPT_LOCAL
    if x < md.CT[0] - 0.1: return round(md.z_parq(x, 6.2), 2)
    if x <= 12.0: return md.NPT_JARDIN
    return 0.0 if x <= md.CT[2] + 0.1 else md.NPT_LOCAL

def _iv(geom, axis):
    out = []
    gs = [geom] if geom.geom_type == "LineString" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "LineString"]
    for g in gs:
        if g.is_empty: continue
        v = [(p[0] if axis == "ys" else YT - p[1]) for p in g.coords]; out.append((min(v), max(v)))
    return sorted(out)

class Corte:
    """Corte vertical. axis='x': plano x = val, abscisa u = ys (de la colindancia norte hacia la calle). axis='ys': plano ys = val, abscisa u = x."""
    def __init__(self, axis, val, lo, hi):
        self.axis, self.val, self.lo, self.hi = axis, val, lo, hi
        self.ln = LineString([(val, Yn(lo)), (val, Yn(hi))]) if axis == "x" else LineString([(lo, Yn(val)), (hi, Yn(val))])
    def pt(self, u): return (self.val, u) if self.axis == "x" else (u, self.val)          # (x, ys)
    def iv(self, g): return _iv(self.ln.intersection(g), self.axis)
    def openings(self, key):
        o = []
        for d in md.DOORS:
            if d["lv"] == key:
                for a, b in self.iv(d["gap"].buffer(0.012, join_style=2)): o.append((a, b, 0.0, 2.10, "p"))
        for w in md.WINDOWS:
            if w["lv"] == key:
                for a, b in self.iv(w["gap"]): o.append((a, b, w["sill"], w["head"], "v"))
        for l2, g, k in md.OPENINGS:
            if l2 == key:
                for a, b in self.iv(g.buffer(0.012, join_style=2)): o.append((a, b, 0.0, 2.10, "p"))
        return o

def draw_corte(ax, C, rooms_lab=True, beams=True, people=(), fs=4.0, ground=True):
    u0, u1 = C.lo, C.hi
    # --- terreno y piso de planta baja
    n = 200; us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    inside = lambda u: md.LOT.contains(Point(C.pt(u)[0], Yn(C.pt(u)[1])))
    lot_iv = C.iv(md.LOT); la, lb = lot_iv[0][0], lot_iv[-1][1]
    def zg(u):
        x, ys = C.pt(u)
        if la <= u <= lb: return zfloor(x, ys)
        if u < la: return zfloor(*C.pt(la + 0.3))                                # colindancia: se dibuja al nivel del piso contiguo
        pe = md.pt_at_x(x) if C.axis == "x" else md.pt_at_ys(ys)
        return md.z_acera(md.s_front(pe))                                        # acera
    zs = [zg(u) for u in us]
    if ground:
        ax.fill_between(us, [z - 0.55 for z in zs], zs, facecolor="#f1eadc", edgecolor="none", hatch="////", zorder=1)
        ax.plot(us, zs, color="k", lw=0.7, zorder=4)
    # --- losas
    for z in (3.40, 6.46, 9.52):
        for a, b in C.iv(PLATE[z]): rect(ax, a, z - LOSA, b, z, fc=CONC, ec="k", lw=0.45, z=5)
    # --- pretiles de azotea y del patio
    for a, b in C.iv(PLATE[9.52]):
        for e, s in ((a, 1), (b, -1)):
            x, ys = C.pt(e - s * 0.12)
            if STAIR_HOLE.contains(Point(x, Yn(ys))):                     # llegada de la escalera: baranda, no pretil
                line(ax, [(e, 9.52), (e, 9.52 + 1.05)], c="k", lw=0.6, z=6.5); continue
            rect(ax, min(e, e + s * 0.15), 9.52, max(e, e + s * 0.15), 9.52 + PRETIL, fc=WALL, ec="k", lw=0.35, z=5)
    # --- muros por piso
    for (nm, key, z0, z1) in PISOS:
        ops = C.openings(key)
        walls = C.iv(dd.solid_walls(key))
        for a, b in walls:
            x, ys = C.pt((a + b) / 2)
            zb = min(zg(a - 0.03), zg(b + 0.03)) if key == "PB" else z0
            if key == "PB" and not inside((a + b) / 2): continue
            cuts = sorted([(max(a, oa), min(b, ob), s, h, k) for (oa, ob, s, h, k) in ops if min(b, ob) - max(a, oa) > 0.02])
            cur = a
            for (oa, ob, s, h, k) in cuts:
                if oa > cur + 1e-6: rect(ax, cur, zb, oa, z1 - LOSA, fc=WALL, ec="k", lw=0.3, z=6)
                if s > 0.02: rect(ax, oa, zb, ob, z0 + s if key != "PB" else zb + s, fc=WALL, ec="k", lw=0.3, z=6)
                top = (z0 if key != "PB" else zb) + h
                rect(ax, oa, top, ob, z1 - LOSA, fc=WALL, ec="k", lw=0.3, z=6)
                if k == "v": line(ax, [((oa + ob) / 2, (z0 if key != "PB" else zb) + s), ((oa + ob) / 2, top)], c="#3f7fb0", lw=0.8, z=7)
                cur = ob
            if b > cur + 1e-6: rect(ax, cur, zb, b, z1 - LOSA, fc=WALL, ec="k", lw=0.3, z=6)
        # cielo falso (línea a 2.50 m) en ambientes interiores de los niveles altos
        if key != "PB":
            ed = sorted([v for iv in walls for v in iv])
            for a, b in zip(ed[1:-1:2], ed[2::2]):
                x, ys = C.pt((a + b) / 2); p = Point(x, Yn(ys))
                if any(r["g"].contains(p) and r["cls"] in ("liv", "bed", "wet", "circ") for r in md.rooms[key]):
                    line(ax, [(a, z0 + md.CIELO), (b, z0 + md.CIELO)], c="#777", lw=0.3, z=4.6, ls=(0, (5, 2)))
        # barandas en los bordes de losa que dan al patio
        if key != "PB":
            for a, b in C.iv(PLATE[z0]):
                if b - a < 0.6: continue                                   # franja del muro de colindancia: no lleva baranda
                for e, sg in ((a, -1), (b, 1)):
                    x, ys = C.pt(e + sg * 0.12)
                    if md.VOID.contains(Point(x, Yn(ys))):
                        line(ax, [(e - sg * 0.04, z0), (e - sg * 0.04, z0 + 1.05)], c="k", lw=0.6, z=6.5); line(ax, [(e - sg * 0.10, z0 + 1.05), (e + sg * 0.02, z0 + 1.05)], c="k", lw=0.6, z=6.5)
        if rooms_lab:
            edges = sorted(set([u0] + [v for iv in walls for v in iv] + ([v for iv in C.iv(PLATE[z0]) for v in iv] if key != "PB" else []) + [u1]))
            last = None
            for a, b in zip(edges[:-1], edges[1:]):
                if b - a < 1.1: continue
                x, ys = C.pt((a + b) / 2); p = Point(x, Yn(ys))
                for r in md.rooms[key]:
                    if r["g"].contains(p):
                        zb = zg((a + b) / 2) if key == "PB" else z0
                        nm = "PATIO" if r["cls"] == "void" else r["short"].upper()
                        if nm == last: break
                        last = nm
                        if r["cls"] == "void": txt(ax, (a + b) / 2, z0 + 1.45, "PATIO", fs=fs, color="#666", style="italic")
                        else: txt(ax, (a + b) / 2, zb + 1.45, nm, fs=fs, bold=True, bg="white")
                        break
    # --- vigas (peralte bajo losa) en los ejes que cruza el corte
    if beams:
        for z in (3.40, 6.46, 9.52):
            if C.axis == "x":
                ys_ax = [ys for t, ys in md.EJES_Y if t != "D"] + [md.ys_edge(C.val) - 0.30]
                for ys in ys_ax:
                    if any(a - 0.05 <= ys <= b + 0.05 for a, b in C.iv(PLATE[z])): rect(ax, ys - 0.15, z - VIGA, ys + 0.15, z - LOSA, fc=CONC, ec="k", lw=0.35, z=5.5)
            else:
                for t, x in md.EJES_X:
                    if any(a + 0.1 <= x <= b - 0.1 for a, b in C.iv(PLATE[z])): rect(ax, x - 0.15, z - VIGA, x + 0.15, z - LOSA, fc=CONC, ec="k", lw=0.35, z=5.5)
    for (u, kind) in people:
        fig2d.person2d(ax, u, zg(u), kind=kind, seed=int(u * 7))

def niveles(ax, x, side="R", extra=(), fs=4.6):
    for z, t in [(0.0, "NPT ±0.00 · acceso"), (3.40, "NPT +3.40 · nivel 2"), (6.46, "NPT +6.46 · nivel 3"), (9.52, "NPT +9.52 · azotea"), (10.72, "+10.72 · pretil")] + list(extra):
        dr.lvl_elev(ax, x, z, t, side=side, fs=fs)

def cotas_altura(ax, x, fs=4.3):
    for a, b in ((0.0, 3.40), (3.40, 6.46), (6.46, 9.52), (9.52, 10.72)): dim(ax, (x, a), (x, b), 0, fs=fs, ext=False)

def escalera_corte(ax, lane="S"):
    """Perfil de la escalera: tramo cortado (carril sur, llega de oriente a poniente) y tramo en vista (carril norte)."""
    def flight(xa, za, n, d, cut):
        """n contrahuellas desde (xa, za), avanzando en dirección d (+1 oriente, -1 poniente). Devuelve (x, z) del final."""
        pts = [(xa, za)]; x, z = xa, za
        for i in range(n):
            z += md.RISER; pts.append((x, z))
            if i < n - 1: x += d * md.TREAD; pts.append((x, z))
        if cut:
            g = 0.15 / math.cos(math.atan(md.RISER / md.TREAD))
            poly = pts + [(x, z - 0.17 - g), (xa, za - g)]
            ax.add_patch(dr.MPoly(poly, closed=True, fc=CONC, ec="k", lw=0.45, zorder=6))
        else: line(ax, pts, c="#555", lw=0.35, z=4.5)
        return x, z
    xe = md.X_LAND_E
    for (z0, key) in ((0.0, "PB"), (3.40, "T"), (6.46, "T")):
        s = md.STAIR[key]
        x1, zl = flight(s["x1a"], z0, s["r1"], +1, False)                      # tramo 1 (carril norte), en vista
        rect(ax, xe, zl - 0.15, md.ST[2], zl, fc=CONC, ec="k", lw=0.45, z=6)   # descanso oriente
        flight(xe, zl, s["r2"], -1, True)                                      # tramo 2 (carril sur), cortado
        line(ax, [(s["x1a"], z0 + 0.95), (xe, zl + 0.95)], c="#555", lw=0.3, z=4.5, ls=(0, (4, 2)))            # pasamanos
        line(ax, [(xe, zl + 0.95), (s["x2b"], z0 + (s["r1"] + s["r2"]) * md.RISER + 0.95)], c="k", lw=0.45, z=6.5)

# ------------------------------------------------------------------ fachada desarrollada a calle
def s_of_x(x): return md.s_front(md.pt_at_x(x))
def fachada(ax, s0=-1.5, s1=None, people=((3.0, 1), (15.6, 2), (24.0, 0)), cars=True, fs=4.0):
    s1 = s1 if s1 is not None else md.S_NE + 1.5
    n = 240; ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    zc = lambda s: md.z_acera(min(max(s, 0.0), md.S_NE))
    ax.fill_between(ss, [zc(s) - 0.5 for s in ss], [zc(s) for s in ss], facecolor="#f1eadc", edgecolor="none", hatch="////", zorder=1)
    ax.plot(ss, [zc(s) for s in ss], color="k", lw=0.8, zorder=8)
    S0, S1 = 0.0, md.S_NE
    # volumen
    rect(ax, S0, 3.15, S1, 10.72, fc="#f7f5f0", ec="none", z=2)
    for z in (3.40, 6.46, 9.52): rect(ax, S0, z - LOSA, S1, z, fc="#deddd9", ec="#555", lw=0.3, z=3)
    rect(ax, S0, 9.52, S1, 10.72, fc="#eceae4", ec="#555", lw=0.3, z=3)
    line(ax, [(S0, 10.72), (S1, 10.72)], c="k", lw=0.8, z=8); line(ax, [(S0, zc(S0)), (S0, 10.72)], c="k", lw=0.8, z=8); line(ax, [(S1, zc(S1)), (S1, 10.72)], c="k", lw=0.8, z=8)
    # quiebres del frente
    for s, t in ((md.S_E, "quiebre del lindero"), (md.S_D, "inicio del ochave"), (md.S_C, "fin del ochave · Av. Santiago")):
        line(ax, [(s, zc(s)), (s, 10.72)], c="#888", lw=0.3, z=3.5, ls=(0, (6, 2)))
        txt(ax, s, 11.0, t, fs=fs, color="#555", style="italic", bg="white")
    # planta baja: fondo en sombra, columnas del eje D y cerramientos
    sp = [S0 + (S1 - S0) * i / 120 for i in range(121)]
    ax.add_patch(dr.MPoly([(q, zc(q)) for q in sp] + [(S1, 3.15), (S0, 3.15)], closed=True, fc="#e3e3e1", ec="none", zorder=1.5))
    cols = sorted([(md.s_front(md.pt_at_x(c["x"])), c) for c in md.COLS if c["eje"] == "D"] + [(md.s_front(md.pt_at_ys(c["ys"])), c) for c in md.COLS if c["eje"] == "C" and c["n"] == "10"] + [(md.S_NE - 0.3, None)])
    for s, c in cols: rect(ax, s - 0.2, zc(s), s + 0.2, 3.15, fc="#cfcfcd", ec="k", lw=0.45, z=6)
    rect(ax, S0, zc(S0), S0 + 0.2, 3.15, fc=WALL, ec="k", lw=0.4, z=6)
    # estacionamiento: autos de frente
    if cars:
        for (nm, g, acc), col in zip(md.STALLS, ("#d9dde2", "#c9b9a6", "#e6e2d6", "#b9c7d6")):
            x0, _, x1, _ = g.bounds; xc = (x0 + (x1 - (1.0 if acc else 0))) / 2; s = s_of_x(xc)
            fig2d.car_rear2d(ax, s, zc(s) + 0.02, color=col)
    # acceso: portón
    sa, sb = s_of_x(md.X_LOB[0]), s_of_x(md.X_LOB[1]); zb = zc((sa + sb) / 2)
    rect(ax, sa, zb, sb, zb + 2.4, fc="white", ec="k", lw=0.5, z=6)
    k = sa + 0.1
    while k < sb: line(ax, [(k, zb + 0.05), (k, zb + 2.35)], c="#444", lw=0.3, z=6.5); k += 0.12
    rect(ax, sa, zb + 2.4, sb, 3.15, fc=WALL, ec="k", lw=0.35, z=6)
    txt(ax, (sa + sb) / 2, zb + 2.75, "ACCESO", fs=fs - 0.4, bold=True, color="white", z=9)
    # local: muros y vitrinas
    sl = s_of_x(md.X_LOC - 0.2); sT = md.s_front(md.TA)
    rect(ax, sl, zc(sl), sT, 3.15, fc="#f7f5f0", ec="k", lw=0.4, z=5)
    for w in md.WINDOWS:
        if w["lv"] != "PB" or w["host"] != "calle": continue
        a, b = sorted((md.s_front(w["a"]), md.s_front(w["b"]))); z0 = md.NPT_LOCAL
        if a > md.S_C - 0.2: rect(ax, a - 0.6, zc(a), md.S_NE, 3.15, fc="#f7f5f0", ec="k", lw=0.4, z=5)
        rect(ax, a, z0 + w["sill"], b, z0 + w["head"], fc=GLASS, ec="k", lw=0.5, z=7)
        m_ = max(1, round((b - a) / 1.2))
        for i in range(1, m_): line(ax, [(a + (b - a) * i / m_, z0 + w["sill"]), (a + (b - a) * i / m_, z0 + w["head"])], c="#555", lw=0.3, z=7.5)
    # terraza del ochave: abierta, con el frente de vidrio del local al fondo
    sC10 = md.s_front(md.pt_at_ys(3.62))
    rect(ax, sT + 0.2, md.NPT_LOCAL + 0.0, sC10 - 0.2, 2.45, fc="#e4eef5", ec="#777", lw=0.3, z=4)
    txt(ax, (sT + sC10) / 2, 2.75, "TERRAZA CUBIERTA\nfrente de vidrio del local al fondo", fs=fs, color="#444", z=9)
    rect(ax, sC10 + 0.2, zc(sC10), md.S_NE, 3.15, fc="#f7f5f0", ec="none", z=4.5)
    # niveles altos: ventanas
    for z0 in (3.40, 6.46):
        for w in md.WINDOWS:
            if w["lv"] != "T" or w["host"] != "calle": continue
            a, b = sorted((md.s_front(w["a"]), md.s_front(w["b"])))
            rect(ax, a, z0 + w["sill"], b, z0 + w["head"], fc=GLASS, ec="k", lw=0.5, z=7)
            m_ = max(2, round((b - a) / 0.95))
            for i in range(1, m_): line(ax, [(a + (b - a) * i / m_, z0 + w["sill"]), (a + (b - a) * i / m_, z0 + w["head"])], c="#555", lw=0.3, z=7.5)
            if w["kind"] == "b":                                          # baranda de la puerta-ventana
                rect(ax, a, z0 + 0.05, b, z0 + 1.05, fc="none", ec="k", lw=0.5, z=8)
                k = a + 0.11
                while k < b: line(ax, [(k, z0 + 0.08), (k, z0 + 1.02)], c="#333", lw=0.25, z=8); k += 0.11
            rect(ax, a - 0.08, z0 + w["head"], b + 0.08, z0 + w["head"] + 0.10, fc="#c9c5bb", ec="#555", lw=0.3, z=7.6)     # alero
        for s, c in cols[:-1]: line(ax, [(s - 0.2, z0), (s - 0.2, z0 + 2.81)], c="#bbb", lw=0.2, z=3.2); line(ax, [(s + 0.2, z0), (s + 0.2, z0 + 2.81)], c="#bbb", lw=0.2, z=3.2)
    # pérgola de azotea
    pa, pb = s_of_x(18.3), s_of_x(22.2)
    for s in (pa, (pa + pb) / 2, pb): rect(ax, s - 0.06, 10.72, s + 0.06, 12.02 - 0.15, fc="#a8946f", ec="#555", lw=0.3, z=3)
    rect(ax, pa - 0.3, 12.02 - 0.15, pb + 0.3, 12.02, fc="#a8946f", ec="#555", lw=0.3, z=3)
    for (s, kind) in people:
        if s0 < s < s1: fig2d.person2d(ax, s, zc(s), kind=kind, seed=int(s * 3), color=True)

# ------------------------------------------------------------------ elevación interior del patio (galería), vista al sur
def patio_sur(ax, fs=4.2):
    x0, x1 = md.CT[0], md.CT[2]; xg = md.GA[0]
    us = [x0, 12.0, 12.0, x1]; zs = [md.NPT_JARDIN, md.NPT_JARDIN, 0.0, 0.0]
    ax.fill_between([x0 - 0.2] + us + [x1 + 0.2, x1 + 0.2, x1 + 1.2], [z - 0.55 for z in [md.NPT_JARDIN] + zs + [0.0, md.NPT_LOCAL, md.NPT_LOCAL]],
                    [md.NPT_JARDIN] + zs + [0.0, md.NPT_LOCAL, md.NPT_LOCAL], facecolor="#f1eadc", edgecolor="none", hatch="////", zorder=1)
    ax.plot(us, zs, color="k", lw=0.7, zorder=6)
    rect(ax, x0, md.NPT_JARDIN, x1, 10.72, fc="#f7f5f0", ec="none", z=2)
    for xa, xb in ((x0 - 0.2, x0), (x1, x1 + 0.2)):                                  # muros laterales del patio, cortados
        rect(ax, xa, md.NPT_JARDIN if xa < x0 else md.NPT_LOCAL, xb, 10.72, fc=WALL, ec="k", lw=0.35, z=6)
    for z in (3.40, 6.46, 9.52):
        rect(ax, x1 + 0.2, z - LOSA, x1 + 1.2, z, fc=CONC, ec="k", lw=0.45, z=5)
    # planta baja: muro de servicios con sus puertas, y el paso del acceso
    band = B(x0, 3.85, x1, 4.12)
    for d in md.DOORS:
        if d["lv"] == "PB" and d["gap"].intersects(band) and d["ax"] == "h":
            a, b = d["gap"].bounds[0], d["gap"].bounds[2]; zb = zfloor((a + b) / 2, 3.0)
            rect(ax, a, zb, b, zb + 2.10, fc="#e9e4da", ec="k", lw=0.45, z=4); txt(ax, (a + b) / 2, zb + 1.1, d["tipo"], fs=fs - 0.6, color="#333")
    rect(ax, md.X_LOB[0], 0.0, md.X_LOB[1], 2.60, fc="#d8d8d5", ec="k", lw=0.45, z=4); txt(ax, sum(md.X_LOB) / 2, 1.3, "paso al\nacceso", fs=fs - 0.4, color="#333")
    line(ax, [(x0, 3.40 - VIGA), (x1, 3.40 - VIGA)], c="#888", lw=0.3, z=3)
    # niveles altos: losa de galería, baranda, puertas y ventanas altas
    for z0 in (3.40, 6.46):
        rect(ax, xg, z0 - LOSA, x1, z0, fc=CONC, ec="k", lw=0.45, z=7)
        rect(ax, x0, z0 - LOSA, xg, z0, fc="#deddd9", ec="#555", lw=0.3, z=3)
        for d in md.DOORS:
            if d["lv"] == "T" and d["gap"].intersects(band) and d["ax"] == "h":
                a, b = d["gap"].bounds[0], d["gap"].bounds[2]
                rect(ax, a, z0, b, z0 + 2.10, fc="#c9b89a", ec="k", lw=0.45, z=4); txt(ax, (a + b) / 2, z0 + 1.25, d["tipo"], fs=fs - 0.6, color="#222")
        for w in md.WINDOWS:
            if w["lv"] == "T" and w["host"] in ("galería", "patio") and w["gap"].intersects(band):
                a, b = w["gap"].bounds[0], w["gap"].bounds[2]
                rect(ax, a, z0 + w["sill"], b, z0 + w["head"], fc=GLASS, ec="k", lw=0.45, z=4)
                line(ax, [((a + b) / 2, z0 + w["sill"]), ((a + b) / 2, z0 + w["head"])], c="#555", lw=0.3, z=4.5)
                txt(ax, (a + b) / 2, z0 + w["sill"] - 0.2, w["tag"], fs=fs - 0.8, color="#333")
        rect(ax, xg, z0 + 0.05, x1, z0 + 1.05, fc="none", ec="k", lw=0.5, z=8)        # baranda de la galería
        k = xg + 0.12
        while k < x1: line(ax, [(k, z0 + 0.08), (k, z0 + 1.02)], c="#444", lw=0.22, z=8); k += 0.12
        line(ax, [(x0, z0 + 3.06 - VIGA), (x1, z0 + 3.06 - VIGA)], c="#888", lw=0.3, z=3)
    rect(ax, x0, 9.52, x1, 10.72, fc="#eceae4", ec="#555", lw=0.35, z=3); line(ax, [(x0 - 0.2, 10.72), (x1 + 0.2, 10.72)], c="k", lw=0.8, z=8)
    for c in md.COLS:
        if c["eje"] == "B" and x0 < c["x"] < x1: rect(ax, c["x"] - 0.2, zfloor(c["x"], 3.0), c["x"] + 0.2, 9.52, fc="#e6e4de", ec="#999", lw=0.25, z=2.5)
