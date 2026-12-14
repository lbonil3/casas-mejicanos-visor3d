"""Hojas de arquitectura: conjunto, plantas, acotadas, techos, cielos."""
import math
import m, mep, plans
from dr import *
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union

PX0, PY0 = 0.75, 1.55          # origen de plantas 1:75 en la hoja

def site_numbers():
    rp_pb = m.room_polys("PB"); rp_t = m.room_polys("N1")
    lot = m.LOTP.area; fp = m.FLOOR.area; can = box(*m.CANOPY).area if m.CANOPY else 0.0
    built = fp * 3
    garden = m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
    east = m.LOTP.difference(m.FLOOR).intersection(Polygon([(m.xe(1.0), 1.0), (30, 1.0), (30, 15), (m.xe(15.0), 15.0)]))
    north_ = m.LOTP.difference(m.FLOOR).difference(m.PATIO).intersection(Polygon([(0, 6.0), (30, 6.0), (30, 15), (0, 15)])).difference(east)
    perm = garden.area + east.area + north_.area
    A = sum(r["area"] for r in rp_t if r["apt"] == "A"); B = sum(r["area"] for r in rp_t if r["apt"] == "B")
    C = sum(r["area"] for r in rp_pb if r["apt"] == "C")          # Rev. L: apto. C en planta baja
    return dict(lot=lot, fp=fp, can=can, built=built, perm=perm, garden=garden.area, east=east.area, north=north_.area, A=A, B=B, C=C,
                fos=(fp + can) / lot, fot=built / lot, H=sum(r["area"] for r in rp_t if r["code"] == "H"))

def cutmarks(ax, level):
    cutmark(ax, (-1.05, 4.0), (27.75, 4.0), "A", "A-13", look=(0, 1))
    cutmark(ax, (12.30, -1.45), (12.30, 13.0), "B", "A-14", look=(1, 0))
    cutmark(ax, (6.0, -1.45), (6.0, 13.6), "C", "A-14", look=(1, 0))
    cutmark(ax, (22.60, -1.45), (22.60, 10.55), "D", "A-15", look=(1, 0))
    cutmark(ax, (-0.2, 8.30), (28.30, 8.30), "E", "A-15", look=(0, 1))

def elevmarks(ax):
    elevmark(ax, 9.3, -1.45, "1", "A-10", look=(0, 1)); elevmark(ax, 28.40, 5.0, "1", "A-11", look=(-1, 0))
    elevmark(ax, -1.05, 11.2, "2", "A-11", look=(1, 0)); elevmark(ax, 17.0, 12.9, "1", "A-12", look=(0, -1))

LEG_PLAN = [("muro", "Muro de bloque de concreto (exterior 0.15 / interior 0.12)"), ("col", "Columna de concreto reforzado C-1 0.40 × 0.55"),
            ("V", "Ventana (ver cuadro A-22)"), ("P", "Puerta / cortina / rejilla (ver A-21 y A-25)"), ("npt", "Nivel de piso terminado"),
            ("cut", "Línea de sección / elevación (letra / hoja)")]

def legend(fr, x, y, items=LEG_PLAN, fs=5.6, title="SIMBOLOGÍA"):
    fr.text(x, y, title, fontsize=6.6, fontweight="bold"); y -= 0.22
    for k, t in items:
        if k == "muro": fr.add_patch(Rectangle((x, y - 0.05), 0.32, 0.09, fc=plans.WALL_FC, ec="none"))
        elif k == "col": fr.add_patch(Rectangle((x + 0.1, y - 0.07), 0.12, 0.12, fc="k"))
        elif k == "V": fr.add_patch(RegularPolygon((x + 0.16, y), 6, radius=0.09, fc="white", ec="k", lw=0.5)); fr.text(x + 0.16, y, "V", fontsize=4, ha="center", va="center")
        elif k == "P": fr.add_patch(Circle((x + 0.16, y), 0.085, fc="white", ec="k", lw=0.5)); fr.text(x + 0.16, y, "P", fontsize=4, ha="center", va="center")
        elif k == "npt": fr.add_patch(Rectangle((x, y - 0.06), 0.32, 0.12, fc="white", ec="k", lw=0.5)); fr.text(x + 0.16, y, "NPT", fontsize=3.6, ha="center", va="center")
        elif k == "cut":
            fr.add_patch(Circle((x + 0.16, y), 0.09, fc="white", ec="k", lw=0.5)); fr.plot([x + 0.07, x + 0.25], [y, y], color="k", lw=0.4)
            fr.text(x + 0.16, y + 0.04, "A", fontsize=3.4, ha="center", va="center", fontweight="bold")
        elif k == "dash": fr.plot([x, x + 0.32], [y, y], color="k", lw=0.5, ls=(0, (3, 2)))
        elif k == "grid": fr.add_patch(Circle((x + 0.16, y), 0.085, fc="white", ec="k", lw=0.5)); fr.text(x + 0.16, y, "2", fontsize=4, ha="center", va="center")
        else: fr.add_patch(Rectangle((x, y - 0.06), 0.32, 0.12, fc=k, ec="k", lw=0.3))
        fr.text(x + 0.42, y, t, fontsize=fs, va="center"); y -= 0.19
    return y

def area_table(fr, x, y, level, w=(0.55, 1.6, 0.6), fs=5.3):
    rows = [["Código", "Ambiente", "Área m²"]]
    rp = m.room_polys(level)
    for r in rp: rows.append([r["code"], r["name"], f"{r['area']:.2f}"])
    apts = "AB" if level != "PB" else "C"
    for apt in apts: rows.append(["", f"Total útil apartamento {apt}", f"{sum(r['area'] for r in rp if r['apt'] == apt):.2f}"])
    rows.append(["", "Total útil de la planta", f"{sum(r['area'] for r in rp):.2f}"])
    n = len(rows)
    return table(fr, x, y, w, rows, fs=fs, rh=0.135, align="lll" if False else ["l", "l", "r"], bold_rows=tuple(range(n - 1 - len(apts), n)))

def plan_axes(fig):
    return sax(fig, PX0, PY0, plans.XLIM, plans.YLIM, 75)

# ------------------------------------------------------------------ A-01 conjunto
def A01(pdf):
    fig, fr = page("A-01", "Planta de conjunto y datos del terreno", "1:100")
    ax = sax(fig, 0.55, 1.75, (-1.6, 29.0), (-3.4, 15.2), 100)
    S = site_numbers()
    shp(ax, m.LOTP, fc="#fbfbf7", ec="none", z=0)
    plans.draw_lot(ax)
    shp(ax, m.FLOOR, fc="#d9d9d9", ec="k", lw=0.9, z=3)
    shp(ax, m.FLOOR, fc="none", ec="#777", lw=0, hatch="////", z=3)
    shp(ax, m.stair_poly(), fc="white", ec="k", lw=0.5, z=4)
    for i in range(9): line(ax, [(m.ST["x0"], 6.75 + i * 0.28), (m.ST["xm0"], 6.75 + i * 0.28)], lw=0.25, z=5)
    for j in range(8): line(ax, [(m.ST["xm1"], 8.99 - j * 0.28), (m.ST["x1"], 8.99 - j * 0.28)], lw=0.25, z=5)
    garden = m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
    shp(ax, garden, fc="#e6f0e1", ec="#7b9a6e", lw=0.3, z=2)
    east = m.LOTP.difference(m.FLOOR).intersection(Polygon([(m.xe(1.0), 1.0), (30, 1.0), (30, 15), (m.xe(15.0), 15.0)])); shp(ax, east, fc="#e6f0e1", ec="#7b9a6e", lw=0.3, z=2)
    plans.tapias(ax)
    txt(ax, 11.0, -2.75, "PJE. QUINTA AMALIA", fs=7, style="italic"); txt(ax, 28.25, 3.0, "AV. SANTIAGO", fs=7, rot=77.3, style="italic")
    line(ax, [(-1.2, -0.30), (26.0, -0.30)], lw=0.35, c="#555")
    txt(ax, 13.0, 3.8, "EDIFICIO DE APARTAMENTOS\n3 plantas + azotea con pérgolas\nNPT PB ±0.00", fs=6.2, bold=True, bg="white")
    txt(ax, 9.7, 9.6, "JARDÍN\n−0.05", fs=5.2, color="#456"); txt(ax, 16.3, 8.8, "JARDÍN\n−0.05", fs=5.2, color="#456")
    txt(ax, 13.0, 11.0, "escalera abierta\nhasta la azotea", fs=4.6, color="#333")
    # linderos: longitudes y rumbos (respecto al norte del plano)
    P = m.LOT + [m.LOT[0]]
    for p, q in zip(P[:-1], P[1:]):          # Rev. M: solo los lados rectos de la parcela catastral (la curva de la esquina se rotula aparte)
        L_ = math.hypot(q[0] - p[0], q[1] - p[1]); az = (math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) + 360) % 360
        if L_ > 2.0: dim(ax, p, q, -0.75, f"{L_:.2f} m · azimut {az:.1f}°", fs=5.0)
    for i, (x, y) in enumerate(m.LOT_MAIN):
        txt(ax, x + (-0.45 if x < 10 else 0.45), y + (-0.40 if y < 5 else 0.40), f"V{i + 1}", fs=5, bold=True)
    _cv = LineString(m.LOT[3:-1]); txt(ax, 26.6, 1.75, f"curva de la esquina\n(desarrollo {_cv.length:.2f} m)", fs=4.2, color="#555", ha="left")
    # retiros
    _xm = m.LOT_MID[0]; dim(ax, (_xm, m.ys(_xm)), (_xm, 1.0), 0.0, f"{1.0 - m.ys(_xm):.2f}", fs=4.6, ext=False)          # Rev. M: retiro frontal máximo (0 en los extremos)
    txt(ax, 20.0, m.yn(20.0) + 0.45, "colindancia norte (junta de 5 cm)", fs=4.2, color="#555", rot=-10.5)
    for _y in (4.6, 7.6):
        _p = (m.xe(_y), _y); _d = (m.xle(_y) - m.xe(_y)) * m.E_DIR[1]; dim(ax, _p, (_p[0] - m.E_N[0] * _d, _p[1] - m.E_N[1] * _d), 0, f"{_d:.2f}", fs=4.6, ext=False)
    dim(ax, (m.xl(11.0), 11.0), (m.xw(11.0), 11.0), 0, f"{m.xw(11.0) - m.xl(11.0):.2f}", fs=4.2, ext=False)
    dim(ax, (m.xw(1.0), 1.0), (m.xe(1.0), 1.0), -2.5, None, fs=5)
    for x0_, x1_ in ((1.45, 3.65), (4.10, 7.80), (8.10, 11.40), (14.60, 17.90), (18.20, 21.55)): arrow(ax, ((x0_ + x1_) / 2, -0.9), ((x0_ + x1_) / 2, 0.8), lw=0.4, c="#666", hw=0.1)
    arrow(ax, (13.0, -0.9), (13.0, 0.8), lw=0.6, c="#1f5fa8", hw=0.12); txt(ax, 13.0, -1.15, "acceso peatonal", fs=4.6, color="#1f5fa8")
    txt(ax, 5.95, -1.15, "accesos vehiculares (5 cajones)", fs=4.6, color="#555")
    arrow(ax, (25.75, 0.75), (25.05, 2.05), lw=0.6, c="#1f5fa8", hw=0.12); txt(ax, 26.1, 0.5, "apto. C", fs=4.6, color="#1f5fa8")          # Rev. M: entrada del apto. C por el ochave
    north(ax, 0.3, 13.6, r=0.55)
    scalebar(ax, 17.0, -3.1, L=10, step=2)
    dtitle(fr, 0.6, 1.62, 1, "PLANTA DE CONJUNTO", "1:100")
    # datos
    x0, y0 = 12.75, 10.45
    fr.text(x0, y0, "DATOS DEL TERRENO Y DEL PROYECTO", fontsize=7.2, fontweight="bold")
    rows = [["Concepto", "Valor"],
            ["Ubicación", "Mejicanos, San Salvador (13.7313 N, 89.2220 O)"],
            ["Área del lote (parcela catastral 0608U180097)", f"{m.LOT_AREA_CNR:.1f} m²"],
            ["Huella edificada PB (incl. muros)", f"{S['fp']:.2f} m²"],
            ["Factor de ocupación del suelo (FOS)", f"{S['fos']:.2f}"],
            ["Área construida cerrada (3 plantas)", f"{S['built']:.2f} m²"],
            ["Factor de ocupación total (FOT)", f"{S['fot']:.2f}"],
            ["Área permeable (jardines y retiros)", f"{S['perm']:.2f} m² ({S['perm'] / S['lot'] * 100:.0f} %)"],
            ["Apartamentos", "5 (C en planta baja; A y B en N1 y N2)"],
            ["Área útil apto. A / B / C", f"{S['A']:.2f} / {S['B']:.2f} / {S['C']:.2f} m²"],
            ["Estacionamientos", "5 autos (1 compacto) + 2 motos + 3 bicicletas"],
            ["Altura máxima (a remate de pretil)", "10.30 m · 3 plantas"],
            ["Uso", "Habitacional multifamiliar"]]
    yb_ = table(fr, x0, y0 - 0.1, [1.95, 1.95], rows, fs=5.4, rh=0.165)
    notes(fr, x0, yb_ - 0.12, [
        "NOTAS",
        "1. Rev. M: polígono y área tomados de la parcela catastral 0608U180097 del CNR (sector U18 de Mejicanos), según la capa de planimetría del geovisor de OPAMSS. Son linderos referenciales: verificar con escritura, ubicación catastral del CNR y levantamiento topográfico antes de solicitar permisos.",
        f"2. Rev. M: el edificio conserva su tamaño en un lote 9 % menor. El muro norte queda en colindancia, la fachada sur toca el lindero en sus dos extremos (retiro frontal de 0 a {1.0 - m.LOT_MID[1]:.2f} m) y el retiro a la Av. Santiago mide de {(m.xle(4.0) - m.xe(4.0)) * m.E_DIR[1]:.2f} a {(m.xle(8.3) - m.xe(8.3)) * m.E_DIR[1]:.2f} m. FOS, FOT, retiros, área permeable y estacionamientos deben confrontarse con la calificación de lugar y la línea de construcción que emita OPAMSS.",
        "3. Desde el 16/02/2023 (reforma Art. VI.33-A) la dotación de estacionamientos es referencial; confirmar con OPAMSS las condiciones que aplique al calificar el proyecto (5 viviendas, 5 cajones, uno de ellos compacto).",
        "4. La escalera común es abierta y sube hasta la azotea sin cubierta; las pérgolas de la azotea no son área techada cerrada (confirmar criterio con OPAMSS).",
    ], fs=5.4, width=80)
    # croquis de ubicación (esquemático)
    cx, cy = 12.85, 2.15
    fr.add_patch(Rectangle((cx, cy), 3.7, 2.0, fc="#fafafa", ec="k", lw=0.5))
    fr.text(cx + 0.08, cy + 1.86, "CROQUIS DE UBICACIÓN (esquemático, sin escala)", fontsize=5.2, fontweight="bold")
    fr.plot([cx + 0.2, cx + 3.5], [cy + 0.55, cy + 0.55], color="#999", lw=4); fr.text(cx + 1.2, cy + 0.32, "Pje. Quinta Amalia", fontsize=5, style="italic")
    fr.plot([cx + 2.55, cx + 3.05], [cy + 0.2, cy + 1.75], color="#999", lw=4); fr.text(cx + 3.12, cy + 1.2, "Av. Santiago", fontsize=5, style="italic", rotation=72)
    fr.add_patch(MPoly([(cx + 1.3, cy + 0.72), (cx + 2.5, cy + 0.72), (cx + 2.62, cy + 1.12), (cx + 1.42, cy + 1.32)], fc="#c33", ec="k", lw=0.4))
    fr.text(cx + 1.25, cy + 1.48, "PROYECTO", fontsize=5.2, fontweight="bold", color="#c33")
    fr.text(cx + 0.1, cy + 0.08, "Mejicanos, San Salvador · 13.7313 N, 89.2220 O", fontsize=4.8)
    save(pdf, fig)

# ------------------------------------------------------------------ plantas arquitectónicas
NOTES_PB = [
    "NOTAS — PLANTA BAJA",
    "1. NPT ±0.00 = vestíbulo y apto. C. El Pje. Quinta Amalia sube ≈ 5 % al poniente (acera +0.55 en el lindero poniente, −0.75 en la esquina) y la Av. Santiago ≈ 3 % al norte, según DEM de 30 m: confirmar con topografía.",
    "2. Estacionamientos con piso inclinado: E-4 y E-5 al 5 % (−0.07 a −0.44); E-1 a E-3 al 3 % (+0.07 a +0.40), con ≥ 2.05 m libres bajo la viga de fachada y canaleta con rejilla (A-25). E-1 es compacto (2.9 m al frente, 2.3 m al fondo, cortina de 2.20 m); 2 motos junto al E-2 y 3 bicicletas colgadas al fondo del E-1.",
    "3. Apto. C: 2.45 m libres bajo vigas; acceso por el ochave (P-9, 3 gradas) y salida sin gradas al jardín (P-10). Muros de 15 cm hacia el estacionamiento; ventanas con antepecho 0.90 y reja.",
    "4. Jardín y andadores a −0.05 con tragantes (H-07); el lado oriente es el patio del apto. C (seto). Jardineras bajo la escalera.",
    "5. Cisterna de 6.5 m³ útiles bajo el jardín poniente, junto al cuarto de bombas (H-02, E-07). Bodegas a +0.28 y cuarto de basura a +0.24.",
    "6. Rev. M: centro de medición (5 + 1) en la fachada oriente, bajo la V-9, legible desde la acera; tablero TSC en el vestíbulo. Medidor ANDA junto al eje 3.",
    "7. Cotas en A-05. Mobiliario y vehículos, referenciales.",
]
NOTES_T = [
    "NOTAS — PLANTA TÍPICA",
    "1. N1 (NPT +3.00) y N2 (NPT +6.00) son idénticas, salvo la llegada de la escalera.",
    "2. Altura libre: salas, comedores, dormitorios y cocinas 2.45 m bajo vigas (Art. VI.4: ≥ 2.40 m); baños y pasillos 2.30 m bajo el cielo de instalaciones (G-05).",
    "3. Sin ventanas a las colindancias poniente y norte (Art. VI.5). Baños sin ventana: extractor a ducto.",
    "4. Cocina eléctrica (sin gas). Calentador instantáneo de 18 kW y torre lavadora-secadora en el clóset de servicio C.S.",
    "5. Barandal de vidrio templado h = 1.00 m en V-2, V-5 y V-10.",
    "6. Cotas en A-06. Mobiliario referencial.",
    "7. Apto. B: dormitorio principal en la esquina (B-03); B-05 es el dormitorio 2, con baño privado. Clóset de blancos (0.45 m) en cada pasillo.",
    "8. Celosías de lamas de acero (+2.40 a +10.00) a los costados de la escalera: privacidad de V-10 y V-12, ≥ 50 % libre.",
    "9. Rev. L: baños del apto. A 0.60 m más anchos (tabique en x = 4.55); baño privado B con ducha de 0.90 en la esquina de mayor fondo.",
]

def plan_sheet(pdf, code, title, level, mode, notes_l, legend_items=LEG_PLAN, table_level=None):
    fig, fr = page(code, title, "1:75")
    ax = plan_axes(fig)
    plans.plan(ax, level, mode)
    plans.axes(ax, level)
    cutmarks(ax, level)
    if level == "PB": elevmarks(ax)
    if mode == "dim":
        plans.dims_exterior(ax, level); plans.dims_interior(ax, level)
    north(ax, 0.4, 13.2)
    scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, title.upper(), "1:75")
    # notas en esquina superior derecha (simbología completa en G-02)
    y = notes(fr, 13.15, 10.45, notes_l + ["Simbología y abreviaturas en G-02."], fs=5.2, width=74)
    if table_level:
        area_table(fr, 13.15, y - 0.05, table_level, w=(0.48, 1.7, 0.55), fs=4.8)
    save(pdf, fig)
    return ax

def A02(pdf): plan_sheet(pdf, "A-02", "Planta arquitectónica planta baja (vestíbulo NPT ±0.00)", "PB", "arq", NOTES_PB)
def A03(pdf): plan_sheet(pdf, "A-03", "Planta arquitectónica nivel 1 (NPT +3.00)", "N1", "arq", NOTES_T)
def A04(pdf): plan_sheet(pdf, "A-04", "Planta arquitectónica nivel 2 (NPT +6.00)", "N2", "arq", NOTES_T)

LEG_DIM = [("muro", "Muro (cotas a caras de obra gris + repello 1.5 cm)"), ("col", "Columna C-1"), ("grid", "Eje estructural"),
           ("V", "Ventana"), ("P", "Puerta")]
def A05(pdf): plan_sheet(pdf, "A-05", "Planta acotada planta baja", "PB", "dim", [
    "NOTAS DE COTAS", "1. Cotas en metros, a caras de obra gris. Las cotas rigen sobre la escala.",
    "2. Vanos de cortinas medidos entre caras de columna; verificar en obra antes de fabricar.",
    "3. Ejes 1 y C son inclinados (paralelos a lindero poniente y fachada norte).",
    "4. Cotas de ventanas y puertas también en cuadros A-21 y A-22.", "5. Cuadro de áreas en G-01."], LEG_DIM)
def A06(pdf): plan_sheet(pdf, "A-06", "Planta acotada típica (N1 = N2)", "N1", "dim", [
    "NOTAS DE COTAS", "1. Cotas en metros, a caras de obra gris. Las cotas rigen sobre la escala.",
    "2. N1 y N2 tienen la misma distribución; solo cambia la escalera (ver A-04 y A-16).",
    "3. Ejes 1 y C son inclinados (paralelos a lindero poniente y fachada norte).", "4. Cuadro de áreas en G-01."], LEG_DIM)

# ------------------------------------------------------------------ A-07 techos
def roof_plan(ax, fade=False, mep_=False):
    c = "#999" if fade else "k"
    plans.draw_lot(ax, fade=True)
    shp(ax, m.FLOOR, fc="white", ec=c, lw=0.8, z=2)
    inner = m.INT
    shp(ax, inner, fc="#f4f4f4" if not fade else "white", ec=c, lw=0.4, z=2)
    # piso cerámico de azotea (retícula 0.60)
    for xx in [0.3 + 0.6 * k for k in range(42)]:
        seg = LineString([(xx, 0.5), (xx, 13.5)]).intersection(inner)
        for s in getattr(seg, "geoms", [seg]):
            if not s.is_empty: line(ax, list(s.coords), c="#ddd" if not fade else "#eee", lw=0.2, z=3)
    for yy in [1.3 + 0.6 * k for k in range(21)]:
        seg = LineString([(-1, yy), (26, yy)]).intersection(inner)
        for s in getattr(seg, "geoms", [seg]):
            if not s.is_empty: line(ax, list(s.coords), c="#ddd" if not fade else "#eee", lw=0.2, z=3)
    shp(ax, m.EXTRING, fc="#cfcfcf" if not fade else "#eee", ec=c, lw=0.4, z=4)       # pretil
    # tragantes de azotea sobre las bajantes
    for (x, y) in mep.BALL:
        rect(ax, x - 0.15, 1.17, x + 0.15, 1.47, fc="white", ec=c, lw=0.5, z=6); ax.add_patch(Circle((x, 1.32), 0.06, fc="#ccc", ec=c, lw=0.4, zorder=7))
        rect(ax, x - 0.2, 0.80, x + 0.2, 1.0, fc="#ddd", ec=c, lw=0.4, z=6)
        if not fade: txt(ax, x, 0.55, "tragante → BALL Ø4\"", fs=3.6)
    for (x, y) in mep.GARG:
        rect(ax, x - 0.12, 0.92, x + 0.12, 1.18, fc="white", ec=c, lw=0.4, z=6)
        if not fade: txt(ax, x, 0.72, "rebalse", fs=3.3, color="#444")
    # pendientes
    for x in (2.5, 9.3, 16.7, 25.0):
        y0 = 5.6 if x < 17 or x > 17.9 else 5.6
        arrow(ax, (x, 5.0), (x, 2.2), lw=0.6, c=c, hw=0.14)
        if not fade: txt(ax, x + 0.35, 3.6, "1.5 %", fs=4.6, rot=90)
    for x in (5.5,): arrow(ax, (x, 11.2), (x, 7.6), lw=0.6, c=c, hw=0.14)
    for x in (21.0,): arrow(ax, (x, 8.6), (x, 7.0), lw=0.6, c=c, hw=0.14)
    # escalera que llega a la azotea, salida por el pretil y pérgolas
    plans.stair(ax, "AZ", fade=fade)
    shp(ax, box(11.75, 6.60, 14.25, 6.75), fc="white", ec="none", z=5)
    if not fade: txt(ax, 13.0, 5.85, "salida a la azotea (vano en pretil 2.50)", fs=3.6, bg="white")
    if not fade:                                   # Rev. K: mobiliario de la azotea
        for f in m.ROOF_FURN: plans.FX2[f["t"]](ax, f, "#555", 0.3)
    plans.pergolas(ax, fade=fade, labels=not fade)
    if not fade:                                   # Rev. K: velas de sombra (sobre el nivel de piso: en trazos)
        from matplotlib.patches import Polygon as _MP
        for k_, sc_ in enumerate(m.SAILS):
            ol = m.sail_outline(sc_)
            ax.add_patch(_MP(ol, closed=True, fc="#e7c79c", ec="#a8743a", lw=0.5, ls=(0, (5, 2)), alpha=0.45, zorder=8.4))
            Q = m.sail_outline(sc_, sag=0.0, n=1)
            for (x, y, z), (qx, qy) in zip(sc_, Q): line(ax, [(x, y), (qx, qy)], c="#7a5230", lw=0.35, z=8.5)
        for (x, y, z) in m.SAIL_POSTS: ax.add_patch(Circle((x, y), 0.07, fc="#555", ec="k", lw=0.3, zorder=9))
        txt(ax, 13.0, 3.9, "VELA DE SOMBRA (×3)", fs=4.0, color="#7a5230", bg="white")
    for k, (x, y) in mep.BAN.items():
        ax.add_patch(Circle((x, y), 0.09, fc="white", ec=c, lw=0.5, zorder=7)); ax.add_patch(Circle((x, y), 0.03, fc=c, ec=c, zorder=7))
        if not fade: txt(ax, x + 0.55, y, "VTR Ø2\"", fs=3.6)


def A07(pdf):
    fig, fr = page("A-07", "Planta de azotea", "1:75")
    ax = plan_axes(fig)
    roof_plan(ax)
    plans.axes(ax, "N2"); plans.lot_side_labels(ax)
    for (x, y, t) in ((5.0, 1.8, "N +9.02"), (5.5, 11.6, "N +9.12"), (21.0, 8.4, "N +9.10"), (13.0, 2.6, "N +9.05"), (13.0, 7.20, "N +9.00 llegada")):
        lvl_plan(ax, x, y, t, fs=4.0)
    lvl_plan(ax, 9.0, 0.30, "Pretil N +10.30", fs=4.0)
    dim(ax, (m.xw(1.0), 1.0), (m.xe(1.0), 1.0), -1.0, None, fs=4.6)
    dim(ax, (m.xe(1.0), 1.0), m.NE, -0.9, None, fs=4.6)
    cutmarks(ax, "N2")
    north(ax, 0.4, 13.2)
    scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, "PLANTA DE AZOTEA (N +9.00)", "1:75", "transitable, de uso común")
    y = notes(fr, 13.15, 10.45, [
        "AZOTEA TRANSITABLE (REV. D)",
        "1. Losa de vigueta y bovedilla h 0.25 a N +9.00 (E-05); mortero de pendiente 1.5 % hacia el sur, impermeabilización con membrana APP 4 mm con media caña y subida de 0.30 en pretiles. Etapa 1: membrana con acabado transitable; etapa 2: piso cerámico antideslizante 60 × 60 (retícula dibujada).",
        "2. Pretil a N +10.30 (1.25 m sobre el piso terminado) como baranda perimetral; en el patio y alrededor de la escalera, baranda h 1.10 m.",
        "3. Desagüe: 4 tragantes con rejilla a las bajantes BALL Ø4\" de las pilastras y rebalses en el pretil.",
        "4. Etapa 2 (dejar placas de anclaje en la losa en la etapa 1): pérgolas de madera tratada (o tubo metálico) 3.70 × 3.10 y 3.30 × 3.10, postes 0.12 × 0.12 anclados con placa a la losa, vigas 0.05 × 0.20 y listones 0.05 × 0.15 @ 0.40; remate a N +11.45. Sin cubierta.",
        "5. Acceso por la escalera común (llega a N +9.00) y vano de 2.50 m en el pretil sur del patio. Luminarias, tomacorriente y grifo en la azotea.",
        "6. Azotea {:.1f} m². VTR Ø2\" a 2.10 m sobre el piso terminado. Escotilla eliminada.".format(m.INT.area),
        "7. 3 velas de sombra HDPE 340 g/m² ({:.0f} m²), tensores inox a pérgolas y 4 postes Ø 4\" anclados sobre vigas; desmontables.".format(sum(m.sail_area(c) for c in m.SAILS)),
    ], fs=5.2, width=74)
    save(pdf, fig)

# ------------------------------------------------------------------ cielos
CEIL_T = {"BAN": "Tablayeso resistente a la humedad 1/2\" + pintura anti-hongos", "DOR": "Tablayeso 1/2\" sobre perfilería galvanizada + pintura",
          "SOC": "Tablayeso 1/2\" sobre perfilería galvanizada + pintura", "COC": "Tablayeso resistente a la humedad 1/2\" + pintura", "VES": "Tablayeso 1/2\" + pintura"}

def lum_symbol(ax, x, y, t, fade=False, s=1.0):
    c = "#999" if fade else "k"
    if t in ("P", "H"):
        ax.add_patch(Circle((x, y), 0.17 * s, fc="white", ec=c, lw=0.5, zorder=9)); ax.add_patch(Circle((x, y), 0.08 * s, fc=c if t == "P" else "white", ec=c, lw=0.4, zorder=9))
        if t == "H": txt(ax, x, y, "h", fs=3.0, color=c, z=10)
    elif t == "D": ax.add_patch(Circle((x, y), 0.11 * s, fc="white", ec=c, lw=0.5, zorder=9)); line(ax, [(x - 0.11, y), (x + 0.11, y)], c=c, lw=0.3, z=9); line(ax, [(x, y - 0.11), (x, y + 0.11)], c=c, lw=0.3, z=9)
    elif t == "C": ax.add_patch(Circle((x, y), 0.15 * s, fc="white", ec=c, lw=0.5, zorder=9)); line(ax, [(x - 0.1, y - 0.1), (x + 0.1, y + 0.1)], c=c, lw=0.3, z=9); line(ax, [(x - 0.1, y + 0.1), (x + 0.1, y - 0.1)], c=c, lw=0.3, z=9)
    elif t == "R": rect(ax, x - 0.60 * s, y - 0.07, x + 0.60 * s, y + 0.07, fc="white", ec=c, lw=0.5, z=9); line(ax, [(x - 0.55 * s, y), (x + 0.55 * s, y)], c=c, lw=0.3, z=9)
    elif t == "A": ax.add_patch(MPoly([(x - 0.14, y), (x + 0.14, y), (x, y + 0.2)], fc="white", ec=c, lw=0.5, zorder=9))
    elif t == "B": ax.add_patch(Circle((x, y), 0.12 * s, fc=c, ec=c, lw=0.4, zorder=9))
    elif t == "Q":                                                    # Rev. J: plafón de dormitorio 30 W (doble anillo)
        ax.add_patch(Circle((x, y), 0.21 * s, fc="white", ec=c, lw=0.5, zorder=9)); ax.add_patch(Circle((x, y), 0.14 * s, fc="white", ec=c, lw=0.4, zorder=9))
        ax.add_patch(Circle((x, y), 0.07 * s, fc=c, ec=c, lw=0.3, zorder=9))
    elif t == "V":                                                    # Rev. J: aplique sobre espejo
        rect(ax, x - 0.16 * s, y - 0.05 * s, x + 0.16 * s, y + 0.05 * s, fc="#ffe9a8", ec=c, lw=0.5, z=9)
    elif t == "E": rect(ax, x - 0.2, y - 0.08, x + 0.2, y + 0.08, fc="#ffd84a", ec=c, lw=0.5, z=9); txt(ax, x, y, "E", fs=3.2, color=c, z=10)
    elif t == "F":                                                    # Rev. K: ventilador de techo con luz
        ax.add_patch(Circle((x, y), 0.10 * s, fc="white", ec=c, lw=0.5, zorder=9.2)); ax.add_patch(Circle((x, y), 0.04 * s, fc=c, ec=c, lw=0.3, zorder=9.3))
        for k in range(4):
            a_ = math.pi / 2 * k + 0.35
            ax.add_patch(MPoly([(x + 0.09 * s * math.cos(a_ - 0.25), y + 0.09 * s * math.sin(a_ - 0.25)), (x + 0.42 * s * math.cos(a_ - 0.12), y + 0.42 * s * math.sin(a_ - 0.12)),
                                (x + 0.44 * s * math.cos(a_ + 0.10), y + 0.44 * s * math.sin(a_ + 0.10)), (x + 0.09 * s * math.cos(a_ + 0.25), y + 0.09 * s * math.sin(a_ + 0.25))], closed=True, fc="white", ec=c, lw=0.4, zorder=9.1))
    elif t == "L": rect(ax, x - 0.10, y - 0.10, x + 0.10, y + 0.10, fc="white", ec=c, lw=0.5, z=9); line(ax, [(x - 0.1, y - 0.1), (x + 0.1, y + 0.1)], c=c, lw=0.3, z=9)

LUM_LEG = [("F", "Ventilador de techo 52\" con luz LED (dormitorios y salas)"), ("P", "Plafón LED 18 W 4000 K (cocina y bodegas)"), ("Q", "Plafón LED 30 W 3000 K (dormitorios)"), ("V", "Aplique LED 8 W IP44 sobre espejo"), ("H", "Plafón LED 18 W IP44 (baños)"), ("D", "Downlight LED 12 W (empotrado en cielo; de sobreponer en losa vista)"), ("C", "Colgante LED 15 W (comedor e isla)"),
           ("R", "Regleta LED 2 × 18 W IP65 (estacionamiento)"), ("A", "Aplique exterior LED 12 W IP65"), ("B", "Bolardo LED 7 W (jardín)"),
           ("E", "Luz de emergencia LED 2 × 3 W, 90 min"), ("L", "Luminaria escalera LED 12 W IP65 en columna")]

LUM_SHORT = {"F": "Ventilador c/ luz", "Q": "Plafón LED 30 W", "V": "Aplique espejo 8 W", "P": "Plafón LED 18 W", "H": "Plafón LED 18 W IP44", "D": "Downlight LED 12 W", "C": "Colgante LED 15 W", "R": "Regleta LED 2×18 W",
             "A": "Aplique ext. LED 12 W", "B": "Bolardo LED 7 W", "E": "Emergencia 90 min", "L": "Luminaria escalera 12 W"}
def lum_legend(fr, x, y, fs=5.0):
    fr.text(x, y, "LUMINARIAS", fontsize=6.4, fontweight="bold"); y -= 0.22
    for i, (t, d) in enumerate(LUM_LEG):
        xx = x + (i % 2) * 1.75; yy = y - (i // 2) * 0.17
        sax_ = fig_lum(fr, xx, yy)
        lum_symbol(sax_, 0.0, 0.0, t, s=(0.55 if t == "R" else (0.45 if t == "F" else 1.0)))
        fr.text(xx + 0.32, yy, LUM_SHORT[t], fontsize=fs, va="center")
    return y - ((len(LUM_LEG) + 1) // 2) * 0.17

def fig_lum(fr, x, y):
    fig = fr.figure
    a = fig.add_axes([(x - 0.05) / PW, (y - 0.08) / PH, 0.3 / PW, 0.16 / PH]); a.set_xlim(-0.75, 0.75); a.set_ylim(-0.4, 0.4); a.set_aspect("equal"); a.axis("off")
    return a

def ceil_labels(ax, level):
    for r in m.room_polys(level):
        x, y = plans.LABEL_AT.get(r["code"], (r["poly"].centroid.x, r["poly"].centroid.y))
        zc = m.ceiling(level, r["code"])
        if zc is not None:
            t = ("tablayeso RH" if r["fin"] in ("BAN", "COC") else "tablayeso") + f" N +{zc:.2f}"
        else:
            t = "losa expuesta pintada" if (level == "PB" and not r.get("apt")) else "losa repellada y pintada"
        if level == "PB" and r["code"] in ("PB-07", "PB-08", "PB-09", "PB-10", "PB-11", "PB-12", "PB-13"): continue          # Rev. L: bodegas pequeñas (ver nota 2)
        x, y = plans.clear_of_lights(level, r, x, y, dy=0.16)          # Rev. M: mismo corrimiento que el rótulo del ambiente
        x2, y2 = plans.clear_of_lights(level, r, x, y - 0.35, dy=0.0, half=0.75, hv=0.18)
        txt(ax, x2, y2, t, fs=3.6, color="#444", bg="white")

def ceil_sheet(pdf, code, title, level):
    fig, fr = page(code, title, "1:75")
    ax = plan_axes(fig)
    plans.plan(ax, level, "ceil")
    plans.room_labels(ax, level, area=False, codes=False, npt=False, fs=4.8)
    ceil_labels(ax, level)
    lv = "PB" if level == "PB" else "T"
    for (x, y, t, c) in mep.LUM[lv]: lum_symbol(ax, x, y, t)
    if level != "PB": rect(ax, 12.65, 4.30, 13.35, 5.00, ec="k", lw=0.6, z=8) if level == "N2" else None
    if level == "N2": txt(ax, 13.0, 5.18, "escotilla a techo", fs=3.6)
    plans.axes(ax, level); north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, title.upper(), "1:75")
    y = lum_legend(fr, 13.15, 10.45)
    notes(fr, 13.15, y - 0.1, [
        "NOTAS — CIELOS",
        "1. Rev. J: cielo falso de tablayeso 1/2\" en cocinas (RH) y pasillo común bajo vigas (+2.45 sobre NPT); en pasillos de apartamento y baños (RH) a +2.30 para que la tubería pase bajo las vigas (G-05). Registros 0.60 × 0.60 bajo llaves. Salas, comedores y dormitorios: losa repellada y pintada con vigas vistas, luminarias de sobreponer; en la losa solo va conduit eléctrico.",
        "2. Estacionamiento, bodegas, basura y bombas: losa expuesta pintada (altura libre bajo vigas de 2.05 a 2.88 m según el nivel del piso).",
        "3. Circuitos en EL-02/EL-03." + ("" if level == "PB" else " En N2, escotilla 0.70 × 0.70 al entretecho en el pasillo común."),
    ] + (["4. Rev. L, apto. C: tablayeso RH a +2.30 en hall y baño (tuberías de los baños del apto. B) y sofito sobre el mueble de cocina (BAN-6); sala-comedor y dormitorio con losa repellada y vigas vistas (2.45 m)."] if level == "PB" else []), fs=5.2, width=74)          # Rev. L: notas por nivel (no pisan el lindero)
    save(pdf, fig)

def A08(pdf): ceil_sheet(pdf, "A-08", "Planta de cielos e iluminación planta baja", "PB")
def A09(pdf): ceil_sheet(pdf, "A-09", "Planta de cielos e iluminación típica (N1 y N2)", "N2")
