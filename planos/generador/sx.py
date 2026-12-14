"""Hojas complementarias (Rev. I): A-26 despiece de pisos, A-27 herrería, A-28 jardinería, T-01 topografía y terracería."""
import math, random
import numpy as np
import m, plans, mep, se
from dr import *
from sc import crect, CON
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union

RED = "#b3261e"; BLUE = "#1f5fa8"; GREEN = "#3d6b2c"

# ------------------------------------------------------------------ A-26 despiece de pisos
TILE = {"SOC": (0.45, "#ecdcc4", "Cerámica 45 × 45 tono arena"), "DOR": (0.45, "#e4cfae", "Cerámica 45 × 45 tono madera"),
        "COC": (0.45, "#efe3cf", "Cerámica 45 × 45 tono arena"), "BAN": (0.30, "#dbe6ec", "Cerámica antideslizante 30 × 30"),
        "VES": (0.45, "#efe6d6", "Cerámica 45 × 45 tráfico alto (PEI 4)")}

def tile_room(ax, g, s, fc, ec="#a08b6c"):
    """Despiece desde el centro del ambiente: cortes iguales en los bordes; marca de arranque."""
    shp(ax, g, fc=fc, ec="none", z=1)
    c = g.representative_point() if not g.centroid.within(g) else g.centroid
    cx, cy = c.x, c.y
    x0, y0, x1, y1 = g.bounds
    xs = np.arange(cx - math.ceil((cx - x0) / s) * s, x1 + s, s); ys = np.arange(cy - math.ceil((cy - y0) / s) * s, y1 + s, s)
    for x in xs:
        seg = LineString([(x, y0 - 1), (x, y1 + 1)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c=ec, lw=0.22, z=1.2)
    for y in ys:
        seg = LineString([(x0 - 1, y), (x1 + 1, y)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c=ec, lw=0.22, z=1.2)
    ax.add_patch(Circle((cx, cy), 0.13, fc="white", ec=RED, lw=0.6, zorder=8))
    line(ax, [(cx - 0.20, cy), (cx + 0.20, cy)], c=RED, lw=0.6, z=8.1); line(ax, [(cx, cy - 0.20), (cx, cy + 0.20)], c=RED, lw=0.6, z=8.1)
    return (cx, cy)

def tile_qty(level):
    q = {}
    for r in m.room_polys(level):
        if r["fin"] in TILE: q[r["fin"]] = q.get(r["fin"], 0.0) + r["area"]
    return q

def A26(pdf):
    fig, fr = page("A-26", "Despiece de pisos cerámicos", "1:75")
    ax = sax(fig, 0.55, 2.0, (-0.6, 28.4), (-0.4, 13.6), 75)
    plans.draw_lot(ax);
    for r in m.room_polys("N1"):
        if r["fin"] in TILE:
            s, fc, _ = TILE[r["fin"]]; tile_room(ax, r["poly"], s, fc)
    plans.draw_walls(ax, "N1"); plans.draw_openings(ax, "N1", tags=False, ext_tags=False); plans.stair(ax, "N1")
    plans.room_labels(ax, "N1", area=True, codes=True, npt=False, fs=4.6)
    north(ax, 0.2, 12.9)
    dtitle(fr, 0.6, 1.77, 1, "DESPIECE DE PISOS — NIVELES 1 Y 2 (IGUALES)", "1:75", "arranque al centro de cada ambiente (⊕); cortes iguales en bordes", fs=7.4)
    # cuadro de cantidades
    q = tile_qty("N1"); qv = sum(r["area"] for r in m.room_polys("PB") if r["fin"] == "VES")
    rows = [["Acabado", "Formato", "N1 + N2 + apto. C (m²)", "+8 % cortes (m²)", "Cajas aprox."]]
    qc = {}                                                                 # Rev. L: apto. C (planta baja)
    for r in m.room_polys("PB"):
        if r["code"].startswith("C-") and r["fin"] in TILE: qc[r["fin"]] = qc.get(r["fin"], 0.0) + r["area"]
    tot = 0.0
    for k in ("SOC", "DOR", "COC", "BAN", "VES"):
        a = 2 * q.get(k, 0.0) + qc.get(k, 0.0) + (qv if k == "VES" else 0.0); s, fc, t = TILE[k]
        if a <= 0: continue
        bx = 1.62 if s == 0.45 else 1.00
        rows.append([t, f"{int(s * 100)} × {int(s * 100)}", f"{a:.1f}", f"{a * 1.08:.1f}", f"{math.ceil(a * 1.08 / bx)} (de {bx:.2f} m²)"]); tot += a
    rows.append(["Total", "", f"{tot:.1f}", f"{tot * 1.08:.1f}", ""])
    fr.text(11.75, 10.5, "CUADRO DE PISOS CERÁMICOS", fontsize=6.6, fontweight="bold")
    yb_ = table(fr, 11.75, 10.4, [1.85, 0.5, 0.75, 0.7, 0.85], rows, fs=4.9, rh=0.17, align=["l", "c", "r", "r", "r"])
    for k, code in enumerate(("SOC", "DOR", "COC", "BAN", "VES")):
        fr.add_patch(Rectangle((11.57, 10.4 - 0.17 * (k + 1.5) - 0.05), 0.12, 0.10, fc=TILE[code][1], ec="#333", lw=0.3))
    notes(fr, 11.75, yb_ - 0.2, [
        "NOTAS DE DESPIECE", "1. Iniciar cada ambiente en su punto de arranque (⊕) con hilos a escuadra; piezas cortadas iguales en los bordes y nunca menores de media pieza a la vista.",
        "2. Cambios de material bajo la hoja de la puerta, con umbral de aluminio o junta recta.",
        "3. Baños: porcelanato antideslizante R11; pendiente 1.5 % en ducha y 1 % en el resto hacia la coladera. Enchapes de pared según A-18 y A-19.",
        "4. Pegamento cementicio e = 6 mm con llana dentada; juntas de 3 mm con boquilla sin arena; zócalo h 0.08 del mismo piso con junta perimetral de 5 mm; juntas de dilatación cada 6 m.",
        "5. Comprar todo el material de un mismo lote de fabricación (tono y calibre).",
        "6. Rev. L: el cuadro incluye el apto. C de planta baja (planta en A-32), con el mismo criterio de arranque al centro de cada ambiente.",
    ], fs=5.1, width=80)
    save(pdf, fig)

# ------------------------------------------------------------------ A-27 herrería
STEEL = "#4a4f55"

def railing(ax, L=2.40, h=0.95, step=0.11, hand=True, title=None):
    rect(ax, -0.05, -0.20, L + 0.05, 0.0, fc="#d9d9d9", ec="k", lw=0.5, z=2, hatch="..")
    for x in (0.0, L): rect(ax, x - 0.025, 0.0, x + 0.025, h, fc=STEEL, ec="k", lw=0.4, z=4)
    rect(ax, -0.025, h - 0.05, L + 0.025, h, fc=STEEL, ec="k", lw=0.4, z=4)
    rect(ax, -0.025, 0.08, L + 0.025, 0.12, fc=STEEL, ec="k", lw=0.4, z=4)
    x = step
    while x < L - 0.03:
        line(ax, [(x, 0.12), (x, h - 0.05)], c=STEEL, lw=0.8, z=3.5); x += step
    if hand:
        line(ax, [(-0.05, h + 0.06), (L + 0.05, h + 0.06)], c="#8b5e3c", lw=2.2, z=5)
    for x in (0.0, L): rect(ax, x - 0.06, -0.01, x + 0.06, 0.0, fc="#888", ec="k", lw=0.3, z=5)

def gate(ax, W=1.00, H=2.20):
    rect(ax, -0.06, 0.0, W + 0.06, H + 0.06, fc="none", ec="k", lw=0.6, z=2)
    rect(ax, 0.0, 0.0, W, H, fc="#e6e6e6", ec=STEEL, lw=1.2, z=3)
    rect(ax, 0.06, 1.10, W - 0.06, H - 0.06, fc="none", ec=STEEL, lw=0.6, z=4)
    x = 0.14
    while x < W - 0.06: line(ax, [(x, 1.10), (x, H - 0.06)], c=STEEL, lw=0.9, z=4); x += 0.10
    rect(ax, 0.06, 0.06, W - 0.06, 1.04, fc="#9aa1a8", ec=STEEL, lw=0.6, z=4)
    for yy in np.arange(0.12, 1.0, 0.05):
        for xx in np.arange(0.12, W - 0.08, 0.05): ax.add_patch(Circle((xx, yy), 0.008, fc="#555", ec="none", zorder=4.5))
    rect(ax, W - 0.16, 1.00, W - 0.08, 1.14, fc="#333", ec="none", z=5)
    for yy in (0.25, H - 0.25): rect(ax, -0.04, yy - 0.06, 0.0, yy + 0.06, fc="#333", ec="none", z=5)

def pergola(ax):
    """Pérgola de azotea, elevación lado largo (3.70 m)."""
    rect(ax, -0.4, -0.25, 4.1, 0.0, fc="#d9d9d9", ec="k", lw=0.5, z=2, hatch="..")
    for x in (0.0, 3.70):
        rect(ax, x - 0.05, 0.0, x + 0.05, 2.20, fc=STEEL, ec="k", lw=0.4, z=4)
        rect(ax, x - 0.10, 0.0, x + 0.10, 0.012, fc="#888", ec="k", lw=0.3, z=5)
    rect(ax, -0.25, 2.20, 3.95, 2.40, fc="#6e4b32", ec="k", lw=0.5, z=4)
    for x in np.arange(-0.15, 3.95, 0.30): rect(ax, x - 0.025, 2.40, x + 0.025, 2.52, fc="#8b5e3c", ec="k", lw=0.3, z=4)

def A27(pdf):
    fig, fr = page("A-27", "Herrería: barandales, rejas y pérgolas", "1:25 / 1:50 / 1:10")
    ax = sax(fig, 0.9, 7.75, (-0.30, 2.80), (-0.35, 1.25), 25)
    railing(ax, 2.40, 0.95, 0.11)
    dim(ax, (2.40, 0.0), (2.40, 0.95), -0.15, "0.95", fs=4.6); dim(ax, (0.0, 0.12), (0.11, 0.12), -0.10, "0.11", fs=4.4)
    leader(ax, (1.2, 1.01), (1.5, 1.18), "pasamanos de madera o tubo Ø 1½\" a +0.95–1.01", fs=4.8)
    leader(ax, (0.55, 0.5), (0.9, 0.55), "barrote vertical □ 5/8\" @ 0.11 (luz libre ≤ 0.10)", fs=4.8)
    leader(ax, (0.0, 0.5), (-0.25, 0.75), "parante □ 2\" × 2\"\n@ 1.20 máx.", fs=4.8, ha="right")
    dtitle(fr, 0.6, 7.52, 1, "BARANDAL DE ESCALERA Y PASILLO", "1:25", "h 0.95 sobre nariz de huella; 1.05 en descansos y vacíos", fs=7.0)
    ax = sax(fig, 6.0, 7.75, (-0.30, 2.30), (-0.35, 1.25), 25)
    railing(ax, 1.80, 0.95, 0.11, hand=False)
    rect(ax, -0.10, -0.35, 1.90, -0.20, fc="#d8d1c4", ec="k", lw=0.4, z=2)
    leader(ax, (0.9, 0.93), (1.2, 1.15), "barandal de ventana V-2 / V-5 (balcón francés)", fs=4.8)
    dtitle(fr, 5.9, 7.52, 2, "BARANDAL DE VENTANA PISO-TECHO", "1:25", "anclado a jambas con taquete químico", fs=7.0)
    ax = sax(fig, 10.4, 6.6, (-0.45, 1.60), (-0.15, 2.45), 25)
    gate(ax, 0.90, 2.10)          # Rev. L: reja abatible de la puerta P-10 del apto. C (antes, portón peatonal P-6)
    dim(ax, (0.0, 0.0), (0.90, 0.0), -0.12, "0.90", fs=4.6); dim(ax, (0.0, 0.0), (0.0, 2.10), 0.20, "2.10", fs=4.6)
    leader(ax, (0.45, 0.55), (1.30, 0.65), "lámina perforada\ncal. 18", fs=4.6)
    leader(ax, (0.45, 1.6), (1.30, 1.85), "barrotes □ 1/2\"\n@ 0.10", fs=4.6)
    leader(ax, (0.78, 1.07), (1.30, 1.25), "cerradura de sobreponer\ncon llave por ambos lados", fs=4.6)
    dtitle(fr, 10.3, 6.37, 3, "REJA ABATIBLE DE LA PUERTA P-10 (APTO. C)", "1:25", "marco tubo 2\" × 2\" cal. 16, bisagras de pin; abre hacia el patio", fs=7.0)
    ax = sax(fig, 0.9, 2.3, (-1.8, 5.4), (-0.35, 2.75), 50)
    pergola(ax)
    dim(ax, (0.0, 0.0), (3.70, 0.0), -0.30, "3.70", fs=4.6); dim(ax, (3.70, 0.0), (3.70, 2.20), -0.45, "2.20", fs=4.6)
    leader(ax, (1.8, 2.30), (2.2, 2.62), "viga 2\" × 8\" madera tratada (o perfil C 6\") ", fs=4.6)
    leader(ax, (1.05, 2.46), (0.3, 2.62), "listones 2\" × 3\" @ 0.30", fs=4.6, ha="right")
    leader(ax, (0.0, 1.2), (-0.4, 1.4), "columna tubo □ 4\" × 4\" cal. 3/16\"", fs=4.6, ha="right")
    dtitle(fr, 0.6, 2.07, 4, "PÉRGOLA DE AZOTEA (ETAPA 2)", "1:50", "2 un. de 3.70 × 3.10 sobre losa de azotea", fs=7.0)
    ax = sax(fig, 6.6, 2.3, (-0.14, 0.52), (-0.10, 0.20), 10)
    rect(ax, -0.12, -0.10, 0.30, 0.0, fc="#d9d9d9", ec="k", lw=0.5, z=2, hatch="..")
    rect(ax, -0.05, 0.0, 0.15, 0.0064, fc="#888", ec="k", lw=0.5, z=3)
    rect(ax, 0.0, 0.0064, 0.10, 0.18, fc=STEEL, ec="k", lw=0.5, z=3)
    for x in (-0.03, 0.13): rect(ax, x - 0.006, -0.08, x + 0.006, 0.02, fc="#555", ec="k", lw=0.3, z=4)
    for x in (0.0, 0.10): ax.add_patch(MPoly([(x, 0.0064), (x + (-0.02 if x == 0 else 0.02), 0.0064), (x, 0.03)], closed=True, fc="#555", ec="none", zorder=4))
    leader(ax, (0.14, 0.003), (0.25, -0.005), "platina 6\" × 6\" × 1/4\"", fs=4.8)
    leader(ax, (0.13, -0.05), (0.25, -0.07), "2 pernos de expansión Ø 1/2\"\n× 4\" (no tocar refuerzo)", fs=4.8)
    leader(ax, (0.10, 0.012), (0.25, 0.15), "soldadura de filete 3/16\"\ntodo alrededor", fs=4.8)
    dtitle(fr, 6.5, 2.07, 5, "ANCLAJE DE COLUMNA METÁLICA A LOSA", "1:10", "pérgolas y parantes de barandal", fs=7.0)
    notes(fr, 11.0, 4.9, [
        "NOTAS DE HERRERÍA",
        "1. Acero A-36 / tubo estructural ASTM A-500; soldadura E-70XX; esmerilar y limpiar escoria.",
        "2. Acabado: anticorrosivo epóxico 2 manos + esmalte negro mate 2 manos; madera con preservante y sellador UV.",
        "3. Barandales resisten 90 kg/m horizontal en el pasamanos; luz libre entre barrotes ≤ 0.10 m (seguridad infantil) y sin travesaños escalables.",
        "4. Anclajes a concreto con pernos de expansión o taquete químico a ≥ 0.10 m del borde; no perforar vigas en las zonas de 2h ni los nudos.",
        "5. Cortinas metálicas enrollables (R-1, R-2): suministro e instalación del proveedor según vanos de A-21; motor opcional.",
        "6. Verificar medidas en obra antes de fabricar.",
        "7. Rev. L: rejas fijas de protección en las ventanas de planta baja del apto. C (V-13, V-14 y V-15): marco de ángulo 1¼\" × 1/8\" y barrotes de varilla cuadrada de 1/2\" @ 0.12 m, ancladas al muro con 6 taquetes. Reja abatible de P-10 según detalle 3; mismo acabado.",
    ], fs=5.2, width=95)
    save(pdf, fig)

# ------------------------------------------------------------------ A-28 jardinería
SPEC = [("A", "Limonaria (Murraya paniculata)", "arbusto / árbol pequeño", "1.20 m", 4, "#4f7a3a", 0.55),
        ("B", "Palma areca (Dypsis lutescens)", "palma en macolla", "1.50 m", 3, "#6f9e52", 0.45),
        ("C", "Duranta golden (Duranta erecta)", "seto h 1.50 (patio del apto. C)", "0.60 m", 30, "#c5c04f", 0.16),
        ("D", "Heliconia (Heliconia psittacorum)", "macizo a media sombra", "0.50 m", 12, "#d9693f", 0.20),
        ("E", "Maní forrajero (Arachis pintoi)", "cubresuelo", "plántula", 0, "#a9c98f", 0.0)]

def A28(pdf):
    fig, fr = page("A-28", "Jardinería y paisajismo del patio", "1:50 / 1:20")
    ax = sax(fig, 0.6, 2.05, (7.6, 18.4), (6.3, 13.1), 50)
    P = m.PATIO.difference(m.stair_poly().buffer(0.02))
    garden = P.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
    shp(ax, garden, fc="#cfe3bd", ec=GREEN, lw=0.6, z=1)
    walk = box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60).union(box(11.0, 7.60, 15.0, 12.0)).intersection(m.PATIO).difference(m.stair_poly())
    shp(ax, walk, fc="#ece7dd", ec="#999", lw=0.4, z=1)
    from sp import grid_in
    grid_in(ax, walk, 0.60, "#cfc8bb")
    shp(ax, m.stair_poly(), fc="#e0e0e0", ec="k", lw=0.6, z=2); txt(ax, 13.0, 8.6, "ESCALERA\n(A-16)", fs=5.0)
    plans.draw_walls(ax, "PB")
    rnd = random.Random(3)
    # Rev. L: plantación tomada del modelo (m.TREES_PLAN y m.GARDEN_ITEMS): seto del patio del apto. C y jardín poniente sin árboles sobre la cisterna
    SH = [(f["a"][0], f["a"][1], f["r"]) for f in m.GARDEN_ITEMS if f["t"] == "shrub"]
    HX = 15.45
    pts = {"A": [(x, y) for (x, y, r) in m.TREES_PLAN], "B": [(x, y) for (x, y, r) in SH if r >= 0.40]}
    cis = next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern")
    rect(ax, cis[0], cis[1], cis[2], cis[3], ec="#1f5fa8", lw=0.6, ls=(0, (6, 2)), z=4); rect(ax, cis[0] + 0.45, cis[3] - 0.85, cis[0] + 1.05, cis[3] - 0.25, fc="white", ec="#1f5fa8", lw=0.6, z=4.1)
    txt(ax, (cis[0] + cis[2]) / 2 + 0.30, cis[1] + 0.50, "cisterna bajo grama\n(solo cubresuelo; tapa de registro)", fs=4.2, color="#1f5fa8")
    for code, name, _, _, n, col, r in SPEC:
        if code in pts:
            for (x, y) in pts[code]:
                ax.add_patch(Circle((x + 0.08, y - 0.08), r, fc="k", alpha=0.12, ec="none", zorder=5))
                ax.add_patch(Circle((x, y), r, fc=col, ec=GREEN, lw=0.6, alpha=0.9, zorder=5.1))
                for k in range(7):
                    a = k * 2 * math.pi / 7; line(ax, [(x, y), (x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a))], c="#2f4f22", lw=0.3, z=5.2)
                txt(ax, x, y, code, fs=5.2, bold=True, color="white", z=6)
    hedge = []
    hy = sorted(y for (x, y, r) in SH if abs(x - HX) < 0.01)
    for seg in (LineString([(HX, hy[0] - 0.15), (HX, hy[-1] + 0.15)]),):
        for t in np.arange(0.1, seg.length, 0.42):
            p = seg.interpolate(t); ax.add_patch(Circle((p.x, p.y), 0.16, fc="#c5c04f", ec="#7d7a2a", lw=0.4, zorder=5)); hedge.append(p)
    PD = [(x, y) for (x, y, r) in SH if r < 0.40 and abs(x - HX) > 0.01] + [(9.30, 10.12), (9.80, 10.20), (10.30, 10.08), (16.05, 10.62), (17.55, 9.80)]
    for (x, y) in PD:
        ax.add_patch(Circle((x, y), 0.18, fc="#d9693f", ec="#8a3b1f", lw=0.4, zorder=5)); txt(ax, x, y, "D", fs=3.6, color="white", z=6)
    for (x, y) in mep.TRAG:
        if garden.buffer(0.3).contains(Point(x, y)) or walk.buffer(0.3).contains(Point(x, y)):
            rect(ax, x - 0.15, y - 0.15, x + 0.15, y + 0.15, fc="white", ec=BLUE, lw=0.6, z=7); line(ax, [(x - 0.15, y), (x + 0.15, y)], c=BLUE, lw=0.4, z=7.1)
    for (x, y) in ((11.1, 7.75), (14.9, 7.75)):
        ax.add_patch(Circle((x, y), 0.09, fc=BLUE, ec="k", lw=0.3, zorder=7)); txt(ax, x + 0.1, y + 0.22, "GJ", fs=4.2, color=BLUE, bold=True)
    txt(ax, 9.55, 9.95, "cubresuelo E en todo el jardín", fs=4.6, color=GREEN, style="italic")
    north(ax, 7.95, 12.6, r=0.30)
    dtitle(fr, 0.6, 1.82, 1, "PLANTA DE JARDINERÍA — PATIO CENTRAL", "1:50", "tragantes de aguas lluvias (□) según H-07; GJ = grifo de jardín", fs=7.2)
    rows = [["Clave", "Especie", "Tipo", "Al plantar", "Cant.", "Nota"]]
    notes_ = {"A": "raíz no invasiva; a ≥ 1.5 m de la cisterna", "B": "riego 2 veces/semana en verano", "C": "poda de forma cada 2 meses; da privacidad al dormitorio C",
              "D": "media sombra bajo escalera", "E": "sustituye la grama; no requiere corte"}
    for code, name, typ, h, n, col, r in SPEC:
        cnt = {"A": len(pts["A"]), "B": len(pts["B"]), "C": len(hedge), "D": len(PD)}.get(code, 0)
        rows.append([code, name, typ, h, f"{cnt}" if cnt else f"{garden.area:.0f} m²", notes_[code]])
    fr.text(9.1, 10.5, "CUADRO DE ESPECIES", fontsize=6.6, fontweight="bold")
    yb_ = table(fr, 9.1, 10.4, [0.4, 2.15, 1.25, 0.6, 0.55, 2.4], rows, fs=4.9, rh=0.17, align=["c", "l", "l", "c", "c", "l"])
    for k, (code, *_r) in enumerate(SPEC):
        fr.add_patch(Circle((9.0, 10.4 - 0.17 * (k + 1.5)), 0.05, fc=SPEC[k][5], ec="#333", lw=0.3))
    # sección de jardinera
    ax2 = sax(fig, 9.2, 2.05, (-0.30, 1.75), (-0.75, 0.55), 20)
    rect(ax2, -0.30, -0.75, 1.75, -0.45, fc="#c9b79a", ec="none", z=1, hatch="..")
    rect(ax2, 0.0, -0.45, 1.45, -0.35, fc="#bdbdbd", ec="k", lw=0.4, z=2, hatch="oo")
    line(ax2, [(0.0, -0.35), (1.45, -0.35)], c="#7a7a7a", lw=1.0, ls=(0, (4, 2)), z=3)
    rect(ax2, 0.0, -0.35, 1.45, 0.0, fc="#7b5a3a", ec="k", lw=0.4, z=2)
    for x in np.arange(0.1, 1.4, 0.18): ax2.add_patch(Circle((x, 0.03), 0.05, fc="#a9c98f", ec="none", zorder=3))
    crect(ax2, -0.30, -0.45, 0.0, 0.10); crect(ax2, 1.45, -0.45, 1.75, 0.0)
    ax2.add_patch(Circle((0.73, -0.40), 0.05, fc="white", ec=BLUE, lw=0.8, zorder=4))
    leader(ax2, (1.0, 0.05), (1.95, 0.40), "maní forrajero o arbustos (cuadro)", fs=4.8)
    leader(ax2, (1.1, -0.15), (1.95, 0.18), "tierra negra + compost 0.35 (mezcla 3:1)", fs=4.8)
    leader(ax2, (1.3, -0.35), (1.95, -0.04), "geotextil no tejido", fs=4.8)
    leader(ax2, (1.35, -0.42), (1.95, -0.26), "grava 3/4\" e = 0.10", fs=4.8)
    leader(ax2, (0.73, -0.40), (1.95, -0.50), "dren Ø 3\" perforado a tragante (1 %)", fs=4.8)
    leader(ax2, (-0.15, 0.05), (-0.25, 0.40), "bordillo de concreto 0.15 × 0.30", fs=4.8)
    dtitle(fr, 9.1, 1.82, 2, "SECCIÓN TÍPICA DE JARDINERA", "1:20", None, fs=7.2)
    notes(fr, 9.2, 8.85, ["NOTAS DE JARDINERÍA",
                            "1. Especies de raíz no invasiva y bajo consumo de agua; el árbol a ≥ 1.50 m de la cisterna y sin plantación leñosa sobre ella. Rev. L: el lado oriente es el patio del apto. C, con seto de 1.50 m y entrada desde el andador.",
                            "2. Riego manual con 2 grifos de jardín GJ (Ø 1/2\" desde la red de PB, con llave de paso) y manguera de 15 m.",
                            "3. Drenaje: capa de grava con dren perforado hacia los tragantes del patio (H-07); pendiente de andadores 1 % a tragantes.",
                            "4. Mantenimiento: poda trimestral, abono orgánico 2 veces al año; a cargo de la administración del edificio."],
          fs=5.1, width=150)
    save(pdf, fig)

# ------------------------------------------------------------------ T-01 topografía y terracería (preliminar)
def bearing(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    az = math.degrees(math.atan2(dx, dy)) % 360
    ns = "N" if dy >= 0 else "S"; ew = "E" if dx >= 0 else "O"
    ang = math.degrees(math.atan2(abs(dx), abs(dy)))
    d = int(ang); mm = int((ang - d) * 60); ss = round(((ang - d) * 60 - mm) * 60)
    return f"{ns} {d:02d}°{mm:02d}'{ss:02d}\" {ew}"

def earthworks():
    F = m.footings()
    exc_z = sum(f["poly"].buffer(0.30, join_style=2).area * 1.55 for f in F)
    conc_z = sum(f["poly"].area * {"Z-1": 0.40, "Z-2": 0.45, "Z-3": 0.40, "Z-4": 0.45, "Z-5": 0.50, "Z-6": 0.50, "ZC": 0.50, "ZE": 0.25}.get(f["type"], 0.45) for f in F)
    import sq
    va_len = sum(L for _, L, _ in sq.beam_lines_all())
    exc_va = va_len * 0.60 * 0.55
    walls = unary_union([m.ext_walls("PB"), m.int_walls("PB")]); sf_len = walls.area / 0.15
    exc_sf = sf_len * 0.60 * 0.45
    exc_cis = (3.6 + 0.8) * (2.7 + 0.8) * 2.9
    desc = m.LOTP.area * 0.20
    conc = conc_z + len(m.COLUMNS) * 0.55 * 0.70 * 0.65 + va_len * 0.30 * 0.40 + sf_len * 0.40 * 0.25 + 3.6 * 2.7 * 2.9 * 0.35
    exc = exc_z + exc_va + exc_sf + exc_cis
    rell = exc - conc - 3.6 * 2.7 * 2.6
    base = m.FLOOR.area * 0.15 + m.PATIO.area * 0.10
    a_c = sum(r["poly"].area for r in m.room_polys("PB") if r["code"].startswith("C-")) * 1.15          # Rev. L: huella del apto. C con muros
    rell_c = a_c * 0.30                                                                                      # su piso sube a NPT ±0.00 sobre un terreno a ≈ −0.45
    return [("Descapote e = 0.20 (todo el lote)", desc, "desalojo"), ("Excavación de zapatas (sobreancho 0.30, prof. 1.55)", exc_z, ""),
            ("Excavación de VA-1 y SF-1", exc_va + exc_sf, ""), ("Excavación de cisterna (sobreancho 0.40)", exc_cis, ""),
            ("Relleno compactado con material del sitio (95 % PM)", rell, "si el suelo es apto"), ("Relleno bajo el piso del apto. C (hasta NPT ±0.00)", rell_c, "Rev. L, material del sitio"),
            ("Base de material selecto bajo firmes y andadores", base, "importado"),
            ("Desalojo de excedentes (esponjamiento 25 %)", (desc + exc - rell - rell_c) * 1.25, "")]

def T01(pdf):
    fig, fr = page("T-01", "Topografía y terracería (preliminar)", "1:125")
    ax = sax(fig, 0.6, 3.0, (-2.4, 30.8), (-3.2, 15.8), 125)
    L = m.LOT
    shp(ax, m.LOTP, fc="#f6f3ec", ec="k", lw=0.9, z=1)
    shp(ax, Polygon(m.ENV), fc="#e6e6e6", ec="#555", lw=0.5, z=2, ls=(0, (4, 2)))
    for i, (p, q) in enumerate(zip(L, L[1:] + L[:1])):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; d = math.hypot(q[0] - p[0], q[1] - p[1])
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        nx, ny = (q[1] - p[1]) / d, -(q[0] - p[0]) / d
        if d > 2.0: ax.text(mx + nx * 0.9, my + ny * 0.9, f"{d:.2f} m\n{bearing(p, q)}", fontsize=5.0, ha="center", va="center", rotation=ang, zorder=9)
    txt(ax, 26.9, 1.6, f"curva 4–5\ndesarrollo {m.LOT_CURVE.length:.2f} m", fs=4.6, color="#555", ha="left")
    for i, p in enumerate(m.LOT_MAIN):
        ax.add_patch(Circle(p, 0.22, fc="white", ec=RED, lw=0.8, zorder=8)); txt(ax, p[0], p[1], str(i + 1), fs=4.6, color=RED, bold=True)
    txt(ax, 13.0, -2.2, "PJE. QUINTA AMALIA (sube ≈ 5 % al poniente; confirmar)", fs=6.0, style="italic")
    txt(ax, 29.6, 5.0, "AV. SANTIAGO (sube ≈ 3 % al norte)", fs=5.6, style="italic", rot=77.3)
    for (x_, y_) in ((27.0, 1.2), (28.6, 8.0)): txt(ax, x_ - 1.3, y_, f"acera {m.terrain(x_, y_):+.2f}".replace("-", "−"), fs=4.6, color="#555", rot=77.3)
    for (x, y, t) in ((1.6, 0.6, "acera +0.47"), (13.0, 0.6, "NPT ±0.00 = acera + 0.10"), (13.0, 9.5, "patio +0.00 / jardín −0.05"), (24.5, 0.6, "acera −0.68")):
        lvl_plan(ax, x, y, t)
    txt(ax, 13.0, 4.5, "EDIFICIO\n(huella)", fs=6.0, color="#555")
    north(ax, -1.8, 14.6, r=0.6)
    dtitle(fr, 0.6, 2.77, 1, "POLIGONAL DEL LOTE Y NIVELES DE PROYECTO", "1:125", "coordenadas locales; rumbos respecto al eje Y del plano", fs=7.2)
    rows = [["Vértice", "X (m)", "Y (m)", "Lado", "Distancia (m)", "Rumbo"]]
    LM = m.LOT_MAIN
    for i, p in enumerate(LM):
        q = LM[(i + 1) % len(LM)]
        if i == 3: rows.append(["4", f"{p[0]:.2f}", f"{p[1]:.2f}", "4–5 (curva)", f"{m.LOT_CURVE.length:.2f}", f"cuerda {math.hypot(q[0] - p[0], q[1] - p[1]):.2f} m"])
        else: rows.append([str(i + 1), f"{p[0]:.2f}", f"{p[1]:.2f}", f"{i + 1}–{(i + 1) % len(LM) + 1}", f"{math.hypot(q[0] - p[0], q[1] - p[1]):.2f}", bearing(p, q)])
    rows.append(["", "", "", "Área", f"{m.LOT_AREA_CNR:.1f} m²", f"perímetro {m.LOTP.length:.2f} m"])
    fr.text(12.3, 10.5, "CUADRO DE COORDENADAS (LOCALES)", fontsize=6.6, fontweight="bold")
    yb_ = table(fr, 12.3, 10.4, [0.5, 0.6, 0.6, 0.5, 0.85, 1.3], rows, fs=5.0, rh=0.17, align=["c", "r", "r", "c", "r", "c"])
    rows = [["Concepto", "Volumen (m³)", "Nota"]] + [[t, f"{v:.1f}", n] for t, v, n in earthworks()]
    fr.text(12.3, yb_ - 0.25, "CUADRO DE TERRACERÍA (ESTIMADO)", fontsize=6.6, fontweight="bold")
    yb2 = table(fr, 12.3, yb_ - 0.35, [2.45, 0.75, 1.15], rows, fs=4.9, rh=0.17, align=["l", "r", "l"])
    notes(fr, 12.3, yb2 - 0.2, [
        "NOTAS — PRELIMINAR",
        "1. Poligonal tomada de la parcela catastral 0608U180097 del CNR (capa de planimetría del geovisor de OPAMSS; 262.6 m²), referencial. Debe sustituirse por el levantamiento topográfico firmado (linderos, niveles, árboles, postes, pozos y colectores) antes del trámite.",
        "2. Rev. K: el Pje. Quinta Amalia sube ≈ 5 % hacia el poniente (≈ 1.30 m en el frente del lote). La PB acompaña la pendiente en los estacionamientos (A-02); el levantamiento debe dar niveles de acera cada 5 m y del interior del lote para ajustar NPT, cortes y rellenos.",
        "3. Volúmenes estimados con las fundaciones de E-02; los rellenos solo con material del sitio aprobado por el estudio de suelos.",
        "4. Coordenadas locales; enlazar a coordenadas oficiales (CNR) con el levantamiento.",
    ], fs=5.1, width=72)
    save(pdf, fig)
