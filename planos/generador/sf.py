"""Rev. J: hojas de fases de construcción — F-01 logística de obra, F-02 secuencia constructiva, F-03 cronograma, flujo de caja y puntos de espera."""
import rutas
import math
import m, mep, plans
from dr import *
from shapely.geometry import Point, LineString, Polygon, MultiPolygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from matplotlib.path import Path as MPath
import matplotlib.colors as mcol

ACC = "#d9622b"            # elementos de la fase en curso
BLUE = "#1f5fa8"
INK, INK2 = "#191919", "#666666"
COL = {"conc": "#cbc6bc", "zap": "#b9b3a8", "block": "#ddd5c6", "finish": "#f4f1ea", "memb": "#5d6166", "green": "#9cc184",
       "wood": "#8b5e3c", "fence": "#a9aeb4", "box": "#7d8e9e", "glass": "#a9c7dc"}

# ------------------------------------------------------------------ fases (semanas) y visitas del ingeniero
PHASES = [
    (1, "Preliminares y trazo", (1, 2), ["Tapial de lámina h 2.20, portón y acceso peatonal", "Caseta-bodega, sanitario, agua y energía provisionales", "Trazo con estación total y niveletas"], "Visita 1: trazo y niveles"),
    (2, "Excavación, fundaciones y cisterna", (2, 7), ["Excavación a −1.50 (cisterna −3.10) con ademes", "Zapatas, pedestales, VA-1, VE-1 y SF-1", "Cisterna f'c 280 con prueba de 72 h"], "Visita 2: armado de fundaciones"),
    (3, "Planta baja y losa N+3.00", (7, 12), ["Columnas C-1 de PB (12 #7)", "Vigas y losa de vigueta y bovedilla apuntaladas", "Arranque de la escalera"], "Visitas 3 y 4: columnas y losa N+3.00"),
    (4, "Nivel 1 y losa N+6.00", (12, 17), ["Columnas de N1 con traslapes en la mitad central", "Vigas y losa N+6.00; reapuntalado del nivel inferior", "Escalera hasta N+6.00"], "Visita 5: losa N+6.00"),
    (5, "Nivel 2 y azotea N+9.00", (17, 22), ["Columnas de N2", "Vigas y losa de azotea (CV 350 kg/m²)", "Escalera hasta la azotea"], "Visita 6: losa de azotea"),
    (6, "Mampostería y pretiles", (13, 27), ["Bloque por nivel al retirar puntales", "Juntas de 2 cm con columnas y vigas (E-12)", "Pretiles con columnetas @2.00 m"], "Liberación por el supervisor, nivel por nivel"),
    (7, "Instalaciones, repellos e impermeabilización", (16, 34), ["Tuberías y pruebas a 150 psi antes de cerrar", "Repellos, afinados y cielos", "Membrana APP y prueba de inundación de 48 h"], "Visita 7: pruebas antes de cerrar cielos"),
    (8, "Acabados, exteriores y entrega", (28, 40), ["Pisos, carpintería, puertas y ventanas", "Pintura, artefactos, luminarias y jardín", "Limpieza, pruebas finales y planos como construido"], "Visita 8: recepción final"),
]
VISITS = [(1, 1, "Trazo y niveles", "Ejes, niveletas, NPT ±0.00 y cotas de desplante contra planos A-01 y E-02"),
          (2, 5, "Armado de fundaciones", "Fondo y tamaño de zapatas, parrillas, recubrimiento 7.5 cm, arranques de columnas, VA-1 y VE-1"),
          (3, 8, "Columnas de PB", "12 #7, estribos #4 @0.10 con ganchos 135°, traslapes en la mitad central, plomo"),
          (4, 11, "Losa N+3.00", "Puntales y contraflecha, apoyo de viguetas, malla, bastones, camisas (G-05), tuberías embebidas"),
          (5, 16, "Losa N+6.00", "Lo mismo que la visita 4 y reapuntalado del nivel inferior"),
          (6, 21, "Losa de azotea N+9.00", "Lo mismo que la visita 4, arranques de columnetas de pretil y dados de anclaje"),
          (7, 31, "Pruebas de instalaciones", "Prueba hidrostática 150 psi 2 h, drenajes con 3 m de columna, aislamiento eléctrico, antes de cerrar cielos"),
          (8, 40, "Recepción final", "Lista de pendientes, pruebas de equipos, planos como construido, manuales y garantías")]

# ------------------------------------------------------------------ geometría 3D (painter's algorithm)
def faces_of(geom, z0, z1):
    """Caras de un prisma vertical de cualquier polígono (con huecos): tapa superior completa + lados de todos los anillos."""
    out = []
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty or g.geom_type != "Polygon" or g.area < 1e-4: continue
        g = orient(g, 1.0)
        out.append(("cap", g, z1, (0, 0, 1)))
        for ring in [g.exterior] + list(g.interiors):
            P = list(ring.coords)[:-1]
            for (xa, ya), (xb, yb) in zip(P, P[1:] + P[:1]):
                L = math.hypot(xb - xa, yb - ya)
                if L < 1e-6: continue
                out.append(("side", [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], None, ((yb - ya) / L, -(xb - xa) / L, 0)))
    return out

def view(az=-38, el=30):
    v = (math.cos(math.radians(az + 180)), math.sin(math.radians(az + 180)))
    R = (v[1], -v[0]); ce, se_ = math.cos(math.radians(el)), math.sin(math.radians(el))
    def proj(p):
        x, y, z = p; d = x * v[0] + y * v[1]
        return (x * R[0] + y * R[1], z * ce + d * se_), d * ce - z * se_
    cam = (-v[0] * ce, -v[1] * ce, se_)
    return proj, cam

def render(ax, items, az=-38, el=30, lw=0.22, zo=2):
    """items: (geom, z0, z1, color, alpha). Dibuja con orden de profundidad; devuelve la extensión 2D."""
    proj, cam = view(az, el)
    Lgt = (-0.45, 0.35, 0.82); n_ = math.sqrt(sum(c * c for c in Lgt)); Lgt = [c / n_ for c in Lgt]
    polys = []
    for it_ in items:
        geom, z0, z1, col, alpha = it_[:5]; nocap = len(it_) > 5 and it_[5] == "nocap"
        for kind, data, zc, n in faces_of(geom, z0, z1):
            if kind == "cap" and nocap: continue
            if n[0] * cam[0] + n[1] * cam[1] + n[2] * cam[2] <= 1e-6: continue
            sh = 0.66 + 0.34 * max(0.0, n[0] * Lgt[0] + n[1] * Lgt[1] + n[2] * Lgt[2])
            rgb = [min(1, c * sh) for c in mcol.to_rgb(col)]
            if kind == "cap":
                rings = [list(data.exterior.coords)] + [list(r.coords) for r in data.interiors]
                verts, codes, dsum, nd = [], [], 0.0, 0
                for r in rings:
                    P = [proj((x, y, zc)) for x, y in r]
                    verts += [p[0] for p in P]; codes += [MPath.MOVETO] + [MPath.LINETO] * (len(P) - 2) + [MPath.CLOSEPOLY]
                    dsum += sum(p[1] for p in P); nd += len(P)
                polys.append((dsum / nd, ("path", verts, codes), rgb, alpha))
            else:
                P = [proj(p) for p in data]
                polys.append((sum(p[1] for p in P) / 4, ("poly", [p[0] for p in P]), rgb, alpha))
    xs, ys = [], []
    for depth, shape, rgb, alpha in sorted(polys, key=lambda t: -t[0]):
        if shape[0] == "path":
            ax.add_patch(PathPatch(MPath(shape[1], shape[2]), fc=rgb, ec="#4d4d4d", lw=lw, alpha=alpha, zorder=zo))
            xs += [p[0] for p in shape[1]]; ys += [p[1] for p in shape[1]]
        else:
            ax.add_patch(MPoly(shape[1], closed=True, fc=rgb, ec="#4d4d4d", lw=lw, alpha=alpha, zorder=zo))
            xs += [p[0] for p in shape[1]]; ys += [p[1] for p in shape[1]]
    return (min(xs), max(xs), min(ys), max(ys)) if xs else (0, 1, 0, 1), proj

def beam_geoms():
    out = []
    for a, b, pa, pb in m.beam_lines():
        bw, h = m.beam_sec(a, b)
        out.append((LineString([pa, pb]).buffer(bw / 2, cap_style=2), h))
    return out

ROOF = None
def roof_poly():
    global ROOF
    if ROOF is None: ROOF = Polygon(m.ENV).difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20))
    return ROOF

def stair_items(upto):
    S = m.ST; out = []
    core = box(S["xm0"], S["y0"], S["xm1"], S["y1"])
    tops = {3: 3.0, 4: 6.0, 5: 9.0}
    zt = tops.get(min(upto, 5), 0.0) if upto >= 3 else 0.0
    if zt > 0: out.append((core, 0.0, zt))
    for k, base in enumerate((0.0, 3.0, 6.0)):
        if base + 3.0 > zt + 1e-6: continue
        land = box(S["x0"], S["y1"], S["x1"], S["y2"])
        out.append((land, base + 1.588 - 0.15, base + 1.588))
        for i in range(4):                                         # tramos como escalonado simplificado
            y0 = S["y0"] + i * (S["y1"] - S["y0"]) / 4; y1 = y0 + (S["y1"] - S["y0"]) / 4
            out.append((box(S["x0"], y0, S["xm0"], y1), base + 1.588 * (i + 1) / 4 - 0.18, base + 1.588 * (i + 1) / 4))
            out.append((box(S["xm1"], S["y1"] - (i + 1) * (S["y1"] - S["y0"]) / 4, S["x1"], S["y1"] - i * (S["y1"] - S["y0"]) / 4),
                        base + 1.588 + 1.412 * (i + 1) / 4 - 0.18, base + 1.588 + 1.412 * (i + 1) / 4))
    return out

def phase_items(ph):
    """Elementos visibles al terminar la fase ph; los de la fase ph van en el color de acento."""
    it = []
    def add(g, z0, z1, kind, p, alpha=1.0):
        if p > ph: return
        it.append((g, z0, z1, ACC if p == ph and kind not in ("fence", "box", "green") else COL[kind], alpha))
    lot = m.LOTP
    if ph <= 7:                                                      # tapial y caseta-bodega
        fence = LineString([(0.0, 0.0), (26.11, 0.0), (28.08, 8.72)]).buffer(0.06, cap_style=2)
        add(fence, 0.0, 2.2, "fence", 1)
        add(box(15.15, 7.85, 16.95, 10.65), 0.0, 2.5, "box", 1)
    if ph == 2:                                                      # fundaciones y cisterna (solo en su fase)
        for f in m.footings():
            z1 = -1.50 + {"Z-1": 0.40, "Z-2": 0.45, "Z-3": 0.40, "Z-4": 0.45, "Z-5": 0.50, "Z-6": 0.50, "ZC": 0.50, "ZE": 0.25}.get(f["type"], 0.45)
            add(f["poly"], -1.50, z1, "zap", 2)
        for c in m.COLUMNS:
            add(box(c["x"] - 0.275, c["y"] - 0.35, c["x"] + 0.275, c["y"] + 0.35), -1.05, 0.0, "zap", 2)
        cist = box(8.50, 7.55, 11.15, 10.00)                         # Rev. L: cisterna bajo el jardín poniente
        add(cist.difference(cist.buffer(-0.15, join_style=2)), -2.6, 0.0, "conc", 2)
    if ph >= 3:
        add(m.FLOOR, -0.10, 0.0, "conc", 3, 1.0)
    levels = [(3, 0.0, 3.0), (4, 3.0, 6.0), (5, 6.0, 9.0)]
    for p, z0, z1 in levels:
        for c in m.COLUMNS:
            add(m.col_poly(c), z0 if z0 > 0 else -0.40, z1, "conc", p)
        for g, h in beam_geoms():
            add(g, z1 - h, z1, "conc", p)
        slab = m.FLOOR if z1 < 9 else roof_poly()
        add(slab, z1 - 0.25, z1, "conc", p, 0.92 if p == ph else 1.0)
    for g, z0, z1 in stair_items(ph):
        it.append((g, z0, z1, ACC if (3 <= ph <= 5 and z1 > {3: 0, 4: 3.0, 5: 6.0}[ph]) else COL["conc"], 1.0))
    # mampostería (fase 6) y acabados de muros (fase 7 en adelante)
    if ph >= 6:
        kind = "block" if ph == 6 else "finish"
        for lv, z0 in (("PB", 0.0), ("N1", 3.0), ("N2", 6.0)):
            add(m.ext_walls(lv).buffer(0), z0, z0 + 2.75, kind, 6)
            add(m.int_walls(lv, with_doors=False).buffer(0), z0, z0 + 2.75, kind, 6)
        add(m.EXTRING.buffer(0), 9.0, m.Z_PRETIL, kind, 6)
    if ph >= 7:
        add(m.INT.difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20)).buffer(0), 9.0, 9.06, "memb", 7)
    if ph >= 8:
        g = m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
        add(g, 0.0, 0.04, "green", 8)
        for (x0, y0, x1, y1) in m.PERGOLAS:
            for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                add(box(px - 0.06, py - 0.06, px + 0.06, py + 0.06), 9.06, m.Z_PERG - 0.2, "wood", 8)
            for k in range(9):
                yy = y0 + (y1 - y0) * k / 8
                add(box(x0 - 0.1, yy - 0.025, x1 + 0.1, yy + 0.025), m.Z_PERG - 0.2, m.Z_PERG, "wood", 8)
    return it

def draw_lot(ax, proj):
    P = [proj((x, y, 0.0))[0] for x, y in m.LOT]
    ax.add_patch(MPoly(P, closed=True, fc="#efede8", ec="#9a9a9a", lw=0.4, ls=(0, (4, 2)), zorder=1))

# ------------------------------------------------------------------ F-02
def F02(pdf):
    global EXT
    import matplotlib.pyplot as _plt
    _f = _plt.figure(); _a = _f.add_subplot(111)
    proj0, _ = view()
    e8, _ = render(_a, phase_items(8)); e2, _ = render(_a, phase_items(2))
    LP = [proj0((x, y, 0.0))[0] for x, y in m.LOT]
    EXT = (min([e8[0], e2[0]] + [p[0] for p in LP]), max([e8[1], e2[1]] + [p[0] for p in LP]), min([e8[2], e2[2]] + [p[1] for p in LP]), max([e8[3], e2[3]] + [p[1] for p in LP]))
    _plt.close(_f)
    fig, fr = page("F-02", "Secuencia constructiva por fases", "Sin escala")
    W, H = 4.0, 4.55
    for k, (n, t, (w0, w1), tasks, hold) in enumerate(PHASES):
        col, row = k % 4, k // 4
        x0 = 0.55 + col * (W + 0.05); y0 = 10.62 - (row + 1) * H
        ax = fig.add_axes([(x0 + 0.05) / PW, (y0 + 1.40) / PH, (W - 0.15) / PW, (H - 2.05) / PH]); ax.axis("off"); ax.set_aspect("equal")
        proj, _ = view()
        draw_lot(ax, proj)
        ext, _ = render(ax, phase_items(n))
        ax.set_xlim(EXT[0] - 0.6, EXT[1] + 0.6); ax.set_ylim(EXT[2] - 0.6, EXT[3] + 0.6)
        if n == 1:                                               # trazo: ejes sobre el terreno
            for xg in (3.95, 7.95, 11.55, 14.45, 18.05, 21.70):
                a, b = proj((xg, 0.6, 0.0))[0], proj((xg, 12.0, 0.0))[0]
                ax.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=3)
            for yg in (1.15, 6.60):
                a, b = proj((0.3, yg, 0.0))[0], proj((26.5, yg, 0.0))[0]
                ax.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.5, ls=(0, (6, 2, 1, 2)), zorder=3)
        # rótulo de la fase
        fr.add_patch(Rectangle((x0, y0 + 0.08), W - 0.08, H - 0.12, fc="none", ec="#c8c8c8", lw=0.5))
        fr.add_patch(Circle((x0 + 0.30, y0 + H - 0.32), 0.19, fc=INK, ec="none"))
        fr.text(x0 + 0.30, y0 + H - 0.32, str(n), fontsize=9, color="white", ha="center", va="center", fontweight="bold")
        fr.text(x0 + 0.58, y0 + H - 0.26, t.upper(), fontsize=6.6, fontweight="bold", va="center")
        fr.text(x0 + 0.58, y0 + H - 0.45, f"Semanas {w0} a {w1}", fontsize=5.6, color=INK2, va="center")
        yy = y0 + 1.30
        for s in tasks:
            fr.text(x0 + 0.14, yy, "•  " + s, fontsize=5.2, va="center"); yy -= 0.19
        fr.add_patch(Rectangle((x0 + 0.12, yy - 0.10), 0.10, 0.10, fc="white", ec=ACC, lw=0.8))
        fr.text(x0 + 0.30, yy - 0.05, hold, fontsize=5.2, va="center", color="#9a3d12", fontweight="bold")
    # leyenda
    yl = 1.50
    fr.add_patch(Rectangle((0.6, yl - 0.06), 0.30, 0.12, fc=ACC, ec="#4d4d4d", lw=0.3)); fr.text(1.0, yl, "Elementos que se ejecutan en la fase", fontsize=5.4, va="center")
    fr.add_patch(Rectangle((3.6, yl - 0.06), 0.30, 0.12, fc=COL["conc"], ec="#4d4d4d", lw=0.3)); fr.text(4.0, yl, "Concreto ya ejecutado", fontsize=5.4, va="center")
    fr.add_patch(Rectangle((5.8, yl - 0.06), 0.30, 0.12, fc=COL["block"], ec="#4d4d4d", lw=0.3)); fr.text(6.2, yl, "Bloque sin repellar", fontsize=5.4, va="center")
    fr.add_patch(Rectangle((7.8, yl - 0.06), 0.30, 0.12, fc=COL["finish"], ec="#4d4d4d", lw=0.3)); fr.text(8.2, yl, "Muro repellado y pintado", fontsize=5.4, va="center")
    fr.add_patch(Rectangle((10.1, yl - 0.06), 0.30, 0.12, fc=COL["fence"], ec="#4d4d4d", lw=0.3)); fr.text(10.5, yl, "Tapial y caseta provisionales (F-01)", fontsize=5.4, va="center")
    fr.text(13.4, yl, "Isométricos desde el sureste, sin escala. Las fases 6 a 8 se traslapan con la estructura (F-03).", fontsize=5.2, va="center", color=INK2)
    save(pdf, fig)

# ------------------------------------------------------------------ F-03 cronograma, flujo de caja y puntos de espera
ACTS = [  # (nombre, semana inicio, semana fin, grupo, partidas del presupuesto con fracción)
    ("Preliminares, tapial y trazo", 1, 2, 0, {"1.1": 1.0}),
    ("Excavación y rellenos", 2, 4, 0, {"1.2": 1.0, "5.4c": 1.0, "5.4d": 0.5}),
    ("Fundaciones y cisterna", 3, 7, 0, {"2.1": 1.0, "2.7": 1.0, "2.7b": 1.0}),
    ("Columnas, vigas y losa N+3.00", 7, 12, 0, {"2.2": 1 / 3, "2.3": 0.5, "2.5": 0.5}),
    ("Columnas, vigas y losa N+6.00", 12, 17, 0, {"2.2": 1 / 3, "2.3": 0.5, "2.5": 0.5}),
    ("Columnas, vigas y losa de azotea", 17, 22, 0, {"2.2": 1 / 3, "2.4": 1.0, "2.8": 1.0}),
    ("Escalera común", 10, 24, 0, {"2.6": 1.0}),
    ("Mampostería y pretiles", 13, 27, 1, {"3.1": 1.0, "3.2": 1.0}),
    ("Impermeabilización y prueba", 24, 27, 1, {"4.1": 1.0, "4.2": 1.0}),
    ("Instalaciones hidrosanitarias", 16, 33, 2, {"8.1": 1.0, "8.1b": 1.0, "8.2": 1.0, "8.3": 1.0, "8.4": 1.0, "8.4b": 1.0, "8.5": 1.0}),
    ("Instalaciones eléctricas", 16, 35, 2, {"9.1": 1.0, "9.1b": 1.0, "9.2": 1.0, "9.4": 1.0}),
    ("Repellos y afinados", 22, 32, 3, {"3.3": 0.6, "3.4": 0.6, "3.5": 1.0}),
    ("Cielos", 28, 33, 3, {"4.4": 1.0, "4.5": 1.0}),
    ("Pisos y enchapes", 30, 36, 3, {"5.1": 1.0, "5.2": 1.0, "5.3": 1.0, "5.4": 1.0, "5.4b": 1.0, "5.4d": 0.5, "5.5": 1.0}),
    ("Puertas, ventanas y herrería", 30, 37, 3, {"6.1": 1, "6.2": 1, "6.3": 1, "6.4": 1, "6.5": 1, "6.5b": 1, "6.5c": 1, "6.6": 1, "6.7": 1, "6.7b": 1, "6.8": 1, "6.9": 1, "6.10": 1, "6.11": 1}),
    ("Muebles, artefactos y luminarias", 34, 38, 3, {"7.1": 1, "7.1b": 1, "7.1c": 1, "7.1d": 1, "7.1e": 1, "7.1f": 1, "7.1g": 1, "7.1h": 1, "9.3b": 1, "7.2": 1, "7.3": 1, "7.4": 1, "7.5": 1, "7.5b": 1, "7.6": 1, "9.3": 1}),
    ("Pintura", 33, 39, 3, {"3.3": 0.4, "3.4": 0.4}),
    ("Exteriores, tapias, jardín y velas de sombra", 35, 39, 3, {"10.1": 1.0, "10.1b": 1.0, "10.2": 1.0, "4.3b": 1.0}),
    ("Limpieza, pruebas y entrega", 39, 40, 3, {"10.3": 1.0, "1.3": 1.0}),
]
GROUPS = [("Obra gris", BLUE), ("Mampostería y techo", "#c0582a"), ("Instalaciones", "#2f8f83"), ("Acabados", "#c9962b")]

def budget(path=rutas.XLSX):
    """Partidas y resumen del presupuesto (valores calculados)."""
    import openpyxl, os
    if not os.path.exists(path): path = path.replace("RevL", "RevK")
    wb = openpyxl.load_workbook(path, data_only=True)
    items = {}
    for r in wb["Presupuesto"].iter_rows(min_row=5, values_only=True):
        if r[1] and isinstance(r[6], (int, float)): items[str(r[1])] = float(r[6])
    res = {}
    for r in wb["Resumen"].iter_rows(values_only=True):
        if r and isinstance(r[0], str) and len(r) > 1 and isinstance(r[1], (int, float)): res[r[0]] = float(r[1])
    sup = {}
    for r in wb["Supuestos"].iter_rows(values_only=True):
        if r and isinstance(r[0], str) and len(r) > 1 and isinstance(r[1], (int, float)): sup[r[0]] = float(r[1])
    return items, res, sup

def cashflow():
    items, res, sup = budget()
    ind = sup.get("Indirectos y utilidad del contratista", 0.18); iva = sup.get("Tasa de IVA", 0.13) * sup.get("¿Contratista cotiza con IVA aparte? (1 = sí, 0 = no)", 1)
    k = (1 + ind) * (1 + iva)
    weekly = [0.0] * 41
    used = {}
    for name, w0, w1, g, parts in ACTS:
        amt = sum(items.get(c, 0.0) * f for c, f in parts.items())
        for c, f in parts.items(): used[c] = used.get(c, 0.0) + f
        for w in range(w0, w1 + 1): weekly[w] += amt * k / (w1 - w0 + 1)
    months = [sum(weekly[1 + 4 * i: 5 + 4 * i]) for i in range(10)]
    pre = sum(v for kk, v in res.items() if kk.startswith("Diseño") or kk.startswith("Permisos") or kk.startswith("Estudio"))
    missing = {c: v for c, v in items.items() if v > 0 and abs(used.get(c, 0.0) - 1.0) > 1e-6}
    return months, pre, res, missing

def F03(pdf):
    fig, fr = page("F-03", "Cronograma, flujo de caja y puntos de espera", "Sin escala")
    # ---------------- Gantt
    gx0, gx1, gy1 = 3.55, 16.35, 10.45
    wk = (gx1 - gx0) / 40.0
    rh = 0.215
    fr.text(0.6, gy1 + 0.08, "CRONOGRAMA DE OBRA (40 SEMANAS)", fontsize=7.2, fontweight="bold", va="bottom")
    for i in range(10):                                            # meses de obra de 4 semanas
        xa = gx0 + i * 4 * wk
        fr.add_patch(Rectangle((xa, gy1 - 0.20), 4 * wk, 0.20, fc="#f2f2f2" if i % 2 == 0 else "white", ec="#bdbdbd", lw=0.3))
        fr.text(xa + 2 * wk, gy1 - 0.10, f"Mes {i + 1}", fontsize=5.4, ha="center", va="center", color=INK)
    for w in range(40):
        xa = gx0 + w * wk
        fr.text(xa + wk / 2, gy1 - 0.30, str(w + 1), fontsize=3.9, ha="center", va="center", color=INK2)
    y = gy1 - 0.42
    rows_y = []
    for idx, (name, w0, w1, g, parts) in enumerate(ACTS):
        yc = y - rh / 2
        if idx % 2 == 0: fr.add_patch(Rectangle((0.6, y - rh), gx1 - 0.6, rh, fc="#fafafa", ec="none", zorder=0))
        fr.text(0.66, yc, name, fontsize=5.4, va="center", color=INK)
        fr.add_patch(FancyBboxPatch((gx0 + (w0 - 1) * wk + 0.01, yc - 0.06), (w1 - w0 + 1) * wk - 0.02, 0.12, boxstyle="round,pad=0,rounding_size=0.03",
                                    fc=GROUPS[g][1], ec="none", zorder=3))
        rows_y.append(yc); y -= rh
    # hitos: visitas del ingeniero
    yc = y - rh / 2
    fr.add_patch(Rectangle((0.6, y - rh), gx1 - 0.6, rh, fc="#fff4ec", ec="none", zorder=0))
    fr.text(0.66, yc, "Puntos de espera (visitas del ingeniero)", fontsize=5.4, va="center", color="#9a3d12", fontweight="bold")
    for n, w, t, _ in VISITS:
        xc = gx0 + (w - 0.5) * wk
        fr.add_patch(RegularPolygon((xc, yc), 4, radius=0.075, fc=INK, ec="white", lw=0.6, zorder=4))
        fr.text(xc + (0.10 if n < 8 else -0.10), yc, f"V{n}", fontsize=4.8, ha=("left" if n < 8 else "right"), va="center", color=INK, fontweight="bold")
    y -= rh
    for w in range(0, 41, 4):
        fr.plot([gx0 + w * wk] * 2, [y, gy1 - 0.40], color="#d0d0d0", lw=0.35, zorder=1)
    fr.plot([gx0, gx1], [y, y], color="#999", lw=0.4)
    # leyenda de grupos
    lx = 0.66
    for name, c in GROUPS:
        fr.add_patch(FancyBboxPatch((lx, y - 0.24), 0.28, 0.10, boxstyle="round,pad=0,rounding_size=0.03", fc=c, ec="none"))
        fr.text(lx + 0.36, y - 0.19, name, fontsize=5.2, va="center"); lx += 1.55
    fr.add_patch(RegularPolygon((lx + 0.12, y - 0.19), 4, radius=0.06, fc=INK, ec="white", lw=0.5)); fr.text(lx + 0.26, y - 0.19, "Visita del ingeniero: no se cuela ni se cierra sin su liberación firmada en bitácora", fontsize=5.2, va="center")
    ytop2 = y - 0.50
    # ---------------- flujo de caja (dos gráficos: mensual y acumulado; sin doble eje)
    months, pre, res, missing = cashflow()
    if missing:
        import dr as _dr; _dr.ISSUES.append(("F-03", "partidas del presupuesto sin programar", sorted(missing)))
    total_con = sum(months)
    cum = []; acc = 0.0
    for v in months: acc += v; cum.append(acc)
    labels = ["Previo"] + [f"M{i + 1}" for i in range(10)]
    vals = [pre] + months
    axb = fig.add_axes([0.95 / PW, (ytop2 - 1.75) / PH, 7.3 / PW, 1.35 / PH])
    xs = list(range(len(vals)))
    axb.bar(xs, [v / 1000 for v in vals], width=0.66, color=[INK2] + [BLUE] * 10, edgecolor="white", linewidth=0.8, zorder=3)
    for spine in ("top", "right", "left"): axb.spines[spine].set_visible(False)
    axb.spines["bottom"].set_color("#999"); axb.spines["bottom"].set_linewidth(0.5)
    axb.tick_params(axis="both", labelsize=5.0, colors=INK2, length=0); axb.set_xticks(xs); axb.set_xticklabels(labels)
    axb.yaxis.grid(True, color="#e3e3e3", lw=0.5, zorder=0); axb.set_axisbelow(True)
    axb.set_ylabel("miles de US$", fontsize=5.2, color=INK2)
    imax = max(range(1, len(vals)), key=lambda i: vals[i])
    for i in (0, imax):
        axb.text(i, vals[i] / 1000 + max(vals) / 1000 * 0.04, f"{vals[i] / 1000:,.0f}", fontsize=5.0, ha="center", va="bottom", color=INK)
    fr.text(0.95, ytop2 - 0.10, "FLUJO DE CAJA MENSUAL (CONSTRUCCIÓN CON INDIRECTOS E IVA)", fontsize=6.4, fontweight="bold", va="top")
    axc = fig.add_axes([0.95 / PW, (ytop2 - 3.25) / PH, 7.3 / PW, 1.12 / PH])
    axc.plot(range(1, 11), [c / 1000 for c in cum], color=BLUE, lw=1.4, marker="o", ms=3.2, mfc=BLUE, mec="white", mew=0.6, zorder=3)
    axc.set_xlim(-0.5, 10.5); axc.set_xticks(range(0, 11)); axc.set_xticklabels(labels)
    for spine in ("top", "right", "left"): axc.spines[spine].set_visible(False)
    axc.spines["bottom"].set_color("#999"); axc.spines["bottom"].set_linewidth(0.5)
    axc.tick_params(axis="both", labelsize=5.0, colors=INK2, length=0)
    axc.yaxis.grid(True, color="#e3e3e3", lw=0.5, zorder=0); axc.set_axisbelow(True); axc.set_ylabel("miles de US$", fontsize=5.2, color=INK2)
    axc.set_ylim(0, total_con / 1000 * 1.12)
    for i in (4, 9):
        axc.text(i + 1, cum[i] / 1000 + total_con / 1000 * 0.05, f"{cum[i] / 1000:,.0f} ({cum[i] / total_con * 100:.0f} %)", fontsize=5.0, ha="center", va="bottom", color=INK)
    fr.text(0.95, ytop2 - 1.98, "COSTO ACUMULADO DE CONSTRUCCIÓN (CURVA S)", fontsize=6.4, fontweight="bold", va="top")
    imp = next((v for kk, v in res.items() if kk.startswith("Imprevistos")), 0.0)
    tot = next((v for kk, v in res.items() if kk.startswith("TOTAL")), 0.0)
    notes(fr, 0.95, ytop2 - 3.48, [
        f"Construcción US${total_con:,.0f} repartida por semanas según las partidas del presupuesto; previo (diseño, permisos y estudios) US${pre:,.0f}; "
        f"imprevistos US${imp:,.0f} como reserva no programada. Total del proyecto US${tot:,.0f}.",
    ], fs=5.0, width=150)
    # ---------------- puntos de espera
    tx = 8.75
    fr.text(tx, ytop2 - 0.10, "PUNTOS DE ESPERA — LISTA DEL PROPIETARIO-SUPERVISOR", fontsize=6.4, fontweight="bold", va="top")
    rows = [["V", "Sem.", "Etapa", "Qué se revisa antes de liberar", "Firma"]]
    for n, w, t, d in VISITS: rows.append([f"V{n}", str(w), t, d, "Ing. + prop."])
    yb = table(fr, tx, ytop2 - 0.30, [0.3, 0.38, 1.35, 4.95, 0.62], rows, fs=4.9, rh=0.155, wrap=[None, None, 24, 92, None], align=["c", "c", "l", "l", "c"])
    notes(fr, tx, yb - 0.12, [
        "Semana 1 = inicio de obra, con permisos de OPAMSS, ANDA y AES ya aprobados (el trámite no está en el cronograma).",
        "Si la estructura cae en la época lluviosa (mayo a octubre), colar por la mañana y tener plástico para cubrir el concreto fresco.",
        "El supervisor registra en bitácora cada liberación con fecha, fotos y firma; sin esa firma no se pide el concreto.",
    ], fs=5.0, width=110)
    save(pdf, fig)


def street_section(ax):
    """Corte por el Pje. Quinta Amalia durante la estructura: andamio con malla, bandeja peatonal, tapial y bomba de concreto (coordenada = y del plano)."""
    import ent
    rect(ax, -9.0, -0.25, -1.5, -0.10, fc="#5d6166", ec="none", z=1)                         # calle
    rect(ax, -1.5, -0.25, 0.0, 0.0, fc="#c9c5bd", ec="#777", lw=0.3, z=1)                    # acera
    ent.earth(ax, 0.0, 7.2, 0.0, d=0.35, heavy=1.2)
    line(ax, [(-9.0, -0.10), (-1.5, -0.10), (-1.5, 0.0), (0.0, 0.0)], lw=1.2, z=6)
    # edificio en obra gris
    for z in (3.0, 6.0, 9.0):
        rect(ax, 0.32, z - 0.25, 7.2, z, fc="#262626", ec="k", lw=0.4, z=4)
        rect(ax, 0.85, z - 0.50, 1.45, z, fc="#262626", ec="k", lw=0.4, z=4)                  # viga eje A
    rect(ax, 0.95, 0.0, 1.35, 9.0, fc="#262626", ec="k", lw=0.4, z=4)                          # columna eje A
    rect(ax, 6.40, 0.0, 6.80, 9.0, fc="none", ec="#555", lw=0.4, ls=(0, (3, 2)), z=3)         # columna eje B (detrás)
    rect(ax, 0.32, 9.0, 0.47, 10.30, fc="white", ec="k", lw=0.4, z=4, hatch="////")            # pretil
    for z in (3.0, 6.0):                                                                         # puntales y baranda de borde
        for yy in (2.2, 3.4, 4.6, 5.8): line(ax, [(yy, z - 3.0 + 0.0), (yy, z - 0.25)], c="#9a3d12", lw=0.5, z=3)
    for z in (3.0, 6.0, 9.0): line(ax, [(0.40, z), (0.40, z + 1.0)], c="#2e7d32", lw=0.8, z=5); line(ax, [(0.40, z + 1.0), (0.80, z + 1.0)], c="#2e7d32", lw=0.8, z=5)
    # andamio con malla y bandeja de protección
    for yy in (-0.95, -0.05):
        line(ax, [(yy, 0.0), (yy, 10.9)], c="#555", lw=0.6, z=5)
    for z in [k * 2.0 for k in range(1, 6)] + [10.9]:
        line(ax, [(-0.95, z), (-0.05, z)], c="#555", lw=0.5, z=5)
    rect(ax, -1.02, 0.0, -0.95, 10.9, fc="#9fc5a0", ec="none", z=5.2, alpha=0.7)
    line(ax, [(-0.95, 2.6), (-2.45, 3.6)], c="#c0582a", lw=1.2, z=6)                            # bandeja
    rect(ax, -1.45, 2.2, -0.05, 2.30, fc="#c0582a", ec="none", z=6)                              # techo de pasarela
    line(ax, [(0.0, 0.0), (0.0, 2.2)], c="#4a4f55", lw=1.6, z=6)                                # tapial
    ent.person(ax, -0.75, -0.0, kind=1, c="#6d6d6d")
    ent.person(ax, -0.55, 6.0, kind=0, c="#6d6d6d")
    # bomba de concreto y pluma
    rect(ax, -8.8, 0.25, -4.2, 2.6, fc="white", ec="#1f5fa8", lw=0.6, z=5)
    rect(ax, -4.2, 0.25, -3.2, 2.2, fc="white", ec="#1f5fa8", lw=0.6, z=5)
    for yy in (-8.0, -6.6, -4.7): ax.add_patch(Circle((yy, 0.25), 0.45, fc="white", ec="#1f5fa8", lw=0.6, zorder=6))
    line(ax, [(-6.0, 2.6), (-3.8, 8.6), (1.8, 11.4), (4.2, 10.0), (4.2, 9.4)], c="#1f5fa8", lw=1.4, z=7)
    line(ax, [(-8.8, 0.0), (-9.0, -0.10)], c="#1f5fa8", lw=0.8, z=6)
    for yy in (-2.2, -2.7): ax.add_patch(MPoly([(yy - 0.15, -0.10), (yy + 0.15, -0.10), (yy, 0.55)], closed=True, fc="#f47230", ec="none", zorder=6))
    leader(ax, (-1.2, 3.25), (-4.4, 5.4), "bandeja de protección", fs=4.6)
    leader(ax, (-0.98, 8.0), (-3.4, 10.4), "andamio con malla", fs=4.6)
    leader(ax, (-0.8, 2.25), (-2.6, 4.6), "pasarela peatonal cubierta", fs=4.6)
    leader(ax, (-6.0, 1.6), (-6.4, 4.4), "bomba de concreto", fs=4.6, c="#1f5fa8")
    leader(ax, (2.2, 1.6), (3.0, 2.25), "puntales", fs=4.6, c="#9a3d12")
    leader(ax, (0.40, 9.6), (1.9, 9.6), "baranda provisional h 1.00", fs=4.6, c="#2e7d32")
    leader(ax, (0.0, 1.4), (1.6, 0.55), "tapial h 2.20", fs=4.6)
    txt(ax, -5.4, -0.55, "PJE. QUINTA AMALIA", fs=4.8, style="italic", color="#555")
    txt(ax, -0.75, -0.55, "acera", fs=4.4, color="#555")

# ------------------------------------------------------------------ F-01 logística de obra
def site_base(ax):
    lot = m.LOTP
    shp(ax, lot, fc="#fbfaf7", ec="none", z=0)
    plans.draw_lot(ax, fade=False)
    # calles y acera (referenciales)
    rect(ax, -1.5, -4.2, 29.5, -0.30, fc="#e6e6e6", ec="none", z=0)
    line(ax, [(-1.5, -0.30), (26.0, -0.30)], c="#777", lw=0.4, z=1)
    txt(ax, 5.0, -2.6, "PJE. QUINTA AMALIA", fs=5.4, style="italic", color="#555")
    ax.add_patch(MPoly([(26.11, 0.0), (28.08, 8.72), (30.5, 8.72), (30.5, -4.2), (26.11, -4.2)], closed=True, fc="#e6e6e6", ec="none", zorder=0))
    txt(ax, 29.2, 4.5, "AV. SANTIAGO", fs=5.4, rot=77.3, style="italic", color="#555")

def tapial(ax):
    pts = [(0.0, 0.0), (26.11, 0.0), (28.08, 8.72)]
    line(ax, pts, c="#4a4f55", lw=1.6, z=6)
    # portón vehicular y acceso peatonal (huecos en el tapial)
    for a, b, t in ((16.5, 20.5, "portón 4.00"), (12.45, 13.55, "peatonal")):
        line(ax, [(a, 0.0), (b, 0.0)], c="white", lw=2.2, z=6.1)
        line(ax, [(a, 0.0), (a, -0.35)], c="#4a4f55", lw=0.6, z=6.2); line(ax, [(b, 0.0), (b, -0.35)], c="#4a4f55", lw=0.6, z=6.2)
        txt(ax, (a + b) / 2, -0.62, t, fs=4.0, color="#333")

def tag(ax, x, y, n, c="#1c1c1c"):
    ax.add_patch(Circle((x, y), 0.34, fc=c, ec="white", lw=0.6, zorder=12))
    txt(ax, x, y, str(n), fs=4.6, color="white", bold=True, z=13)

NAMES = {2: "caseta-bodega", 3: "sanitario", 4: "banco de varilla", 5: "arena y grava", 6: "concretera y agua", 7: "escombros", 8: "tablero provisional", 9: "tierra de relleno",
         10: "bomba y camiones", 11: "andamio con bandeja de protección", 12: "acopio bajo losa", 13: "malacate", 14: "bodega de acabados", 15: "corte de cerámica", 16: "pintura y solventes", 17: "oficina de obra"}
def zone(ax, g, n, fc, ec, hatch=None, label_at=None, side="b", name=None):
    shp(ax, g, fc=fc, ec=ec, lw=0.6, z=7, hatch=hatch)
    c = label_at or (g.centroid.x, g.centroid.y)
    tag(ax, c[0], c[1], n)
    t = name or NAMES.get(n)
    if t and side:
        dx, dy, ha = {"b": (0, -0.72, "center"), "t": (0, 0.72, "center"), "r": (0.50, 0, "left"), "l": (-0.50, 0, "right")}[side]
        ax.text(c[0] + dx, c[1] + dy, t, fontsize=3.5, ha=ha, va="center", zorder=14, color="#222", bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))

def safety(ax, ext=(), bot=(), pr=None):
    """Extintores (E), botiquín (+) y punto de reunión (PR)."""
    for (x, y) in ext:
        ax.add_patch(Rectangle((x - 0.24, y - 0.24), 0.48, 0.48, fc="#c62828", ec="white", lw=0.5, zorder=15)); ax.text(x, y, "E", fontsize=3.4, color="white", ha="center", va="center", zorder=16, fontweight="bold")
    for (x, y) in bot:
        ax.add_patch(Rectangle((x - 0.24, y - 0.24), 0.48, 0.48, fc="#2e7d32", ec="white", lw=0.5, zorder=15)); ax.text(x, y, "+", fontsize=4.6, color="white", ha="center", va="center", zorder=16, fontweight="bold")
    if pr:
        ax.add_patch(Circle(pr, 0.42, fc="#2e7d32", ec="white", lw=0.6, zorder=15)); ax.text(pr[0], pr[1], "PR", fontsize=3.4, color="white", ha="center", va="center", zorder=16, fontweight="bold")

LOGI = [  # n, descripción, medida / nota
    (1, "Tapial de lámina h 2.20 con portón vehicular de 4.00 m y acceso peatonal", "rótulo de obra y permisos visibles"),
    (2, "Caseta-bodega de lámina con oficina, extintor de 10 lb y botiquín", "1.80 × 2.80 m, en el patio"),
    (3, "Sanitario portátil", "1.20 × 1.20 m"),
    (4, "Banco de armado de varilla (acero habilitado por el proveedor)", "1.20 × 3.00 m"),
    (5, "Acopio de arena y grava en bunkers de bloque", "2 × 1.40 × 2.00 m"),
    (6, "Concretera, tanque de agua de 1,100 L y lavado de herramienta", "con trampa de sedimentos"),
    (7, "Contenedor de escombros, retiro semanal", "2.00 × 2.40 m"),
    (8, "Tablero eléctrico provisional con GFCI y acometida de agua", "en la esquina, cerca del futuro centro de medición"),
    (9, "Acopio de tierra para rellenos, cubierto con plástico", "solo material aprobado"),
    (10, "Bomba de concreto y fila de camiones en el Pje. Quinta Amalia", "permiso municipal y banderilleros"),
    (11, "Andamio perimetral con malla y bandeja de protección peatonal", "fachadas sur y oriente"),
    (12, "Acopio de bloque, encofrados y varilla bajo la losa N+3.00", "en los cajones E-1 a E-3"),
    (13, "Malacate de 500 kg para subir materiales", "en el patio, al oriente de la escalera (no sobre la cisterna)"),
    (14, "Bodega de acabados con llave: cerámica, puertas, artefactos y luminarias", "bodegas 3 a 5 de planta baja"),
    (15, "Mesa de corte de cerámica con agua y trampa de lodos", "cajón E-1"),
    (16, "Área de pintura y solventes, ventilada y con extintor", "cajón E-2; sin fumar ni chispas"),
    (17, "Oficina de obra y planos, al desmontar la caseta del patio", "bodega 1"),
]

def F01(pdf):
    fig, fr = page("F-01", "Logística de obra: organización del sitio por fase", "1:200")
    fp = m.FLOOR
    XL, YL = (-1.5, 30.5), (-4.0, 13.6)
    # ---------------- fase A: fundaciones
    ax = sax(fig, 0.55, 6.55, XL, YL, 200)
    site_base(ax)
    for f in m.footings(): shp(ax, f["poly"], fc="#e7e1d6", ec="#9c8f7b", lw=0.4, z=3, ls=(0, (3, 1.5)))
    shp(ax, box(8.40, 7.45, 11.25, 10.10), fc="#e7e1d6", ec="#9c8f7b", lw=0.4, z=3, ls=(0, (3, 1.5)))          # excavación de la cisterna (jardín poniente)
    shp(ax, fp, fc="none", ec="#bdbdbd", lw=0.4, z=2, ls=(0, (6, 3)))
    tapial(ax)
    zone(ax, box(15.15, 7.85, 16.95, 10.65), 2, "#cfd8e2", "#4a5866", side="r")
    zone(ax, box(9.0, 10.75, 10.2, 11.95), 3, "#cfd8e2", "#4a5866", side="r")
    zone(ax, box(4.45, 3.15, 7.45, 4.35), 4, "#f6d9c7", "#9a3d12")
    zone(ax, box(18.55, 2.65, 21.25, 4.65), 5, "#efe3c2", "#8a6d1e", hatch="..")
    zone(ax, box(14.95, 2.65, 17.55, 4.85), 6, "#d7ebf4", "#2c6e91", side="t")
    zone(ax, box(22.15, 2.65, 24.15, 5.05), 7, "#dcdcdc", "#555", side="t")
    zone(ax, box(23.6, 0.25, 24.5, 0.85), 8, "#fff2b3", "#8a6d1e", side="l")
    zone(ax, box(8.45, 2.65, 11.05, 4.95), 9, "#e8dcc8", "#8c7a5b", hatch="////", side="t")
    tag(ax, 3.0, -0.95, 1)
    arrow(ax, (18.5, -3.4), (18.5, -0.5), lw=0.8, c="#1f5fa8"); txt(ax, 18.9, -3.0, "camiones", fs=4.2, ha="left", color="#1f5fa8")
    arrow(ax, (13.0, -2.0), (13.0, -0.4), lw=0.6, c="#2e7d32"); txt(ax, 13.3, -1.7, "personal", fs=4.2, ha="left", color="#2e7d32")
    safety(ax, ext=[(16.05, 7.45)], bot=[(16.05, 11.1)], pr=(8.0, -1.6))
    north(ax, 0.3, 12.6, r=0.45)
    dtitle(fr, 0.6, 6.32, 1, "FASE A — PRELIMINARES Y FUNDACIONES (SEMANAS 1 A 7)", "1:200", "zapatas en trazos; bodegas y acopios fuera de las excavaciones", fs=6.6)
    # ---------------- fase B: estructura y mampostería
    ax2 = sax(fig, 7.00, 6.55, XL, YL, 200)
    site_base(ax2)
    shp(ax2, fp, fc="#ecebe8", ec="#555", lw=0.6, z=2)
    for c in m.COLUMNS + m.ST_COLS: shp(ax2, m.col_poly(c), fc="k", ec="none", z=3)
    shp(ax2, m.stair_poly(), fc="#f5f5f5", ec="#777", lw=0.4, z=3)
    tapial(ax2)
    zone(ax2, box(0.32, -0.25, 25.3, 0.95), 11, "#fde3d3", "#c0582a", hatch="xx", label_at=(6.0, 0.35), side="r")
    zone(ax2, box(10.2, -3.9, 19.0, -1.3), 10, "#e0e8f3", "#1f5fa8", label_at=(12.0, -2.6), side="r")
    rect(ax2, 16.0, -3.6, 18.6, -1.6, fc="none", ec="#1f5fa8", lw=0.5, z=8)                 # bomba
    zone(ax2, box(0.9, 1.6, 10.9, 5.9), 12, "#f1ece2", "#8c7a5b", hatch="//", label_at=(5.6, 3.9))
    zone(ax2, box(22.15, 2.65, 24.15, 5.05), 7, "#dcdcdc", "#555", side="t")
    zone(ax2, box(15.15, 7.85, 16.95, 10.65), 2, "#cfd8e2", "#4a5866", side="r")
    zone(ax2, box(9.0, 10.75, 10.2, 11.95), 3, "#cfd8e2", "#4a5866", side="r")
    zone(ax2, box(14.40, 7.80, 15.10, 8.70), 13, "#f6d9c7", "#9a3d12", side="l")          # malacate al oriente de la escalera (no sobre la cisterna)
    zone(ax2, box(14.95, 2.65, 17.55, 4.85), 6, "#d7ebf4", "#2c6e91", side="t")
    zone(ax2, box(23.6, 0.25, 24.5, 0.85), 8, "#fff2b3", "#8a6d1e", side=None)
    safety(ax2, ext=[(16.05, 7.45), (12.2, 5.6), (20.4, 5.6)], bot=[(16.05, 11.1)], pr=(4.0, -1.6))
    north(ax2, 0.3, 12.6, r=0.45)
    dtitle(fr, 7.05, 6.32, 2, "FASE B — ESTRUCTURA Y MAMPOSTERÍA (SEMANAS 7 A 27)", "1:200", "acopios bajo la losa N+3.00; bomba en la calle con permiso", fs=6.6)
    # ---------------- fase C: acabados y exteriores
    ax4 = sax(fig, 0.55, 2.30, XL, YL, 200)
    site_base(ax4)
    shp(ax4, fp, fc="#f3f1ea", ec="#555", lw=0.6, z=2)
    plans.draw_walls(ax4, "PB", fade=True)
    R = {r["code"]: r["poly"] for r in m.room_polys("PB")}
    tapial(ax4)
    zone(ax4, unary_union([R["PB-09"], R["PB-10"], R["PB-11"]]).buffer(-0.12), 14, "#e3ecd8", "#4f7a3a", side="r", label_at=(5.6, 11.0))
    zone(ax4, R["PB-07"].buffer(-0.12), 17, "#cfd8e2", "#4a5866", side="r")
    zone(ax4, box(0.9, 1.5, 3.6, 4.3), 15, "#d7ebf4", "#2c6e91")
    zone(ax4, box(4.4, 1.5, 7.5, 4.3), 16, "#fbe0dc", "#b3261e")
    zone(ax4, box(8.4, 1.5, 11.1, 5.9), 12, "#f1ece2", "#8c7a5b", hatch="//", name="acopio de cerámica, puertas y tablayeso", label_at=(9.75, 4.2))
    zone(ax4, box(14.9, 1.5, 17.5, 3.7), 6, "#d7ebf4", "#2c6e91", name="mezcladora de mortero")
    zone(ax4, box(18.5, 1.5, 20.6, 3.9), 7, "#dcdcdc", "#555")
    zone(ax4, box(9.0, 10.75, 10.2, 11.95), 3, "#cfd8e2", "#4a5866", side="r")
    zone(ax4, box(0.32, -0.25, 25.3, 0.95), 11, "#fdeee4", "#c0582a", hatch="xx", label_at=(13.0, 0.35), side="r", name="andamio: se desmonta por tramos al pintar")
    arrow(ax4, (18.5, -3.4), (18.5, -0.5), lw=0.8, c="#1f5fa8"); txt(ax4, 18.9, -3.0, "entregas en horario", fs=4.2, ha="left", color="#1f5fa8")
    safety(ax4, ext=[(6.0, 5.0), (12.2, 5.6), (20.4, 5.6), (5.6, 9.4)], bot=[(2.3, 6.2)], pr=(4.0, -1.6))
    north(ax4, 0.3, 12.6, r=0.45)
    dtitle(fr, 0.6, 2.07, 3, "FASE C — ACABADOS Y EXTERIORES (SEMANAS 28 A 40)", "1:200", "el material fino se guarda bajo llave; el tapial sale al terminar las fachadas", fs=6.6)
    # ---------------- corte
    ax3 = sax(fig, 7.60, 1.95, (-9.2, 7.3), (-0.8, 11.6), 125)
    street_section(ax3)
    dtitle(fr, 7.05, 1.72, 4, "CORTE POR EL PJE. QUINTA AMALIA DURANTE LA ESTRUCTURA", "1:125", "protección peatonal, bomba y bordes de losa", fs=6.6)
    # ---------------- leyenda y notas
    x0, y = 13.42, 10.52
    fr.text(x0, y, "ELEMENTOS DE LA OBRA PROVISIONAL", fontsize=6.0, fontweight="bold"); y -= 0.10
    rows = [["N.º", "Elemento y nota"]] + [[str(n), d + ". " + t[0].upper() + t[1:] + "."] for n, d, t in LOGI]
    y = table(fr, x0, y, [0.27, 2.88], rows, fs=4.4, rh=0.118, wrap=[None, 72], align=["c", "l"])
    yy = y - 0.16
    for col_, t_, kind in (("#c62828", "E  Extintor de 10 lb", "sq"), ("#2e7d32", "+  Botiquín", "sq"), ("#2e7d32", "PR  Punto de reunión, en la acera", "ci")):
        fr.add_patch(Rectangle((x0, yy - 0.05), 0.10, 0.10, fc=col_, ec="none") if kind == "sq" else Circle((x0 + 0.05, yy), 0.055, fc=col_, ec="none")); fr.text(x0 + 0.17, yy, t_, fontsize=4.6, va="center"); yy -= 0.15
    notes(fr, x0, yy - 0.06, [
        "NOTAS DE ORGANIZACIÓN",
        "1. Antes de entrar: acta de vecindad con fotos de las colindancias (especificaciones, sección 15) y permiso municipal para ocupar la calle y la acera.",
        "2. Horario según la ordenanza de Mejicanos; sin trabajos ruidosos de noche ni en domingo. Calle y acera limpias al final de cada jornada.",
        "3. El acero llega cortado y doblado según la planilla E-14/E-15: el banco en obra es solo para ajustes y amarre.",
        "4. Concreto premezclado con bomba para columnas, vigas y losas (plan de colados en F-06); la concretera es para soleras, columnetas y pisos.",
        "5. Ningún acopio sobre excavaciones abiertas ni a menos de 0.60 m de su borde; sobre las losas, máximo 200 kg/m² repartidos y solo después de 7 días.",
        "6. Bordes de losa con baranda provisional de 1.00 m y rodapié; huecos tapados; arnés sobre 1.80 m (Ley General de Prevención de Riesgos).",
        "7. Agua de lavado a la trampa de sedimentos, nunca a la calle; el tragante público se protege con malla.",
        "8. Carga y descarga solo en el horario permitido, con banderilleros en cada maniobra en el Pje. Quinta Amalia.",
        "9. En la fase C, el patio se libera para jardinería: la oficina pasa a la bodega 1 y el material fino a las bodegas 3 a 5.",
    ], fs=4.5, width=70, lh=1.22)
    save(pdf, fig)
