# -*- coding: utf-8 -*-
"""Opción D — hojas generales, conjunto, cuadros, seguridad, estructura preliminar e instalaciones."""
import math
from collections import Counter, OrderedDict
import dr, dd, md, ds
from dd import page, plan, Yn, YT, fz
from dr import txt, line, rect, shp, dim, table, notes, dtitle, sax, heading

INDICE = []          # lo llena armar.py: (código, título)

# ------------------------------------------------------------------ G-00 portada
def G00(pdf):
    fig, fr = page("G-00", "Portada e índice de hojas", "—")
    I = md.info(); U = I["units"]
    fr.text(0.85, 10.2, "EDIFICIO MIXTO DE ESQUINA", fontsize=25, fontweight="bold", va="center", color=dr.INK)
    fr.text(0.85, 9.72, "Opción D · local comercial, estacionamiento y seis apartamentos de dos dormitorios", fontsize=10.5, va="center", color="#333")
    fr.text(0.85, 9.42, "Pasaje Quinta Amalia y Av. Santiago, Mejicanos, San Salvador · parcela catastral 0608U180097", fontsize=7.5, va="center", color="#555")
    fr.text(16.3, 10.2, "ANTEPROYECTO ARQUITECTÓNICO", fontsize=9, fontweight="bold", va="center", ha="right", color=dr.ACCENT)
    fr.text(16.3, 9.92, "Revisión A · " + dd.DATE, fontsize=7.5, va="center", ha="right", color="#333")
    ax = sax(fig, 2.3, 4.72, (-1.6, md.S_NE + 1.6), (-0.9, 12.4), 125)
    ds.fachada(ax, s0=-1.6, s1=md.S_NE + 1.6, people=((3.1, 1), (15.55, 2), (25.2, 0)), fs=3.4)
    fr.text(8.5, 4.55, "Fachada desarrollada sobre el pasaje, el ochave y la avenida", fontsize=6, ha="center", va="center", color="#555")
    heading(fr, 0.85, 4.1, "RESUMEN")
    rows = [["Dato", "Valor"], ["Área del lote", f"{I['lot']:.2f} m²"], ["Huella construida", f"{I['huella']:.1f} m² ({100 * I['huella'] / I['lot']:.0f} %)"],
            ["Área construida techada", f"{I['constr']:.0f} m²"], ["Niveles", "Planta baja + 2 + azotea común"],
            ["Apartamentos", f"6 de 2 dormitorios: {U['A']:.1f}, {U['B']:.1f} y {U['C']:.1f} m²"], ["Local comercial", f"{I['local']:.1f} m² + terraza de {I['terr']:.1f} m²"],
            ["Estacionamiento", "4 plazas cubiertas (1 accesible), motos y bicicletas"], ["Suelo permeable", f"{I['garden']:.1f} m² ({100 * I['garden'] / I['lot']:.0f} % del lote)"],
            ["Altura", "+9.52 a la azotea · +10.72 al pretil"]]
    table(fr, 0.85, 3.88, [1.55, 3.05], rows, fs=5.4, rh=0.172, align=["l", "l"])
    heading(fr, 5.95, 4.1, "ÍNDICE DE HOJAS")
    n = len(INDICE); h = (n + 2) // 3
    for k in range(3):
        part = INDICE[k * h:(k + 1) * h]
        if part: table(fr, 5.95 + k * 3.55, 3.88, [0.5, 2.95], [["Hoja", "Contenido"]] + [[c, t] for c, t in part], fs=5.0, rh=0.172, align=["c", "l"], wrap=[None, 52])
    dr.save(pdf, fig)

# ------------------------------------------------------------------ G-01 datos, áreas y normativa
def G01(pdf):
    fig, fr = page("G-01", "Datos del proyecto, cuadro de áreas y revisión normativa", "—")
    I = md.info(); U = I["units"]; L = I["lot"]
    heading(fr, 0.85, 10.35, "CUADRO DE ÁREAS")
    rows = [["Nivel", "Uso", "Área (m²)"],
            ["Planta baja", "Estacionamiento cubierto (4 plazas, motos y bicicletas)", f"{I['park']:.1f}"], ["", "Local comercial con baño", f"{I['local']:.1f}"], ["", "Terraza cubierta del local", f"{I['terr']:.1f}"],
            ["", "Acceso y vestíbulo", f"{I['acceso']:.1f}"], ["", "Bodegas (5) y cuarto de basura", f"{I['bodegas'] + I['basura']:.1f}"], ["", "Cisterna y bombas", f"{I['bombas']:.1f}"],
            ["", "Jardín (suelo permeable)", f"{I['garden']:.1f}"],
            ["Nivel 2", f"Apartamentos A, B y C ({U['A']:.1f} + {U['B']:.1f} + {U['C']:.1f})", f"{U['A'] + U['B'] + U['C']:.1f}"], ["", "Galería y escalera", f"{I['galesc']:.1f}"],
            ["Nivel 3", "Apartamentos A, B y C", f"{U['A'] + U['B'] + U['C']:.1f}"], ["", "Galería y escalera", f"{I['galesc']:.1f}"],
            ["Azotea", "Terraza común", f"{I['rterr']:.1f}"], ["", "Tendederos y lavaderos", f"{I['rtend']:.1f}"], ["", "Área técnica (tanques y paneles)", f"{I['rtec']:.1f}"],
            ["Totales", "Área útil de los seis apartamentos", f"{I['util']:.1f}"], ["", "Área construida techada (3 niveles)", f"{I['constr']:.1f}"], ["", "Huella sobre el lote", f"{I['huella']:.1f}"], ["", "Lote", f"{L:.2f}"]]
    yb = table(fr, 0.85, 10.13, [0.95, 3.6, 0.8], rows, fs=5.3, rh=0.172, align=["l", "l", "r"], bold_rows=(16, 17, 18, 19))
    fr.text(0.85, yb - 0.16, "Áreas de apartamentos y local: libres interiores, sin muros. Área construida: de cara exterior a cara exterior, sin el vacío del patio.", fontsize=4.8, va="center", color="#555")
    heading(fr, 0.85, yb - 0.55, "PROGRAMA DE LOS APARTAMENTOS")
    rows = [["Tipo", "Cantidad", "Dormitorios", "Baños", "Área útil", "Da a"], ["A", "2", "2", "2", f"{U['A']:.1f} m²", "pasaje y patio"], ["B", "2", "2", "2", f"{U['B']:.1f} m²", "pasaje y galería"], ["C", "2", "2", "1", f"{U['C']:.1f} m²", "ochave y Av. Santiago"]]
    table(fr, 0.85, yb - 0.77, [0.5, 0.75, 0.9, 0.6, 0.9, 1.7], rows, fs=5.3, rh=0.172, align=["c", "c", "c", "c", "c", "l"])
    heading(fr, 6.75, 10.35, "REVISIÓN CONTRA EL REGLAMENTO DE OPAMSS", "texto consolidado a diciembre de 2025 · a confirmar en la calificación de lugar y la revisión vial")
    rows = [["Tema", "Artículo", "Referencia", "En este anteproyecto", ""],
            ["Altura libre de ambientes", "VI.4.1", "2.40 m o más", "2.50 m bajo cielo falso", "Cumple"],
            ["Ventanas hacia colindancias", "VI.5", "No se permiten", "Ninguna: todo abre a la calle o al patio", "Cumple"],
            ["Patio para ambientes habitables", "VI.6", "2.45 × 2.45 m (3 niveles); 3.35 × 3.35 (4)", "12.45 × 3.70 m; 3.70 m libres frente a la cocina A y 7.70 m frente al dormitorio 1 A", "Cumple"],
            ["Rampas de acera", "VI.8", "6.00 m máx.; 1.20 m de arriate entre rampas; a 4.00 m o más de la curva de esquina", "5.55 y 6.00 m, con arriate de 1.43 m; la más cercana queda a más de 8 m de la curva", "Cumple"],
            ["Escaleras en edificios de 3 niveles o más", "VI.15 y VI.18", "Dos escaleras, o una abierta al exterior", "Una escalera abierta al patio en todos sus niveles", "A validar"],
            ["Huella y contrahuella", "VI.16", "Contrahuella de 18 cm máx. y huella de 27 cm mín. (3 niveles)", "17 y 29 cm", "Cumple"],
            ["Ancho de escalera y descansos", "VI.17", "1.20 m o más", "1.20 m", "Cumple"],
            ["Ascensor", "VI.19", "Obligatorio sobre 5 niveles", "3 niveles: no se requiere", "Cumple"],
            ["Distancia a la escalera", "VI.20", "35 m máx.", "Unos 6 m desde la puerta más lejana", "Cumple"],
            ["Plazas de estacionamiento", "V.46 y VI.34", "2.50 × 5.00 m; accesible de 3.50 × 5.00 m", "3 de 2.50 × 5.00 y 1 accesible de 3.50 × 5.00", "Cumple"],
            ["Cantidad de plazas", "VI.33-A y VI.34", "Referencial desde febrero de 2023: unas 8 (5 por apartamentos, 1 de visitas, 2 del local)", "4 plazas, más motos y bicicletas", "Por debajo de la referencia"],
            ["Suelo permeable", "VI.4.3", "Según la calificación de lugar", f"{I['garden']:.1f} m², el {100 * I['garden'] / L:.0f} % del lote", "A definir"]]
    yb2 = table(fr, 6.75, 9.98, [1.65, 0.75, 2.45, 3.3, 1.45], rows, fs=5.1, rh=0.2, align=["l", "c", "l", "l", "l"], wrap=[26, 12, 42, 58, 22])
    heading(fr, 6.75, yb2 - 0.35, "NOTAS GENERALES")
    notes(fr, 6.75, yb2 - 0.58, [
        "1. Este juego es un anteproyecto de distribución. No sirve para construir ni para tramitar permisos sin levantamiento topográfico, estudio de suelos, diseño estructural e instalaciones firmados por profesionales responsables.",
        "2. El lindero sale de la parcela catastral 0608U180097 del CNR y es referencial: mide 262.42 m² y 70.11 m de perímetro. Las medidas reales las fija el levantamiento.",
        "3. Las pendientes de la calle (5 % en el pasaje, 3 % en la avenida) son estimadas. Con el levantamiento se ajustan los niveles del estacionamiento y del local.",
        "4. Cantidad de plazas: el reglamento la trata como referencia desde febrero de 2023; si no se alcanza, se reduce en proporción el índice de impermeabilización permitido. Conviene confirmarlo con OPAMSS antes de avanzar.",
        "5. La lectura del reglamento es propia y no sustituye la revisión de OPAMSS ni la del arquitecto responsable.",
        "6. Estructura indicativa: marcos de concreto con columnas de 0.40 × 0.55 m coordinadas con las tres plantas; ver E-01."], fs=5.2, width=150)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ A-01 conjunto
def A01(pdf):
    fig, fr = page("A-01", "Planta de conjunto, linderos y techos", "1:100")
    ax = sax(fig, 0.7, 1.85, (-4.2, 31.6), (-5.6, 16.0), 100)
    dd.context(ax, names=True, road=True, fs=6.5)
    shp(ax, md.LOT, fc="#efeeea", ec="none", z=2)
    for r in md.rooms["AZ"]:
        shp(ax, r["g"], fc={"terr": "#f3ecd9", "circ": "#eef0f0", "serv": "#e6e8ea", "void": "white", "gal": "#f5f3ee", "stair": "#f5f3ee"}.get(r["cls"], "white"), ec="#777", lw=0.3, z=3)
    for g in md.PERG: shp(ax, g, fc="none", ec="#8a7a55", lw=0.5, hatch="||||", z=4)
    dd.stair(ax, "AZ", text=False)
    dd.lot_line(ax, lw=0.9)
    V = [("1", md.P_NW), ("2", md.P_NE), ("3", md.P_C), ("4", md.P_D), ("5", md.P_E), ("6", md.P_F)]
    off = {"1": (-0.55, 0.5), "2": (0.6, 0.5), "3": (0.85, 0.1), "4": (0.65, -0.6), "5": (0.45, 0.8), "6": (-0.6, -0.55)}
    for n, p in V:
        ax.add_patch(dr.Circle(p, 0.09, fc=dr.ACCENT, ec="none", zorder=12)); o = off[n]
        ax.add_patch(dr.Circle((p[0] + o[0], p[1] + o[1]), 0.3, fc="white", ec=dr.ACCENT, lw=0.5, zorder=12)); txt(ax, p[0] + o[0], p[1] + o[1], n, fs=5.6, bold=True, color=dr.ACCENT, z=13)
    dd.lot_dims(ax, off=1.15, fs=5.2)
    txt(ax, 2.6, Yn(6.0), "ÁREA TÉCNICA\ntanques y paneles", fs=4.8, bold=True); txt(ax, 9.6, Yn(8.0), "TENDEDEROS", fs=4.8, bold=True)
    txt(ax, 20.3, Yn(4.2), "TERRAZA COMÚN", fs=5.4, bold=True); txt(ax, 9.0, Yn(1.5), "PATIO\n(vacío hasta el jardín)", fs=4.6, color="#555")
    txt(ax, 15.0, Yn(1.45), "escalera", fs=4.2, color="#555")
    txt(ax, 13.0, YT + 2.0, "COLINDANCIA NORTE · construcción vecina", fs=5.2, color="#666", style="italic")
    txt(ax, -2.2, Yn(6.0), "COLINDANCIA\nPONIENTE", fs=5.2, color="#666", style="italic", rot=90)
    for (xa, xb, lab) in md.RAMPAS:
        pm = md.pt_at_x((xa + xb) / 2); txt(ax, pm[0], pm[1] - 0.5, lab.lower(), fs=4.2, color=dr.ACCENT, bg="#e9e9e6")
    pa = md.pt_at_x(15.15); dr.arrow(ax, (pa[0], pa[1] - 1.9), (pa[0], pa[1] - 0.25), lw=0.9, c=dr.ACCENT, hw=0.2); txt(ax, pa[0], pa[1] - 2.2, "ACCESO\napartamentos", fs=4.6, bold=True, color=dr.ACCENT)
    pl = md.RING[5]; dr.arrow(ax, (pl[0] + 2.0, pl[1] - 0.9), (pl[0] + 0.3, pl[1] - 0.12), lw=0.9, c=dr.ACCENT, hw=0.2); txt(ax, pl[0] + 2.9, pl[1] - 1.25, "ACCESO\nlocal", fs=4.6, bold=True, color=dr.ACCENT)
    dr.arrow(ax, (29.6, 6.0), (30.4, 11.5), lw=0.6, c="#555", hw=0.16); txt(ax, 30.75, 8.6, "sube 3 %", fs=4.6, color="#555", rot=82)
    dd.north_rot(ax, 29.3, 14.2, r=0.75); dr.scalebar(ax, 9.5, -4.9, L=10.0, step=2.0)
    dtitle(fr, 0.78, 10.38, 1, "PLANTA DE CONJUNTO Y TECHOS", "1:100", "lindero catastral, calles y cubierta del edificio")
    S = md.SIDES
    rows = [["Lado", "Vértices", "Rumbo", "Distancia (m)", "Colinda con"],
            ["Norte", "1 – 2", md.rumbo(md.P_NW, md.P_NE), f"{S['norte']:.2f}", "Construcción vecina"], ["Oriente", "2 – 3", md.rumbo(md.P_NE, md.P_C), f"{S['oriente']:.2f}", "Av. Santiago"],
            ["Ochave", "3 – 4", "curva", f"{S['ochave']:.2f}", "Esquina"], ["Sur, tramo oriente", "4 – 5", md.rumbo(md.P_D, md.P_E), f"{S['sur2']:.2f}", "Pasaje Quinta Amalia"],
            ["Sur, tramo poniente", "5 – 6", md.rumbo(md.P_E, md.P_F), f"{S['sur1']:.2f}", "Pasaje Quinta Amalia"], ["Poniente", "6 – 1", md.rumbo(md.P_F, md.P_NW), f"{S['poniente']:.2f}", "Construcción vecina"],
            ["", "", "Perímetro", f"{md.info()['perim']:.2f}", f"Área: {md.info()['lot']:.2f} m²"]]
    heading(fr, 11.35, 4.05, "CUADRO DE LINDEROS")
    table(fr, 11.35, 3.83, [1.25, 0.65, 0.95, 0.85, 1.4], rows, fs=5.2, rh=0.172, align=["l", "c", "c", "r", "l"], bold_rows=(7,))
    fr.text(11.35, 2.25, "Rumbos y distancias calculados de la parcela catastral del CNR (referenciales).\nEl norte del plano está girado 16.7° respecto del norte verdadero.", fontsize=4.8, va="center", color="#555", linespacing=1.4)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ A-19 puertas y ventanas
PDESC = {"P-1": ("Principal de apartamento", "Metálica con forro de madera, cerradura de seguridad y mirilla"), "P-2": ("Dormitorio", "Tablero de MDF, marco de madera"),
         "P-3": ("Baño y lavado", "Tablero de MDF con rejilla inferior"), "P-4": ("Baño del dormitorio 1, apto. A", "Tablero de MDF con rejilla; abre hacia el dormitorio"),
         "P-5": ("Bodega", "Metálica con celosía de ventilación"), "P-6": ("Cuartos de servicio", "Metálica con celosía"), "P-7": ("Baño del local", "Tablero de MDF con rejilla")}
def A19(pdf):
    fig, fr = page("A-19", "Cuadro de puertas y ventanas", "1:75")
    cnt = Counter(); wd = {}
    for d in md.DOORS: cnt[d["tipo"]] += 2 if d["lv"] == "T" else 1; wd[d["tipo"]] = d["w"]
    rows = [["Tipo", "Ancho × alto (m)", "Cant.", "Ubicación", "Descripción"]]
    for t in sorted(cnt): rows.append([t, f"{wd[t]:.2f} × 2.10", str(cnt[t]), PDESC[t][0], PDESC[t][1]])
    rows.append(["PT-1", "1.46 × 2.40", "1", "Acceso de apartamentos", "Portón peatonal metálico de barrotes, con chapa eléctrica y citófono"])
    rows.append(["PC", "0.80 a 0.90 × 2.10", "4", "Clóset vestidor (aptos. A y B)", "Puerta corrediza de MDF"])
    heading(fr, 0.85, 10.35, "PUERTAS")
    yb = table(fr, 0.85, 10.13, [0.5, 1.05, 0.45, 1.9, 3.6], rows, fs=5.2, rh=0.172, align=["c", "c", "c", "l", "l"], wrap=[None, None, None, 30, 60])
    W = OrderedDict()
    for w in md.WINDOWS:
        k = w["tag"]
        if k not in W: W[k] = dict(n=0, w=w)
        W[k]["n"] += 2 if w["lv"] == "T" else 1
    keys = sorted(W, key=lambda t: int(t.split("-")[1]))
    HOST = {"calle": "fachada a calle", "patio": "patio", "galería": "galería", "terraza": "terraza del local"}
    rows = [["Tipo", "Ancho × alto (m)", "Antepecho", "Cant.", "Da a", "Descripción"]]
    for k in keys:
        w = W[k]["w"]; nm = md.WKIND[w["kind"]][0]
        rows.append([k, f"{w['Lr']:.2f} × {w['head'] - w['sill']:.2f}", f"{w['sill']:.2f}", str(W[k]["n"]), HOST[w["host"]], nm + (", aluminio y vidrio claro" if w["kind"] in ("v", "k", "p", "a") else ", aluminio y vidrio templado")])
    heading(fr, 8.85, 10.35, "VENTANAS Y VITRINAS")
    yb2 = table(fr, 8.85, 10.13, [0.5, 1.0, 0.65, 0.42, 1.15, 3.85], rows, fs=5.2, rh=0.172, align=["c", "c", "c", "c", "l", "l"], wrap=[None, None, None, None, 18, 64])
    # elevaciones tipo
    heading(fr, 0.85, 6.72, "ELEVACIONES TIPO", "vistas desde el exterior")
    for ri, ks in enumerate([keys[:7], keys[7:]]):
        x = 0.9; yy = 4.3 - ri * 2.12
        for k in ks:
            w = W[k]["w"]; Lw = w["Lr"]; wi = (Lw + 0.5) / 75 * dr.K
            ax = sax(fig, x, yy, (-0.25, Lw + 0.25), (-0.15, 3.55), 75)
            line(ax, [(-0.25, 0), (Lw + 0.25, 0)], c="k", lw=0.6)
            rect(ax, 0, w["sill"], Lw, w["head"], fc=ds.GLASS, ec="k", lw=0.6, z=4)
            m_ = max(2, round(Lw / (0.95 if w["kind"] != "vt" else 1.2))) if Lw > 1.0 else 1
            for i in range(1, m_): line(ax, [(Lw * i / m_, w["sill"]), (Lw * i / m_, w["head"])], c="#444", lw=0.4, z=5)
            if w["kind"] == "b":
                rect(ax, 0, 0.05, Lw, 1.05, fc="none", ec="k", lw=0.5, z=6); q = 0.11
                while q < Lw: line(ax, [(q, 0.08), (q, 1.02)], c="#333", lw=0.25, z=6); q += 0.11
            if w["sill"] > 0.2: dim(ax, (-0.12, 0), (-0.12, w["sill"]), 0, fs=3.6, ext=False)
            txt(ax, Lw / 2, w["head"] + 0.52, k, fs=5.4, bold=True); txt(ax, Lw / 2, w["head"] + 0.22, f"{Lw:.2f} × {w['head'] - w['sill']:.2f}", fs=4.0, color="#444")
            x += wi + 0.12
    heading(fr, 13.45, 6.72, "NOTAS")
    notes(fr, 13.45, 6.42, ["1. Cantidades para todo el edificio: los tipos de los niveles 2 y 3 se cuentan dos veces.",
                          "2. Ventanas corredizas de aluminio con vidrio claro de 5 mm. Las puertas-ventana (V-1 a V-4) llevan baranda metálica de 1.00 m por dentro del vano.",
                          "3. Ventanas altas a la galería (V-9 a V-11): antepecho a 1.75 m para dar luz y aire sin perder privacidad.",
                          "4. Vitrinas y puerta del local en vidrio templado de 10 mm.",
                          "5. Las medidas son de vano terminado; verificar en obra antes de fabricar."], fs=5.2, width=52)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ A-20 acabados
CLS = OrderedDict([("liv", "Sala, comedor y cocina"), ("bed", "Dormitorios y clóset"), ("wet", "Baños y lavado"), ("circ", "Pasillos"), ("gal", "Galería, vestíbulo y acceso"), ("stair", "Escalera"),
                   ("park", "Estacionamiento"), ("serv", "Bodegas y cuartos de servicio"), ("com", "Local comercial"), ("terr", "Terrazas"), ("green", "Jardín")])
def A20(pdf):
    fig, fr = page("A-20", "Cuadro de acabados", "—")
    rows = [["Ambiente", "Piso", "Paredes", "Cielo"]]
    for k, nm in CLS.items():
        if k in md.ACAB: rows.append([nm] + list(md.ACAB[k]))
    heading(fr, 0.85, 10.35, "ACABADOS POR TIPO DE AMBIENTE")
    yb = table(fr, 0.85, 10.13, [2.2, 3.6, 4.3, 3.2], rows, fs=5.4, rh=0.2, align=["l", "l", "l", "l"], wrap=[30, 52, 62, 46])
    rows = [["Elemento", "Acabado"], ["Fachadas", "Repello, afinado y pintura elastomérica para exterior en dos tonos; bordes de losa vistos"],
            ["Muros del patio", "Repello, afinado y pintura clara para reflejar la luz"], ["Barandas y portón", "Tubo y barrote de hierro con anticorrosivo y esmalte"],
            ["Azotea", "Losa con pendiente de 2 %, impermeabilizante elastomérico y piso cerámico antideslizante en la terraza"],
            ["Pérgolas", "Estructura metálica con cubierta de policarbonato o lámina traslúcida"], ["Zócalos", "De 7 cm, del mismo material del piso"],
            ["Muebles fijos", "Cocinas y clósets de melamina; cubiertas de granito o cuarzo"]]
    heading(fr, 0.85, yb - 0.4, "EXTERIORES Y ELEMENTOS COMUNES")
    yb2 = table(fr, 0.85, yb - 0.62, [2.2, 8.0], rows, fs=5.4, rh=0.19, align=["l", "l"], wrap=[30, 120])
    heading(fr, 0.85, yb2 - 0.4, "NOTAS")
    notes(fr, 0.85, yb2 - 0.62, ["1. Los acabados son una propuesta de gama media para renta; se ajustan con el presupuesto.",
                                "2. Paredes de bloque de concreto, repelladas y afinadas por ambas caras: 0.20 m terminadas en el perímetro y las colindancias, 0.15 m hacia el patio y 0.12 m en las divisiones interiores.",
                                "3. Cielos de tabla yeso; en baños y lavado, tabla yeso resistente a la humedad.",
                                "4. Marcas, formatos y colores, por definir con el propietario."], fs=5.4, width=150)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ plantas dobles a 1:125 con capa temática
XL, YL = (-0.9, 27.0), (-0.75, 13.0)
def _mini(fig, lv, x0, y0, **kw):
    ax = sax(fig, x0, y0, XL, YL, 125)
    plan(ax, lv, furn=False, only_fixed=True, labels=None, tags=False, npt=False, ctx=True, names=False, fade=True, **kw)
    return ax

def _route(ax, pts, c="#1a7f37"):
    P = [(x, Yn(ys)) for x, ys in pts]
    line(ax, P, c=c, lw=1.5, z=14)
    dr.arrow(ax, P[-2], P[-1], lw=1.5, c=c, hw=0.28, z=15)

def _sym(ax, x, ys, kind):
    y = Yn(ys)
    if kind == "ext": ax.add_patch(dr.Circle((x, y), 0.26, fc="#c62828", ec="white", lw=0.5, zorder=16)); txt(ax, x, y, "E", fs=4.4, bold=True, color="white", z=17)
    elif kind == "luz": ax.add_patch(dr.Rectangle((x - 0.24, y - 0.16), 0.48, 0.32, fc="#f9c513", ec="k", lw=0.4, zorder=16)); txt(ax, x, y, "L", fs=4.2, bold=True, z=17)
    elif kind == "det": ax.add_patch(dr.Circle((x, y), 0.2, fc="white", ec="#1565c0", lw=0.8, zorder=16)); txt(ax, x, y, "D", fs=3.8, bold=True, color="#1565c0", z=17)
    elif kind == "sal": ax.add_patch(dr.Rectangle((x - 0.42, y - 0.17), 0.84, 0.34, fc="#1a7f37", ec="white", lw=0.4, zorder=16)); txt(ax, x, y, "SALIDA", fs=3.2, bold=True, color="white", z=17)

def A21(pdf):
    fig, fr = page("A-21", "Seguridad y evacuación", "1:125")
    ax = _mini(fig, "PB", 0.7, 6.25)
    _route(ax, [(12.9, 0.8), (12.9, 3.35), (15.15, 3.35), (15.15, md.ys_edge(15.15) + 0.9)])
    _route(ax, [(19.2, 6.4), (22.3, 5.6), (23.3, 5.85), (24.6, 7.1)])
    for (x, ys, k) in [(15.6, 5.2, "ext"), (13.55, 6.6, "ext"), (4.6, 6.35, "ext"), (20.2, 1.3, "ext"), (12.4, 2.9, "luz"), (15.15, 7.6, "luz"), (7.0, 6.35, "luz"), (21.0, 4.2, "luz"),
                       (15.15, md.ys_edge(15.15) - 0.45, "sal"), (22.75, 5.15, "sal"), (19.0, 4.6, "det"), (12.2, 4.75, "det")]: _sym(ax, x, ys, k)
    pm = md.pt_at_x(15.15); ax.add_patch(dr.Circle((pm[0], pm[1] - 1.35), 0.42, fc="#1a7f37", ec="white", lw=0.6, zorder=16)); txt(ax, pm[0], pm[1] - 1.35, "PE", fs=5.2, bold=True, color="white", z=17)
    dtitle(fr, 9.75, 10.1, 1, "PLANTA BAJA", "1:125", "salidas a la calle y punto de encuentro", fs=7.0)
    bx = _mini(fig, "T", 0.7, 1.75)
    _route(bx, [(6.83, 4.6), (6.83, 3.3), (13.2, 3.3), (13.2, 2.1)]); _route(bx, [(11.45, 4.6), (11.45, 3.3), (13.2, 3.3)]); _route(bx, [(18.3, 3.2), (16.6, 3.3), (13.2, 3.3)])
    for (x, ys, k) in [(9.0, 3.72, "ext"), (16.9, 2.2, "luz"), (8.0, 2.95, "luz"), (13.2, 0.75, "luz"), (5.6, 8.2, "det"), (12.2, 8.6, "det"), (21.6, 5.6, "det"), (4.5, 5.0, "det"), (12.8, 4.9, "det"), (18.9, 1.4, "det")]: _sym(bx, x, ys, k)
    dtitle(fr, 9.75, 5.6, 2, "NIVELES 2 Y 3", "1:125", "recorrido de los apartamentos a la escalera", fs=7.0)
    heading(fr, 9.75, 9.35, "SIMBOLOGÍA")
    lx = sax(fig, 9.75, 7.2, (0, 60), (0, 22), 125 * 4)          # eje auxiliar para los símbolos de la leyenda
    for i, (k, t) in enumerate([("ext", "Extintor de polvo químico ABC de 10 lb (tipo K en la cocina del local)"), ("luz", "Luminaria de emergencia con batería"),
                                ("det", "Detector de humo autónomo (uno por apartamento y en el local)"), ("sal", "Rótulo de salida")]):
        y = 20 - i * 3.6
        if k == "ext": lx.add_patch(dr.Circle((1.6, y), 1.0, fc="#c62828", ec="white", lw=0.5)); lx.text(1.6, y, "E", fontsize=4.4, fontweight="bold", color="white", ha="center", va="center")
        elif k == "luz": lx.add_patch(dr.Rectangle((0.6, y - 0.7), 2.0, 1.4, fc="#f9c513", ec="k", lw=0.4)); lx.text(1.6, y, "L", fontsize=4.2, fontweight="bold", ha="center", va="center")
        elif k == "det": lx.add_patch(dr.Circle((1.6, y), 0.85, fc="white", ec="#1565c0", lw=0.8)); lx.text(1.6, y, "D", fontsize=3.8, fontweight="bold", color="#1565c0", ha="center", va="center")
        else: lx.add_patch(dr.Rectangle((0.0, y - 0.7), 3.3, 1.4, fc="#1a7f37", ec="white", lw=0.4)); lx.text(1.65, y, "SALIDA", fontsize=3.0, fontweight="bold", color="white", ha="center", va="center")
        lx.text(4.4, y, t, fontsize=5.2, va="center")
    y = 20 - 4 * 3.6; lx.plot([0.2, 3.2], [y, y], color="#1a7f37", lw=1.5); lx.text(4.4, y, "Ruta de evacuación", fontsize=5.2, va="center")
    y = 20 - 5 * 3.6; lx.add_patch(dr.Circle((1.6, y), 1.2, fc="#1a7f37", ec="white", lw=0.6)); lx.text(1.6, y, "PE", fontsize=4.6, fontweight="bold", color="white", ha="center", va="center"); lx.text(4.4, y, "Punto de encuentro, en la acera frente al acceso", fontsize=5.2, va="center")
    heading(fr, 9.75, 4.75, "NOTAS")
    notes(fr, 9.75, 4.52, ["1. Una sola escalera, abierta al patio: no acumula humo y funciona como salida protegida. Debe validarse con OPAMSS y con el Cuerpo de Bomberos.",
                           "2. De la puerta más lejana a la escalera hay unos 6 m; de la escalera a la calle, 12 m por el vestíbulo y el acceso.",
                           "3. El local evacua directo a la esquina por la terraza, sin cruzarse con los apartamentos.",
                           "4. Extintores a no más de 15 m de recorrido entre sí; uno por nivel en la galería, y en acceso, estacionamiento y local.",
                           "5. Cisterna con reserva y toma para bomberos en la fachada; a dimensionar en el diseño hidráulico.",
                           "6. Barandas de 1.05 m en galería y escalera; pretil de 1.20 m en la azotea."], fs=5.2, width=92)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ E-01 estructura preliminar
def E01(pdf):
    fig, fr = page("E-01", "Estructura preliminar: ejes y columnas", "1:125")
    ax = sax(fig, 0.7, 4.3, (-2.5, 27.4), (-2.6, 15.4), 125)
    plan(ax, "T", furn=False, labels=None, tags=False, npt=False, ctx=False, names=False, fade=True, cols=True)
    dd.ejes(ax, top=YT + 1.6, left=-1.5, fs=5.4, r=0.3, bottom=-0.6)
    byn = {}
    for c in md.COLS: byn.setdefault(c["n"], []).append(c)
    for n, cs in byn.items():                                              # marcos en el sentido corto (norte–sur)
        cs = sorted(cs, key=lambda c: c["ys"])
        for a, b in zip(cs[:-1], cs[1:]): line(ax, [(a["x"], Yn(a["ys"])), (b["x"], Yn(b["ys"]))], c=dr.ACCENT, lw=1.3, z=11, ls=(0, (6, 2)))
    for e in "ABCD":                                                        # marcos en el sentido largo (oriente–poniente)
        cs = sorted([c for c in md.COLS if c["eje"] == e], key=lambda c: c["x"])
        for a, b in zip(cs[:-1], cs[1:]): line(ax, [(a["x"], Yn(a["ys"])), (b["x"], Yn(b["ys"]))], c="#1565c0", lw=1.0, z=11, ls=(0, (6, 2)))
    for c in md.COLS: txt(ax, c["x"] + 0.42, Yn(c["ys"]) + 0.42, f"{c['eje']}-{c['n']}", fs=3.8, bold=True, bg="white", z=14)
    xs = [x for _, x in md.EJES_X]
    for a, b in zip(xs[:-1], xs[1:]): dim(ax, (a, YT + 0.85), (b, YT + 0.85), 0, fs=4.2, ext=False)
    dim(ax, (xs[0], YT + 0.45), (xs[-1], YT + 0.45), 0, fs=4.2, ext=False)
    ysl = [ys for _, ys in md.EJES_Y[:3]]
    for a, b in zip(ysl[:-1], ysl[1:]): dim(ax, (-0.8, Yn(a)), (-0.8, Yn(b)), 0, fs=4.2, ext=False)
    dd.north_rot(ax, 26.2, -1.5, r=0.7); dr.scalebar(ax, 13.0, -2.1, L=10.0, step=2.0)
    dtitle(fr, 0.78, 3.85, 1, "PLANTA DE EJES Y COLUMNAS", "1:125", "sobre la planta tipo · columnas iguales en los tres niveles")
    lx, ly = 0.85, 3.05
    fr.plot([lx, lx + 0.4], [ly, ly], color=dr.ACCENT, lw=1.3, ls=(0, (6, 2))); fr.text(lx + 0.5, ly, "Marco principal (sentido corto, norte–sur)", fontsize=5.2, va="center")
    fr.plot([lx, lx + 0.4], [ly - 0.19, ly - 0.19], color="#1565c0", lw=1.0, ls=(0, (6, 2))); fr.text(lx + 0.5, ly - 0.19, "Viga de amarre (sentido largo)", fontsize=5.2, va="center")
    fr.add_patch(dr.Rectangle((lx + 0.14, ly - 0.44), 0.09, 0.12, fc="#111", ec="none")); fr.text(lx + 0.5, ly - 0.38, "Columna de concreto de 0.40 × 0.55 m", fontsize=5.2, va="center")
    heading(fr, 10.9, 10.35, "PREDIMENSIONAMIENTO")
    rows = [["Elemento", "Propuesta", "Criterio"], ["Sistema", "Marcos de concreto reforzado en dos direcciones", "Zona sísmica alta; planta irregular por el ochave"],
            ["Columnas", f"{len(md.COLS)} de 0.40 × 0.55 m", "Lado largo en el sentido del marco principal"], ["Vigas", "0.30 × 0.55 m", "Luz mayor de 5.8 m (cerca de L/10)"],
            ["Losas", "Vigueta y bovedilla de 0.25 m", "Luces de hasta 3.6 m entre marcos"], ["Voladizo", "Sala del apto. C sobre la terraza", "Apoyado en columnas D-9 y C-10; revisar"],
            ["Escalera", "Losa de concreto de 0.15 m", "Apoyada en vigas de descanso"], ["Cimentación", "Zapatas con vigas de fundación, o losa", "Según el estudio de suelos"],
            ["Colindancias", "Junta sísmica con los vecinos", "Ancho según el cálculo de derivas"]]
    yb = table(fr, 10.9, 10.13, [0.9, 2.3, 2.3], rows, fs=5.0, rh=0.2, align=["l", "l", "l"], wrap=[None, 36, 36])
    heading(fr, 10.9, yb - 0.38, "NOTAS")
    notes(fr, 10.9, yb - 0.6, ["1. Esta hoja NO es un diseño estructural. Muestra dónde caben las columnas sin estorbar plazas, puertas, ventanas ni muebles, para que el ingeniero parta de una retícula viable.",
                               "2. Los ejes 3, 5 y 8 no cruzan todo el edificio: algunas columnas se interrumpen en el patio o en el local. El ingeniero decide si agrega columnas o vigas de transferencia.",
                               "3. El eje D sigue la fachada, que no es recta: sus columnas van alineadas al lindero.",
                               "4. Columnas exentas en planta baja: B-6, C-2, C-4, C-8, C-9, C-10, D-2, D-4, D-7 y D-9. Ninguna invade una plaza ni la franja de la plaza accesible.",
                               "5. Las secciones pueden cambiar con el cálculo; si crecen, hay que volver a revisar plazas y vanos."], fs=5.1, width=84)
    dr.save(pdf, fig)

# ------------------------------------------------------------------ I-01 instalaciones
def _tagI(ax, x, ys, n):
    ax.add_patch(dr.Circle((x, Yn(ys)), 0.36, fc="#1565c0", ec="white", lw=0.5, zorder=16)); txt(ax, x, Yn(ys), str(n), fs=4.8, bold=True, color="white", z=17)

def I01(pdf):
    fig, fr = page("I-01", "Esquema de instalaciones y servicios", "1:125")
    ax = _mini(fig, "PB", 0.7, 6.25)
    for (x, ys, n) in [(1.9, 1.75, 1), (4.0, 1.25, 2), (3.2, 3.35, 3), (15.35, 9.3, 4), (12.3, 4.8, 5), (7.0, 9.2, 6), (8.4, 2.0, 7), (20.4, 1.2, 8), (15.15, md.ys_edge(15.15) + 0.75, 9)]: _tagI(ax, x, ys, n)
    for f in md.FURN["T"]:
        if f["t"] == "duct":
            b = f["g"].bounds; ax.add_patch(dr.Rectangle((b[0] - 0.08, b[1] - 0.08), b[2] - b[0] + 0.16, b[3] - b[1] + 0.16, fc="#ffb300", ec="k", lw=0.5, zorder=15))
    dtitle(fr, 9.75, 10.1, 1, "PLANTA BAJA", "1:125", "acometidas, cisterna, medidores y bajadas", fs=7.0)
    bx = _mini(fig, "AZ", 0.7, 1.75)
    for (x, ys, n) in [(2.05, 6.9, 10), (3.0, 1.6, 11), (8.1, 6.9, 12), (20.3, 3.4, 13)]: _tagI(bx, x, ys, n)
    for f in md.FURN["T"]:
        if f["t"] == "duct":
            b = f["g"].bounds; bx.add_patch(dr.Rectangle((b[0] - 0.08, b[1] - 0.08), b[2] - b[0] + 0.16, b[3] - b[1] + 0.16, fc="#ffb300", ec="k", lw=0.5, zorder=15))
    dtitle(fr, 9.75, 5.6, 2, "AZOTEA", "1:125", "tanques, calentadores solares y salidas de ductos", fs=7.0)
    rows = [["N.º", "Elemento", "Descripción"],
            ["1", "Cisterna", "Enterrada bajo el cuarto de bombas, de unos 12 m³: un día y medio de consumo más reserva"], ["2", "Bombas", "Dos bombas alternas"],
            ["3", "Tanque hidroneumático", "Mantiene la presión en la red de los apartamentos y del local"], ["4", "Medidores", "Banco de 8 medidores eléctricos (6 apartamentos, local y áreas comunes) y buzones, en el acceso"],
            ["5", "Cuarto de basura", "Ventilado, con piso lavable y punto de agua; se saca por el estacionamiento"], ["6", "Motos y bicicletas", "Franja de 0.97 × 5.00 m entre las plazas E2 y E3"],
            ["7", "Jardín", "Suelo permeable: recibe las bajadas de agua lluvia del patio"], ["8", "Cocina del local", "Extracción por ducto hasta la azotea y trampa de grasa"],
            ["9", "Acometidas", "Agua potable, aguas negras y energía entran por el Pasaje Quinta Amalia"],
            ["10", "Tanques elevados", "Dos de 2,500 litros sobre el área técnica, para dar presión por gravedad si falla la bomba"], ["11", "Calentadores solares", "Cuatro colectores con termotanque; opción a calentadores eléctricos de paso"],
            ["12", "Tendederos y lavaderos", "Dos pilas comunes y cinco líneas de tendido"], ["13", "Terraza común", "Pérgolas, parrilla y punto de agua; drena con 2 % hacia las bajadas"]]
    heading(fr, 9.75, 9.35, "LEYENDA")
    yb = table(fr, 9.75, 9.13, [0.38, 1.45, 4.8], rows[:10], fs=5.0, rh=0.19, align=["c", "l", "l"], wrap=[None, 22, 84])
    table(fr, 9.75, 4.85, [0.38, 1.45, 4.8], [rows[0]] + rows[10:], fs=5.0, rh=0.19, align=["c", "l", "l"], wrap=[None, 22, 84])
    fr.add_patch(dr.Rectangle((9.78, 3.32), 0.13, 0.13, fc="#ffb300", ec="k", lw=0.5)); fr.text(10.0, 3.385, "Ducto vertical: bajadas sanitarias, ventilación de baños y extracción", fontsize=5.2, va="center")
    notes(fr, 9.75, 3.05, ["1. Esquema de ubicación, no diseño. Diámetros, cargas y recorridos los definen los ingenieros hidrosanitario y eléctrico.",
                           "2. Los cinco ductos coinciden en los niveles 2 y 3 y llegan al cielo de la planta baja; de ahí las tuberías van colgadas bajo la losa hasta la calle.",
                           "3. Factibilidades de ANDA y de la distribuidora eléctrica, por tramitar."], fs=5.2, width=92)
    dr.save(pdf, fig)
