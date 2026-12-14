"""Hojas de estructura (predimensionamiento): E-01 a E-07."""
import math
import m, plans, elev
from dr import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union, nearest_points
from sc import crect, CON, BLK
from sa import PX0, PY0, plan_axes

STRAPS = [("A1", "A2"), ("W1", "B2"), ("C1", "C2"), ("C2", "C3"), ("C3", "B3"), ("C6", "B6"), ("C7", "B7"), ("C8", "B8")]
LONG = m.BEAM_LONG

def colmap(): return {c["id"]: c for c in m.COLUMNS + m.ST_COLS}

def beam_type(a, b):
    if (a, b) in m.BEAM_SHORT or (b, a) in m.BEAM_SHORT: return "VK"
    return "V-2" if (a, b) in LONG or (b, a) in LONG else "V-1"

def struct_base(ax, level="N1"):
    plans.draw_lot(ax, fade=True); plans.lot_side_labels(ax)
    shp(ax, m.ext_walls(level), fc="#e9e9e9", ec="none", z=2); shp(ax, m.int_walls(level), fc="#e9e9e9", ec="none", z=2)
    plans.axes(ax, level)

def draw_columns(ax, labels=True, fs=3.8):
    for c in m.COLUMNS + m.ST_COLS:
        shp(ax, m.col_poly(c), fc="k", ec="none", z=8)
        if labels: txt(ax, c["x"] + 0.32, c["y"] + 0.30, c["id"], fs=fs, color="#b3261e", z=9)

def draw_beams(ax, z=6, labels=True, roof=False):
    for a, b, pa, pb in m.beam_lines():
        w = m.beam_sec(a, b)[0]
        g = LineString([pa, pb]).buffer(w / 2, cap_style=2)
        shp(ax, g, fc="none", ec="#b3261e" if beam_type(a, b) == "VK" else "#1f5fa8", lw=0.6, z=z, ls=(0, (5, 2)))
        if labels:
            mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
            ang = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))
            if ang > 90 or ang < -90: ang += 180
            t = beam_type(a, b)
            txt(ax, mx, my, t, fs=3.6, rot=ang, color="#1f5fa8", bg="white", z=9)

def slab_arrows(ax):
    """Dirección de viguetas por paño (losa de vigueta y bovedilla)."""
    panels = [((0.9, 3.95), "x"), ((3.95, 7.95), "x"), ((7.95, 11.55), "x"), ((11.55, 14.45), "x"), ((14.45, 18.05), "x"), ((18.05, 21.70), "x"), ((21.70, 26.30), "x")]
    for (x0, x1), d in panels:
        ym = 3.9; xm = (x0 + x1) / 2
        arrow(ax, (xm - 0.9, ym), (xm + 0.9, ym), lw=0.6, c="#b3261e", hw=0.12); arrow(ax, (xm + 0.9, ym), (xm - 0.9, ym), lw=0.6, c="#b3261e", hw=0.12)
        txt(ax, xm, ym + 0.35, "L-1", fs=4.2, color="#b3261e", bold=True)
    for xm, y0, y1 in ((5.6, 7.3, 11.4), (19.8, 7.0, 9.2), (23.3, 7.0, 8.4)):
        arrow(ax, (xm, y0), (xm, y1), lw=0.6, c="#b3261e", hw=0.12); arrow(ax, (xm, y1), (xm, y0), lw=0.6, c="#b3261e", hw=0.12)
        txt(ax, xm + 0.45, (y0 + y1) / 2, "L-1" if xm > 10 else "L-2", fs=4.2, color="#b3261e", bold=True, rot=90)
    shp(ax, box(11.70, 6.60, 14.30, 6.75), fc="none", ec="#b3261e", lw=0.4, z=7)

# ------------------------------------------------------------------ E-01
def E01(pdf):
    fig, fr = page("E-01", "Notas estructurales, cargas y predimensionamiento", "Sin escala")
    y = notes(fr, 0.7, 10.5, [
        "NOTAS GENERALES DE ESTRUCTURA — PREDIMENSIONAMIENTO",
        "1. Este juego estructural es de predimensionamiento para anteproyecto. El diseño definitivo (análisis sísmico, memoria de cálculo, armados y planos firmados) corresponde a un ingeniero civil/estructural autorizado.",
        "2. Normas de referencia: Reglamento para la Seguridad Estructural de las Construcciones de El Salvador y sus normas técnicas (diseño por sismo, por viento, concreto y mampostería); ACI 318-19 y ACI 530 como referencia complementaria.",
        "3. Sistema estructural: marcos de concreto reforzado (columnas C-1 y vigas en todos los ejes) con losas de vigueta pretensada y bovedilla. Muros de bloque como cerramiento, desligados de los marcos con junta de 2 cm y sello elástico, salvo que el modelo los incluya.",
        "4. Sismo (Rev. G, análisis preliminar, resumen en E-08): Norma Técnica para Diseño por Sismo; zona I, A = 0.40; I = 1.0; suelo S2 supuesto (Co = 2.75, To = 0.50 s); marcos de concreto con detallado especial R = 12, Cd = 8; T = 0.38 s; Cs = 0.0917; V = 57.3 t (servicio); torsión accidental 5 % × 1.27; deriva Cd·Δ ≤ 0.015 h.",
        "5. Las secciones de la Rev. G (C-1 0.40 × 0.55 con 12 #7 y lado largo norte–sur, V-1 0.30 × 0.50, V-2 0.30 × 0.55 y zapatas de E-03) cumplen derivas, columna fuerte–viga débil (≥ 1.20), cortante en nudos y presión en suelo en el modelo 3D preliminar. La memoria completa va aparte y la firma el ingeniero.",
        "6. Suelo: capacidad admisible supuesta qa = 15 t/m² a −1.50 m. Obligatorio estudio de suelos (tierra blanca/talpetate típicos del AMSS; verificar colapsabilidad y erosión). Desplante mínimo −1.50 m.",
        "7. Rev. L: la cisterna va bajo el jardín poniente. Las zapatas B3, B4 y E1, vecinas a la cisterna, se desplantan al nivel del fondo de la cisterna (−3.10 m) con concreto ciclópeo bajo la zapata. Primero se cuela la cisterna y luego se rellena compactado a su alrededor (E-07).",
        "8. Pérgolas de azotea (etapa 2): madera tratada o tubo ASTM A500 Gr. B, ancladas a la losa con placas y pernos de expansión; no aportan carga relevante.",
        "9. Inspección antes de cada colado (supervisión del propietario + visita del ingeniero estructural): fondo y tamaño de zapatas; armado, estribos y ganchos de 135° de columnas y nudos; separadores y recubrimientos; armado de vigas y bastones; cilindros de concreto (3 por colado, f'c a 28 días) y vibrado.",
    ], fs=5.6, width=125)
    rows = [["Material", "Especificación"],
            ["Concreto estructural", "f'c = 210 kg/cm² (21 MPa) a 28 días; zapatas, columnas, vigas, losas, escalera"],
            ["Concreto de cisterna", "f'c = 280 kg/cm², impermeabilizante integral, relación a/c ≤ 0.45"],
            ["Acero de refuerzo", "Grado 60, fy = 4200 kg/cm² (#3 en adelante); #2 grado 40"],
            ["Bloque de concreto", "15 × 20 × 40 y 10 × 20 × 40, f'm ≥ 70 kg/cm²; mortero tipo S; grout f'c 140 kg/cm²"],
            ["Recubrimientos", "zapatas 7.5 cm; columnas y vigas 4 cm; losas 2.5 cm; muros de cisterna 5 cm"],
            ["Losa", "vigueta pretensada y bovedilla h = 0.25 (0.20 + 0.05), malla electrosoldada 6 × 6 – 6/6"]]
    y = table(fr, 0.7, y - 0.1, [1.5, 5.3], rows, fs=5.5, rh=0.17)
    rows = [["Cargas de diseño (servicio)", "kg/m²"],
            ["Losa vigueta y bovedilla h 0.25 (verificar con fabricante)", "300"], ["Piso + mortero", "100"], ["Cielo falso + instalaciones", "35"],
            ["Muros divisorios (carga equivalente)", "150"], ["Carga muerta total entrepiso", "585"],
            ["Carga viva habitación (apartamentos)", "170"], ["Carga viva pasillos y escaleras comunes", "350"],
            ["Azotea: losa 300 + pendiente, impermeab. y piso 150 + cielo 35", "485"], ["Carga viva azotea transitable (uso común)", "350"]]
    y2 = table(fr, 7.9, 6.95 if False else y - 0.1, [3.3, 0.8], rows, fs=5.5, rh=0.165, align=["l", "r"])
    # predimensionamiento
    W1 = 188.6 * (0.585 + 0.25 * 0.17) * 2 + 188.6 * (0.485 + 0.25 * 0.35) + 24 * 0.4 * 0.4 * 9.0 * 2.4 + 162 * 0.75   # + muros exteriores y pretiles (≈ 162 t; PB al 50 %)
    rows = [["Elemento", "Predimensión", "Criterio"],
            ["Columna C-1", "0.40 × 0.55, 12 #7", "lado largo N–S; rige deriva en Y y columna fuerte–viga débil; uso P-M ≤ 0.47"],
            ["Viga V-1 (claros ≤ 4.5 m)", "0.30 × 0.50", "ancho 0.30 para nudo y rigidez; incluye losa"],
            ["Viga V-2 (claros 4.6–5.45 m)", "0.30 × 0.55", "ejes 1–7 entre A y B, B3–C3, B7–B8, C7–C8"],
            ["Viga corta VK (luz libre < 4 d)", "0.30 × 0.50", "B8–C8, A7'–A8, A7–A7', B1–B2: estribos @ 0.075"],
            ["Vigas de azotea", "V-1 / V-2", "como en entrepisos"],
            ["Losa L-1 (claros ≤ 4.0 m)", "h = 0.25", "viguetas en sentido oriente-poniente"],
            ["Losa L-2 (ala A, claros hasta 5.9 m)", "h = 0.25 o 0.30", "verificar tablas del fabricante; viguetas norte-sur"],
            ["Zapatas Z-1 / Z-2 / Z-4 / Z-5 / Z-6 / ZE", "1.80 / 2.00 / 2.10 / 2.20 / 2.30 / 1.00 (h 0.25–0.50)", "q ≤ 15 t/m² en servicio y ≤ 20 t/m² con sismo, con zapata y relleno"],
            ["Peso sísmico (modelo 3D)", "W = 626 t", "D + 0.25 L; V = 0.0917 W = 57.3 t"]]
    table(fr, 0.7, y2 - 0.2 if y2 < y else y - 0.2, [2.0, 2.2, 6.4], rows, fs=5.5, rh=0.17)
    save(pdf, fig)

# ------------------------------------------------------------------ E-02 fundaciones
def straps():
    F = m.footings(); C = colmap(); out = []
    for a, b in STRAPS:
        fa = next(f for f in F if any(c["id"] == a for c in f["cols"])); fb = next(f for f in F if any(c["id"] == b for c in f["cols"]))
        pa = (C[a]["x"], C[a]["y"]); pb = (C[b]["x"], C[b]["y"])
        out.append((a, b, pa, pb))
    return out

MESH = {"Z-1": ("#5", 0.15), "Z-2": ("#5", 0.15), "Z-4": ("#5", 0.12), "Z-5": ("#5", 0.12), "Z-6": ("#6", 0.15), "Z-3": ("#5", 0.15), "ZC": ("#5", 0.12), "ZE": ("#3", 0.15)}

def draw_mesh(ax, poly, s):
    """Parrilla inferior en ambos sentidos, recortada al polígono de la zapata (recubrimiento 0.075)."""
    g = poly.buffer(-0.075, join_style=2)
    if g.is_empty: return
    x0, y0, x1, y1 = g.bounds
    x = x0
    while x <= x1 + 1e-6:
        seg = LineString([(x, y0 - 1), (x, y1 + 1)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c="#b3261e", lw=0.22, z=5.5, alpha=0.75)
        x += s
    y = y0
    while y <= y1 + 1e-6:
        seg = LineString([(x0 - 1, y), (x1 + 1, y)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c="#b3261e", lw=0.22, z=5.5, alpha=0.75)
        y += s

def E02(pdf):
    fig, fr = page("E-02", "Planta de fundaciones armada", "1:75")
    ax = plan_axes(fig)
    struct_base(ax, "PB")
    F = m.footings()
    for f in F:
        shp(ax, f["poly"], fc="#f3e1c8" if f["type"] in ("Z-3", "ZC") else "#efefef", ec="k", lw=0.6, z=5)
        c = f["poly"].centroid
        ly = c.y - 0.42 if f["type"] != "ZC" else f["poly"].bounds[1] + 0.18
        if f["type"] != "ZC" and any(abs(k["x"] - c.x) < 0.75 and abs(k["y"] - (ly - 0.13)) < 0.55 for k in f["cols"]): ly = min(c.y + 0.95, f["poly"].bounds[3] - 0.25)   # Rev. M: el rótulo libra la columna en las zapatas de lindero
        bar, sp = MESH.get(f["type"], ("#5", 0.15))
        draw_mesh(ax, f["poly"], sp)
        txt(ax, c.x, ly, f["name"], fs=4.4, bold=True, z=9, color="#7a3e00" if f["type"] in ("Z-3", "ZC") else "k", bg="white")
        txt(ax, c.x, ly - 0.27, f"{bar} @{sp:.2f} a.s." + (" + sup." if f["type"] == "ZC" else ""), fs=3.6, z=9, color="#b3261e", bg="white")
    # vigas de amarre en todos los ejes
    for a, b, pa, pb in m.beam_lines():
        shp(ax, LineString([pa, pb]).buffer(0.15, cap_style=2), fc="none", ec="#555", lw=0.45, z=6, ls=(0, (4, 2)))
    for a, b, pa, pb in straps():
        shp(ax, LineString([pa, pb]).buffer(0.15, cap_style=2), fc="#cfe0f3", ec="#1f5fa8", lw=0.6, z=6)
        tt = 0.62 if (a, b) == ("W1", "B2") else 0.5
        txt(ax, pa[0] + (pb[0] - pa[0]) * tt + (0.3 if tt != 0.5 else 0.0), pa[1] + (pb[1] - pa[1]) * tt + (0.3 if tt == 0.5 else 0.0), "VE-1", fs=4.0, color="#1f5fa8", bold=True, bg="white")
    # soleras bajo muros interiores que no están en ejes
    sf = m.int_walls("PB", with_doors=False)
    shp(ax, sf.buffer(0.14, join_style=2), fc="none", ec="#7a7a7a", lw=0.35, z=4, ls=(0, (2, 1.5)))
    # cisterna
    cis = next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern")          # Rev. L: bajo el jardín poniente
    rect(ax, cis[0], cis[1], cis[2], cis[3], fc="#dfeaf5", ec="#1f5fa8", lw=0.7, z=5)
    txt(ax, (cis[0] + cis[2]) / 2, (cis[1] + cis[3]) / 2, "CISTERNA\nfondo −3.10\n(E-07)", fs=4.0, color="#1f5fa8")
    draw_columns(ax)
    north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, "PLANTA DE FUNDACIONES ARMADA", "1:75", "desplante −1.50 a −2.05 m (nota 5)")
    leg = [("#efefef", "Zapata aislada Z-1 / Z-2 / Z-4 / Z-5 / Z-6 / ZE"), ("#f3e1c8", "Zapata excéntrica Z-3 o combinada ZC"), ("#cfe0f3", "Viga de equilibrio VE-1 0.30 × 0.60"),
           ("dash", "Viga de amarre VA-1 0.30 × 0.40 (todos los ejes)"), ("k", "Columna C-1 / CE (escalera)"), ("mesh", "Parrilla inferior de zapata (a.s. = ambos sentidos)")]
    y = 10.45; fr.text(13.15, y, "SIMBOLOGÍA", fontsize=6.6, fontweight="bold"); y -= 0.22
    for c, t in leg:
        if c == "dash": fr.plot([13.15, 13.47], [y, y], color="#555", lw=0.8, ls=(0, (4, 2)))
        elif c == "mesh":
            fr.add_patch(Rectangle((13.15, y - 0.06), 0.32, 0.12, fc="white", ec="k", lw=0.3))
            for k in range(1, 6): fr.plot([13.15 + k * 0.32 / 6] * 2, [y - 0.06, y + 0.06], color="#b3261e", lw=0.3)
            for k in range(1, 3): fr.plot([13.15, 13.47], [y - 0.06 + k * 0.04] * 2, color="#b3261e", lw=0.3)
        else: fr.add_patch(Rectangle((13.15, y - 0.06), 0.32, 0.12, fc=c, ec="k", lw=0.3))
        fr.text(13.57, y, t, fontsize=5.5, va="center"); y -= 0.19
    notes(fr, 13.15, y - 0.1, [
        "NOTAS",
        "1. Todas las zapatas quedan dentro del lote; las de lindero son excéntricas Z-3 con viga de equilibrio VE-1.",
        "2. Soleras SF-1 (0.40 × 0.25) bajo todo muro de bloque; vigas de amarre VA-1 entre todas las zapatas.",
        "3. Las tuberías sanitarias pasan sobre las zapatas; no perforar pedestales ni vigas sin camisa aprobada.",
        "4. Parrillas: a.s. = ambos sentidos, recubrimiento 7.5 cm; ZC con parrilla superior #4 @0.20. Cuadro, VE-1 y VA-1 en E-03; arranques de columna en E-11.",
        "5. Rev. K: la calle baja ≈ 5 % hacia la esquina; desplante = 1.25 m bajo la acera frente a cada zapata, mínimo −1.50: zapatas hasta x ≈ 15 −1.50; x ≈ 18 −1.60/−1.65; x ≈ 21.7 −1.80; esquina y fachada oriente −1.95 a −2.05. Pedestales más altos en esas zapatas; confirmar con estudio de suelos y levantamiento.",
        "6. Rev. L: cisterna bajo el jardín poniente; zapatas vecinas B3, B4 y E1 según la nota 7 de E-01 y E-07.",
    ], fs=5.2, width=108)
    save(pdf, fig)

def footing_section(ax, B, t, x0=0.0, ecc=False, label=""):
    rect(ax, x0 - B / 2 - 0.3, -1.65, x0 + B / 2 + 0.3, 0.0, fc="none", ec="none", hatch="////", z=0)
    line(ax, [(x0 - B / 2 - 0.3, 0.0), (x0 + B / 2 + 0.3, 0.0)], lw=0.9, z=6)
    rect(ax, x0 - B / 2 - 0.05, -1.55, x0 + B / 2 + 0.05, -1.50, fc="#bbb", ec="k", lw=0.3, z=4)
    crect(ax, x0 - B / 2, -1.50, x0 + B / 2, -1.50 + t)
    xc = x0 if not ecc else x0 - B / 2 + 0.30
    crect(ax, xc - 0.30, -1.50 + t, xc + 0.30, -0.40); crect(ax, xc - 0.25, -0.40, xc + 0.25, 0.6)
    crect(ax, xc - 0.15 - (0 if not ecc else 0), -0.40, xc + 0.15 + (0.6 if ecc else 0.0), 0.0) if ecc else crect(ax, xc - 0.35, -0.40, xc + 0.35, 0.0)
    line(ax, [(x0 - B / 2 + 0.075, -1.50 + 0.075), (x0 + B / 2 - 0.075, -1.50 + 0.075)], lw=1.0, c="#b3261e", z=7)
    for k in range(int(B / 0.15) + 1): ax.add_patch(Circle((x0 - B / 2 + 0.075 + k * (B - 0.15) / max(1, int(B / 0.15)), -1.50 + 0.10), 0.012, fc="#b3261e", ec="none", zorder=7))
    for dx in (-0.19, -0.065, 0.065, 0.19): line(ax, [(xc + dx, -1.50 + 0.09), (xc + dx, 0.6)], lw=0.8, c="#b3261e", z=7)
    dim(ax, (x0 - B / 2, -1.50), (x0 + B / 2, -1.50), -0.22, f"{B:.2f}", fs=5)
    dim(ax, (x0 + B / 2, -1.50), (x0 + B / 2, -1.50 + t), -0.15, f"{t:.2f}", fs=5)
    dim(ax, (x0 - B / 2 - 0.15, -1.50), (x0 - B / 2 - 0.15, 0.0), 0, "1.50", fs=5, ext=False)

def E03(pdf):
    fig, fr = page("E-03", "Detalles de fundaciones y cuadro de zapatas", "1:25")
    for i, (B, t, ecc, nm, sub) in enumerate(((1.80, 0.40, False, "Z-1 / ZE", "1.80 × 1.80 × 0.40 (ZE 1.00 × 1.00 × 0.25)"), (2.10, 0.45, False, "Z-2 / Z-4 / Z-5 / Z-6", "se muestra Z-4; lado y peralte según cuadro"), (1.80, 0.40, True, "Z-3 + VE-1", "excéntrica de lindero"))):
        ax = sax(fig, 0.8 + i * 3.6, 6.3, (-1.35, 1.35), (-1.95, 0.75), 25)
        footing_section(ax, B, t, ecc=ecc)
        dtitle(fr, 0.7 + i * 3.6, 6.05, i + 1, f"ZAPATA {nm}", "1:25", sub)
    # SF-1 y VA-1
    ax = sax(fig, 11.75, 7.7, (-0.5, 0.6), (-0.75, 0.40), 25)
    rect(ax, -0.5, -0.75, 0.6, 0.0, fc="none", ec="none", hatch="////", z=0); line(ax, [(-0.5, 0.0), (0.6, 0.0)], lw=0.9, z=6)
    crect(ax, -0.20, -0.55, 0.20, -0.30); crect(ax, -0.075, -0.30, 0.075, 0.40, "b")
    for dx in (-0.14, 0.14):
        for dz in (-0.50, -0.35): ax.add_patch(Circle((dx * 0.8, dz), 0.012, fc="#b3261e", zorder=7))
    dim(ax, (-0.20, -0.55), (0.20, -0.55), -0.12, "0.40", fs=5); dim(ax, (0.20, -0.55), (0.20, -0.30), -0.15, "0.25", fs=5)
    dtitle(fr, 11.65, 7.45, 4, "SOLERA DE FUNDACIÓN SF-1", "1:25", "4 #4, est. #2 @ 0.20")
    ax = sax(fig, 14.3, 7.7, (-0.35, 0.45), (-0.75, 0.40), 25)
    crect(ax, -0.15, -0.60, 0.15, -0.20)
    for dx in (-0.10, 0.10):
        for dz in (-0.55, -0.25): ax.add_patch(Circle((dx, dz), 0.013, fc="#b3261e", zorder=7))
    rect(ax, -0.12, -0.58, 0.12, -0.22, fc="none", ec="#b3261e", lw=0.6, z=7)
    dim(ax, (-0.15, -0.60), (0.15, -0.60), -0.1, "0.30", fs=5); dim(ax, (0.15, -0.60), (0.15, -0.20), -0.12, "0.40", fs=5)
    dtitle(fr, 14.2, 7.45, 5, "VIGA DE AMARRE VA-1", "1:25", "2+2 #5, est. #3 @ 0.15")
    F = m.footings()
    rows = [["Zapata", "Columnas", "Planta (m)", "Peralte", "Refuerzo (indicativo)", "Cant."]]
    agg = {}
    for f in F:
        key = f["type"] if f["type"] not in ("Z-3", "ZC") else f["name"] + " (" + ",".join(c["id"] for c in f["cols"]) + ")"
        agg.setdefault(key, [f, []]); agg[key][1] += [c["id"] for c in f["cols"]]
    REF = {"Z-1": "#5 @ 0.15 ambos sentidos, lecho inferior", "Z-2": "#5 @ 0.15 ambos sentidos, lecho inferior", "Z-4": "#5 @ 0.12 ambos sentidos, lecho inferior",
           "Z-5": "#5 @ 0.12 ambos sentidos, lecho inferior", "Z-6": "#6 @ 0.15 ambos sentidos, lecho inferior", "Z-3": "#5 @ 0.15 inf. + VE-1 3 #6 sup / 2 #5 inf",
           "ZC": "#5 @ 0.12 inf. y #4 @ 0.20 sup.", "ZE": "#3 @ 0.15 ambos sentidos"}
    for k, (f, ids) in sorted(agg.items()):
        b = f["poly"].bounds; n = len(ids) if f["type"] not in ("Z-3", "ZC") else 1
        rows.append([k, ", ".join(sorted(ids)), f"{b[2] - b[0]:.2f} × {b[3] - b[1]:.2f}" + (" (polígono)" if f["type"] in ("Z-3", "ZC") else ""), f"{f['h']:.2f}", REF.get(f["type"], ""), str(n)])
    table(fr, 0.7, 5.1, [1.55, 1.75, 1.55, 0.5, 3.25, 0.4], rows, fs=5.2, rh=0.16, wrap=[None, 24, None, None, None, None])
    notes(fr, 10.2, 5.1, [
        "NOTAS DE FUNDACIONES",
        "1. Plantilla de concreto pobre e = 5 cm bajo toda zapata. Excavación a mano en los últimos 20 cm.",
        "2. Pedestal 0.55 × 0.70 desde la zapata hasta la viga de amarre; columna C-1 (12 #7) anclada con gancho de 90° (0.40) apoyado sobre la parrilla, amarrada antes del colado (E-11).",
        "3. Zapatas Z-3 de lindero: la columna queda en el borde; la viga de equilibrio VE-1 0.30 × 0.60 (3 #6 sup. corridas + 2 #5 inf., est. #3 @0.15, ancladas con gancho en ambas zapatas) toma el momento por excentricidad.",
        "4. VA-1 0.30 × 0.40 en todos los ejes: 2 #5 sup. + 2 #5 inf., est. #3 @0.15; traslapes fuera de las zapatas.",
        "5. Tamaños según el análisis preliminar (E-08): q ≤ 15 t/m² en servicio y ≤ 20 t/m² con sismo, con qa = 15 t/m² supuesto. Donde las zapatas requeridas se tocan se unieron en combinadas ZC. Ajustar con el estudio de suelos.",
        "6. Relleno compactado al 95 % Proctor modificado en capas de 15 cm; losa de piso sobre base de 15 cm de material selecto. Polígonos de ZC y Z-3 según E-02.",
    ], fs=5.4, width=88)
    save(pdf, fig)

# ------------------------------------------------------------------ E-04 entrepisos y E-05 techo
def E04(pdf):
    fig, fr = page("E-04", "Planta estructural de entrepisos N +3.00 y N +6.00", "1:75")
    ax = plan_axes(fig)
    struct_base(ax, "N1")
    shp(ax, m.FLOOR, fc="none", ec="k", lw=0.6, z=4)
    draw_beams(ax); draw_columns(ax); slab_arrows(ax)
    S = m.ST
    shp(ax, box(S["x0"], S["y0"], S["x1"], S["y2"]), fc="none", ec="#7a3e00", lw=0.5, ls=(0, (3, 2)), z=6)
    txt(ax, 13.0, 9.6, "escalera (E-07)", fs=4.2, color="#7a3e00")
    north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, "PLANTA ESTRUCTURAL DE ENTREPISOS", "1:75", "N +3.00 y N +6.00 idénticas")
    notes(fr, 13.15, 10.45, [
        "NOTAS",
        "1. L-1: vigueta y bovedilla h 0.25, viguetas oriente-poniente (claros ≤ 4.0 m). L-2 (ala A): norte-sur, claros hasta 5.9 m, peralte según fabricante.",
        "2. Nervio de borde 0.15 × 0.25 con 2 #4; bastones #3 @ 0.40 sobre vigas; malla 6×6–6/6 en capa de 5 cm.",
        "3. V-1 0.30 × 0.50, V-2 0.30 × 0.55 y vigas cortas VK (en rojo) según E-06; despiece en E-09 y E-10. Losa y huecos de ductos en E-12.",
    ], fs=5.2, width=74)
    save(pdf, fig)

def E05(pdf):
    fig, fr = page("E-05", "Planta estructural de azotea N +9.00", "1:75")
    ax = plan_axes(fig)
    struct_base(ax, "N2")
    shp(ax, m.FLOOR, fc="none", ec="k", lw=0.6, z=4)
    draw_beams(ax, roof=True); draw_columns(ax, labels=False)
    xx = 1.9
    inner = m.INT
    yy = 1.30
    while yy < 12.6:
        seg = LineString([(-1, yy), (26, yy)]).intersection(inner)
        for s in getattr(seg, "geoms", [seg]):
            if not s.is_empty: line(ax, list(s.coords), c="#777", lw=0.35, ls=(0, (6, 3)), z=5)
        yy += 0.90
    plans.pergolas(ax, labels=True)
    north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, "PLANTA ESTRUCTURAL DE AZOTEA", "1:75", "losa L-1 h 0.25 y vigas V-1 / V-2")
    notes(fr, 13.15, 10.45, [
        "NOTAS",
        "1. Losa de azotea de vigueta y bovedilla h 0.25 (como L-1 / L-2 de E-04), diseñada para 350 kg/m² de carga viva (azotea de uso común).",
        "2. Vigas V-1 / V-2 / VK en todos los ejes como en entrepisos; columnas C-1 0.40 × 0.55 hasta N +9.00 y columnetas de pretil @ 2.0 m.",
        "3. Pérgolas ancladas a la losa sobre ejes de vigas (placas 0.20 × 0.20 con 4 pernos de expansión Ø 1/2\").",
    ], fs=5.2, width=74)
    save(pdf, fig)

# ------------------------------------------------------------------ E-06 cuadros y detalles típicos
def col_detail(ax, b=0.30, nb=8, ttl="", h=None):
    if h is not None and nb == 12:
        # columna rectangular b (X) × h (Y), 12 barras: 4 por cara, estribo perimetral + 2 grapas por sentido
        crect(ax, -b / 2, -h / 2, b / 2, h / 2)
        c = 0.04 + 0.0127 + 0.011
        rect(ax, -b / 2 + 0.04, -h / 2 + 0.04, b / 2 - 0.04, h / 2 - 0.04, fc="none", ec="#b3261e", lw=0.8, z=7)
        xs = [-(b / 2 - c) + k * (b - 2 * c) / 3 for k in range(4)]; ys = [-(h / 2 - c) + k * (h - 2 * c) / 3 for k in range(4)]
        pts = [(x, ys[0]) for x in xs] + [(x, ys[-1]) for x in xs] + [(xs[0], y) for y in ys[1:-1]] + [(xs[-1], y) for y in ys[1:-1]]
        for x in xs[1:-1]: line(ax, [(x, -h / 2 + 0.04), (x, h / 2 - 0.04)], lw=0.6, c="#b3261e", z=7)
        for y in ys[1:-1]: line(ax, [(-b / 2 + 0.04, y), (b / 2 - 0.04, y)], lw=0.6, c="#b3261e", z=7)
        for (x, y) in pts: ax.add_patch(Circle((x, y), 0.011, fc="#b3261e", zorder=8))
        dim(ax, (-b / 2, -h / 2), (b / 2, -h / 2), -0.05, f"{b:.2f}", fs=5); dim(ax, (b / 2, -h / 2), (b / 2, h / 2), -0.05, f"{h:.2f}", fs=5)
        return
    crect(ax, -b / 2, -b / 2, b / 2, b / 2)
    c = 0.04 + 0.0095 + 0.0064
    rect(ax, -b / 2 + 0.04, -b / 2 + 0.04, b / 2 - 0.04, b / 2 - 0.04, fc="none", ec="#b3261e", lw=0.8, z=7)
    if nb == 12:
        t3 = 1 / 3
        pts = [(-1, -1), (-t3, -1), (t3, -1), (1, -1), (1, -t3), (1, t3), (1, 1), (t3, 1), (-t3, 1), (-1, 1), (-1, t3), (-1, -t3)]
        for k in (-t3, t3):
            line(ax, [(-b / 2 + 0.04, k * (b / 2 - c)), (b / 2 - 0.04, k * (b / 2 - c))], lw=0.6, c="#b3261e", z=7)
            line(ax, [(k * (b / 2 - c), -b / 2 + 0.04), (k * (b / 2 - c), b / 2 - 0.04)], lw=0.6, c="#b3261e", z=7)
    else:
        pts = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)] if nb == 8 else [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        line(ax, [(-b / 2 + 0.04, 0.0), (b / 2 - 0.04, 0.0)], lw=0.6, c="#b3261e", z=7)
    for (i, j) in pts: ax.add_patch(Circle((i * (b / 2 - c), j * (b / 2 - c)), 0.0064 if nb != 12 else 0.011, fc="#b3261e", zorder=8))
    dim(ax, (-b / 2, -b / 2), (b / 2, -b / 2), -0.05, f"{b:.2f}", fs=5)

def beam_detail(ax, bw, h, top, bot):
    crect(ax, -bw / 2, -h, bw / 2, 0.0); crect(ax, bw / 2, -0.25, bw / 2 + 0.25, 0.0)
    rect(ax, -bw / 2 + 0.04, -h + 0.04, bw / 2 - 0.04, -0.04, fc="none", ec="#b3261e", lw=0.8, z=7)
    for k in range(top): ax.add_patch(Circle((-bw / 2 + 0.055 + k * (bw - 0.11) / max(1, top - 1), -0.055), 0.008, fc="#b3261e", zorder=8))
    for k in range(bot): ax.add_patch(Circle((-bw / 2 + 0.055 + k * (bw - 0.11) / max(1, bot - 1), -h + 0.055), 0.008, fc="#b3261e", zorder=8))
    dim(ax, (-bw / 2, -h), (bw / 2, -h), -0.05, f"{bw:.2f}", fs=5); dim(ax, (-bw / 2, -h), (-bw / 2, 0.0), 0.06, f"{h:.2f}", fs=5)

def E06(pdf):
    fig, fr = page("E-06", "Cuadros de columnas y vigas, detalles típicos de armado", "1:10 / 1:20")
    items = [("C-1", lambda ax: col_detail(ax, b=0.40, nb=12, h=0.55), "0.40 × 0.55 · 12 #7 · est. #4 4 ramas @ 0.10"), ("V-1", lambda ax: beam_detail(ax, 0.30, 0.50, 2, 2), "2 #6 sup · 2 #6 inf corridas · est. #3"),
             ("V-2", lambda ax: beam_detail(ax, 0.30, 0.55, 3, 2), "2 #6 + bastón en apoyos (E-10) · 2 #6 inf"), ("VK", lambda ax: beam_detail(ax, 0.30, 0.50, 3, 3), "2 #6 sup e inf (+1 #5 en B8–C8) · est. @ 0.075"),
             ("VA-1", lambda ax: beam_detail(ax, 0.30, 0.40, 2, 2), "2 #5 sup · 2 #5 inf · est. #3 @ 0.15")]
    for i, (nm, fn, sub) in enumerate(items):
        ax = sax(fig, 0.8 + i * 3.15, 6.9, (-0.45, 0.6), (-0.65, 0.25) if nm != "C-1" else (-0.40, 0.40), 10 if nm == "C-1" else 20)
        fn(ax)
        dtitle(fr, 0.7 + i * 3.15, 6.65, i + 1, f"SECCIÓN {nm}", "1:10" if nm == "C-1" else "1:20", sub, fs=7)
    rows = [["Elemento", "Sección", "Refuerzo longitudinal (indicativo)", "Estribos", "Ubicación"],
            ["C-1", "0.40 × 0.55", "12 #7 (ρ = 2.11 %)", "#4, 4 ramas, @ 0.10 en toda la altura y en nudos (E-11)", "todas, lado de 0.55 en dirección N–S"],
            ["CE (escalera)", "0.30 × 0.30", "8 #4", "#3 @ 0.075 / 0.15", "E1, E2 hasta +7.60"],
            ["V-1", "0.30 × 0.50", "sup 2 #6, inf 2 #6 corridas; bastones y adicionales en E-09 / E-10", "#3 @ 0.10 en 1.00 m desde cada apoyo; @ 0.20 centro", "claros ≤ 4.5 m, entrepisos y azotea"],
            ["V-2", "0.30 × 0.55", "sup 2 #6 corridas + bastón 1 #5 o 1 #6 en apoyos (E-10), inf 2 #6", "#3 @ 0.10 en 1.10 m; @ 0.20 centro", "A–B ejes 1–7; B3–C3; B7–B8; C7–C8"],
            ["VK", "0.30 × 0.50", "2 #6 sup e inf corridas (+ 1 #5 sup e inf en B8–C8 de N+3.00)", "#3 @ 0.075 en toda la luz", "B8–C8, A7'–A8, A7–A7', B1–B2"],
            ["VA-1 / VE-1", "0.30 × 0.40 / 0.30 × 0.60", "2 #5 + 2 #5 / 3 #6 sup + 2 #5 inf", "#3 @ 0.15", "fundaciones"],
            ["Columneta / solera", "0.15 × 0.15 / 0.15 × 0.20", "4 #3", "#2 @ 0.15", "pretiles, tapias, cerramientos"]]
    yb_ = table(fr, 0.7, 5.5, [1.1, 1.4, 2.7, 3.6, 2.6], rows, fs=5.3, rh=0.17)
    notes(fr, 12.4, 5.5, [
        "DETALLES TÍPICOS",
        "1. Traslapes: #3 0.40 m, #4 0.55 m, #5 0.70 m, #6 0.85 m, #7 1.00 m; en columnas solo en la mitad central de la altura libre, con estribos @0.10 en todo el traslape (E-11).",
        "2. Ganchos sísmicos de 135° con extensión 6 db (≥ 7.5 cm) en estribos de columnas y vigas.",
        "3. Nudos viga-columna: continuar estribos de columna dentro del nudo.",
        "4. Anclaje de vigas en columnas extremas con gancho de 90° dentro del núcleo confinado.",
        "5. Muros de bloque: refuerzo vertical #3 @ 0.60 con grout, horizontal escalerilla cada 3 hiladas, solera de cerramiento bajo vigas y en dinteles; junta de 2 cm con columnas (sello elástico) si se desligan.",
        "6. Armados según el análisis preliminar Rev. G (E-08); despiece en E-09 a E-12. Rige la memoria de cálculo firmada del ingeniero estructural.",
    ], fs=5.3, width=66)
    save(pdf, fig)

# ------------------------------------------------------------------ E-07 escalera y cisterna
def E07(pdf):
    fig, fr = page("E-07", "Estructura de escalera y cisterna", "1:75 / 1:50 / 1:25")
    ax = sax(fig, 0.8, 2.95, (10.9, 5.9), (-1.8, 9.6), 75)
    elev.section(ax, ("x", 12.30), +1, (6.0, 10.6), labels=False, footing=False)
    elev.stair_section(ax, 12.30)
    for base in (0.0, 3.0, 6.0):
        line(ax, [(6.75, base + 0.08), (8.99, base + 1.588 - 0.15)], lw=1.1, c="#b3261e", z=8)
        line(ax, [(6.75, base - 0.05), (8.99, base + 1.588 - 0.27)], lw=1.1, c="#b3261e", z=8)
    crect(ax, 9.59, -1.50, 10.59, -1.25)
    txt(ax, 8.3, -0.75, "losa inclinada e = 0.15:\n#4 @ 0.15 long. sup. e inf.\n#3 @ 0.20 transversal", fs=4.4, color="#b3261e")
    dtitle(fr, 0.7, 2.7, 1, "SECCIÓN ESTRUCTURAL DE ESCALERA", "1:75", "tramo poniente; tramo oriente simétrico")
    ax = sax(fig, 5.4, 6.4, (11.3, 14.7), (6.5, 10.6), 50)
    S = m.ST
    shp(ax, box(S["x0"], S["y0"], S["x1"], S["y2"]), fc="#f2f2f2", ec="k", lw=0.5, z=3)
    shp(ax, box(S["xm0"], S["y0"], S["xm1"], S["y1"]), fc="#777", ec="k", lw=0.4, z=4)
    shp(ax, box(S["x0"], S["y2"] - 0.25, S["x1"], S["y2"]), fc="#cfe0f3", ec="#1f5fa8", lw=0.5, z=4)
    for c in m.ST_COLS: shp(ax, m.col_poly(c), fc="k", z=5)
    for x in (S["x0"] + 0.62, S["x1"] - 0.62): arrow(ax, (x, 6.9), (x, 8.85), lw=0.6, c="#b3261e", hw=0.1)
    txt(ax, 13.0, 9.95, "VD 0.25 × 0.40 (descanso)", fs=4.6, color="#1f5fa8"); txt(ax, 13.2, 7.8, "muro\ncentral\nMC 0.15", fs=4.2, color="white", rot=90)
    dtitle(fr, 5.3, 6.15, 2, "PLANTA ESTRUCTURAL DE ESCALERA", "1:50")
    # cisterna (Rev. L: bajo el jardín poniente, junto al cuarto de bombas)
    X0 = next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern")[0]
    ax = sax(fig, 9.9, 2.2, (X0 - 0.30, X0 + 2.35), (-3.4, 0.5), 25)
    rect(ax, X0 - 0.30, -3.4, X0 + 2.35, 0.0, fc="none", ec="none", hatch="////", z=0)
    crect(ax, X0, -3.10, X0 + 2.05, -2.90); crect(ax, X0, -2.90, X0 + 0.15, 0.0); crect(ax, X0 + 1.90, -2.90, X0 + 2.05, 0.0); crect(ax, X0, -0.15, X0 + 2.05, 0.0)
    rect(ax, X0 + 0.15, -2.90, X0 + 1.90, -0.15, fc="#e8f1fa", ec="none", z=3); line(ax, [(X0 + 0.15, -0.40), (X0 + 1.90, -0.40)], lw=0.6, c="#1f5fa8", ls=(0, (4, 2)), z=5)
    rect(ax, X0 + 0.45, -0.15, X0 + 1.05, 0.10, fc="white", ec="k", lw=0.6, z=6)
    dim(ax, (X0 + 0.15, -2.90), (X0 + 1.90, -2.90), -0.25, "1.75 (1.55 en N-S)", fs=5); dim(ax, (X0 + 2.15, -2.90), (X0 + 2.15, -0.40), 0, "2.40 útil", fs=5, ext=False)
    for z, t in ((-3.0, "losa de fondo e = 0.20, #4 @ 0.15 doble lecho"), (-1.5, "muros e = 0.15, #4 @ 0.15 doble lecho, f'c 280"), (-0.07, "losa superior e = 0.15; tapadera hermética 0.60 × 0.60 con brocal de 0.10 sobre la grama"),
                 (-0.4, "nivel máx. de agua (rebalse)")):
        leader(ax, (X0 + 0.75 if z > -2.95 else X0 + 1.15, z), (X0 + 0.80, z + 0.28), t, fs=4.6)
    dtitle(fr, 9.8, 1.95, 3, "CISTERNA 6.5 m³ (SECCIÓN)", "1:25", "bajo el jardín poniente (nivel −0.05), junto al cuarto de bombas; impermeabilizante integral")
    notes(fr, 9.9, 10.45, [
        "NOTAS DE ESCALERA Y CISTERNA",
        "1. Tramos: losas inclinadas e = 0.15 apoyadas en la viga del eje B (y 6.60) y en la viga de descanso VD; el muro central MC 0.15 (#4 @ 0.20 vertical y horizontal) va de zapata corrida a +6.90.",
        "2. Descansos e = 0.15 apoyados en MC, en VD y en columnas E1–E2 (CE 0.30 × 0.30, zapatas ZE 1.00 × 1.00 × 0.25).",
        "3. Junta de 2 cm entre losa de tramo y losa del edificio en la llegada, con apoyo de neopreno, para no rigidizar el marco.",
        "4. Cisterna monolítica de concreto f'c 280 con impermeabilizante integral; prueba de estanqueidad 72 h antes de rellenar; juntas de colado con banda PVC.",
        "5. Las zapatas vecinas a la cisterna (B3, B4 y E1) se desplantan a −3.10 o se diseña el empuje en los muros (E-01, nota 7). Losa superior calculada para 0.20 m de tierra y carga peatonal (no vehicular).",
    ], fs=5.4, width=110)
    save(pdf, fig)

# ------------------------------------------------------------------ E-08 resumen del análisis sísmico (Rev. F)
def E08(pdf):
    import json
    S = json.load(open(__import__("rutas").aqui("sismo_resumen.json")))
    fig, fr = page("E-08", "Resumen del análisis sísmico preliminar", "Sin escala")
    fr.text(0.7, 10.5, "RESUMEN DEL ANÁLISIS SÍSMICO PRELIMINAR — ESTRUCTURA REV. G", fontsize=8, fontweight="bold")
    y = notes(fr, 0.7, 10.28, [
        "Modelo 3D de marcos (OpenSeesPy) con la geometría de estos planos: 24 columnas C-1, vigas V-1 / V-2 / VK en N +3.00, +6.00 y +9.00, vigas de amarre a −0.20 y empotramiento en la cara superior de las zapatas (−1.10). Losas como diafragmas rígidos; inercias agrietadas 0.70 Ig (columnas) y 0.35 Ig (vigas). Método estático equivalente de la NTDS con torsión accidental. La memoria de cálculo completa se entrega aparte; el diseño definitivo y su firma corresponden al ingeniero estructural.",
    ], fs=5.6, width=150)
    rows = [["Parámetro", "Valor"],
            ["Zona sísmica / A", "I / 0.40"], ["Importancia I", "1.0 (vivienda)"], ["Suelo (supuesto)", "S2: Co = 2.75, To = 0.50 s"],
            ["Sistema", "marcos de concreto, detallado especial"], ["R / Cd", "12 / 8"],
            ["Período T (método A)", f"0.073 × 9.0^0.75 = {S['T_A']:.2f} s"], ["Cs = A·I·Co / R", f"{S['Cs']:.4f}"],
            ["Peso sísmico W (D + 0.25 L)", f"{S['W']:.0f} t"], ["Cortante basal V (servicio)", f"{S['V']:.1f} t"],
            ["Torsión accidental", f"5 % × {S['AX']:.2f} (irregularidad torsional en Y)"],
            ["Combinaciones", "1.4D+1.7L · 1.05D+1.275L±1.40E · 0.9D±1.43E; E = 100 % + 30 %"]]
    y1 = table(fr, 0.7, y - 0.15, [1.75, 2.65], rows, fs=5.4, rh=0.17)
    rows = [["Nivel", "W (t)", "h (m)", "F (t)", "V acum. (t)"]]
    acc = 0.0
    for L in sorted(S["levels"], key=lambda d: -d["z"]):
        acc += L["F"]; rows.append([f"N +{L['z']:.2f}", f"{L['W']:.1f}", f"{L['z']:.2f}", f"{L['F']:.1f}", f"{acc:.1f}"])
    y2 = table(fr, 0.7, y1 - 0.25, [0.9, 0.85, 0.85, 0.85, 0.95], rows, fs=5.4, rh=0.17, align=["l", "r", "r", "r", "r"])
    rows = [["Modo", "T (s)", "Masa X", "Masa Y", "Torsión"]]
    for k, p in enumerate(S["modal"][:3]):
        rows.append([str(k + 1), f"{p['T']:.2f}", f"{p['mx'] * 100:.0f} %", f"{p['my'] * 100:.0f} %", f"{p['mr'] * 100:.0f} %"])
    y3 = table(fr, 0.7, y2 - 0.25, [0.9, 0.85, 0.85, 0.85, 0.95], rows, fs=5.4, rh=0.17, align=["l", "r", "r", "r", "r"])
    # derivas
    name = {3.0: "PB (−0.20 a +3.00)", 6.0: "Nivel 1 (+3.00 a +6.00)", 9.0: "Nivel 2 (+6.00 a +9.00)"}
    D = {(d["dir"], d["z"]): d for d in S["drift"]}
    rows = [["Entrepiso", "h (m)", "Δe X (mm)", "Cd·Δ/h X", "Δe Y (mm)", "Cd·Δ/h Y", "Límite", "máx/prom Y"]]
    for z in (9.0, 6.0, 3.0):
        dx, dy = D[("X", z)], D[("Y", z)]
        rows.append([name[z], f"{dx['h']:.2f}", f"{dx['de'] * 1000:.1f}", f"{dx['pct']:.2f} %", f"{dy['de'] * 1000:.1f}", f"{dy['pct']:.2f} %", "1.50 %", f"{dy['tors']:.2f}"])
    y4 = table(fr, 5.6, y - 0.15, [1.6, 0.5, 0.75, 0.75, 0.75, 0.75, 0.6, 0.75], rows, fs=5.4, rh=0.17, align=["l"] + ["r"] * 7)
    # perfil de derivas
    axd = fig.add_axes([6.0 / PW, (y4 - 5.0) / PH, 2.7 / PW, 4.4 / PH])
    zs = [0.0, 3.0, 6.0, 9.0]
    for dname, col, ls in (("X", "#888888", "-"), ("Y", "#1f5fa8", "-")):
        v = [0.0] + [D[(dname, z)]["pct"] for z in (3.0, 6.0, 9.0)]
        xs, ys = [], []
        for k in range(3): xs += [v[k + 1], v[k + 1]]; ys += [zs[k], zs[k + 1]]
        axd.plot(xs, ys, color=col, lw=1.4, ls=ls, label=f"dirección {dname}")
    axd.axvline(1.5, color="#b3261e", lw=0.9, ls=(0, (4, 2))); axd.text(1.52, 8.3, "límite 1.50 %", fontsize=5.2, color="#b3261e")
    axd.set_xlim(0, 2.0); axd.set_ylim(0, 9.5); axd.set_xlabel("deriva inelástica Cd·Δ/h (%)", fontsize=5.4); axd.set_ylabel("altura (m)", fontsize=5.4)
    axd.tick_params(labelsize=5); axd.legend(fontsize=5, frameon=False, loc="lower right")
    for sp in ("top", "right"): axd.spines[sp].set_visible(False)
    fr.text(5.6, y4 - 0.32, "Perfil de derivas por entrepiso (envolvente con torsión accidental)", fontsize=5.6, fontweight="bold")
    # revisiones
    rows = [["Revisión (ACI 318-99, marcos especiales)", "Resultado Rev. G", "Requisito"],
            ["Deriva máxima (Y, nivel 1)", f"{max(d['pct'] for d in S['drift']):.2f} %", "≤ 1.50 %"],
            ["Columnas C-1 a flexocompresión (uso máx.)", f"{S['col_dcr']:.2f}", "≤ 1.00"],
            ["Carga axial de gravedad en columnas", f"≤ {S['axial']:.2f} Ag f'c", "—"],
            ["Columna fuerte–viga débil ΣMnc / ΣMnb (mín.)", f"{S['scwb_min']:.2f}", "≥ 1.20"],
            ["Cortante en nudos (uso máx.)", f"{S['joint_max']:.2f}", "≤ 1.00"],
            ["Cortante por capacidad en columnas Ve", f"{S['col_Ve']:.0f} t → #4 4 ramas @ 0.10", "Ash ≥ " + f"{S['Ash_req']:.2f} cm² (@ 0.10)"],
            ["Cuantía máxima en vigas", f"{S['beam_rho_max'] * 100:.2f} %", "≤ 1.61 % (0.75 ρb)"],
            ["Cortante por capacidad en vigas (máx., VK B8–C8)", f"{S['beam_Ve_max']:.0f} t → #3 @ 0.075", "—"],
            ["Presión en zapatas, servicio / con sismo (máx.)", f"{S['foot_q_max']:.1f} / {S['foot_qE_max']:.1f} t/m²", "≤ 15 / ≤ 20 t/m² (qa supuesto)"]]
    y5 = table(fr, 9.15, y4 - 0.32, [2.85, 1.65, 1.75], rows, fs=5.4, rh=0.17)
    notes(fr, 9.15, y5 - 0.2, [
        "PENDIENTES PARA EL DISEÑO DEFINITIVO",
        "1. Estudio de suelos: tipo de perfil (Co, To), capacidad admisible y desplante. Con otro suelo cambian fuerzas y zapatas.",
        "2. R = 12 exige detallado especial y supervisión; con detallado intermedio (R = 5) las fuerzas serían 2.4 veces mayores.",
        "3. Análisis modal espectral con P-Δ; diafragma en U (colectores en esquinas del patio); losas de vigueta según fabricante; escalera, cisterna y armado de zapatas.",
        "4. Muros de bloque desligados con junta de 2 cm: si se ligan a los marcos, el modelo deja de ser válido.",
        "5. Rev. L: los muros nuevos de planta baja (apto. C y bodegas) se apoyan en soleras de fundación y no cargan el marco; llevan la misma junta de E-12. Sin ella, los antepechos de V-13 a V-15 formarían columnas cortas y el oriente quedaría más rígido que el poniente. El análisis no se repitió: verificar en el diseño definitivo.",
    ], fs=5.3, width=92)
    save(pdf, fig)
