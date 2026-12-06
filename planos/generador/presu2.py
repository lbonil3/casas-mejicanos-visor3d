"""Presupuesto del rediseño Rev. B con cantidades medidas del modelo (m.py) — Excel con fórmulas."""
import rutas
import sys, math
import m, mep, sd, sh
from shapely.geometry import box, LineString, Polygon
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

# ------------------------------------------------------------------ cantidades del modelo
F_ = m.footings()
foot_area = sum(f["poly"].area for f in F_)
foot_vol = sum(f["poly"].area * f["h"] for f in F_)
beams = m.beam_lines(); beam_len = sum(math.dist(pa, pb) for a, b, pa, pb in beams)
long_len = sum(math.dist(pa, pb) for a, b, pa, pb in beams if (a, b) in __import__("se").LONG or (b, a) in __import__("se").LONG)
ped_vol = len(m.COLUMNS) * 0.55 * 0.70 * 0.80 + 2 * 0.40 * 0.40 * 0.80      # Rev. G: pedestales 0.55 × 0.70
va_vol = beam_len * 0.30 * 0.40
ve_len = sum(math.dist(pa, pb) for a, b, pa, pb in __import__("se").straps()); ve_vol = ve_len * 0.30 * 0.60
sf_len = m.int_walls("PB", with_doors=False).area / m.T_INT; sf_vol = sf_len * 0.40 * 0.25
Q_FUND = foot_vol + ped_vol + va_vol + ve_vol + sf_vol
Q_EXC = foot_area * 1.60 + 2.05 * 1.85 * 3.30 + beam_len * 0.50 * 0.60 + sf_len * 0.50 * 0.40
col_vol = sum(m.COL_X * m.COL_Y * (9.00 + 1.20) for c in m.COLUMNS) + 2 * 0.09 * (7.60 + 1.25)
vig_vol = sum(m.beam_sec(a, b)[0] * m.beam_sec(a, b)[1] * math.dist(pa, pb) for a, b, pa, pb in beams) * 2
vt_len = sum(math.dist(pa, pb) for a, b, pa, pb in beams if abs(pa[0] - pb[0]) < 0.6 or b in ("W1", "C1"))
per = m.FLOOR.exterior.length
vt_vol = sum(m.beam_sec(a, b)[0] * m.beam_sec(a, b)[1] * math.dist(pa, pb) for a, b, pa, pb in beams)   # Rev. G: vigas de azotea = V-1 / V-2 en todos los ejes
Q_LOSA = 2 * m.FLOOR.area
def wall_len(g, t): return g.area / t
ext_len = wall_len(m.EXTRING, m.T_EXT)
def op_area(level, edges=True):
    return sum((o["b"] - o["a"]) * (o["head"] - o["sill"]) for o in m.openings(level) if (o["host"][0] in m.EDGES) == edges and o["kind"] != "RJ")
H_EXT = {"PB": 2.75, "N1": 2.75, "N2": m.Z_PRETIL - 6.0}
IW15_PB = sum(math.dist((x0, y0), (x1, y1)) for (x0, y0, x1, y1, t) in m.IW["PB"] if abs(t - m.T_EXT) < 1e-6 and max(x0, x1) < 26)   # Rev. L: muros de 15 cm entre el apto. C y el estacionamiento
Q_BLK15 = sum(ext_len * H_EXT[l] - op_area(l) for l in ("PB", "N1", "N2")) + IW15_PB * 2.75
Q_BLK10 = sum(wall_len(m.int_walls(l, with_doors=False), m.T_INT) * 2.75 - op_area(l, False) for l in ("PB", "N1", "N2")) - IW15_PB * 1.5 * 2.75
outer_len = m.FLOOR.exterior.length
Q_PINT_EXT = outer_len * (m.Z_PRETIL + 0.05) - sum(op_area(l) for l in ("PB", "N1", "N2"))
Q_REP_INT = 2 * Q_BLK10 + Q_BLK15 * 0.9
Q_LAD = 2 * (0.60 + 2 * 0.20) * (m.Z_PRETIL + 0.10)
Q_TECHO = m.INT.area / math.cos(math.atan(0.07))
rp = {l: m.room_polys(l) for l in ("PB", "N1")}
A_apt = sum(r["area"] for r in rp["N1"]) * 2
CIELO_FIN = ("BAN", "COC", "VES")          # Rev. G: cielo falso solo en baños, cocinas y áreas comunes
# Rev. J: cielos falsos según la coordinación G-05 (también en pasillos de apartamento, a +2.30)
Q_CIELO = 2 * sum(r["area"] for r in rp["N1"] if r["code"] in m.CEIL_REL) + sum(r["area"] for r in rp["PB"] if r["code"] in m.CEIL_REL)
RC = [r for r in rp["PB"] if r["code"].startswith("C-")]          # Rev. L: ambientes del apto. C (planta baja)
A_C = sum(r["area"] for r in RC)
Q_CIELO_LOSA = 2 * sum(r["area"] for r in rp["N1"] if r["code"] not in m.CEIL_REL) + sum(r["area"] for r in RC if r["code"] not in m.CEIL_REL)
Q_PORC = 2 * sum(r["area"] for r in rp["N1"] if r["fin"] in ("SOC", "COC", "DOR", "VES")) + sum(r["area"] for r in rp["PB"] if r["code"] == "PB-04") + 2 * (16 * 1.25 * 0.28 + 2.65 * 1.25) \
         + sum(r["area"] for r in RC if r["fin"] in ("SOC", "COC", "DOR"))
Q_PBAN = 2 * sum(r["area"] for r in rp["N1"] if r["fin"] == "BAN") + sum(r["area"] for r in RC if r["fin"] == "BAN")
A_C_BRUTA = A_C * 1.15                                                # huella del apto. C con muros
front = Polygon([(m.xl(0.0), 0.0), (26.11, 0.0), (26.11 + 1.97 / 8.72, 1.0), (m.xl(1.0), 1.0)]).difference(m.FLOOR).area
Q_CONC_PQ = sum(r["area"] for r in rp["PB"] if r["fin"] == "PB-PQ") + front
Q_CONC_SERV = sum(r["area"] for r in rp["PB"] if r["fin"] == "SERV")
Q_AZUL = 4 * 12.8 + 4 * 11.0 + 14.0 + 4 * (2.6 + 1.7) * 0.58 + 2.2 * 0.58          # Rev. L: baños A más grandes (12.8 m² c/u), baño C (14 m²) y salpicadero de su cocina
rows_d, cnt_d = sd.door_rows()
DC = {}
for (t, w, h), n in cnt_d.items(): DC[t] = DC.get(t, 0) + n
Q_CORT = sum(w * h * n for (t, w, h), n in cnt_d.items() if t.startswith("R"))
wc = sd.window_rows()
Q_VENT = sum(w * h * n for (t, w, h, s), n in wc.items() if t.startswith("V"))
N_RJ = sum(n for (t, w, h, s), n in wc.items() if t.startswith("RJ"))
Q_BAR_V = 2 * (3.2 + 2.9 + 2.2)
Q_BAR_E = 2 * (2 * math.hypot(2.24, 1.588) + 2.65 + 2 * 1.25) + 1.25
N_LUM = 2 * sum(1 for l in mep.LUM["T"] if l[2] != "F") + sum(1 for l in mep.LUM["PB"] if l[2] != "F")
N_FAN = 2 * sum(1 for l in mep.LUM["T"] if l[2] == "F") + sum(1 for l in mep.LUM["PB"] if l[2] == "F")
N_GLASS = 2 * len({round(sum(p[0] + q[0] for p, q in [sg]) , 1) for sg in m.shower_glass()})
N_SHOWER = 2 * sum(1 for f in m.FURN["T"] if f["t"] == "shower") + sum(1 for f in m.FURN["PB"] if f["t"] == "shower")
Q_REJAS = sum(w * h * n for (t, w, h, s), n in wc.items() if t in ("V-13", "V-14", "V-15"))          # rejas de las ventanas de PB del apto. C
Q_CANAL = sum(o["b"] - o["a"] for o in m.OPEN if o["kind"] == "CORT" and o["host"][0] == "S" and o["b"] < 11.5)          # accesos de E-1, E-2 y E-3
garden = m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0)).area + m.LOTP.difference(m.FLOOR).intersection(Polygon([(m.xe(1.0), 1.0), (30, 1.0), (30, 15), (m.xe(15.0), 15.0)])).area
tap_len = LineString([(0.0, 0.0), (2.95, 13.36), (28.08, 8.72)]).length
A_UTIL = 2 * (sum(r["area"] for r in rp["N1"] if r["apt"] == "A") + sum(r["area"] for r in rp["N1"] if r["apt"] == "B")) + A_C
A_CONST = 3 * m.FLOOR.area

# ------------------------------------------------------------------ libro
wb = Workbook()
F = lambda **k: Font(**{"name": "Arial", "size": 10, **k})
BLUE = F(color="0000FF"); BOLD = F(bold=True); HEAD = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HF = PatternFill("solid", fgColor="44546A"); YF = PatternFill("solid", fgColor="FFFF00"); CF = PatternFill("solid", fgColor="E7E6E6")
thin = Side(style="thin", color="BFBFBF"); BD = Border(top=thin, bottom=thin, left=thin, right=thin)
USD = '$#,##0;($#,##0);-'; USD2 = '$#,##0.00;($#,##0.00);-'; PCT = '0.0%'; NUM = '#,##0.0;(#,##0.0);-'

s = wb.active; s.title = "Supuestos"
s["A1"] = "SUPUESTOS DEL PRESUPUESTO (celdas amarillas = editables)"; s["A1"].font = Font(name="Arial", size=12, bold=True)
sup = [("Indirectos y utilidad del contratista", 0.18, PCT, "Administración de obra, herramienta, seguros, utilidad. Rango típico 15–25 %."),
       ("Diseño y planos firmados (arq. + ingenierías)", 0.05, PCT, "Sobre costo de obra con indirectos."),
       ("Permisos y factibilidades (OPAMSS, ANDA, AES, alcaldía)", 0.02, PCT, "Estimado; confirmar tarifas vigentes."),
       ("Supervisión externa", 0.0, PCT, "Desde Rev. G la supervisa el propietario (visitas del ingeniero estructural en la partida 1.3). Poner 3 % si se contrata."),
       ("Estudio de suelos + topografía ($)", 2100, USD, "Estimado: ~$1,500 suelos + ~$600 topografía."),
       ("Imprevistos", 0.10, PCT, "Recomendado 10 % en anteproyecto."),
       ("¿Contratista cotiza con IVA aparte? (1 = sí, 0 = no)", 1, '0', "Si es 1, se suma IVA a obra + indirectos."),
       ("Tasa de IVA", 0.13, PCT, "IVA El Salvador."),
       ("Número de apartamentos", 5, '0', "Planos A-02 a A-04: 4 de 2 dormitorios (N1 y N2) + apto. C de 1 dormitorio en planta baja (Rev. L)."),
       ("Área construida cerrada total (m²)", round(A_CONST, 1), '#,##0.0', f"3 × huella {m.FLOOR.area:.2f} m² (G-01)."),
       ("Área útil de apartamentos (m²)", round(A_UTIL, 1), '#,##0.0', "2 niveles × (apto. A + apto. B) + apto. C, cuadro de áreas G-01."),
       ("Factor de ajuste de precios unitarios", 1.00, '0.00', "Escenarios: 0.90 económico · 1.15 alto.")]
s.append([]); s.append(["Supuesto", "Valor", "Nota"])
for c in s[3]: c.font = HEAD; c.fill = HF
for i, (a, v, fmt, n) in enumerate(sup):
    r = 4 + i; s.cell(r, 1, a).font = F(); c = s.cell(r, 2, v); c.font = BLUE; c.fill = YF; c.number_format = fmt; s.cell(r, 3, n).font = F(color="595959")
s.column_dimensions["A"].width = 52; s.column_dimensions["B"].width = 14; s.column_dimensions["C"].width = 70
R = {k: f"Supuestos!$B${4 + i}" for i, k in enumerate(["ind", "dis", "per", "sup", "est", "imp", "ivaon", "iva", "napt", "area", "util", "fac"])}
s["A18"] = "Fuente de referencia: costo promedio de construcción en El Salvador US$503/m² en 2024 (CAF, citado por revista E&N, 10-mar-2026); concreto 210 kg/cm² $145.34/m³ en jul-2026 (Casalco vía El Mundo)."
s["A19"] = "Precios unitarios: estimados de referencia (material + mano de obra, sin indirectos) a validar con cotizaciones. Cantidades medidas automáticamente del modelo de los planos Rev. L."
for a in ("A18", "A19"): s[a].font = F(italic=True, color="595959")

p = wb.create_sheet("Presupuesto")
p["A1"] = "PRESUPUESTO POR PARTIDAS — EDIFICIO DE 5 APARTAMENTOS, MEJICANOS (anteproyecto Rev. L, dic-2026)"; p["A1"].font = Font(name="Arial", size=12, bold=True)
p["A2"] = "Azul = cantidad o precio editable · Total = Cantidad × P.U. × factor de ajuste (Supuestos). Cantidades medidas del modelo de los planos Rev. L, formato OPAMSS (estructura según análisis sísmico preliminar y detalles E-09 a E-12)."; p["A2"].font = F(italic=True, color="595959")
hdr = ["Capítulo", "Cód.", "Descripción", "Unidad", "Cantidad", "P.U. ($)", "Total ($)", "Origen de la cantidad"]
p.append([]); p.append(hdr)
for c in p[4]: c.font = HEAD; c.fill = HF; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
CAPS = ["01 Preliminares y terracería", "02 Estructura", "03 Mampostería y acabados de muros", "04 Techo y cielos", "05 Pisos y enchapes",
        "06 Puertas, ventanas y herrería", "07 Muebles y artefactos", "08 Instalaciones hidráulicas", "09 Instalaciones eléctricas", "10 Exteriores y limpieza"]
rows = [
 (0, "1.1", "Instalaciones provisionales, bodega, trazo y nivelación", "global", 1, 6000, "Estimado"),
 (0, "1.2", "Excavación para fundaciones, vigas de amarre y cisterna; relleno compactado", "m³", round(Q_EXC, 1), 18, "E-02 / E-07 (zapatas, VA, SF y cisterna)"),
 (0, "1.3", "Visitas de inspección del ingeniero estructural antes de colados (supervisión del propietario)", "visita", 8, 150, "E-01 nota 9 (estimado)"),
 (1, "2.1", "Fundaciones: zapatas, pedestales, vigas de amarre y equilibrio, soleras", "m³", round(Q_FUND, 1), 420, f"E-02/E-03: {len(F_)} zapatas, VA {beam_len:.0f} ml, VE {ve_len:.1f} ml"),
 (1, "2.2", "Columnas C-1 0.40×0.55 con 12 #7 y estribos #4 @0.10 en toda la altura (24) y CE de escalera (2)", "m³", round(col_vol, 1), 875, "E-06 / E-11; acero ≈ 440 kg/m³ según planilla E-14"),
 (1, "2.3", "Vigas V-1 0.30×0.50, V-2 0.30×0.55 y VK (N+3.00 y N+6.00)", "m³", round(vig_vol, 1), 600, f"{beam_len:.0f} ml por nivel (E-04)"),
 (1, "2.4", "Vigas de azotea V-1 / V-2 / VK (todos los ejes)", "m³", round(vt_vol, 1), 600, "E-05"),
 (1, "2.8", "Losa de azotea vigueta y bovedilla h = 0.25 (N +9.00, CV 350 kg/m²)", "m²", round(m.FLOOR.area, 1), 58, "E-05"),
 (1, "2.5", "Losa vigueta y bovedilla h = 0.25 (N+3.00 y N+6.00)", "m²", round(Q_LOSA, 1), 55, "2 × huella (E-04)"),
 (1, "2.6", "Escalera abierta de concreto (6 tramos, 3 descansos, muro central) hasta la azotea", "global", 1, 13500, "A-16 / E-07"),
 (1, "2.7", "Cisterna de concreto f'c 280 impermeabilizada (6.5 m³ útiles), bajo el jardín poniente", "global", 1, 5200, "E-07 / H-01"),
 (1, "2.7b", "Rev. L: desplante a −3.10 de las zapatas B3, B4 y E1, vecinas a la cisterna (excavación y pedestales más altos), o refuerzo equivalente de los muros de la cisterna", "global", 1, 1900, "E-01 nota 7 / E-07; ajustar con el estudio de suelos y el diseño estructural"),
 (2, "3.1", "Muro de bloque 15 cm reforzado (perímetro, patio, pretil y muros del apto. C hacia el estacionamiento)", "m²", round(Q_BLK15, 1), 32, "Longitud de muro exterior × altura − vanos + 9.1 m de muros del apto. C"),
 (2, "3.2", "Muro de bloque 10 cm (divisiones interiores, bodegas y apto. C)", "m²", round(Q_BLK10, 1), 26, "A-05 / A-06"),
 (2, "3.3", "Repello, afinado y pintura interior", "m²", round(Q_REP_INT, 1), 12, "Ambas caras de divisiones + cara interior de perimetrales"),
 (2, "3.4", "Repello y pintura elastomérica de fachadas", "m²", round(Q_PINT_EXT, 1), 14, "Perímetro × 10.35 m − vanos (A-10 a A-12)"),
 (2, "3.5", "Enchape de ladrillo de barro en pilastras del núcleo", "m²", round(Q_LAD, 1), 45, "A-10"),
 (3, "4.1", "Azotea etapa 1: mortero de pendiente 1.5 %, membrana APP 4 mm con acabado transitable (piso cerámico en etapa 2)", "m²", round(m.INT.area, 1), 38, "A-07 / A-17"),
 (3, "4.2", "Tragantes de azotea, bajantes BALL, botaguas, media caña y rebalses", "global", 1, 2200, "A-07 / A-17 / H-07"),
 (3, "4.3", "Pérgolas de azotea (etapa 2, no incluidas; anclajes en losa sí)", "m²", 0, 120, f"A-07 / A-25: {sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in m.PERGOLAS):.1f} m² en etapa 2"),
 (3, "4.3b", "Velas de sombra HDPE 340 g/m² (×3) con tensores inox y 4 postes de acero Ø 4\" anclados a losa", "m²", round(sum(m.sail_area(c) for c in m.SAILS), 1), 78, "A-07: 3 velas sobre azotea común; tela+tensores ≈ $45/m² + 4 postes × $220 prorrateados"),
 (3, "4.4", "Cielo falso de tablayeso (baños, cocinas, pasillos, pasillo común, vestíbulo y hall y baño del apto. C)", "m²", round(Q_CIELO, 1), 22, "A-08 / A-09"),
 (3, "4.5", "Cielo de losa repellado y pintado (salas, comedores y dormitorios; vigas vistas)", "m²", round(Q_CIELO_LOSA, 1), 9, "A-09"),
 (4, "5.1", "Cerámica 45×45 PEI IV (apartamentos, pasillos, vestíbulo y escalera)", "m²", round(Q_PORC, 1), 22, "A-23"),
 (4, "5.2", "Porcelanato antideslizante 30×30 en baños", "m²", round(Q_PBAN, 1), 30, "9 baños (A-18 / A-19 / A-32)"),
 (4, "5.3", "Azulejo de paredes de baño y salpicaderos de cocina", "m²", round(Q_AZUL, 1), 30, "A-18 a A-20 y A-32 (9 baños, 5 cocinas)"),
 (4, "5.4", "Piso de concreto escobillado (estacionamiento y franja frontal)", "m²", round(Q_CONC_PQ, 1), 22, "A-02 / A-23"),
 (4, "5.4b", "Canaleta de concreto con rejilla galvanizada en los accesos de E-1, E-2 y E-3 (piso bajo la acera), conectada a aguas lluvias", "m", round(Q_CANAL, 1), 95, "A-02 nota 2 / H-07"),
 (4, "5.4c", "Rev. K: sobrecimiento, relleno y excavación adicional por la pendiente (PB oriente hasta −0.45; zapatas oriente hasta −2.05)", "glb", 1, 2100, "A-02 / E-02; ajustar con levantamiento"),
 (4, "5.4d", "Rev. L: relleno compactado, firme de concreto e = 0.10 con malla y barrera de vapor bajo el piso del apto. C (NPT ±0.00); 3 gradas de concreto en P-9", "m²", round(A_C_BRUTA, 1), 34, "A-02 nota 3 / A-32 (≈ 0.30 m de relleno)"),
 (4, "5.5", "Piso de concreto pulido (5 bodegas y su pasillo, cuarto de basura y cuarto de bombas)", "m²", round(Q_CONC_SERV, 1), 18, "A-02"),
 (5, "6.1", "Puerta P-1 de acceso, doble, aluminio y vidrio templado", "u", DC.get("P-1", 0), 1600, "A-21"),
 (5, "6.2", "Puerta P-2 de apartamento, metálica tipo tambor", "u", DC.get("P-2", 0), 480, "A-21"),
 (5, "6.3", "Puertas P-3 de dormitorio", "u", DC.get("P-3", 0), 220, "A-21"),
 (5, "6.4", "Puertas P-4 de baño", "u", DC.get("P-4", 0), 200, "A-21"),
 (5, "6.5", "Puertas metálicas P-5, P-7, P-8 y P-11 (5 bodegas y su pasillo, bombas, vestíbulo y basura)", "u", sum(DC.get(k, 0) for k in ("P-5", "P-7", "P-8", "P-11")), 300, "A-21"),
 (5, "6.5b", "Rev. L: puerta P-9 de entrada del apto. C, metálica de seguridad con cerradura multipunto", "u", DC.get("P-9", 0), 560, "A-21"),
 (5, "6.5c", "Rev. L: puerta P-10 del dormitorio C al jardín, aluminio y vidrio templado, con reja abatible", "u", DC.get("P-10", 0), 720, "A-21 / A-27 detalle 3"),
 (5, "6.6", "Cortinas metálicas enrollables R-1 / R-2", "m²", round(Q_CORT, 1), 60, "A-21 / A-25"),
 (5, "6.7", "Ventanas de aluminio y vidrio 6 mm (V-1 a V-15)", "m²", round(Q_VENT, 1), 95, "Cuadro A-22"),
 (5, "6.7b", "Rev. L: rejas de protección de las ventanas de planta baja del apto. C (V-13, V-14 y V-15)", "m²", round(Q_REJAS, 1), 58, "A-22 / A-27 nota 7"),
 (5, "6.8", "Rejillas de ventilación RJ-1", "u", N_RJ, 120, "A-22 / A-25"),
 (5, "6.9", "Barandal de vidrio templado 10 mm h = 1.00 (V-2, V-5, V-10)", "ml", round(Q_BAR_V, 1), 180, "A-17 / A-22"),
 (5, "6.10", "Barandas y pasamanos de acero de la escalera", "ml", round(Q_BAR_E * 1.5 + 6.0, 1), 75, "A-16 (incluye baranda en la llegada a la azotea)"),
 (5, "6.11", "Rev. K: celosías de lamas verticales de acero a los costados de la escalera (+2.40 a +10.00)", "m²", 50.8, 60, "A-03 nota 8 (2 × 3.34 m × 7.60 m; pintura anticorrosiva)"),
 (6, "7.1", "Mueble de cocina (bajo, alto y cubierta postformada)", "u", 4, 1750, "A-20"),
 (6, "7.1b", "Isla de cocina 0.70 × 1.40 con cubierta volada y 2 bancos", "u", 4, 650, "A-03 / A-20"),
 (6, "7.1c", "Mamparas de vidrio templado 8 mm para duchas (fija + puerta, herrajes de acero inoxidable)", "u", N_SHOWER, 380, "A-18 / A-19 / A-32"),
 (6, "7.1g", "Rev. L, apto. C: mueble de cocina de 2.20 m (bajo, alto y cubierta postformada)", "u", 1, 1150, "A-32"),
 (6, "7.1h", "Rev. L, apto. C: barra-comedor 0.70 × 1.40 con 3 bancos", "u", 1, 620, "A-32"),
 (6, "7.1d", "Puertas de 2 hojas del clóset de servicio (MDF pintado con rejilla)", "u", 4, 260, "A-03 / A-31"),
 (6, "7.1e", "Rev. K: panel de recibidor de lamas de madera h 2.45 × 1.60 con repisa", "u", 4, 380, "A-03 (nota 7)"),
 (6, "7.1f", "Clóset de blancos en pasillo (0.45 m de fondo) y de blancos y abrigos del apto. C (melamina, puertas abatibles)", "ml", 10.4, 260, "A-03 (2.45 m en A y 2.05 m en B, × 2 niveles) + 1.40 m en el apto. C"),
 (6, "7.2", "Clósets de melamina / MDF", "u", 13, 450, "2 por apartamento A y B + 4 closets de servicio + 1 del dormitorio C"),
 (6, "7.3", "Artefactos de baño (inodoro, lavamanos, ducha, grifería, accesorios)", "u", 9, 450, "9 baños"),
 (6, "7.4", "Fregadero doble y grifería", "u", 5, 250, "A-20 / A-32"),
 (6, "7.5", "Calentadores instantáneos eléctricos 18 kW, sin tanque (instalados)", "u", 4, 520, "H-03 / EL-05"),
 (6, "7.5b", "Rev. L, apto. C: calentador instantáneo eléctrico 12 kW (instalado)", "u", 1, 420, "H-02 / EL-04"),
 (6, "7.6", "Campanas recirculantes", "u", 5, 140, "A-20 / A-32"),
 (7, "8.1", "Agua potable fría y caliente por apartamento (A y B)", "u", 4, 1250, "H-03"),
 (7, "8.1b", "Rev. L, apto. C: agua fría y caliente (baño, cocina y lavadora), ramal Ø 3/4\" de 22 m bajo vigas desde el ducto DH y submedidor SM-C", "u", 1, 1150, "H-02 / H-09"),
 (7, "8.2", "Equipo hidroneumático: 2 bombas 2 HP + tanque 80 gal + tablero", "global", 1, 3600, "H-01 / H-02"),
 (7, "8.3", "Acometida ANDA, medidor, llenado de cisterna y principal Ø 1¼\"", "global", 1, 1800, "H-02"),
 (7, "8.4", "Aguas negras: bajantes, derivaciones, 6 cajas (fondos de −0.20 a −1.35), ramales del apto. C bajo su piso y acometida Ø 6\" en la esquina oriente", "global", 1, 7100, "H-05 / H-06"),
 (7, "8.4b", "Bajantes BAN-5 / BAN-6 Ø 3\" de lavandería en C.S. (3 niveles, con desvío bajo la losa de N1), VTR y conexión a colector; cajas de lavadora empotradas", "global", 1, 1600, "H-05 / H-06"),
 (7, "8.5", "Aguas lluvias: tragantes, tubería y descargas a cordón", "global", 1, 2500, "H-07"),
 (8, "9.1", "Instalación eléctrica por apartamento A o B (tablero TA 125 A, circuitos, salidas; 2 circuitos 2P-40 A del calentador y 2P-30 A de secadora)", "u", 4, 3480, "EL-03 / EL-05"),
 (8, "9.1b", "Rev. L, apto. C: tablero TA-C 125 A, 14 circuitos y salidas (2P-60 A del calentador, 2P-30 A de secadora)", "u", 1, 2650, "EL-02 / EL-04 / EL-06"),
 (8, "9.2", "Acometida 400 A, centro de medición (6 medidores, pared norte), TSC y 5 alimentadores #2 Cu a 2P-100 A", "global", 1, 10600, "EL-01 / EL-06"),
 (8, "9.3", "Luminarias LED (apartamentos y áreas comunes)", "u", N_LUM, 28, "EL-02 / EL-03"),
 (8, "9.3b", "Ventiladores de techo 52\" con luz LED y control de pared (dormitorios y salas)", "u", N_FAN, 140, "EL-03"),
 (8, "9.4", "Intercomunicador, cerradura eléctrica, CCTV, timbre del apto. C y puesta a tierra", "global", 1, 2660, "EL-07"),
 (9, "10.1", "Jardín y retiro: grama, plantas, andadores y drenaje", "m²", round(garden, 1), 18, "A-01 / A-02 / A-28"),
 (9, "10.1b", "Rev. L: seto de duranta y pasos de piedra del patio del apto. C", "global", 1, 180, "A-28"),
 (9, "10.2", "Tapias de colindancia h 2.50", "ml", round(tap_len, 1), 120, "A-25"),
 (9, "10.3", "Limpieza final y desalojo", "global", 1, 1500, "Estimado"),
]
r0 = 5
for i, (cap, cod, desc, un, q, pu, src) in enumerate(rows):
    r = r0 + i
    p.cell(r, 1, CAPS[cap]); p.cell(r, 2, cod); p.cell(r, 3, desc); p.cell(r, 4, un)
    cq = p.cell(r, 5, q); cq.number_format = NUM
    cp = p.cell(r, 6, pu); cp.number_format = USD2
    ct = p.cell(r, 7, f"=E{r}*F{r}*{R['fac']}"); ct.number_format = USD
    p.cell(r, 8, src)
    for col in range(1, 9):
        c = p.cell(r, col); c.border = BD
        c.font = BLUE if col in (5, 6) else (F(color="595959", size=9) if col == 8 else F())
rl = r0 + len(rows) - 1
tr = rl + 1
p.cell(tr, 3, "COSTO DIRECTO DE OBRA").font = BOLD; c = p.cell(tr, 7, f"=SUM(G{r0}:G{rl})"); c.font = BOLD; c.number_format = USD
for col in range(1, 9): p.cell(tr, col).fill = CF
for col, w in zip("ABCDEFGH", (30, 7, 62, 8, 11, 12, 14, 48)): p.column_dimensions[col].width = w
p.freeze_panes = "A5"

z = wb.create_sheet("Resumen", 0)
z["A1"] = "RESUMEN DEL PRESUPUESTO — EDIFICIO DE 5 APARTAMENTOS, MEJICANOS (Rev. L)"; z["A1"].font = Font(name="Arial", size=13, bold=True)
z["A2"] = "Anteproyecto, sin terreno. Precios de referencia dic-2026 a validar con cotizaciones. Editá cantidades y precios en 'Presupuesto' y los porcentajes en 'Supuestos'."
z["A2"].font = F(italic=True, color="595959")
z.append([]); z.append(["Capítulo", "Total ($)", "% del directo"])
for c in z[4]: c.font = HEAD; c.fill = HF
for i, cap in enumerate(CAPS):
    r = 5 + i; z.cell(r, 1, cap).font = F()
    c = z.cell(r, 2, f'=SUMIF(Presupuesto!$A${r0}:$A${rl},A{r},Presupuesto!$G${r0}:$G${rl})'); c.font = F(color="008000"); c.number_format = USD
    c = z.cell(r, 3, f"=IF($B$15=0,0,B{r}/$B$15)"); c.number_format = PCT; c.font = F()
z["A15"] = "COSTO DIRECTO DE OBRA"; z["B15"] = "=SUM(B5:B14)"; z["C15"] = "=SUM(C5:C14)"
lines = [("Indirectos y utilidad del contratista", f"=B15*{R['ind']}"), ("SUBTOTAL CONSTRUCCIÓN", "=B15+B16"),
         ("IVA (si el contratista lo cobra aparte)", f"=B17*{R['iva']}*{R['ivaon']}"), ("Diseño y planos firmados", f"=B17*{R['dis']}"),
         ("Permisos y factibilidades", f"=B17*{R['per']}"), ("Supervisión externa", f"=B17*{R['sup']}"), ("Estudio de suelos y topografía", f"={R['est']}"),
         ("Imprevistos", f"=(B17+B19+B20+B21+B22)*{R['imp']}"), ("TOTAL ESTIMADO DEL PROYECTO", "=B17+B18+B19+B20+B21+B22+B23")]
for i, (a, f) in enumerate(lines):
    r = 16 + i; z.cell(r, 1, a).font = F(); c = z.cell(r, 2, f); c.number_format = USD; c.font = F()
for r in (15, 17, 24):
    for col in (1, 2, 3): z.cell(r, col).font = BOLD; z.cell(r, col).fill = CF
z["B15"].number_format = USD; z["C15"].number_format = PCT
z["A26"] = "INDICADORES"; z["A26"].font = BOLD
ind = [("Costo por apartamento", f"=B24/{R['napt']}", USD), ("Costo por m² construido", f"=B24/{R['area']}", USD2),
       ("Costo por m² útil de apartamento", f"=B24/{R['util']}", USD2), ("Costo directo por m² construido", f"=B15/{R['area']}", USD2)]
for i, (a, f, fmt) in enumerate(ind):
    r = 27 + i; z.cell(r, 1, a).font = F(); c = z.cell(r, 2, f); c.number_format = fmt; c.font = F()
z["A32"] = "Escenarios: cambiá el factor de ajuste en Supuestos (0.90 económico · 1.00 base · 1.15 alto)."; z["A32"].font = F(italic=True, color="595959")
z.column_dimensions["A"].width = 46; z.column_dimensions["B"].width = 16; z.column_dimensions["C"].width = 14
# hoja de planilla de acero (E-14 / E-15)
import sq
_A, _B = sq.build()
a = wb.create_sheet("Planilla de acero")
a["A1"] = "PLANILLA DE ACERO (E-14 y E-15, Rev. L) — longitudes en m, pesos en kg"; a["A1"].font = Font(name="Arial", size=12, bold=True)
a["A2"] = "Fuente: modelo de los planos; kg/m según ASTM A615. Celda amarilla = % de desperdicio editable."; a["A2"].font = F(italic=True)
a["J2"] = "Desperdicio"; a["K2"] = 0.05; a["K2"].font = BLUE; a["K2"].fill = PatternFill("solid", fgColor="FFFF00"); a["K2"].number_format = "0%"
hd = ["Marca", "Elemento / posición", "Ø", "Forma", "Long. (m)", "Por elem.", "Elem.", "Cant.", "Long. total (m)", "kg/m", "Peso (kg)", "Notas"]
for j, h in enumerate(hd, 1):
    c = a.cell(4, j, h); c.font = HEAD; c.fill = PatternFill("solid", fgColor="1F3B5C"); c.border = BD
r_ = 5
for S_, t_ in ((_A, "CIMENTACIÓN Y COLUMNAS (E-14)"), (_B, "VIGAS, LOSAS Y PRETILES (E-15)")):
    a.cell(r_, 1, t_).font = BOLD; r_ += 1
    for row in S_.rows:
        vals = [row["mark"], row["elem"], row["bar"], row["shape"], row["L"], row["per"], row["n"]]
        for j, v in enumerate(vals, 1): a.cell(r_, j, v).border = BD
        a.cell(r_, 8, f"=F{r_}*G{r_}"); a.cell(r_, 9, f"=E{r_}*H{r_}"); a.cell(r_, 10, sq.KG[row["bar"]])
        a.cell(r_, 11, f"=I{r_}*J{r_}"); a.cell(r_, 12, row["note"])
        for j in range(8, 13): a.cell(r_, j).border = BD
        for j in (5, 9): a.cell(r_, j).number_format = "0.00"
        a.cell(r_, 11).number_format = "#,##0.0"
        r_ += 1
last = r_ - 1
r_ += 1
a.cell(r_, 1, "RESUMEN POR DIÁMETRO").font = BOLD; r_ += 1
for j, h in enumerate(["Ø", "Peso neto (kg)", "Con desperdicio (kg)", "Varillas de 6.00 m", "qq (100 lb)"], 1):
    c = a.cell(r_, j, h); c.font = HEAD; c.fill = PatternFill("solid", fgColor="1F3B5C")
r_ += 1; r0 = r_
for bar in ("#2", "#3", "#4", "#5", "#6", "#7"):
    a.cell(r_, 1, bar)
    a.cell(r_, 2, f'=SUMIF($C$5:$C${last},A{r_},$K$5:$K${last})').number_format = "#,##0"
    a.cell(r_, 3, f"=B{r_}*(1+$K$2)").number_format = "#,##0"
    a.cell(r_, 4, f'=ROUNDUP(C{r_}/(SUMIF($C$5:$C${last},A{r_},$J$5:$J${last})/MAX(1,COUNTIF($C$5:$C${last},A{r_})))/6,0)').number_format = "#,##0"
    a.cell(r_, 5, f"=C{r_}/45.36").number_format = "#,##0.0"
    r_ += 1
a.cell(r_, 1, "Total").font = BOLD
for j, col in ((2, "B"), (3, "C"), (5, "E")):
    c = a.cell(r_, j, f"=SUM({col}{r0}:{col}{r_ - 1})"); c.font = BOLD; c.number_format = "#,##0"
for col, w in zip("ABCDEFGHIJKL", (8, 58, 6, 7, 10, 9, 7, 8, 13, 7, 11, 18)): a.column_dimensions[col].width = w
wb.save(rutas.XLSX)
print("ok", len(rows), "partidas")
