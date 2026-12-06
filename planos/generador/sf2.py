# -*- coding: utf-8 -*-
"""F-02 a F-06: secuencia constructiva ampliada, cronograma con precedencias, flujo de caja y compras, plan de colados y apuntalamiento."""
import rutas
import math, datetime, textwrap
import numpy as np
import m, sf
from dr import *
from shapely.geometry import box, LineString, Polygon, Point
from shapely.ops import unary_union
from matplotlib.path import Path as MPath
import matplotlib.colors as mcol

INK, INK2 = sf.INK, sf.INK2
EARTH, EARTH2, WOOD, STEEL = "#e6dfcd", "#d3c9b2", "#b78a4c", "#3a3a3a"
RED = "#b3261e"

_Q = {}
def qty():
    """Cantidades del presupuesto por código de partida."""
    if not _Q:
        import openpyxl
        wb = openpyxl.load_workbook(rutas.XLSX, data_only=True)
        for r in wb["Presupuesto"].iter_rows(min_row=5, values_only=True):
            if r[1] and isinstance(r[6], (int, float)): _Q[str(r[1])] = float(r[4] or 0)
    return _Q

# personal estimado por actividad (mismo orden que sf.ACTS)
CREW = [5, 6, 10, 12, 12, 12, 2, 6, 3, 3, 3, 6, 3, 5, 3, 3, 4, 4, 4]
def weekly_crew():
    w = [0] * 41
    st = [0] * 41                                    # fundaciones y los tres niveles son la misma cuadrilla: en la semana de traslape no se suma dos veces
    for i, ((name, w0, w1, g, parts), c) in enumerate(zip(sf.ACTS, CREW)):
        for k in range(w0, w1 + 1):
            if 2 <= i <= 5: st[k] = max(st[k], c)
            else: w[k] += c
    return [a_ + b_ for a_, b_ in zip(w, st)]


# ====================================================================================== escena 3D por fase
CIST_PIT = box(8.50, 7.55, 11.15, 10.00).buffer(0.30, join_style=2)

def extras(ph):
    """Elementos de obra que no son el edificio: niveletas, arranques de acero, puntales, velas."""
    it = []
    def posts(pts, z0, z1, s, col):
        for (x, y) in pts: it.append((box(x - s / 2, y - s / 2, x + s / 2, y + s / 2), z0, z1, col, 1.0))
    def grid(step, inset=0.55):
        g = m.FLOOR.buffer(-inset); x0, y0, x1, y1 = g.bounds; out = []; x = x0 + step / 2
        while x < x1:
            y = y0 + step / 2
            while y < y1:
                if g.contains(Point(x, y)): out.append((x, y))
                y += step
            x += step
        return out
    def starters(z):
        for c in m.COLUMNS:
            for dx in (-0.14, 0.14):
                for dy in (-0.20, 0.20): it.append((box(c["x"] + dx - 0.025, c["y"] + dy - 0.025, c["x"] + dx + 0.025, c["y"] + dy + 0.025), z, z + 1.0, STEEL, 1.0))
    if ph == 1:
        for xg in m.GX.values(): posts([(xg, 0.45), (xg, m.yn(xg) - 0.45)], 0.0, 0.6, 0.12, WOOD)
    if ph == 2: starters(0.0)
    lev = {3: (0.0, 3.0), 4: (3.0, 6.0), 5: (6.0, 9.0)}
    if ph in lev:
        z0, z1 = lev[ph]; posts(grid(1.6), z0, z1 - 0.26, 0.09, WOOD)
        if ph > 3: posts(grid(3.2, 0.8), z0 - 3.0, z0 - 0.26, 0.09, WOOD)       # reapuntalado del nivel inferior
        if ph < 5: starters(z1)
    if ph == 8:
        for s in m.SAILS:
            z = sum(p[2] for p in s) / 4; it.append((Polygon(m.sail_outline(s)).buffer(0), z, z + 0.04, "#efe2c4", 0.95))
        for (x, y, z) in m.SAIL_POSTS: it.append((box(x - 0.06, y - 0.06, x + 0.06, y + 0.06), 9.06, z, "#666666", 1.0))
    return it

def _cap(ax, geom, z, col, proj, zo):
    rgb = [min(1, c * 0.939) for c in mcol.to_rgb(col)]
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty or g.geom_type != "Polygon": continue
        verts, codes = [], []
        for r in [g.exterior] + list(g.interiors):
            P = [proj((x, y, z))[0] for x, y in r.coords]
            verts += P; codes += [MPath.MOVETO] + [MPath.LINETO] * (len(P) - 2) + [MPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MPath(verts, codes), fc=rgb, ec="#4d4d4d", lw=0.22, zorder=zo))

def draw_scene(ax, ph):
    """Terreno como bloque (con las excavaciones abiertas en la fase 2) y el edificio en el estado de la fase."""
    proj, _ = sf.view()
    items = sf.phase_items(ph) + extras(ph)
    below = [it for it in items if it[2] <= 1e-6 and it[1] < -0.5]
    above = [it for it in items if not (it[2] <= 1e-6 and it[1] < -0.5)]
    lot = m.LOTP
    if ph == 2:
        inner = lot.buffer(-0.05)
        pits = unary_union([f["poly"].buffer(0.30, join_style=2) for f in m.footings()] + [CIST_PIT]).intersection(inner)
        cp = CIST_PIT.intersection(inner)
        sf.render(ax, [(lot.difference(cp), -3.0, -1.50, EARTH2, 1.0), (cp, -3.0, -2.75, EARTH2, 1.0)], zo=1.0)
        ground = lot.difference(pits)
        sf.render(ax, below + [(ground, -1.50, 0.0, EARTH, 1.0, "nocap")], zo=1.3)
        _cap(ax, ground, 0.0, EARTH, proj, 1.6)
    else:
        sf.render(ax, [(lot, -0.45, 0.0, EARTH, 1.0)], zo=1.0)
    sf.render(ax, above, zo=2)
    if ph == 1:
        for xg in m.GX.values():
            a, b = proj((xg, 0.45, 0.6))[0], proj((xg, m.yn(xg) - 0.45, 0.6))[0]; ax.plot([a[0], b[0]], [a[1], b[1]], color=sf.ACC, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=3)
        for yg in m.GY.values():
            a, b = proj((0.6, yg, 0.3))[0], proj((26.3, yg, 0.3))[0]; ax.plot([a[0], b[0]], [a[1], b[1]], color=sf.ACC, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=3)
    return proj

CALL = {  # rótulos sobre el isométrico: (texto, punto 3D, desplazamiento en el dibujo)
    1: [("tapial de lámina h 2.20", (6.0, 0.0, 2.2), (-5.0, -4.2)), ("caseta-bodega", (16.0, 9.2, 2.5), (4.0, 4.5)), ("ejes con hilo y niveletas", (18.05, 0.45, 0.6), (-5.0, -4.2))],
    2: [("zapatas en su excavación", (7.95, 1.15, -1.0), (-6.5, -4.5)), ("cisterna (fondo a −3.10)", (9.8, 8.8, 0.0), (1.0, 6.0)), ("arranques de columna", (21.7, 6.6, 1.0), (5.5, 4.5))],
    3: [("puntales bajo la losa", (9.7, 1.0, 1.4), (-6.5, -4.5)), ("losa N+3.00", (19.0, 3.9, 3.0), (6.5, 5.0)), ("arranques para el nivel 1", (3.95, 1.15, 4.0), (-3.5, 4.5))],
    4: [("reapuntalado de planta baja", (9.7, 1.0, 1.4), (-6.5, -4.5)), ("losa N+6.00", (19.0, 3.9, 6.0), (6.5, 4.5)), ("escalera hasta N+6.00", (13.0, 9.4, 6.0), (1.5, 5.0))],
    5: [("losa de azotea N+9.00", (19.0, 3.9, 9.0), (6.5, 4.0)), ("puntales del nivel 2", (9.7, 1.0, 7.4), (-8.5, 0.5)), ("escalera hasta la azotea", (13.0, 9.4, 9.0), (2.0, 4.2))],
    6: [("bloque de fachada, nivel por nivel", (7.0, 1.0, 4.4), (-6.5, -6.0)), ("pretil con columnetas", (20.0, 1.0, 10.0), (7.0, 3.2)), ("muros del apartamento C", (24.0, 1.0, 1.4), (-6.0, -3.6))],
    7: [("membrana de azotea", (7.0, 4.0, 9.06), (-7.0, 0.8)), ("fachadas repelladas", (20.0, 1.0, 4.4), (-7.5, -5.6)), ("tapial todavía en su lugar", (6.0, 0.0, 1.5), (-6.0, -4.0))],
    8: [("velas de sombra", (13.0, 3.8, 11.7), (3.5, 3.8)), ("pérgolas", (5.9, 3.7, 11.45), (-6.5, 0.2)), ("apartamento C terminado", (24.0, 1.0, 1.4), (-6.0, -3.6)), ("sin tapial: acera repuesta", (10.0, 0.0, 0.0), (-7.0, -4.0))],
}

INFO = {  # contenido de cada fase; las cantidades {…} salen del presupuesto
    1: dict(q=["Tapial: {tap:.0f} m de lámina", "Trazo de 24 columnas y 2 de escalera"], eq="estación total y nivel", care=["Acta de vecindad con fotos antes de excavar.", "Confirmar linderos y niveles contra T-01 y T-02."], refs="T-01 · T-02 · F-01"),
    2: dict(q=["Excavación: {exc:,.0f} m³", "Concreto de fundaciones: {fund:,.0f} m³", "Cisterna de 6.5 m³ útiles, f'c 280"], eq="retroexcavadora, compactadora, bomba de achique",
            care=["Ademar la excavación de la cisterna; nada a menos de 0.60 m del borde.", "Tapar los taludes con plástico si llueve."], refs="E-02 · E-03 · E-07 · E-22"),
    3: dict(q=["Columnas: {col:.1f} m³", "Vigas: {vig:.1f} m³", "Losa de vigueta: {losa:.0f} m²"], eq="bomba de concreto, vibradores, puntales",
            care=["Puntales a L/2 hasta 7 días y 70 % de f'c (E-12).", "Baranda de borde en cuanto se cuela la losa."], refs="E-04 · E-06 · E-09 · F-06"),
    4: dict(q=["Columnas: {col:.1f} m³", "Vigas: {vig:.1f} m³", "Losa de vigueta: {losa:.0f} m²"], eq="bomba de concreto, malacate, andamio con bandeja",
            care=["Reapuntalar planta baja antes de colar la losa de arriba.", "Traslapes de columna solo en la mitad central."], refs="E-04 · E-06 · E-11 · F-06"),
    5: dict(q=["Columnas: {col:.1f} m³", "Vigas de azotea: {vt:.1f} m³", "Losa de azotea: {laz:.0f} m²"], eq="bomba de concreto, malacate, andamio con bandeja",
            care=["Dejar antes de colar: anclas de pérgolas y postes, pases de bajantes y tragantes.", "Arranques de las columnetas del pretil."], refs="E-05 · A-07 · A-30 · F-06"),
    6: dict(q=["Bloque de 15: {b15:,.0f} m²", "Bloque de 10: {b10:,.0f} m²"], eq="andamios, mezcladora, malacate",
            care=["Junta de 2 cm entre bloque y marco, con sello (E-12).", "No cargar bloque sobre losas de menos de 7 días."], refs="A-02 a A-04 · E-12"),
    7: dict(q=["Repello interior: {ri:,.0f} m²", "Fachadas: {rf:,.0f} m²", "Membrana de azotea: {mem:.0f} m²"], eq="andamio de fachada, bomba de prueba, soplete",
            care=["Probar tuberías a 150 psi antes de repellar o cerrar cielos.", "Prueba de inundación de la azotea: 48 h."], refs="H-02 a H-12 · EL-02 a EL-14 · A-30"),
    8: dict(q=["Cerámica de piso: {cer:,.0f} m²", "Azulejo: {azu:,.0f} m²", "5 apartamentos equipados"], eq="cortadoras de cerámica, compresor de pintura",
            care=["Proteger pisos terminados; la pintura final va al último.", "Lista de pendientes con el propietario antes de recibir."], refs="A-21 a A-35 · EL-08 · F-01 (fase C)"),
}

def _fmt():
    Q = qty()
    return dict(tap=26.11 + math.hypot(28.08 - 26.11, 8.72), exc=Q["1.2"], fund=Q["2.1"], col=Q["2.2"] / 3, vig=Q["2.3"] / 2, losa=Q["2.5"] / 2, vt=Q["2.4"], laz=Q["2.8"],
                b15=Q["3.1"], b10=Q["3.2"], ri=Q["3.3"], rf=Q["3.4"], mem=Q["4.1"], cer=Q["5.1"] + Q["5.2"], azu=Q["5.3"])

_EXT = {}
def _extent():
    """Encuadre común a las ocho fases (para que todas queden a la misma escala)."""
    if not _EXT:
        import matplotlib.pyplot as _plt
        f = _plt.figure(); a = f.add_subplot(111); proj, _ = sf.view()
        xs, ys = [], []
        for ph in (2, 8):
            for geom, z0, z1, *_r in sf.phase_items(ph) + extras(ph):
                for g in getattr(geom, "geoms", [geom]):
                    if g.is_empty or g.geom_type != "Polygon": continue
                    for x, y in g.exterior.coords:
                        for z in (z0, z1): p = proj((x, y, z))[0]; xs.append(p[0]); ys.append(p[1])
        for x, y in m.LOT:
            for z in (-3.0, 0.0): p = proj((x, y, z))[0]; xs.append(p[0]); ys.append(p[1])
        _plt.close(f); _EXT.update(x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys))
    return _EXT

def seq_sheet(pdf, code, phases, part):
    fig, fr = page(code, f"Secuencia constructiva: fases {phases[0]} a {phases[-1]}", "Sin escala")
    E = _extent(); F = _fmt(); wc = weekly_crew()
    W, H = 7.98, 4.40
    for k, n in enumerate(phases):
        _, t, (w0, w1), tasks, hold = sf.PHASES[n - 1]
        col, row = k % 2, k // 2
        x0 = 0.55 + col * (W + 0.07); y0 = 10.62 - (row + 1) * (H + 0.04)
        fr.add_patch(Rectangle((x0, y0), W, H, fc="white", ec="#c8c8c8", lw=0.5))
        # encabezado
        fr.add_patch(Circle((x0 + 0.34, y0 + H - 0.31), 0.21, fc=INK, ec="none"))
        fr.text(x0 + 0.34, y0 + H - 0.31, str(n), fontsize=10, color="white", ha="center", va="center", fontweight="bold")
        fr.text(x0 + 0.66, y0 + H - 0.23, t.upper(), fontsize=7.4, fontweight="bold", va="center")
        fr.text(x0 + 0.66, y0 + H - 0.44, f"Semanas {w0} a {w1}  ·  {w1 - w0 + 1} semanas", fontsize=5.6, color=INK2, va="center")
        # mini línea de tiempo de 40 semanas
        tx0, tw = x0 + 5.66, W - 5.80
        fr.add_patch(Rectangle((x0 + 5.52, y0 + 0.04), W - 5.56, H - 0.08, fc="#f7f5f0", ec="none", zorder=0.5))
        fr.add_patch(Rectangle((tx0, y0 + H - 0.33), tw, 0.09, fc="#dedad1", ec="none"))
        fr.add_patch(Rectangle((tx0 + (w0 - 1) / 40 * tw, y0 + H - 0.35), (w1 - w0 + 1) / 40 * tw, 0.13, fc=sf.ACC, ec="none"))
        for wk_ in (1, 10, 20, 30, 40): fr.text(tx0 + (wk_ - 0.5) / 40 * tw, y0 + H - 0.46, str(wk_), fontsize=3.8, color=INK2, ha="center", va="center")
        fr.text(tx0, y0 + H - 0.15, "SEMANA DE OBRA", fontsize=4.4, fontweight="bold", color=INK2, ha="left", va="center")
        # isométrico
        ax = fig.add_axes([(x0 + 0.04) / PW, (y0 + 0.04) / PH, 5.46 / PW, (H - 0.08) / PH]); ax.axis("off"); ax.set_aspect("equal"); ax._chart = True
        proj = draw_scene(ax, n)
        ax.set_xlim(E["x0"] - 1.2, E["x1"] + 1.2); ax.set_ylim(E["y0"] - 0.6, E["y1"] + 3.4)
        for txt_, p3, (dx, dy) in CALL[n]:
            p = proj(p3)[0]
            ax.annotate(txt_, p, (p[0] + dx, p[1] + dy), fontsize=5.0, color=INK, ha="center", va="center", zorder=30,
                        arrowprops=dict(arrowstyle="-", lw=0.45, color="#333", shrinkA=1, shrinkB=0), bbox=dict(fc="white", ec="#bdbdbd", lw=0.3, pad=1.2))
            ax.plot([p[0]], [p[1]], "o", ms=1.8, color="#333", zorder=31)
        # columna de información
        ix, iw = x0 + 5.66, W - 5.76; yy = y0 + H - 0.68
        def sec(title, lines, bullet="•", color=INK, bold=False):
            nonlocal yy
            fr.text(ix, yy, title, fontsize=4.8, fontweight="bold", color=INK2, va="center"); yy -= 0.15
            for s in lines:
                wr = textwrap.wrap(s, 50) or [""]
                for j, ln in enumerate(wr):
                    fr.text(ix + (0.0 if not bullet else 0.09), yy, ln, fontsize=5.5, va="center", color=color, fontweight="bold" if bold else "normal")
                    if bullet and j == 0: fr.text(ix, yy, bullet, fontsize=5.5, va="center", color=color)
                    yy -= 0.132
            yy -= 0.075
        sec("QUÉ SE HACE", tasks)
        sec("CANTIDADES PRINCIPALES", [q.format(**F) for q in INFO[n]["q"]])
        sec("EQUIPO Y PERSONAL", [INFO[n]["eq"][0].upper() + INFO[n]["eq"][1:] + ".", f"Personal estimado en obra: {min(wc[w0:w1 + 1])} a {max(wc[w0:w1 + 1])} personas."], bullet=None)
        sec("CUIDADOS", INFO[n]["care"])
        hw = textwrap.wrap(hold, 44); hh = 0.26 + 0.13 * len(hw)
        fr.add_patch(Rectangle((ix - 0.05, yy - hh + 0.10), iw + 0.02, hh, fc="#fdf1ea", ec=sf.ACC, lw=0.6))
        fr.add_patch(Rectangle((ix + 0.03, yy - 0.14), 0.10, 0.10, fc="white", ec=sf.ACC, lw=0.9))
        fr.text(ix + 0.20, yy - 0.02, "PUNTO DE ESPERA", fontsize=4.4, fontweight="bold", color="#9a3d12", va="center")
        for j, ln in enumerate(hw): fr.text(ix + 0.20, yy - 0.16 - 0.13 * j, ln, fontsize=5.3, va="center", color="#9a3d12", fontweight="bold")
        yy -= hh + 0.08
        fr.text(ix, yy, "PLANOS", fontsize=4.8, fontweight="bold", color=INK2, va="center"); fr.text(ix, yy - 0.15, INFO[n]["refs"], fontsize=5.2, color=INK, va="center")
    yl = 1.50; lx = 0.6
    for c_, t_ in ((sf.ACC, "Lo que se ejecuta en la fase"), (sf.COL["conc"], "Concreto ya ejecutado"), (WOOD, "Puntales y niveletas"), (sf.COL["block"], "Bloque sin repellar"), (sf.COL["finish"], "Muro repellado y pintado"),
                   (sf.COL["fence"], "Tapial y caseta (F-01)"), (EARTH, "Terreno")):
        fr.add_patch(Rectangle((lx, yl - 0.06), 0.28, 0.12, fc=c_, ec="#4d4d4d", lw=0.3)); fr.text(lx + 0.36, yl, t_, fontsize=5.2, va="center"); lx += 0.50 + 0.058 * len(t_)
    fr.text(16.55, yl, f"Isométricos desde el sureste, todos a la misma escala. Parte {part} de 2. Las fases 6 a 8 se traslapan con la estructura (F-04).", fontsize=5.0, va="center", ha="right", color=INK2)
    save(pdf, fig)

def F02(pdf): seq_sheet(pdf, "F-02", [1, 2, 3, 4], 1)
def F03(pdf): seq_sheet(pdf, "F-03", [5, 6, 7, 8], 2)


# ====================================================================================== F-04 cronograma con precedencias
# (predecesora, sucesora, tipo, desfase en semanas): mínimos técnicos supuestos para calcular holguras
LINKS = [(0, 1, "SS", 1), (1, 2, "SS", 1), (2, 3, "FS", -1), (3, 4, "FS", -1), (4, 5, "FS", -1), (3, 6, "SS", 3), (5, 6, "FF", 2), (3, 7, "FS", 0), (5, 7, "FF", 5),
         (5, 8, "FS", 1), (7, 8, "FF", 0), (7, 9, "SS", 3), (7, 10, "SS", 3), (7, 11, "SS", 6), (7, 11, "FF", 5), (9, 12, "FF", 0), (11, 12, "SS", 6), (12, 13, "FF", 2),
         (11, 13, "SS", 8), (11, 14, "SS", 6), (6, 14, "FS", 0), (13, 15, "SS", 4), (10, 15, "FF", 2), (14, 15, "FF", 0), (11, 16, "FS", 0), (13, 17, "SS", 4), (8, 17, "FS", 0),
         (15, 18, "FS", 0), (16, 18, "FF", 1), (17, 18, "FF", 0)]
HITOS = [(1, "Inicio de obra"), (7, "Fundaciones listas"), (12, "Losa N+3.00"), (17, "Losa N+6.00"), (22, "Tope de estructura"), (27, "Edificio cerrado e impermeable"), (33, "Instalaciones probadas"), (40, "Entrega")]

def cpm():
    A = sf.ACTS; n = len(A); S = [a[1] for a in A]; E = [a[2] for a in A]; D = [e - s + 1 for s, e in zip(S, E)]
    def need(p, q, t, lag): return {"SS": S[p] + lag, "FS": E[p] + 1 + lag, "FF": E[p] + lag - D[q] + 1}[t]
    for p, q, t, lag in LINKS: assert S[q] >= need(p, q, t, lag), ("precedencia no cumplida", A[p][0], A[q][0], t, lag)
    LF = [40] * n
    for _ in range(n):
        for p, q, t, lag in LINKS:
            LSq = LF[q] - D[q] + 1
            LF[p] = min(LF[p], {"SS": LSq - lag + D[p] - 1, "FS": LSq - 1 - lag, "FF": LF[q] - lag}[t])
    TF = [LF[i] - E[i] for i in range(n)]
    drive = [(p, q, t, lag) for p, q, t, lag in LINKS if TF[p] == 0 and TF[q] == 0 and S[q] == need(p, q, t, lag)]
    return D, TF, drive

MES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
def rain_rows():
    acts = [("Excavación y fundaciones", 2, 7), ("Losas, N+3.00 a azotea", 7, 22), ("Impermeabilización", 24, 27), ("Repello y pintura de fachadas", 22, 39)]
    rows = [["Si la obra empieza en…"] + [a[0] for a in acts] + ["Entrega en"]]
    for mo in (1, 3, 5, 7, 9, 11):
        d0 = datetime.date(2027, mo, 1); d0 += datetime.timedelta(days=(7 - d0.weekday()) % 7); r = [MES[mo]]
        for _, a, b in acts:
            days = [d0 + datetime.timedelta(days=k) for k in range(7 * (a - 1), 7 * b)]
            f = sum(1 for d in days if 5 <= d.month <= 10) / len(days)
            r.append("seca" if f < 0.05 else ("en lluvias" if f > 0.95 else f"{f * 100:.0f} % en lluvias"))
        r.append(MES[(d0 + datetime.timedelta(days=7 * 40 - 1)).month]); rows.append(r)
    return rows

def F04(pdf):
    fig, fr = page("F-04", "Cronograma de obra: precedencias, ruta crítica, hitos y personal", "Sin escala")
    A = sf.ACTS; D, TF, drive = cpm()
    gx0, gx1, gy1 = 4.05, 16.40, 10.42; wk = (gx1 - gx0) / 40.0; rh = 0.208
    fr.text(0.6, gy1 + 0.10, "CRONOGRAMA DE OBRA (40 SEMANAS) CON PRECEDENCIAS Y RUTA CRÍTICA", fontsize=7.6, fontweight="bold", va="bottom")
    for i in range(10):
        xa = gx0 + i * 4 * wk
        fr.add_patch(Rectangle((xa, gy1 - 0.19), 4 * wk, 0.19, fc="#eeece6" if i % 2 == 0 else "white", ec="#bdbdbd", lw=0.3)); fr.text(xa + 2 * wk, gy1 - 0.095, f"Mes {i + 1}", fontsize=5.2, ha="center", va="center")
    for w in range(40): fr.text(gx0 + (w + 0.5) * wk, gy1 - 0.28, str(w + 1), fontsize=3.8, ha="center", va="center", color=INK2)
    fr.text(0.66, gy1 - 0.24, "Actividad", fontsize=4.8, fontweight="bold", va="center", color=INK2); fr.text(3.30, gy1 - 0.24, "Sem.", fontsize=4.8, fontweight="bold", va="center", ha="center", color=INK2); fr.text(3.72, gy1 - 0.24, "Holgura", fontsize=4.8, fontweight="bold", va="center", ha="center", color=INK2)
    y = gy1 - 0.38; yc_ = {}
    for i, (name, w0, w1, g, parts) in enumerate(A):
        yc = y - rh / 2; yc_[i] = yc; crit = TF[i] == 0
        if i % 2 == 0: fr.add_patch(Rectangle((0.6, y - rh), gx1 - 0.6, rh, fc="#f8f7f4", ec="none", zorder=0))
        fr.text(0.66, yc, name, fontsize=5.2, va="center", fontweight="bold" if crit else "normal")
        fr.text(3.30, yc, str(D[i]), fontsize=5.0, va="center", ha="center"); fr.text(3.72, yc, "crítica" if crit else f"{TF[i]} sem.", fontsize=4.8, va="center", ha="center", color=RED if crit else INK2, fontweight="bold" if crit else "normal")
        xa = gx0 + (w0 - 1) * wk; wb = (w1 - w0 + 1) * wk
        if TF[i] > 0: fr.add_patch(Rectangle((xa + wb, yc - 0.022), TF[i] * wk, 0.044, fc="#b9b9b9", ec="none", zorder=2.5))
        fr.add_patch(FancyBboxPatch((xa + 0.01, yc - 0.058), wb - 0.02, 0.116, boxstyle="round,pad=0,rounding_size=0.03", fc=sf.GROUPS[g][1], ec=RED if crit else "none", lw=1.0 if crit else 0, zorder=3))
        y -= rh
    # precedencias
    S_ = [a[1] for a in A]; E_ = [a[2] for a in A]
    for p, q, t, lag in LINKS:
        dr_ = (p, q, t, lag) in drive; c_ = RED if dr_ else "#8f8f8f"; lw_ = 0.75 if dr_ else 0.32
        xs = gx0 + (S_[p] - 1) * wk + 0.03 if t == "SS" else gx0 + E_[p] * wk - 0.03
        xe = gx0 + E_[q] * wk - 0.03 if t == "FF" else gx0 + (S_[q] - 1) * wk + 0.03
        ya, yb = yc_[p] - 0.058, yc_[q] + 0.058
        fr.plot([xs, xs, xe, xe], [ya, yb + 0.045, yb + 0.045, yb + 0.02], color=c_, lw=lw_, zorder=4 if dr_ else 2.8, solid_joinstyle="miter")
        fr.add_patch(MPoly([(xe - 0.022, yb + 0.035), (xe + 0.022, yb + 0.035), (xe, yb)], closed=True, fc=c_, ec="none", zorder=4 if dr_ else 2.8))
    # hitos y visitas
    for label, data, col, kind in (("Hitos", HITOS, RED, "h"), ("Puntos de espera (visitas del ingeniero)", sf.VISITS, INK, "v")):
        yc = y - rh / 2
        fr.add_patch(Rectangle((0.6, y - rh), gx1 - 0.6, rh, fc="#fdf1ea" if kind == "v" else "#f3ede3", ec="none", zorder=0))
        fr.text(0.66, yc, label, fontsize=5.2, va="center", fontweight="bold", color="#9a3d12" if kind == "v" else INK)
        for d_ in data:
            w = d_[0] if kind == "h" else d_[1]; t_ = d_[1] if kind == "h" else f"V{d_[0]}"
            xc = gx0 + (w - 0.5) * wk if kind == "v" else gx0 + (w - (1 if w == 1 else 0)) * wk
            fr.add_patch(RegularPolygon((xc, yc), 4, radius=0.07, fc=col, ec="white", lw=0.6, zorder=4))
            right = w >= 38; fr.text(xc + (-0.10 if right else 0.10), yc, t_, fontsize=4.5, ha="right" if right else "left", va="center", color=INK, fontweight="bold" if kind == "v" else "normal")
        y -= rh
    for w in range(0, 41, 4): fr.plot([gx0 + w * wk] * 2, [y, gy1 - 0.36], color="#d0d0d0", lw=0.35, zorder=1)
    fr.plot([gx0, gx1], [y, y], color="#999", lw=0.4)
    # leyenda
    lx = 0.66; yl = y - 0.16
    for name, c in sf.GROUPS:
        fr.add_patch(FancyBboxPatch((lx, yl - 0.05), 0.26, 0.10, boxstyle="round,pad=0,rounding_size=0.03", fc=c, ec="none")); fr.text(lx + 0.33, yl, name, fontsize=5.0, va="center"); lx += 0.50 + 0.056 * len(name)
    fr.add_patch(FancyBboxPatch((lx, yl - 0.05), 0.26, 0.10, boxstyle="round,pad=0,rounding_size=0.03", fc="white", ec=RED, lw=1.0)); fr.text(lx + 0.33, yl, "actividad crítica", fontsize=5.0, va="center"); lx += 1.35
    fr.plot([lx, lx + 0.28], [yl, yl], color=RED, lw=0.75); fr.text(lx + 0.34, yl, "precedencia que manda", fontsize=5.0, va="center"); lx += 1.65
    fr.plot([lx, lx + 0.28], [yl, yl], color="#8f8f8f", lw=0.4); fr.text(lx + 0.34, yl, "otra precedencia", fontsize=5.0, va="center"); lx += 1.35
    fr.add_patch(Rectangle((lx, yl - 0.022), 0.28, 0.044, fc="#b9b9b9", ec="none")); fr.text(lx + 0.34, yl, "holgura", fontsize=5.0, va="center")
    # personal por semana (mismo eje de semanas)
    wc = weekly_crew(); yh = yl - 0.22
    axh = fig.add_axes([gx0 / PW, (yh - 1.02) / PH, (gx1 - gx0) / PW, 0.92 / PH]); axh._chart = True
    axh.bar([w - 0.5 for w in range(1, 41)], wc[1:], width=0.82, color="#8c8f93", zorder=3)
    axh.set_xlim(0, 40); axh.set_ylim(0, max(wc) * 1.22); axh.set_xticks([]); axh.tick_params(axis="y", labelsize=4.6, length=0, colors=INK2)
    for sp in ("top", "right", "left"): axh.spines[sp].set_visible(False)
    axh.spines["bottom"].set_color("#999"); axh.yaxis.grid(True, color="#e3e3e3", lw=0.4, zorder=0); axh.set_axisbelow(True)
    wp = max(range(1, 41), key=lambda w: wc[w])
    axh.text(wp - 0.5, wc[wp] + max(wc) * 0.04, f"máximo {wc[wp]}", fontsize=4.6, ha="center", va="bottom", color=INK)
    fr.text(0.66, yh - 0.30, "Personal estimado en obra", fontsize=5.2, fontweight="bold", va="center"); fr.text(0.66, yh - 0.46, "personas por semana, sumando las", fontsize=4.6, va="center", color=INK2); fr.text(0.66, yh - 0.58, "cuadrillas de las actividades en curso", fontsize=4.6, va="center", color=INK2)
    yb0 = yh - 1.22
    # ruta crítica y lluvias
    crit = [A[i][0] for i in range(len(A)) if TF[i] == 0]
    fr.text(0.6, yb0, "CÓMO LEER LA RUTA CRÍTICA", fontsize=6.2, fontweight="bold", va="top")
    y1 = notes(fr, 0.6, yb0 - 0.18, [
        f"Son críticas {len(crit)} de las {len(A)} actividades: la estructura completa, la mampostería, los repellos, los pisos, los muebles, la pintura y la entrega. Un día de atraso en cualquiera de ellas atrasa la entrega un día.",
        f"Las demás tienen holgura, pero poca: instalaciones, cielos, puertas y exteriores, 1 semana; escalera, {TF[6]}; impermeabilización, {TF[8]}. El acabado va apretado: conviene tener el material en obra antes de la semana en que se usa (F-05).",
        "Las holguras salen de las precedencias dibujadas, que son supuestos de planificación (desfases mínimos entre actividades); el contratista debe confirmar o ajustar el programa antes de firmar.",
    ], fs=5.3, width=106)
    fr.text(0.6, y1 - 0.10, "LLUVIAS: QUÉ CAE EN LA ÉPOCA LLUVIOSA (MAYO A OCTUBRE) SEGÚN EL MES DE INICIO", fontsize=6.2, fontweight="bold", va="top")
    y2 = table(fr, 0.6, y1 - 0.30, [1.2, 1.25, 1.2, 1.05, 1.5, 0.75], rain_rows(), fs=4.7, rh=0.15, align=["l", "c", "c", "c", "c", "c"])
    # puntos de espera
    tx = 7.95
    fr.text(tx, yb0, "PUNTOS DE ESPERA — LISTA DEL PROPIETARIO-SUPERVISOR", fontsize=6.2, fontweight="bold", va="top")
    rows = [["V", "Sem.", "Etapa", "Qué se revisa antes de liberar", "Firma"]]
    for n, w, t, d in sf.VISITS: rows.append([f"V{n}", str(w), t, d, "Ing. + prop."])
    yb = table(fr, tx, yb0 - 0.20, [0.3, 0.38, 1.35, 5.75, 0.62], rows, fs=4.7, rh=0.148, wrap=[None, None, 24, 112, None], align=["c", "c", "l", "l", "c"])
    notes(fr, tx, yb - 0.10, [
        "Semana 1 = inicio de obra, con permisos de OPAMSS, ANDA y AES ya aprobados (el trámite no está en el cronograma).",
        "Para excavar y colar en seco conviene iniciar en noviembre; con inicio en enero, las losas terminan cuando empiezan las lluvias. Si la estructura cae en lluvias: colar por la mañana y tener plástico para cubrir el concreto fresco.",
        "El supervisor registra en bitácora cada liberación con fecha, fotos y firma; sin esa firma no se pide el concreto.",
    ], fs=4.9, width=175)
    save(pdf, fig)


# ====================================================================================== F-05 flujo de caja y compras
BUY = [  # (material o equipo, semana en que se usa, plazo típico de entrega en semanas, nota)
    ("Acero de fundaciones, cortado y doblado según planilla", 3, 2, "pedir con E-14; revisar marcas al recibir"),
    ("Vigueta y bovedilla de la losa N+3.00", 10, 3, "el fabricante confirma tipo de vigueta con E-23"),
    ("Vigueta y bovedilla de la losa N+6.00", 15, 3, "mismo pedido, entrega por nivel"),
    ("Vigueta y bovedilla de la azotea", 20, 3, "carga viva de 350 kg/m²"),
    ("Bloque de 15 y de 10", 13, 1, "entregas parciales por nivel"),
    ("Tubería y accesorios hidráulicos, sanitarios y eléctricos", 16, 1, "un solo proveedor por sistema"),
    ("Membrana de azotea y accesorios", 24, 2, "aplicador certificado por el fabricante"),
    ("Centro de medición y trámite de conexión con la distribuidora", 31, 10, "iniciar el trámite al terminar la estructura"),
    ("Bombas, tanque hidroneumático y calentadores", 31, 3, "probar antes de cerrar cielos"),
    ("Ventanas de aluminio y vidrio", 30, 4, "se miden en obra con el vano repellado"),
    ("Puertas, marcos y cerraduras", 30, 4, "maestreo de llaves por apartamento"),
    ("Cerámica y azulejo", 30, 2, "todo de un mismo lote, con 8 % de reposición"),
    ("Muebles de cocina y clósets", 34, 5, "medidas finales con repello y equipos definidos"),
    ("Cortinas metálicas, rejas y barandales", 32, 4, "medición en obra"),
    ("Artefactos sanitarios, luminarias y ventiladores", 34, 3, "guardar en la bodega con llave"),
    ("Velas de sombra y postes", 35, 4, "revisar anclajes con el ingeniero antes de fabricar"),
]

def F05(pdf):
    fig, fr = page("F-05", "Flujo de caja, costo por capítulo y compras con anticipación", "Sin escala")
    months, pre, res, missing = sf.cashflow()
    if missing:
        import dr as _dr; _dr.ISSUES.append(("F-05", "partidas del presupuesto sin programar", sorted(missing)))
    total = sum(months); cum = list(np.cumsum(months)); labels = ["Previo"] + [f"M{i + 1}" for i in range(10)]; vals = [pre] + months
    def style(ax):
        for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color("#999"); ax.spines["bottom"].set_linewidth(0.5); ax.tick_params(axis="both", labelsize=5.2, colors=INK2, length=0)
        ax.yaxis.grid(True, color="#e3e3e3", lw=0.5, zorder=0); ax.set_axisbelow(True); ax._chart = True
    fr.text(0.6, 10.50, "FLUJO DE CAJA MENSUAL (CONSTRUCCIÓN CON INDIRECTOS E IVA)", fontsize=6.8, fontweight="bold", va="center")
    axb = fig.add_axes([1.0 / PW, 8.25 / PH, 7.2 / PW, 2.0 / PH]); style(axb)
    axb.bar(range(len(vals)), [v / 1000 for v in vals], width=0.68, color=["#8c8f93"] + [sf.BLUE] * 10, edgecolor="white", linewidth=0.8, zorder=3)
    axb.set_xticks(range(len(vals))); axb.set_xticklabels(labels); axb.set_ylabel("miles de US$", fontsize=5.2, color=INK2); axb.set_ylim(0, max(vals) / 1000 * 1.16)
    for i, v in enumerate(vals): axb.text(i, v / 1000 + max(vals) / 1000 * 0.025, f"{v / 1000:,.0f}", fontsize=4.9, ha="center", va="bottom", color=INK)
    fr.text(0.6, 7.98, "COSTO ACUMULADO DE CONSTRUCCIÓN (CURVA S)", fontsize=6.8, fontweight="bold", va="center")
    axc = fig.add_axes([1.0 / PW, 6.05 / PH, 7.2 / PW, 1.7 / PH]); style(axc)
    axc.plot(range(0, 11), [0] + [c / 1000 for c in cum], color=sf.BLUE, lw=1.5, marker="o", ms=3.2, mec="white", mew=0.6, zorder=3); axc.fill_between(range(0, 11), 0, [0] + [c / 1000 for c in cum], color=sf.BLUE, alpha=0.08)
    axc.set_xlim(-0.6, 10.6); axc.set_xticks(range(0, 11)); axc.set_xticklabels(["inicio"] + labels[1:]); axc.set_ylabel("miles de US$", fontsize=5.2, color=INK2); axc.set_ylim(0, total / 1000 * 1.16)
    for i in (2, 4, 6, 9): axc.text(i + 1, cum[i] / 1000 + total / 1000 * 0.05, f"{cum[i] / total * 100:.0f} %", fontsize=5.0, ha="center", va="bottom", color=INK)
    # tabla mensual
    rows = [["Mes", "Semanas", "Desembolso (US$)", "Acumulado (US$)", "Avance"], ["Previo", "antes de iniciar", f"{pre:,.0f}", "—", "—"]]
    for i, v in enumerate(months): rows.append([f"Mes {i + 1}", f"{4 * i + 1} a {4 * i + 4}", f"{v:,.0f}", f"{cum[i]:,.0f}", f"{cum[i] / total * 100:.0f} %"])
    rows.append(["Construcción", "1 a 40", f"{total:,.0f}", "", "100 %"])
    fr.text(8.75, 10.50, "DESEMBOLSO POR MES", fontsize=6.8, fontweight="bold", va="center")
    yb = table(fr, 8.75, 10.38, [0.95, 1.0, 1.15, 1.15, 0.6], rows, fs=5.0, rh=0.158, align=["l", "c", "r", "r", "r"], bold_rows=(len(rows) - 1,))
    imp = next((v for kk, v in res.items() if kk.startswith("Imprevistos")), 0.0); tot = next((v for kk, v in res.items() if kk.startswith("TOTAL")), 0.0)
    notes(fr, 8.75, yb - 0.10, [
        f"«Previo» es diseño, permisos y estudios (US${pre:,.0f}). Los imprevistos (US${imp:,.0f}) son una reserva y no están repartidos. Total del proyecto: US${tot:,.0f}.",
        "Los montos siguen el avance de obra del cronograma F-04; la forma de pago (anticipo, estimaciones, retención) se define en el contrato con el constructor.",
    ], fs=4.9, width=104)
    # costo directo por capítulo
    ch = [(k[3:], v) for k, v in res.items() if k[:2].isdigit()]; cd = sum(v for _, v in ch)
    fr.text(13.9, 10.50, "COSTO DIRECTO POR CAPÍTULO", fontsize=6.8, fontweight="bold", va="center")
    axd = fig.add_axes([13.9 / PW, 6.15 / PH, 2.55 / PW, 4.15 / PH]); axd._chart = True; axd.axis("off")
    mx = max(v for _, v in ch)
    for i, (k, v) in enumerate(ch):
        yy = len(ch) - i
        axd.barh(yy, v / mx, height=0.42, color=sf.BLUE if v == mx else "#8c8f93", zorder=3)
        axd.text(0.0, yy + 0.42, k, fontsize=5.2, va="center", ha="left", color=INK); axd.text(v / mx + 0.03, yy, f"{v / 1000:,.0f} mil · {v / cd * 100:.0f} %", fontsize=5.0, va="center", ha="left", color=INK2)
    axd.set_xlim(0, 1.75); axd.set_ylim(0.4, len(ch) + 0.9)
    fr.text(13.9, 6.02, f"Costo directo: US${cd:,.0f} (sin indirectos ni IVA).", fontsize=5.0, color=INK2, va="center")
    # compras
    fr.text(0.6, 5.62, "COMPRAS CON ANTICIPACIÓN — CUÁNDO PEDIR PARA QUE EL MATERIAL NO DETENGA LA OBRA", fontsize=6.8, fontweight="bold", va="center")
    rows = [["Material o equipo", "Se usa desde la semana", "Plazo típico de entrega", "Pedir a más tardar en la semana", "Nota"]]
    for t, w, lead, note in sorted(BUY, key=lambda b: b[1] - b[2]): rows.append([t, str(w), f"{lead} sem.", str(max(1, w - lead)), note[0].upper() + note[1:] + "."])
    yb = table(fr, 0.6, 5.50, [4.6, 1.5, 1.5, 2.0, 6.35], rows, fs=5.5, rh=0.182, align=["l", "c", "c", "c", "l"], wrap=[84, None, None, None, 112])
    notes(fr, 0.6, yb - 0.10, [
        "Los plazos de entrega son los usuales en el mercado local y hay que confirmarlos con cada proveedor al cotizar. El concreto premezclado y la bomba se reservan una semana antes de cada colado (F-06). "
        "Las semanas son del cronograma F-04: si la obra se atrasa o se adelanta, las fechas de pedido se mueven igual.",
    ], fs=5.3, width=290)
    save(pdf, fig)


# ====================================================================================== F-06 plan de colados y apuntalamiento
def stair_volume():
    S = m.ST; R, Hh = m.R_ESC, 0.28; wd = (S["x1"] - S["x0"] - (S["xm1"] - S["xm0"])) / 2; Lt, Ld = S["y1"] - S["y0"], S["y2"] - S["y1"]; th = math.atan(R / Hh)
    tramo = 0.15 / math.cos(th) * Lt * wd + 0.5 * R * Hh * 8 * wd
    return 6 * tramo + 3 * (S["x1"] - S["x0"]) * Ld * 0.15 + 0.15 * Lt * 6.9

def pours():
    Q = qty(); vz = sum(f["poly"].area * f["h"] for f in m.footings()); A = m.FLOOR.area; K_L = 0.08
    cis = 2.05 * 1.85 * 3.10 - 1.75 * 1.55 * 2.75
    firm = (Q["5.4"] + Q["5.5"] + Q.get("5.4d", 0.0)) * 0.10
    return [("Zapatas", "4 a 5", vz, 210, "bomba"), ("Pedestales, vigas de amarre y de equilibrio, soleras", "6 a 7", Q["2.1"] - vz, 210, "bomba"),
            ("Cisterna: fondo, muros y tapa", "5 a 6", cis, 280, "bomba o canaleta"), ("Columnas de planta baja", "8", Q["2.2"] / 3, 210, "bomba"),
            ("Vigas y losa N+3.00", "11", Q["2.3"] / 2 + K_L * A, 210, "bomba"), ("Columnas del nivel 1", "13", Q["2.2"] / 3, 210, "bomba"),
            ("Vigas y losa N+6.00", "16", Q["2.3"] / 2 + K_L * A, 210, "bomba"), ("Columnas del nivel 2", "18", Q["2.2"] / 3, 210, "bomba"),
            ("Vigas y losa de azotea N+9.00", "21", Q["2.4"] + K_L * A, 210, "bomba"), ("Escalera, por tramos", "10 a 24", stair_volume(), 210, "balde o bomba"),
            ("Firmes y pisos de concreto de planta baja", "30 a 36", firm, 210, "canaleta")]

def pour_plan(ax):
    fl = m.FLOOR; YB = m.GY["B"]; ACC = sf.ACC
    south = fl.intersection(box(-2, 0, 40, YB)); north = fl.intersection(box(-2, YB, 40, 20))
    zones = [(north.intersection(box(-2, 0, 12.0, 20)), "#f6ece0", 1, (5.2, 9.6)), (south.intersection(box(-2, 0, m.GX["4"], 20)), "#eef1f4", 2, (6.0, 3.9)),
             (north.intersection(box(12.0, 0, 40, 20)), "#f6ece0", 3, (21.6, 7.75)), (south.intersection(box(m.GX["4"], 0, 40, 20)), "#eef1f4", 4, (19.8, 3.9))]
    for g, fc, n, c in zones: shp(ax, g, fc=fc, ec="none", z=1)
    shp(ax, fl, fc="none", ec="k", lw=0.8, z=6)
    def hatch(g, vertical):
        x0, y0, x1, y1 = g.bounds; v = (x0 if vertical else y0) + 0.35
        while v < (x1 if vertical else y1):
            ln = (LineString([(v, y0 - 1), (v, y1 + 1)]) if vertical else LineString([(x0 - 1, v), (x1 + 1, v)])).intersection(g)
            for sg in getattr(ln, "geoms", [ln]):
                if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c="#b9b2a4", lw=0.2, z=2)
            v += 0.70
    hatch(south, False); hatch(north, True)
    for g, h in sf.beam_geoms(): shp(ax, g.intersection(fl.buffer(0.25)), fc="#cfcac0", ec="#777", lw=0.3, z=3)
    for c in m.COLUMNS: shp(ax, m.col_poly(c), fc="#2b2b2b", ec="none", z=5)
    # líneas de puntales: perpendiculares a las viguetas, a L/2 (a tercios si el claro pasa de 5 m)
    xs = sorted(set(round(c["x"], 2) for c in m.COLUMNS if abs(c["y"] - m.GY["A"]) < 0.05))
    for a, b in zip(xs[:-1], xs[1:]):
        fr_ = (1 / 3, 2 / 3) if b - a > 5.0 else (0.5,)
        for f in fr_:
            ln = LineString([(a + (b - a) * f, m.GY["A"] + 0.35), (a + (b - a) * f, YB - 0.35)]).intersection(south)
            if not ln.is_empty: line(ax, list(ln.coords), c=ACC, lw=0.9, ls=(0, (4, 2)), z=7)
    for (xa, xb) in ((1.2, m.PATIO_X0 - 0.3), (m.PATIO_X1 + 0.3, m.NE[0] - 0.5)):
        span = max(m.yb(x) - YB for x in (xa, xb))
        for f in ((1 / 3, 2 / 3) if span > 5.0 else (0.5,)):
            pts = [(x, YB + f * (m.yb(x) - 0.2 - YB)) for x in np.linspace(xa, xb, 12)]
            ln = LineString(pts).intersection(north.buffer(-0.25))
            for sg in getattr(ln, "geoms", [ln]):
                if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c=ACC, lw=0.9, ls=(0, (4, 2)), z=7)
    for g, fc, n, c in zones:
        ax.add_patch(Circle(c, 0.62, fc=INK, ec="white", lw=0.8, zorder=12)); txt(ax, c[0], c[1], str(n), fs=7.0, color="white", bold=True, z=13)
    # bomba en el pasaje y sentido de avance
    rect(ax, 15.6, -3.3, 18.6, -1.5, fc="white", ec=sf.BLUE, lw=0.8, z=8); txt(ax, 17.1, -2.4, "bomba", fs=4.6, color=sf.BLUE, z=9)
    for a, b in (((5.2, 8.4), (5.2, 6.9)), ((3.5, 3.9), (9.5, 3.9)), ((23.0, 7.75), (20.2, 7.2)), ((23.5, 2.6), (18.6, 1.6))): arrow(ax, a, b, lw=0.9, c=sf.BLUE, hw=0.28, z=11)
    line(ax, [(17.1, -1.5), (17.1, 0.6)], c=sf.BLUE, lw=1.2, ls=(0, (2, 1.5)), z=8)
    txt(ax, 8.0, -2.4, "PJE. QUINTA AMALIA", fs=5.0, style="italic", color="#555")
    for k, x in m.GX.items(): txt(ax, x, -0.75, k, fs=4.2, color="#555")

def shore_section(ax):
    L = 3.60; ACC = sf.ACC
    rect(ax, -0.55, -0.25, L + 0.55, 0.0, fc="#d8d5ce", ec="k", lw=0.5, z=2, hatch="..")                                   # losa inferior
    for x in (0.0, L):
        rect(ax, x - 0.20, 0.0, x + 0.20, 2.25, fc="#bdbab3", ec="k", lw=0.5, z=3)                                          # columnas
        rect(ax, x - 0.15, 2.25, x + 0.15, 2.75, fc=ACC, ec="k", lw=0.5, z=4, alpha=0.85)                                    # vigas recién coladas
    rect(ax, 0.15, 2.70, L - 0.15, 2.75, fc=ACC, ec="k", lw=0.4, z=4, alpha=0.85)                                          # capa de compresión
    rect(ax, 0.10, 2.50, L - 0.10, 2.70, fc="#efe9da", ec="#777", lw=0.3, z=3)                                             # bovedilla (fondo)
    rect(ax, 0.10, 2.50, L - 0.10, 2.56, fc="#9c9c9c", ec="k", lw=0.4, z=4)                                                # vigueta (patín)
    for x in (L / 2,):
        rect(ax, x - 0.05, 2.40, x + 0.05, 2.50, fc=WOOD, ec="k", lw=0.5, z=5)                                              # madrina
        rect(ax, x - 0.035, 0.05, x + 0.035, 2.40, fc="#8c8f93", ec="k", lw=0.4, z=4); rect(ax, x - 0.20, 0.0, x + 0.20, 0.05, fc=WOOD, ec="k", lw=0.4, z=5)
    for x in (0.42, L - 0.42):
        rect(ax, x - 0.035, 0.05, x + 0.035, 2.20, fc="#8c8f93", ec="k", lw=0.4, z=4); rect(ax, x - 0.20, 0.0, x + 0.20, 0.05, fc=WOOD, ec="k", lw=0.4, z=5)
        line(ax, [(x - 0.30, 2.22), (x + 0.10, 2.22)], c=WOOD, lw=2.0, z=5)
    line(ax, [(-0.03, 2.75), (-0.03, 3.75)], c="#2e7d32", lw=1.0, z=6); line(ax, [(-0.03, 3.75), (0.35, 3.75)], c="#2e7d32", lw=1.0, z=6); line(ax, [(-0.03, 3.25), (0.35, 3.25)], c="#2e7d32", lw=0.6, z=6)
    dim(ax, (0.0, 3.05), (L, 3.05), 0.0, "claro L", fs=4.6); dim(ax, (0.0, 1.25), (L / 2, 1.25), 0.0, "L / 2", fs=4.6)
    leader(ax, (L / 2, 2.45), (L / 2 + 0.35, 1.85), "madrina de 4\" × 4\" bajo las viguetas,\nperpendicular a ellas", fs=4.4)
    leader(ax, (L / 2 + 0.035, 0.8), (L / 2 + 0.35, 0.60), "puntales a cada 1.20 m o menos\n(según el proveedor), con arrastre y cuñas", fs=4.4)
    leader(ax, (0.42, 2.22), (0.62, 1.55), "fondo de viga sobre\nsus propios puntales", fs=4.4)
    leader(ax, (1.0, 2.53), (0.30, 3.40), "vigueta: entra 5 cm en la viga", fs=4.4)
    leader(ax, (2.6, 2.725), (2.2, 3.40), "capa de compresión de 5 cm con malla", fs=4.4)
    leader(ax, (-0.03, 3.5), (-0.50, 3.55), "baranda\nh 1.00", fs=4.4, ha="left")
    txt(ax, L / 2, -0.125, "losa de abajo: reapuntalada si tiene menos de 14 días", fs=4.2, z=9, bg="white")

def joint_detail(fig, fr):
    """Dónde puede ir una junta de colado en una viga: tercio central del claro."""
    ax = fig.add_axes([5.85 / PW, 1.95 / PH, 4.9 / PW, 1.75 / PH]); ax.set_xlim(-0.6, 6.6); ax.set_ylim(-0.95, 1.62); ax.set_aspect("equal"); ax.axis("off"); ax._chart = True
    L = 6.0
    for x in (0.0, L): ax.add_patch(Rectangle((x - 0.2, -0.75), 0.4, 1.25, fc="#bdbab3", ec="k", lw=0.5, zorder=3))
    ax.add_patch(Rectangle((-0.2, 0.0), L + 0.4, 0.5, fc="#e9e6df", ec="k", lw=0.6, zorder=2))
    ax.add_patch(Rectangle((0.2, 0.0), L / 3 - 0.2, 0.5, fc="#f3c9c4", ec="none", zorder=2.5)); ax.add_patch(Rectangle((2 * L / 3, 0.0), L / 3 - 0.2, 0.5, fc="#f3c9c4", ec="none", zorder=2.5))
    ax.add_patch(Rectangle((L / 3, 0.0), L / 3, 0.5, fc="#cfe6cd", ec="none", zorder=2.5)); ax.add_patch(Rectangle((-0.2, 0.0), L + 0.4, 0.5, fc="none", ec="k", lw=0.6, zorder=4))
    ax.plot([L / 2 + 0.3, L / 2 + 0.3], [-0.06, 0.56], color=RED, lw=1.4, zorder=5)
    ax.text(L / 2, 0.25, "aquí sí: tercio central", fontsize=4.8, ha="center", va="center", zorder=6, color="#1e5c2a"); ax.text(L / 6 + 0.1, 0.25, "aquí no", fontsize=4.8, ha="center", va="center", zorder=6, color=RED); ax.text(5 * L / 6 - 0.1, 0.25, "aquí no", fontsize=4.8, ha="center", va="center", zorder=6, color=RED)
    for a, b in ((0.0, L / 3), (L / 3, 2 * L / 3), (2 * L / 3, L)):
        ax.annotate("", (b, 0.82), (a, 0.82), arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color="#555", mutation_scale=5)); ax.text((a + b) / 2, 0.97, "L / 3", fontsize=4.6, ha="center", va="center", color="#555")
    ax.annotate("junta vertical, picada y limpia", (L / 2 + 0.3, -0.06), (L / 2 + 0.9, -0.55), fontsize=4.6, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.4, color=RED), color=RED)
    ax.text(0.0, -0.88, "columna", fontsize=4.2, ha="center", va="center", color="#555"); ax.text(L, -0.88, "columna", fontsize=4.2, ha="center", va="center", color="#555")
    dtitle(fr, 5.75, 1.72, 3, "JUNTA DE COLADO EN VIGAS Y VIGUETAS", "sin escala", "solo si el colado se interrumpe", fs=6.8)

def F06(pdf):
    fig, fr = page("F-06", "Plan de colados, apuntalamiento y control del concreto", "Indicada")
    ax = sax(fig, 0.6, 6.75, (-1.2, 28.8), (-3.5, 13.5), 175); pour_plan(ax)
    north(ax, 0.2, 12.4, r=0.5)
    dtitle(fr, 0.6, 6.48, 1, "COLADO DE UNA LOSA: ORDEN DE AVANCE Y LÍNEAS DE PUNTALES", "1:175", "se empieza por lo más lejano a la bomba y se termina junto a ella; igual en los tres niveles", fs=6.8)
    yl = 10.44; lx = 5.05
    for kind, t_ in (("p", "línea de puntales bajo las viguetas"), ("v", "sentido de las viguetas (cada 0.70 m)"), ("a", "avance del colado"), ("n", "orden de colado")):
        if kind == "p": fr.plot([lx, lx + 0.32], [yl, yl], color=sf.ACC, lw=1.0, ls=(0, (4, 2)))
        elif kind == "v":
            for d_ in (-0.03, 0.0, 0.03): fr.plot([lx, lx + 0.32], [yl + d_, yl + d_], color="#b9b2a4", lw=0.4)
        elif kind == "a": fr.annotate("", (lx + 0.34, yl), (lx, yl), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=sf.BLUE, mutation_scale=6))
        else: fr.add_patch(Circle((lx + 0.16, yl), 0.075, fc=INK, ec="none")); fr.text(lx + 0.16, yl, "1", fontsize=4.2, color="white", ha="center", va="center", fontweight="bold")
        fr.text(lx + 0.42, yl, t_, fontsize=4.8, va="center"); yl -= 0.17
    # cuadro de colados
    P = pours(); rows = [["N.º", "Colado", "Semana", "Volumen (m³)", "f'c", "Camiones de 7 m³", "Muestras", "Cómo"]]; tot = 0.0
    for i, (t, w, v, fc_, how) in enumerate(P): rows.append([str(i + 1), t, w, f"{v:.1f}", str(fc_), str(math.ceil(v / 7.0)), str(max(1, math.ceil(v / 40.0))), how]); tot += v
    rows.append(["", "Total aproximado", "", f"{tot:.0f}", "", str(sum(math.ceil(p[2] / 7.0) for p in P)), str(sum(max(1, math.ceil(p[2] / 40.0)) for p in P)), ""])
    fr.text(9.05, 10.50, "CUADRO DE COLADOS", fontsize=6.8, fontweight="bold", va="center")
    yb = table(fr, 9.05, 10.38, [0.3, 2.55, 0.6, 0.8, 0.4, 0.95, 0.65, 1.2], rows, fs=4.9, rh=0.158, wrap=[None, 50, None, None, None, None, None, None], align=["c", "l", "c", "r", "c", "c", "c", "l"], bold_rows=(len(rows) - 1,))
    y1 = notes(fr, 9.05, yb - 0.10, [
        "Volúmenes del presupuesto (partidas 2.1 a 2.4); zapatas, cisterna y escalera, medidas en el modelo. En las losas se suman las vigas más unos 0.08 m³/m² de capa de compresión y nervios (confirmar con el fabricante de la vigueta).",
        "Cada losa cabe en una jornada: no hace falta junta de colado. Muestras: al menos una por colado y una por cada 40 m³, de 4 cilindros (1 a 7 días, 2 a 28 días y 1 de reserva).",
    ], fs=4.9, width=152)
    # tiempos
    rows = [["Qué", "Cuándo", "Condición"], ["Costados de columnas", "24 h", "sin golpear las aristas; curar de inmediato"], ["Costados de vigas", "48 h", "el fondo y sus puntales se quedan"],
            ["Puntales de las viguetas", "7 días", "y 70 % de f'c (E-12)"], ["Fondos y puntales de vigas", "14 días", "o 70 % de f'c comprobado con cilindros"],
            ["Reapuntalado del nivel de abajo", "14 días", "contados desde el colado del nivel de arriba"], ["Curado húmedo", "7 días", "mojar 3 veces al día o aplicar membrana de curado"],
            ["Bloque sobre la losa", "después de 7 días", "máximo 200 kg/m² repartidos (F-01)"]]
    fr.text(9.05, y1 - 0.12, "CUÁNDO SE RETIRA O SE CARGA", fontsize=6.8, fontweight="bold", va="center")
    y2 = table(fr, 9.05, y1 - 0.24, [2.2, 1.25, 4.0], rows, fs=4.9, rh=0.158, align=["l", "c", "l"])
    fr.text(9.05, y2 - 0.09, "Tiempos usuales con cemento normal y clima cálido: mandan los cilindros y el ingeniero estructural.", fontsize=4.7, color=INK2, va="center")
    # sección de apuntalamiento
    ax2 = sax(fig, 0.75, 1.98, (-0.6, 4.2), (-0.30, 3.85), 40); shore_section(ax2)
    dtitle(fr, 0.6, 1.72, 2, "APUNTALAMIENTO DE LA LOSA DE VIGUETA (SECCIÓN TÍPICA)", "1:40", "corte paralelo a las viguetas", fs=6.8)
    joint_detail(fig, fr)
    notes(fr, 5.75, 5.90, [
        "ANTES DE PEDIR EL CONCRETO",
        "1. Liberación firmada de la visita del ingeniero (F-04) y revisión del supervisor: armado, separadores, recubrimientos, camisas de G-05 y tuberías embebidas.",
        "2. Puntales a plomo, con arrastre sobre piso firme y cuñas apretadas; contraflecha según el fabricante de la vigueta.",
        "3. Bovedilla mojada, encofrado limpio y sin agua estancada. Bomba, vibradores (uno de repuesto) y plástico para lluvia en el sitio.",
        "4. Permiso para ocupar el pasaje y banderilleros (F-01).",
    ], fs=5.6, width=118, lh=1.26)
    notes(fr, 11.15, 5.90, [
        "DURANTE EL COLADO",
        "5. Revenimiento de 10 a 15 cm para bombear (confirmar con la planta). No agregar agua en obra: si no fluye, se rechaza el camión.",
        "6. Vibrar por inmersión, sin tocar el acero ni usar el vibrador para mover el concreto. Vigas primero, luego la capa de compresión.",
        "7. Columnas: colar hasta 2 cm bajo el fondo de la viga; el nudo se cuela con la losa.",
        "8. Si hay que parar: junta vertical en el tercio central del claro de vigas y viguetas, nunca junto al apoyo ni sobre un nudo; picar, limpiar y humedecer antes de seguir.",
        "DESPUÉS",
        "9. Curar desde que el concreto pierde el brillo; baranda de borde el mismo día. Anotar en bitácora hora, camiones, revenimiento y número de cilindros.",
        "10. No colar con lluvia fuerte; si empieza a llover, cubrir con plástico y proteger la junta.",
    ], fs=5.6, width=120, lh=1.26)
    save(pdf, fig)
