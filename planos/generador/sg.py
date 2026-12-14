"""Hojas generales: G-00 portada e índice, G-01 normativa/cumplimiento/áreas, G-02 simbología."""
import rutas
import os, math
import m, mep, plans
from dr import *
from sa import site_numbers, legend, LEG_PLAN
from sd import light_rows
from shapely.geometry import box

COVER_IMG = rutas.aqui("cover.png")

def G00(pdf):
    fig, fr = page("G-00", "Portada e índice de planos", "Sin escala")
    # Rev. M: portada con título, render principal, cifras clave e índice en panel
    fr.text(0.8, 10.42, "A N T E P R O Y E C T O   ·   R E V .  L   ·   " + DATE, fontsize=5.6, color=MUTE, fontweight="medium", va="center")
    fr.text(0.8, 10.02, "EDIFICIO DE 5 APARTAMENTOS", fontsize=27, fontweight="bold", va="center", color=INK)
    fr.text(0.8, 9.60, "Mejicanos, San Salvador · planta baja con 5 estacionamientos y un apartamento + 2 niveles · escalera común abierta", fontsize=9.2, va="center", color="#333")
    fr.add_patch(Rectangle((0.8, 9.36), 0.9, 0.045, fc=ACCENT, ec="none"))
    W = 8.75; H = 4.92; yi = 9.18 - H
    if os.path.exists(COVER_IMG):
        import matplotlib.image as mpimg
        im = mpimg.imread(COVER_IMG)
        h, w = im.shape[:2]; hh = int(round(w * H / W)); o = max(0, (h - hh) // 2)
        a = fig.add_axes([0.8 / PW, yi / PH, W / PW, H / PH]); a.imshow(im[o:o + hh]); a.axis("off")
        fr.add_patch(Rectangle((0.8, yi), W, H, fill=False, ec=INK, lw=0.6, zorder=5))
        fr.text(0.8, yi - 0.14, "Render del modelo 3D (Blender Cycles), vista desde la esquina del Pje. Quinta Amalia y la Av. Santiago. Referencial.", fontsize=5.6, color="#666", va="center")
    else:
        fr.add_patch(Rectangle((0.8, yi), W, H, fc="#f2f2f2", ec="#999")); fr.text(5.1, yi + H / 2, "vista 3D", ha="center", color="#999")
    S = site_numbers()
    tiles = [(f"{S['lot']:.1f} m²", "área del lote"), (f"{S['built']:.0f} m²", "construidos en 3 plantas"), ("5", "apartamentos"), ("5", "estacionamientos"), ("10.30 m", "altura a pretil")]
    tw = W / len(tiles)
    for k, (v, t) in enumerate(tiles):
        x = 0.8 + k * tw
        if k: fr.plot([x, x], [3.22, 3.78], color="#cfcfcf", lw=0.4)
        fr.text(x + (0.14 if k else 0), 3.60, v, fontsize=13, fontweight="bold", va="center", color=INK)
        fr.text(x + (0.14 if k else 0), 3.30, t, fontsize=6.0, va="center", color="#555")
    rows = [["Dato", "Valor"], ["Propietario", "Luis Bonilla"], ["Ubicación", "Mejicanos, San Salvador (13.7313 N, 89.2220 O)"],
            ["Apartamentos", f"4 de 2 dorm. y 2 baños (A {S['A']:.1f} m², B {S['B']:.1f} m²) + 1 de 1 dorm. en PB (C {S['C']:.1f} m²)"],
            ["Estacionamientos", "5 autos (1 compacto) + 2 motos + 3 bicicletas"], ["FOS / FOT", f"{S['fos']:.2f} / {S['fot']:.2f}"], ["Altura", "10.30 m a remate de pretil (pérgolas +11.45)"]]
    table(fr, 0.8, 2.92, [1.5, W - 1.5], rows, fs=5.6, rh=0.175)
    # índice
    fr.add_patch(Rectangle((9.9, 1.42), 6.63, 9.14, fc="#f6f5f2", ec="none", zorder=0))
    fr.text(10.1, 10.30, "ÍNDICE DE PLANOS", fontsize=10, fontweight="bold", va="center", color=INK)
    items = [(c, t) for (c, t, s, f) in SHEETS]
    fr.text(16.35, 10.30, f"{len(items)} hojas", fontsize=6.4, ha="right", va="center", color="#555")
    disc = {"G": "GENERALES", "P": "PRESENTACIÓN", "T": "TOPOGRAFÍA Y TERRACERÍA", "A": "ARQUITECTURA", "E": "ESTRUCTURA (PREDIMENSIONAMIENTO)", "H": "INSTALACIONES HIDROSANITARIAS", "EL": "INSTALACIONES ELÉCTRICAS", "F": "FASES DE CONSTRUCCIÓN"}
    y = 9.98; x = 10.0; last = None
    for c, t in items:
        d = c.split("-")[0]
        if d != last:
            if y < 2.2: x += 2.2; y = 9.98
            elif last is not None: y -= 0.05
            fr.add_patch(Rectangle((x, y - 0.035), 0.05, 0.085, fc=ACCENT, ec="none"))
            fr.text(x + 0.10, y, disc[d] if len(disc[d]) < 30 else disc[d].split(" (")[0], fontsize=5.0, fontweight="bold", color=INK, va="center"); y -= 0.165; last = d
        if y < 1.72: x += 2.2; y = 9.98
        fr.text(x + 0.10, y, c, fontsize=4.5, fontweight="semibold", va="center", color=INK); fr.text(x + 0.50, y, t if len(t) <= 47 else t[:45] + "…", fontsize=4.5, va="center", color="#333"); y -= 0.158
    fmt = "de 22 × 40 in (0.56 × 1.02 m), formato OPAMSS con cuadro de profesionales y espacio de sellos" if OPAMSS["on"] else "tamaño 11 × 17 in (copia de revisión; el juego de trámite es el formato OPAMSS 22 × 40 in)"
    fr.text(10.1, 1.56, f"Total: {len(items)} hojas {fmt}.", fontsize=5.6, color="#555", va="center")
    save(pdf, fig)

def compliance_rows():
    S = site_numbers()
    pw = (11.375 - m.PATIO_X0, min(m.yn(m.PATIO_X0), m.yn(11.375)) - m.PATIO_Y0)
    pe = (m.PATIO_X1 - 14.625, m.yn(m.PATIO_X1) - m.PATIO_Y0)
    lr = light_rows()[1:]
    worst = max(float(r[1]) / float(r[3]) for r in lr if float(r[3]) > 0)
    return [["Requisito (Reglamento OPAMSS)", "Art.", "Proyecto", "Estado"],
            ["Altura libre mínima de piso a cielo 2.40 m", "VI.4", "Habitaciones y cocinas 2.45 m (bajo vigas); baños, pasillos y vestíbulo 2.30 m (cielo de instalaciones)", "Cumple; confirmar baños y pasillos"],
            ["Sin ventanas hacia colindancias", "VI.5", "Fachadas poniente y norte ciegas; ventanas a calle, retiro o patio", "Cumple"],
            ["Patios de iluminación ≥ 3 × 3 m (2–3 plantas)", "VI.6", f"poniente {pw[0]:.2f} × {pw[1]:.2f} m; oriente {pe[0]:.2f} × {pe[1]:.2f} m (mínimos)", "Cumple"],
            ["Iluminación natural: ventana ≥ 1/6 del área del piso (criterio de diseño; el Art. VI.7 lo exige a centros de trabajo)", "VI.7 (ref.)", f"relación más desfavorable 1/{worst:.1f} (A-22)", "Cumple"],
            ["Puerta principal ≥ 1.00 m", "VI.13", "P-1 doble de 1.20 m", "Cumple"],
            ["Puertas de escape ≥ 1.00 m, abren hacia la salida", "VI.14", "P-1 1.20 m abre hacia afuera, sin invadir la acera", "Cumple"],
            ["3 plantas o más: dos salidas por escaleras", "VI.15", "una escalera abierta con exención del Art. VI.18", "Cumple (exención)"],
            ["Huella ≥ 0.27 m, contrahuella ≤ 0.18 m (3 plantas)", "VI.16", "huella 0.28 m · contrahuella 0.1765 m", "Cumple"],
            ["Escalera principal: ancho útil y descansos ≥ 1.20 m", "VI.17", "tramos 1.25 m · descanso 1.25 m", "Cumple"],
            ["Escalera de escape omitible si la principal está ≥ ¾ fuera del edificio y abierta en ≥ 2 lados", "VI.18", "100 % fuera del edificio, abierta al norte y con celosías de lamas (≥ 50 % libre) a oriente y poniente", "Cumple"],
            ["Estacionamientos (referenciales desde 16/02/2023)", "VI.33-A", "5 autos (1 compacto) + 2 motos + 3 bicicletas para 5 viviendas", "Referencial; confirmar"],
            ["FOS / FOT / retiros / área permeable", "calif. de lugar", f"FOS {S['fos']:.2f} · FOT {S['fot']:.2f} · permeable {S['perm'] / S['lot'] * 100:.0f} % · retiros de 0 a 1.60 m al Pje. Quinta Amalia y de 0.75 a 1.25 m a la Av. Santiago", "Verificar con OPAMSS"]]

def G01(pdf):
    fig, fr = page("G-01", "Datos generales, normativa, cumplimiento y cuadro de áreas", "Sin escala")
    fr.text(0.7, 10.55, "CUADRO DE CUMPLIMIENTO NORMATIVO", fontsize=7.5, fontweight="bold")
    yb = table(fr, 0.7, 10.42, [4.4, 0.7, 4.4, 1.2], compliance_rows(), fs=5.4, rh=0.17, wrap=[80, None, 80, 22])
    notes(fr, 0.7, yb - 0.1, [
        "Fuente: Reglamento a la Ley de Desarrollo y Ordenamiento Territorial del AMSS y sus municipios aledaños (OPAMSS), Parte VI; reforma del Art. VI.33-A vigente desde el 16/02/2023.",
        "Los límites de FOS, FOT, retiros y área permeable dependen de la calificación de lugar del inmueble: solicitar línea de construcción y calificación a OPAMSS antes del diseño final.",
    ], fs=5.3, width=170)
    # cuadro de áreas
    rows = [["Planta / ambiente", "Área útil m²"]]
    for lv in ("PB", "N1"):
        rp = m.room_polys(lv)
        if lv == "PB":
            for r in rp:
                if not r["apt"]: rows.append([f"PB · {r['code']} {r['name']}", f"{r['area']:.2f}"])
            rows.append(["Apartamento C (útil, PB)", f"{sum(r['area'] for r in rp if r['apt'] == 'C'):.2f}"])          # Rev. L
        else:
            for apt in "AB":
                rows.append([f"Apartamento {apt} (útil, N1 = N2)", f"{sum(r['area'] for r in rp if r['apt'] == apt):.2f}"])
            rows.append(["Pasillo común (por nivel)", f"{sum(r['area'] for r in rp if r['code'] == 'H'):.2f}"])
    S = site_numbers()
    rows += [["Huella construida por planta (incl. muros)", f"{m.FLOOR.area:.2f}"], ["Área construida cerrada total (3 plantas)", f"{S['built']:.2f}"],
             ["Escalera abierta (proyección) · azotea transitable", f"{m.stair_poly().area:.2f} · {m.INT.area:.2f}"]]
    fr.text(11.6, 6.25, "CUADRO DE ÁREAS", fontsize=7.5, fontweight="bold")
    table(fr, 11.6, 6.12, [3.6, 1.0], rows, fs=5.2, rh=0.150, align=["l", "r"])
    notes(fr, 0.7, 6.25, [
        "DATOS GENERALES",
        "Uso: habitacional multifamiliar, 5 apartamentos: 4 de 2 dormitorios y 2 baños (2 por nivel en N1 y N2) y 1 de 1 dormitorio en planta baja (apto. C, Rev. L).",
        "PB: 5 estacionamientos (uno compacto), 2 motos y 3 bicicletas, 5 bodegas, vestíbulo, cuarto de basura, cuarto de bombas con cisterna bajo el jardín y el apto. C en la esquina oriente.",
        "Circulación vertical: una escalera común abierta en el patio que llega a la azotea; vestíbulo y pasillo común por nivel.",
        "Estructura: marcos de concreto reforzado, losas de vigueta y bovedilla, azotea transitable de uso común con pérgolas, tras pretil de 1.25 m.",
        "Instalaciones: cisterna con equipo hidroneumático; medidores individuales de energía; cocinas eléctricas y calentadores instantáneos eléctricos sin tanque (sin gas).",
        "",
        "NOTAS GENERALES",
        "1. Cotas en metros; niveles referidos a NPT ±0.00 del vestíbulo. Las cotas escritas rigen sobre la escala.",
        "2. Norte del plano = norte verdadero (supuesto); coordenadas del lote tomadas del modelo de anteproyecto — validar con levantamiento topográfico.",
        "3. Este juego es de anteproyecto: requiere estudio de suelos, cálculo estructural, diseño eléctrico e hidráulico firmados por profesionales autorizados, factibilidades de ANDA y de la distribuidora eléctrica, y aprobación de OPAMSS y la municipalidad.",
        "4. Cualquier discrepancia entre planos debe consultarse con el arquitecto antes de construir.",
    ], fs=5.5, width=150)
    save(pdf, fig)

def G02(pdf):
    fig, fr = page("G-02", "Simbología y abreviaturas generales", "Sin escala")
    y = legend(fr, 0.8, 10.4, LEG_PLAN + [("dash", "Elemento sobre el plano de corte (proyección)"), ("grid", "Eje estructural (1–8, A–C)")], fs=6.0, title="SIMBOLOGÍA DE ARQUITECTURA")
    ax = sax(fig, 0.8, y - 2.6, (0, 6), (0, 3.2), 75)
    cutmark(ax, (0.4, 2.6), (5.2, 2.6), "A", "A-13", look=(0, 1)); txt(ax, 2.8, 2.15, "corte: letra / hoja donde se dibuja; flecha = dirección de vista", fs=5)
    elevmark(ax, 0.8, 1.2, "1", "A-10", look=(0, 1)); txt(ax, 3.2, 1.2, "elevación: número / hoja", fs=5)
    detbubble(ax, 0.8, 0.3, "2", "A-17"); txt(ax, 3.2, 0.3, "detalle: número / hoja", fs=5)
    abbr = [("NPT", "nivel de piso terminado"), ("N", "nivel"), ("CR", "caja de registro"), ("BAN", "bajante de aguas negras"), ("BALL", "bajante de aguas lluvias"),
            ("VTR", "ventilación a través de techo"), ("AF / AC", "agua fría / agua caliente"), ("MG / SM", "medidor general / submedidor"), ("DH / DE", "ducto hidráulico / ducto eléctrico y telecom."),
            ("C.S.", "clóset de servicio (calentador y blancos)"), ("CI", "calentador instantáneo eléctrico"), ("TH", "tanque hidroneumático"), ("TA / TSC", "tablero de apartamento / de servicios comunes"),
            ("CM", "centro de medición"), ("GFCI", "toma con protección contra falla a tierra"), ("AA", "previsión de aire acondicionado"), ("RH", "tablayeso resistente a humedad"),
            ("C-1, V-1, VT, VC", "columna, viga, viga de techo, viga corona"), ("Z, ZC, VA, VE, SF", "zapata, zapata combinada, viga de amarre, viga de equilibrio, solera de fundación"),
            ("R-1 / R-2", "cortinas metálicas enrollables"), ("RJ", "rejilla de ventilación"), ("P- / V-", "puerta / ventana (ver A-21, A-22)"), ("PQS", "polvo químico seco (extintor)")]
    fr.text(8.6, 10.4, "ABREVIATURAS", fontsize=6.6, fontweight="bold")
    table(fr, 8.6, 10.25, [1.55, 5.0], [["Abrev.", "Significado"]] + [list(a) for a in abbr], fs=5.6, rh=0.165)
    notes(fr, 8.6, 5.9, ["Simbología específica de cada especialidad: estructura E-02, hidráulica H-01, electricidad EL-01, cielos y luminarias A-08."], fs=5.6, width=110)
    save(pdf, fig)
