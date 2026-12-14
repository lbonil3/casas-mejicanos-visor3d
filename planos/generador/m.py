"""Modelo único del edificio de 5 apartamentos (Mejicanos; Rev. L: apto. C en planta baja). Fuente de verdad para todos los planos.
Coordenadas en metros: x hacia el oriente (a lo largo del Pje. Quinta Amalia), y hacia el norte. Niveles en metros (NPT)."""
import math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union

# ------------------------------------------------------------------ terreno y huella
S_N = 0.18465                       # pendiente del lindero norte (igual al modelo 3D)
# Rev. M: el lote es la parcela catastral 0608U180097 (CNR, sector U18 de Mejicanos; 262.6 m²), tomada de la capa de
# planimetría del geovisor de OPAMSS y llevada a las coordenadas del modelo. Linderos referenciales: confirmar con
# levantamiento topográfico. El edificio conserva su huella: el muro norte queda en colindancia (junta de 5 cm), la fachada
# sur toca el lindero en sus dos extremos, la cara poniente se quiebra en y = 6.75 y la esquina suroriente se recorta con un ochave mayor.
N_GAP = 0.05                        # junta entre la cara norte del edificio y el lindero norte
def yn(x): return 12.81 - S_N * (x - 2.95)          # lindero norte
def yb(x): return yn(x) - N_GAP                     # cara norte del edificio (en colindancia)
XW_SW, XW_K = 0.90, 6.75            # cara poniente: quiebre en y = 6.75 (eje del muro de los baños); al sur se ciñe al lindero catastral
def xw_n(y): return 0.2208 * y + 0.10               # cara poniente al norte del quiebre (se conserva)
def xw(y):                                          # cara poniente del edificio
    return xw_n(y) if y >= XW_K else XW_SW + (xw_n(XW_K) - XW_SW) * (y - 1.0) / (XW_K - 1.0)

LOT = [(0.67, 1.01), (2.46, 12.9), (28.16, 8.15), (26.74, 3.99), (26.73, 3.96), (26.64, 3.72), (26.4, 3.24), (26.05, 2.76), (25.53, 2.24), (24.93, 1.8), (24.36, 1.48), (24.08, 1.36), (23.79, 1.24), (23.23, 1.06), (22.92, 0.99), (11.02, -0.6)]
LOT_SW, LOT_NW, LOT_NE, LOT_E1, LOT_E0, LOT_MID = LOT[0], LOT[1], LOT[2], LOT[3], LOT[-2], LOT[-1]   # vértices principales (de E1 a E0: curva de la esquina)
LOT_MAIN = [LOT_SW, LOT_NW, LOT_NE, LOT_E1, LOT_E0, LOT_MID]   # V1 a V6 (entre V4 y V5 va la curva de la esquina)
LOT_CURVE = LineString(LOT[3:-1])
LOT_AREA_CNR = 262.6                # área de la parcela en proyección UTM 16N (el campo del servidor, en Web Mercator, da 279.8)
CLAVE_CAT = "0608U180097"
LOTP = Polygon(LOT)
def xl(y): return LOT_SW[0] + (LOT_NW[0] - LOT_SW[0]) * (y - LOT_SW[1]) / (LOT_NW[1] - LOT_SW[1])     # lindero poniente
TAP_PTS = [LOT_SW, LOT_NW, LOT_NE]                   # linderos de colindancia (poniente y norte)
STREET_PTS = [LOT_SW, LOT_MID, LOT_E0] + list(reversed(LOT[3:-2])) + [LOT_NE]   # linderos a la calle (pasaje, curva de la esquina y avenida)
def tapia_poly():
    """Tapia de colindancia (0.15 m) solo donde el edificio no ocupa el lindero: tramo poniente al norte del quiebre y frente al patio."""
    g = LineString(TAP_PTS).buffer(0.15, cap_style=2, join_style=2).intersection(LOTP).difference(FLOOR.buffer(0.10))
    return g.buffer(-0.07).buffer(0.07)
def front_strip():
    """Franja entre la fachada sur y el cordón (acera y accesos). Dentro del lote es retiro frontal (0 a 1.60 m); el resto es acera pública."""
    return Polygon([(0.55, 0.0), (26.11, 0.0), (26.11 + 1.97 / 8.72, 1.0), (0.70, 1.0)]).union(LOTP.intersection(box(0, -1.0, 24.0, 1.0)))
def ys(x):
    """Lindero sur (quebrado en LOT_MID) y curva de la esquina: y del lindero para una x dada."""
    pts = [LOT_SW, LOT_MID, LOT_E0] + list(reversed(LOT[3:-2]))
    for (xa, ya), (xb, yb_) in zip(pts[:-1], pts[1:]):
        if xa <= x <= xb: return ya + (yb_ - ya) * (x - xa) / max(xb - xa, 1e-9)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]
# Rev. E: fachada oriente paralela al lindero de la Av. Santiago, con retiro de 1.00 m (medido perpendicular al lindero)
RET_E = 1.00
_LE = math.hypot(28.08 - 26.11, 8.72)                 # Rev. M: línea de la fachada oriente (se conserva; el lindero catastral queda de 1.00 a 1.45 m)
E_DIR = ((28.08 - 26.11) / _LE, 8.72 / _LE)           # dirección del lindero (hacia el norte)
E_N = (-E_DIR[1], E_DIR[0])                           # normal hacia adentro del lote (poniente)
E_SLOPE = E_DIR[0] / E_DIR[1]                         # dx/dy del lindero
_E0 = (26.11 + E_N[0] * RET_E, 0.0 + E_N[1] * RET_E)
def xe(y): return _E0[0] + E_SLOPE * (y - _E0[1])    # cara exterior de la fachada oriente
def xle(y): return LOT_E1[0] + (LOT_NE[0] - LOT_E1[0]) * (y - LOT_E1[1]) / (LOT_NE[1] - LOT_E1[1])   # lindero oriente (tramo recto, y ≥ 3.93)
def xac(y): return 26.11 + E_SLOPE * y                # borde de la acera de la Av. Santiago en el modelo de terreno (línea anterior del lote)
def xe_in(y, t=None): return xe(y) - (0.15 if t is None else t) / E_DIR[1]   # cara interior del muro oriente
def _ne_corner():
    y = 8.3
    for _ in range(60): y = yb(xe(y))
    return (xe(y), y)
NE = _ne_corner()
OCH_A = (21.90, 1.0)                                  # Rev. M: ochave del eje 7 a la fachada oriente (libra la curva del lindero en la esquina)
OCH_B = (xe(3.20), 3.20)
ENV = [(XW_SW, 1.0), OCH_A, OCH_B, NE, (2.92, yb(2.92)), (xw_n(XW_K), XW_K)]
PATIO_X0, PATIO_X1, PATIO_Y0 = 8.10, 17.90, 6.75
FLOOR = Polygon(ENV).difference(box(PATIO_X0, PATIO_Y0, PATIO_X1, 20.0))
T_EXT, T_INT = 0.15, 0.12
INT = FLOOR.buffer(-T_EXT, join_style=2)
EXTRING = FLOOR.difference(INT)
PATIO = Polygon([(PATIO_X0, PATIO_Y0), (PATIO_X1, PATIO_Y0), (PATIO_X1, yn(PATIO_X1)), (PATIO_X0, yn(PATIO_X0))])

LEVELS = {"PB": 0.00, "N1": 3.00, "N2": 6.00}
H_LOSA = 0.25           # losa de entrepiso (incluye piso)
H_LIBRE = 2.75          # de NPT a cara inferior de losa / cielo falso
Z_CIELO_N2 = 8.45          # Rev. F: cielo falso N2 bajo vigas V-2 (altura libre 2.45)
Z_CIELO_N1 = 5.45          # Rev. F: cielo falso N1 bajo vigas V-2 (altura libre 2.45)
Z_CIELO_PB = 2.30          # Rev. J: cielo falso vestíbulo PB bajo la tubería principal (+2.38)
# Rev. J (coordinación G-05): cielos falsos por ambiente, en m sobre el NPT del nivel. Cocinas y pasillo común bajo vigas (+2.45):
# la tubería va por el plenum a +2.70 y cruza los ejes 4 y 5 por camisas. Vestíbulo, pasillos de apartamento y baños a +2.30:
# la tubería pasa bajo las vigas a +2.38 (sin perforarlas). Salas, comedores y dormitorios sin cielo (losa vista).
CEIL_REL = {"PB-04": 2.30, "H": 2.45, "A-03": 2.45, "B-01": 2.45, "A-04": 2.30, "B-04": 2.30,
            "A-05": 2.30, "A-06": 2.30, "B-06": 2.30, "B-07": 2.30, "C-03": 2.30, "C-04": 2.30}          # Rev. L: hall y baño del apto. C
Z_PIPE_LOW, Z_PIPE_PLENUM = 2.38, 2.70
def ceiling(level, code):
    r = CEIL_REL.get(code)
    return None if r is None else LEVELS[level] + r
Z_PRETIL = 10.30          # remate del pretil (≥ 0.28 m sobre la lámina en el extremo norte)
Z_AZ = 9.00                # Rev. D: losa de azotea (cara superior)
def zr(y): return 9.05     # piso terminado de la azotea transitable (pendiente 1.5 % hacia tragantes)
PERGOLAS = [(4.10, 2.20, 7.80, 5.30), (18.25, 2.20, 21.55, 5.30)]   # pérgolas de azotea (x0, y0, x1, y1)
Z_PERG = 11.45             # remate de pérgolas (2.40 m libres sobre la azotea)
R_ESC = 3.0 / 17        # contrahuella
H_ESC = 0.28            # huella

# ------------------------------------------------------------------ bordes exteriores (cara exterior)
SQ2 = math.sqrt(2.0)
EDGES = {
    "S":   dict(p=(XW_SW, 1.0), d=(1.0, 0.0), n=(0.0, 1.0)),          # fachada sur (Pje. Quinta Amalia); u = x
    "OCH": dict(p=OCH_A, d=None, n=None),                               # ochave; u = s (0..OCH_LEN)
    "E":   dict(p=(xe(0.0), 0.0), d=E_DIR, n=E_N),                       # fachada oriente (inclinada); u = y
    "PS":  dict(p=(0.0, 6.75), d=(1.0, 0.0), n=(0.0, -1.0)),          # patio, cara sur; u = x
    "PW":  dict(p=(8.10, 0.0), d=(0.0, 1.0), n=(-1.0, 0.0)),          # patio, cara poniente; u = y
    "PE":  dict(p=(17.90, 0.0), d=(0.0, 1.0), n=(1.0, 0.0)),          # patio, cara oriente; u = y
}
OCH_LEN = math.dist(OCH_A, OCH_B)
_od = ((OCH_B[0] - OCH_A[0]) / OCH_LEN, (OCH_B[1] - OCH_A[1]) / OCH_LEN)
EDGES["OCH"]["d"] = _od; EDGES["OCH"]["n"] = (-_od[1], _od[0])
def edge_point(edge, u):
    e = EDGES[edge]
    if edge == "OCH": return (e["p"][0] + e["d"][0] * u, e["p"][1] + e["d"][1] * u)
    if edge in ("S", "PS"): return (u, e["p"][1])
    if edge == "E": return (xe(u), u)
    return (e["p"][0], u)
def edge_cut(edge, a, b, extra=0.04):
    """Polígono que corta el muro exterior entre a y b (coordenada propia del borde)."""
    e = EDGES[edge]; n = e["n"]
    p0, p1 = edge_point(edge, a), edge_point(edge, b)
    o, i = -extra, T_EXT + extra
    return Polygon([(p0[0] + n[0] * o, p0[1] + n[1] * o), (p1[0] + n[0] * o, p1[1] + n[1] * o),
                    (p1[0] + n[0] * i, p1[1] + n[1] * i), (p0[0] + n[0] * i, p0[1] + n[1] * i)])

# ------------------------------------------------------------------ ejes y columnas (C-1 0.30 x 0.30)
GX = {"2": 3.95, "3": 7.95, "4": 11.55, "5": 14.45, "6": 18.05, "7": 21.70, "8": 24.85}
GY = {"A": 1.15, "B": 6.60}
COL_X, COL_Y = 0.40, 0.55   # Rev. G: columnas rectangulares 0.40 (E–O) × 0.55 (N–S), 12 #7, estribos #4 (análisis sísmico preliminar); CE de escalera 0.30
COL = COL_Y                  # dimensión mayor (para cuadros y verificaciones que usan un solo valor)
COL_BARS = "12 #7"
COL_TXT = "0.40 × 0.55"
V1 = (0.30, 0.50)   # Rev. F: viga V-1 (claros ≤ 4.5 m)
V2 = (0.30, 0.55)   # Rev. F: viga V-2 (claros 4.6–5.45 m)
VA = (0.30, 0.40)   # viga de amarre
BEAM_LONG = {("A1", "B1"), ("A2", "B2"), ("A3", "B3"), ("A4", "B4"), ("A5", "B5"), ("A6", "B6"), ("A7", "B7"), ("B3", "C3"), ("B7", "B8"), ("C7", "C8")}   # V-2
BEAM_SHORT = {("B8", "C8"), ("A7'", "A8"), ("A7", "A7'"), ("B1", "B2")}   # luz libre < 4 d: vigas cortas VK (estribos @ 0.075)
def beam_sec(a, b): return V2 if (a, b) in BEAM_LONG or (b, a) in BEAM_LONG else V1
def _col(name, x, y): return dict(id=name, x=round(x, 3), y=round(y, 3))
COLUMNS = [
    _col("A1", xw(1.15) + 0.21, 1.15), _col("A2", 3.95, 1.15), _col("A3", 7.95, 1.15), _col("A4", 11.55, 1.15), _col("A5", 14.45, 1.15),
    _col("A6", 18.05, 1.15), _col("A7", 21.70, 1.15), _col("A7'", 23.69, 2.40), _col("A8", xe(3.50) - 0.22, 3.50),          # Rev. M: A7' al centro del ochave
    _col("B1", 1.75, 6.60), _col("B2", 3.95, 6.60), _col("B3", 7.95, 6.60), _col("B4", 11.55, 6.60), _col("B5", 14.45, 6.60),
    _col("B6", 18.05, 6.60), _col("B7", 21.70, 6.60), _col("B8", xe(6.60) - 0.22, 6.60),
    _col("W1", 2.27, 8.95),
    _col("C1", 3.06, 12.56), _col("C2", 5.50, 12.11), _col("C3", 7.95, 11.65), _col("C6", 18.05, 9.79), _col("C7", 21.70, 9.12), _col("C8", xe(NE[1] - 0.20) - 0.22, NE[1] - 0.20),
]
_CP = {}
def col_poly(c, s=None):
    """Columna COL_X × COL_Y; si sobresale de la fachada se corre hacia adentro hasta quedar a ras (máx. 0.15 m)."""
    if c["id"].startswith("E"):
        s = 0.30; return box(c["x"] - s / 2, c["y"] - s / 2, c["x"] + s / 2, c["y"] + s / 2)
    sx, sy = (s, s) if s else (COL_X, COL_Y); key = (c["id"], sx, sy)
    if key in _CP: return _CP[key]
    b = box(c["x"] - sx / 2, c["y"] - sy / 2, c["x"] + sx / 2, c["y"] + sy / 2)
    if not b.within(FLOOR.buffer(1e-6)):
        from shapely import affinity
        best = None
        for i in range(-15, 16):
            for j in range(-15, 16):
                bb = affinity.translate(b, i * 0.01, j * 0.01)
                if bb.within(FLOOR.buffer(1e-6)) and (best is None or i * i + j * j < best[0]): best = (i * i + j * j, bb)
        if best: b = best[1]
    _CP[key] = b; return b

# ------------------------------------------------------------------ escalera abierta en el jardín (Art. VI.17/VI.18 OPAMSS)
ST = dict(x0=11.675, x1=14.325, xm0=12.925, xm1=13.075, y0=6.75, y1=6.75 + 8 * H_ESC, y2=6.75 + 8 * H_ESC + 1.25)
ST_COLS = [_col("E1", 11.525, ST["y2"] - 0.15), _col("E2", 14.475, ST["y2"] - 0.15)]
CANOPY = None          # Rev. D: la escalera sigue hasta la azotea; sin cubierta
def stair_poly(): return box(ST["x0"], ST["y0"], ST["x1"], ST["y2"])
# Rev. K: celosías de lamas verticales a los costados de la escalera (privacidad de V-10 y V-12); ≥ 50 % de área libre
CEL = dict(y0=ST["y0"] + 0.20, y1=ST["y2"], z0=2.40, z1=10.00, paso=0.12, lama=(0.15, 0.04), xs=(ST["x0"] - 0.10, ST["x1"] + 0.10))

# ------------------------------------------------------------------ vanos (puertas, ventanas, cortinas, rejillas)
# kind: V ventana | P puerta | VANO abierto | CORT cortina metálica enrollable | RJ rejilla
OPEN = []
def op(tag, kind, levels, host, a, b, sill=0.0, head=2.10, hinge=None, side=None, note=""):
    OPEN.append(dict(tag=tag, kind=kind, levels=levels, host=host, a=a, b=b, sill=sill, head=head, hinge=hinge, side=side, note=note))
PB, TIPO = ("PB",), ("N1", "N2")
# --- planta baja, fachada sur
op("R-1", "CORT", PB, ("S",), 1.45, 3.65, 0.0, 2.40, note="E-1 (compacto)")          # Rev. L: el área de motos pasa a ser el quinto cajón
op("R-2", "CORT", PB, ("S",), 4.25, 7.65, 0.0, 2.40, note="E-2 y 2 motos")
op("R-2", "CORT", PB, ("S",), 8.25, 11.25, 0.0, 2.40, note="E-3")
op("P-1", "P", PB, ("S",), 12.40, 13.60, 0.0, 2.30, hinge="a", side="-", note="acceso al edificio, abre hacia afuera")
OPEN[-1]["dbl"] = True                      # puerta doble 2 × 0.60 (el barrido no invade la acera pública)
op("R-2", "CORT", PB, ("S",), 14.75, 17.75, 0.0, 2.40, note="E-4")
op("R-2", "CORT", PB, ("S",), 18.35, 21.40, 0.0, 2.40, note="E-5")
op("P-9", "P", PB, ("OCH",), 2.75, 3.65, 0.0, 2.10, hinge="b", side="+", note="acceso apto. C por el ochave (3 gradas dentro del lote)")          # Rev. M
# --- planta baja, oriente y patio
# Rev. L: apto. C en la esquina oriente (ventanas con antepecho 0.90 y reja; el baño repite la V-9 de los niveles altos)
op("V-13", "V", PB, ("OCH",), 0.40, 1.60, 0.90, 2.20, note="reja de protección")
op("V-14", "V", PB, ("E",), 3.95, 5.60, 0.90, 2.20, note="reja de protección")
op("V-9", "V", PB, ("E",), 6.95, 7.70, 1.60, 2.20)
op("RJ-1", "RJ", PB, ("PW",), 8.15, 8.95, 1.90, 2.40)
op("VANO", "VANO", PB, ("PS",), 11.85, 14.15, 0.0, 2.75, note="vestíbulo al jardín")
op("P-7", "P", PB, ("PW",), 7.10, 7.90, 0.0, 2.10, hinge="a", side="+", note="cuarto de bombas (desde el jardín)")
op("V-15", "V", PB, ("PE",), 6.95, 8.25, 0.90, 2.20, note="dormitorio apto. C (película esmerilada hasta 1.50 y reja)")
op("P-10", "P", PB, ("PE",), 8.45, 9.35, 0.0, 2.10, hinge="b", side="+", note="dormitorio apto. C al jardín (vidriada, sin gradas)")
# --- niveles 1 y 2
op("V-1", "V", TIPO, ("S",), 1.50, 3.40, 1.00, 2.20)
op("V-2", "V", TIPO, ("S",), 4.40, 7.60, 0.60, 2.20)
op("V-3", "V", TIPO, ("S",), 9.30, 11.10, 1.00, 2.20)
op("V-4", "V", TIPO, ("S",), 12.30, 13.70, 0.90, 2.20)
op("V-3", "V", TIPO, ("S",), 14.90, 16.70, 1.00, 2.20)
op("V-5", "V", TIPO, ("S",), 18.40, 21.30, 0.60, 2.20)
op("V-6", "V", TIPO, ("OCH",), 0.40, 1.70, 1.00, 2.20)
op("V-7", "V", TIPO, ("OCH",), 2.80, 4.00, 1.00, 2.20)
op("V-8", "V", TIPO, ("E",), 3.95, 5.20, 1.00, 2.20)
op("V-9", "V", TIPO, ("E",), 6.95, 7.70, 1.60, 2.20)
op("V-10", "V", TIPO, ("PW",), 7.60, 9.80, 0.60, 2.20)
op("V-11", "V", TIPO, ("PS",), 9.20, 11.20, 1.10, 2.20, note="vidrio esmerilado")
op("VANO", "VANO", ("N1",), ("PS",), 11.85, 14.15, 0.0, 2.75, note="pasillo a la escalera")
op("VANO", "VANO", ("N2",), ("PS",), 11.85, 14.15, 0.0, 4.30, note="pasillo a la escalera y salida a la azotea por el pretil")
op("V-11", "V", TIPO, ("PS",), 14.80, 16.80, 1.10, 2.20, note="vidrio esmerilado")
op("V-12", "V", TIPO, ("PE",), 7.35, 9.05, 1.00, 2.20)

# ------------------------------------------------------------------ muros interiores (eje, espesor 0.12) y sus puertas
def wx(y): return xw(y) + T_EXT
def nface(x): return yb(x) - T_EXT
IW = {"PB": [], "T": []}
def iw(lv, x0, y0, x1, y1, t=T_INT): IW[lv].append((x0, y0, x1, y1, t))
# PB
iw("PB", 11.55, 1.15, 11.55, 6.60); iw("PB", 14.45, 1.15, 14.45, 6.60)
iw("PB", wx(6.75), 6.75, PATIO_X0 - T_EXT, 6.75)
for x in (5.25, 6.55): iw("PB", x, 6.75, x, nface(x))
# Rev. L: bodegas pequeñas con pasillo (x 3.95–5.25), cuarto de basura (sur de x 5.25–6.55) y cuarto de bombas (x 6.55–8.10)
BOD_Y = (8.18, 9.74, 11.28)          # ejes de las divisiones de bodegas
iw("PB", 3.95, 6.75, 3.95, BOD_Y[2])          # muro poniente del pasillo (la bodega 4 ocupa todo el fondo)
for y in BOD_Y[:2]: iw("PB", wx(y), y, 3.95, y)
iw("PB", wx(BOD_Y[2]), BOD_Y[2], 5.25, BOD_Y[2])
Y_BAS = 9.80                          # división entre el cuarto de basura y la bodega 5
iw("PB", 5.25, Y_BAS, 6.55, Y_BAS)
# Rev. L: apto. C. Muros de 15 cm entre el apartamento y el estacionamiento
iw("PB", PATIO_X1 + T_EXT, 6.75, 21.70, 6.75, T_EXT); iw("PB", 21.70, 6.75, 28.0, 6.75)
iw("PB", 21.70, 1.15, 21.70, 6.60, T_EXT)
X_HALL, X_BANO_C = 21.70, 23.05
iw("PB", X_HALL, 6.75, X_HALL, nface(X_HALL)); iw("PB", X_BANO_C, 6.75, X_BANO_C, nface(X_BANO_C))
# tipo (N1 y N2)
iw("T", 11.55, 1.15, 11.55, 6.60); iw("T", 14.45, 1.15, 14.45, 6.60)
iw("T", 3.95, 1.15, 3.95, 5.40); iw("T", wx(5.40), 5.40, 3.95, 5.40)
iw("T", wx(6.75), 6.75, PATIO_X0 - T_EXT, 6.75)
X_BA = 4.55                           # Rev. L: tabique entre los baños y el dormitorio principal A corrido 0.60 m al oriente
iw("T", X_BA, 6.75, X_BA, nface(X_BA))
iw("T", wx(8.95), 8.95, X_BA, 8.95)          # Rev. K: sin muro y = 11.10 (el baño principal A absorbe el clóset)
iw("T", 21.70, 1.15, 21.70, 5.40); iw("T", 21.70, 5.40, 28.0, 5.40)
iw("T", PATIO_X1 + T_EXT, 6.75, 28.0, 6.75)
iw("T", 23.90, 6.75, 23.90, nface(23.90))          # Rev. K: muro entre baños B corrido 0.60 al oriente
iw("T", 22.00, 6.75, 22.00, nface(22.00))          # Rev. K: dormitorio principal B + 0.60 m

# puertas interiores: host ("X", x) o ("Y", y); a..b sobre el eje; hinge a|b; side +|- (hacia dónde abre)
op("P-8", "P", PB, ("X", 11.55), 1.60, 2.50, 0.0, 2.10, hinge="a", side="+", note="vestíbulo-parqueo")
op("P-8", "P", PB, ("X", 14.45), 1.60, 2.50, 0.0, 2.10, hinge="a", side="-", note="vestíbulo-parqueo")
# Rev. L: puertas de PB
op("P-5", "P", PB, ("Y", 6.75), 4.20, 5.00, 0.0, 2.10, hinge="b", side="+", note="pasillo de bodegas")          # abate contra el muro oriente del pasillo (libra la puerta de la bodega 1)
op("P-11", "P", PB, ("Y", 6.75), 5.45, 6.35, 0.0, 2.10, hinge="a", side="+", note="cuarto de basura (con rejilla)")
for a, nb, hg in ((7.15, 1, "b"), (8.65, 2, "a"), (9.85, 3, "a")): op("P-5", "P", PB, ("X", 3.95), a, a + 0.70, 0.0, 2.10, hinge=hg, side="+", note=f"bodega {nb}")   # abren al pasillo
op("P-5", "P", PB, ("Y", BOD_Y[2]), 4.05, 4.75, 0.0, 2.10, hinge="a", side="-", note="bodega 4")
op("P-5", "P", PB, ("X", 5.25), 9.95, 10.65, 0.0, 2.10, hinge="b", side="-", note="bodega 5")
op("P-3", "P", PB, ("Y", 6.75), 22.00, 22.80, 0.0, 2.10, hinge="a", side="-", note="hall apto. C")
op("P-3", "P", PB, ("X", X_HALL), 7.85, 8.65, 0.0, 2.10, hinge="b", side="-", note="dormitorio apto. C")
op("P-4", "P", PB, ("X", X_BANO_C), 7.15, 7.85, 0.0, 2.10, hinge="a", side="+", note="baño apto. C")
op("P-2", "P", TIPO, ("X", 11.55), 1.60, 2.50, 0.0, 2.10, hinge="a", side="-", note="acceso apto. A")
op("P-2", "P", TIPO, ("X", 14.45), 1.60, 2.50, 0.0, 2.10, hinge="a", side="+", note="acceso apto. B")
op("P-3", "P", TIPO, ("Y", 5.40), 2.40, 3.20, 0.0, 2.10, hinge="b", side="-", note="dormitorio 2 A")
op("P-4", "P", TIPO, ("Y", 6.75), 2.90, 3.60, 0.0, 2.10, hinge="a", side="+", note="baño 2 A")
op("P-3", "P", TIPO, ("Y", 6.75), 6.80, 7.60, 0.0, 2.10, hinge="b", side="+", note="dormitorio principal A")
op("P-4", "P", TIPO, ("X", X_BA), 9.60, 10.30, 0.0, 2.10, hinge="a", side="+", note="baño principal A")
op("P-3", "P", TIPO, ("Y", 5.40), 22.20, 23.00, 0.0, 2.10, hinge="a", side="-", note="dormitorio 2 B")
op("P-3", "P", TIPO, ("Y", 6.75), 20.30, 21.10, 0.0, 2.10, hinge="b", side="+", note="dormitorio 2 B (con baño privado)")
op("P-4", "P", TIPO, ("Y", 6.75), 24.02, 24.72, 0.0, 2.10, hinge="a", side="+", note="baño 2 B")
op("P-4", "P", TIPO, ("X", 22.00), 7.30, 8.00, 0.0, 2.10, hinge="a", side="+", note="baño privado B")

def lvkey(level): return "PB" if level == "PB" else "T"
def openings(level): return [o for o in OPEN if level in o["levels"]]
def open_cut(o):
    h = o["host"]
    if h[0] in EDGES: return edge_cut(h[0], o["a"], o["b"])
    if h[0] == "X": return box(h[1] - 0.10, o["a"], h[1] + 0.10, o["b"])
    return box(o["a"], h[1] - 0.10, o["b"], h[1] + 0.10)

def ext_walls(level, cut_full=True):
    """Muro exterior en planta (corte a 1.20 m): se cortan todos los vanos (ventanas, puertas, cortinas)."""
    cuts = [open_cut(o) for o in openings(level) if o["kind"] in ("V", "P", "VANO", "CORT") or (o["kind"] == "RJ" and False)]
    g = EXTRING
    if cuts: g = g.difference(unary_union(cuts))
    return g
def int_walls(level, with_doors=True):
    segs = IW[lvkey(level)]
    g = unary_union([LineString([(a, b), (c, d)]).buffer(t / 2, cap_style=2) for a, b, c, d, t in segs])
    g = g.intersection(INT.buffer(0.001))
    if with_doors:
        cuts = [open_cut(o) for o in openings(level) if o["host"][0] in ("X", "Y")]
        if cuts: g = g.difference(unary_union(cuts))
    return g
def columns(level=None): return list(COLUMNS)
def cols_union(): return unary_union([col_poly(c) for c in COLUMNS])

# ------------------------------------------------------------------ ambientes (cara interior de muros)
ROOMS = {"PB": [], "T": []}
def rm(lv, code, name, region, fin, apt=None):
    ROOMS[lv].append(dict(code=code, name=name, region=region, fin=fin, apt=apt))
B_ = box
rm("PB", "PB-01", "Estacionamiento E-1 (compacto)", B_(0, 1.0, 3.95, 6.75), "PB-PQ")          # Rev. L: 5 cajones; motos junto al E-2
rm("PB", "PB-02", "Estacionamiento E-2", B_(3.95, 1.0, 7.95, 6.75), "PB-PQ")
rm("PB", "PB-03", "Estacionamiento E-3", B_(7.95, 1.0, 11.55, 6.75), "PB-PQ")
rm("PB", "PB-04", "Vestíbulo", B_(11.55, 1.0, 14.45, 6.75), "VES")
rm("PB", "PB-05", "Estacionamiento E-4", B_(14.45, 1.0, 18.05, 6.75), "PB-PQ")
rm("PB", "PB-06", "Estacionamiento E-5", B_(18.05, 1.0, 21.70, 6.75), "PB-PQ")
rm("PB", "PB-07", "Bodega 1", B_(0, 6.75, 3.95, BOD_Y[0]), "SERV")
rm("PB", "PB-08", "Bodega 2", B_(0, BOD_Y[0], 3.95, BOD_Y[1]), "SERV")
rm("PB", "PB-09", "Bodega 3", B_(0, BOD_Y[1], 3.95, BOD_Y[2]), "SERV")
rm("PB", "PB-10", "Bodega 4", B_(0, BOD_Y[2], 5.25, 13.5), "SERV")
rm("PB", "PB-11", "Bodega 5", B_(5.25, Y_BAS, 6.55, 13.5), "SERV")
rm("PB", "PB-12", "Pasillo de bodegas", B_(3.95, 6.75, 5.25, BOD_Y[2]), "SERV")
rm("PB", "PB-13", "Cuarto de basura", B_(5.25, 6.75, 6.55, Y_BAS), "SERV")
rm("PB", "PB-14", "Cuarto de bombas", B_(6.55, 6.75, 8.10, 13.5), "SERV")
rm("PB", "C-01", "Sala-comedor-cocina", B_(21.70, 1.0, 30.0, 6.75), "SOC", "C")
rm("PB", "C-02", "Dormitorio", B_(17.90, 6.75, X_HALL, 13.5), "DOR", "C")
rm("PB", "C-03", "Hall", B_(X_HALL, 6.75, X_BANO_C, 13.5), "SOC", "C")
rm("PB", "C-04", "Baño y lavandería", B_(X_BANO_C, 6.75, 30.0, 13.5), "BAN", "C")
rm("T", "H", "Pasillo común", B_(11.55, 1.0, 14.45, 6.75), "VES")
rm("T", "A-01", "Dormitorio 2", B_(0, 1.0, 3.95, 5.40), "DOR", "A")
rm("T", "A-02", "Sala-comedor", B_(3.95, 1.0, 9.10, 5.40), "SOC", "A")
rm("T", "A-03", "Cocina y recibidor", B_(9.10, 1.0, 11.55, 6.75), "COC", "A")
rm("T", "A-04", "Pasillo", B_(0, 5.40, 9.10, 6.75), "SOC", "A")
rm("T", "A-05", "Baño 2", B_(0, 6.75, X_BA, 8.95), "BAN", "A")
rm("T", "A-06", "Baño principal", B_(0, 8.95, X_BA, 13.5), "BAN", "A")
rm("T", "A-08", "Dormitorio principal", B_(X_BA, 6.75, 8.10, 13.5), "DOR", "A")
rm("T", "B-01", "Cocina y recibidor", B_(14.45, 1.0, 16.90, 6.75), "COC", "B")
rm("T", "B-02", "Sala-comedor", B_(16.90, 1.0, 21.70, 5.40), "SOC", "B")
rm("T", "B-03", "Dormitorio principal", B_(21.70, 1.0, 30.0, 5.40), "DOR", "B")
rm("T", "B-04", "Pasillo", B_(16.90, 5.40, 30.0, 6.75), "SOC", "B")
rm("T", "B-05", "Dormitorio 2", B_(17.90, 6.75, 22.00, 13.5), "DOR", "B")
rm("T", "B-06", "Baño privado", B_(22.00, 6.75, 23.90, 13.5), "BAN", "B")
rm("T", "B-07", "Baño común", B_(23.90, 6.75, 30.0, 13.5), "BAN", "B")

def free_space(level):
    walls = unary_union([ext_walls(level), int_walls(level, with_doors=False), cols_union()])
    return INT.difference(walls)
def room_polys(level):
    fs = free_space(level); out = []
    for r in ROOMS[lvkey(level)]:
        g = fs.intersection(r["region"])
        g = g.buffer(0)
        out.append(dict(r, poly=g, area=g.area))
    return out

# ------------------------------------------------------------------ vigas y zapatas
def beam_lines():
    """Ejes de vigas V-1 entre columnas (iguales en N+3.00, N+6.00 y coronación)."""
    C = {c["id"]: (c["x"], c["y"]) for c in COLUMNS}
    pairs = [("A1", "A2"), ("A2", "A3"), ("A3", "A4"), ("A4", "A5"), ("A5", "A6"), ("A6", "A7"), ("A7", "A7'"), ("A7'", "A8"),
             ("B1", "B2"), ("B2", "B3"), ("B3", "B4"), ("B4", "B5"), ("B5", "B6"), ("B6", "B7"), ("B7", "B8"),
             ("A1", "B1"), ("B1", "W1"), ("W1", "C1"), ("C1", "C2"), ("C2", "C3"), ("C3", "B3"),
             ("A2", "B2"), ("A3", "B3"), ("A4", "B4"), ("A5", "B5"), ("A6", "B6"), ("A7", "B7"), ("A8", "B8"),
             ("B6", "C6"), ("C6", "C7"), ("C7", "C8"), ("C8", "B8"), ("B7", "C7")]
    return [(a, b, C[a], C[b]) for a, b in pairs]

# Lado de zapata por columna (QA/QC Rev. C): cargas de servicio con 2 losas, techo, muros exteriores y pretiles; q ≤ qa = 15 t/m²
# Rev. E: B8, A8 y C8 crecen por la ampliación oriente (vanos B7–B8 de 4.65 m)
# Rev. D: azotea transitable (DL 485 + LL 350 kg/m²) y columnas 0.40 × 0.40
# Rev. F: tamaños del análisis preliminar (memoria de cálculo): q ≤ 15 t/m² en servicio y ≤ 20 t/m² con sismo, con zapata y relleno
FOOT_SIZE = {"B3": 2.30, "B7": 2.20, "B6": 2.10, "A2": 2.10, "A3": 2.10, "A4": 2.00, "A5": 2.00, "A6": 2.00, "B4": 2.00, "B5": 2.00, "A7": 2.00,
             "B1": 2.10, "B2": 2.20, "B8": 1.80, "C8": 1.80, "A8": 1.80, "A7'": 1.80,
             "C7": 2.00, "C1": 1.90, "A1": 1.90, "W1": 1.80, "C2": 1.80, "C3": 1.80, "C6": 1.80}
FOOT_TYPE = {1.00: ("ZE", 0.25), 1.80: ("Z-1", 0.40), 1.90: ("Z-1", 0.40), 2.00: ("Z-2", 0.45), 2.10: ("Z-4", 0.45), 2.20: ("Z-5", 0.50), 2.30: ("Z-6", 0.50)}
def footings():
    lot_in = LOTP.buffer(-0.02, join_style=2)          # Rev. M: el edificio queda a 3–5 cm del lindero en el norte y en la esquina surponiente
    res = []
    allc = COLUMNS + ST_COLS
    for c in allc:
        x, y = c["x"], c["y"]
        s = FOOT_SIZE.get(c["id"], 1.20)
        if c["id"].startswith("E"): s = 1.00
        sq = box(x - s / 2, y - s / 2, x + s / 2, y + s / 2)
        if sq.within(lot_in): res.append(dict(cols=[c], poly=sq, ecc=False, size=s)); continue
        from shapely.ops import nearest_points
        p = nearest_points(LOTP.exterior, Point(x, y))[0]
        dx, dy = x - p.x, y - p.y; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
        k = 0.0
        while k < 1.5:
            sq2 = box(x - s / 2 + dx * k, y - s / 2 + dy * k, x + s / 2 + dx * k, y + s / 2 + dy * k)
            if sq2.within(lot_in): break
            k += 0.01
        res.append(dict(cols=[c], poly=unary_union([sq, sq2]).convex_hull.intersection(lot_in), ecc=True, size=s))
    out = []
    for r in res:
        for o in out:
            if o["poly"].buffer(0.05).intersects(r["poly"]):
                o["poly"] = unary_union([o["poly"], r["poly"]]).convex_hull.intersection(lot_in); o["cols"] += r["cols"]; o["ecc"] = True; break
        else: out.append(dict(r))
    # nombres
    nz = {"ZC": 0}
    for f in out:
        if len(f["cols"]) > 1: f["type"], f["h"] = "ZC", 0.50
        elif f["ecc"]: f["type"], f["h"] = "Z-3", 0.40
        else: f["type"], f["h"] = FOOT_TYPE[round(f["size"], 2)]
        if f["type"] == "ZC": nz["ZC"] += 1
        f["name"] = f["type"] if f["type"] != "ZC" else f"ZC-{nz['ZC']}"
    return out

# ------------------------------------------------------------------ comprobaciones automáticas
def checks():
    errs, notes = [], []
    # 1. columnas dentro de la huella (las de la escalera dentro del patio)
    for c in COLUMNS:
        if not col_poly(c).within(FLOOR.buffer(1e-6)): errs.append(f"columna {c['id']} sale de la huella")
    for c in ST_COLS:
        if not col_poly(c).within(PATIO.buffer(1e-6)): errs.append(f"columna {c['id']} sale del patio")
    # 2. columnas vs vanos (ninguna columna dentro de un vano)
    for o in OPEN:
        cut = open_cut(o)
        for c in COLUMNS:
            if col_poly(c).buffer(-0.005).intersects(cut): errs.append(f"columna {c['id']} choca con vano {o['tag']} ({o['host']}, {o['a']}-{o['b']})")
    # 3. vanos exteriores dentro de su borde y sin traslapes entre sí
    for lv in LEVELS:
        ops = [o for o in openings(lv) if o["host"][0] in EDGES]
        for i, o in enumerate(ops):
            for o2 in ops[i + 1:]:
                if o["host"] == o2["host"] and o["a"] < o2["b"] and o2["a"] < o["b"]: errs.append(f"vanos traslapados {o['tag']}/{o2['tag']} en {lv}")
            # el vano debe caer sobre muro exterior real
            cut = open_cut(o)
            if cut.intersection(EXTRING).area < 0.5 * (o["b"] - o["a"]) * T_EXT: errs.append(f"vano {o['tag']} no cae sobre muro exterior ({o['host']} {o['a']}-{o['b']})")
    # 4. puertas interiores sobre un muro existente
    for lv in LEVELS:
        walls = int_walls(lv, with_doors=False)
        for o in openings(lv):
            if o["host"][0] in ("X", "Y"):
                cut = open_cut(o)
                if cut.intersection(walls).area < 0.9 * (o["b"] - o["a"]) * T_INT: errs.append(f"puerta {o['tag']} ({o['note']}) no está sobre un muro en {lv}")
    # 5. ambientes: cubren el espacio libre sin traslapes
    for lv in LEVELS:
        rp = room_polys(lv)
        fs = free_space(lv)
        tot = sum(r["area"] for r in rp)
        uni = unary_union([r["poly"] for r in rp]).area
        if abs(tot - uni) > 0.01: errs.append(f"ambientes traslapados en {lv}: {tot:.3f} vs {uni:.3f}")
        if abs(uni - fs.area) > 0.05: errs.append(f"espacio libre sin ambiente en {lv}: {fs.area - uni:.3f} m2")
    # 6. zapatas dentro del lote
    for f in footings():
        if f["poly"].difference(LOTP).area > 1e-6: errs.append(f"zapata {f['name']} sale del lote")
        for c in f["cols"]:
            if not f["poly"].contains(col_poly(c)): errs.append(f"zapata {f['name']} no contiene la columna {c['id']}")
    if FLOOR.difference(LOTP.buffer(-0.02)).area > 1e-6: errs.append(f"la huella sale del lote ({FLOOR.difference(LOTP).area:.2f} m2)")
    for p, _ in gradas_c():
        if not p.within(LOTP): errs.append("las gradas de P-9 salen del lote")
    # 7. escalera: anchos y huellas (Art. VI.16 y VI.17)
    w1 = ST["xm0"] - ST["x0"]; w2 = ST["x1"] - ST["xm1"]
    if min(w1, w2) < 1.20 - 1e-9: errs.append("tramo de escalera menor de 1.20 m")
    if ST["y2"] - ST["y1"] < 1.20 - 1e-9: errs.append("descanso menor de 1.20 m")
    if R_ESC > 0.18 or H_ESC < 0.27: errs.append("contrahuella/huella fuera de Art. VI.16 (3 plantas: 18/27)")
    if not stair_poly().within(PATIO): errs.append("la escalera sale del patio")
    # 8. ventanas en colindancias (Art. VI.5): solo fachadas a calle o patio interior
    for o in OPEN:
        if o["kind"] == "V" and o["host"][0] not in ("S", "OCH", "E", "PS", "PW", "PE"): errs.append(f"ventana {o['tag']} en colindancia")
    return errs


# ------------------------------------------------------------------ equipamiento (mobiliario y artefactos), por planta
FURN = {"PB": [], "T": []}
def fu(lv, t, *a, **k): FURN[lv].append(dict(t=t, a=a, **k))
# --- típica (N1 y N2) · apartamento A
fu("T", "bed", 1.99, 1.95, 3.89, 3.35, head="E")                    # dormitorio 2 A, cama matrimonial 1.40
fu("T", "ns", 3.44, 1.50, 3.89, 1.95); fu("T", "ns", 3.44, 3.35, 3.89, 3.80)
fu("T", "closet", 3.29, 3.90, 3.89, 5.34, rod="y")
fu("T", "tv", 4.01, 2.30, 4.41, 3.90)                                # sala A
fu("T", "ctable", 4.95, 2.70, 5.55, 3.50)
fu("T", "sofa", 5.90, 2.05, 6.75, 4.15, back="E")
fu("T", "arm", 5.00, 4.15, 5.75, 4.85, back="N")
fu("T", "dtable", 7.40, 2.80, 8.60, 3.60, chairs="NS")              # comedor A
fu("T", "counter", poly=[(9.20, 6.02), (10.91, 6.02), (10.91, 3.80), (11.49, 3.80), (11.49, 6.45), (11.40, 6.45), (11.40, 6.60), (9.20, 6.60)])
fu("T", "stove", 10.91, 4.40, 11.49, 5.00); fu("T", "hood", 11.09, 4.35, 11.49, 5.05)
fu("T", "fridge", 10.79, 3.00, 11.49, 3.70)
fu("T", "sink", 9.80, 6.07, 10.60, 6.55)            # Rev. K: la lavadora pasa al clóset de servicio
fu("T", "upper", 11.14, 3.80, 11.49, 6.40)
fu("T", "island", 9.30, 3.70, 10.00, 5.10, seats="W")                    # Rev. K: isla de cocina A con 2 bancos
fu("T", "cs", poly="A")                                              # clóset de servicio A (calentador instantáneo + blancos)
fu("T", "heater", 2.02, 6.33, r=0.24, unit=(1.92, 6.56, 2.22, 6.69))          # Rev. K: calentador instantáneo eléctrico 18 kW, de muro
fu("T", "bed", 4.61, 7.60, 6.61, 9.20, head="W")                    # dormitorio principal A, cama queen 1.60 (Rev. L: + 0.60 m al oriente)
fu("T", "ns", 4.61, 7.15, 5.06, 7.60); fu("T", "ns", 4.61, 9.20, 5.06, 9.60)
fu("T", "desk", 7.45, 10.00, 7.95, 11.30)
fu("T", "closet", 4.61, 10.45, 5.21, 12.10, rod="y", back="W")             # Rev. K: clóset del dormitorio principal A (el vestidor pasó al baño)
# Rev. L: baños del apto. A 0.60 m más anchos (5.1 y 6.2 m²): lavamanos en muro recto y duchas más amplias
fu("T", "wc", 2.95, 8.54, face="S"); fu("T", "lav", 4.265, 7.45, face="W"); fu("T", "shower", 3.44, 7.94, 4.49, 8.89)          # baño 2 A
fu("T", "wc", 2.85, 9.36, face="N"); fu("T", "lav", 3.95, 9.235, face="N"); fu("T", "shower", 0.0, 11.30, 4.49, 13.0, room="A-06")  # baño ppal A
# --- típica · apartamento B
fu("T", "counter", poly=[(16.80, 6.02), (15.09, 6.02), (15.09, 3.80), (14.51, 3.80), (14.51, 6.45), (14.60, 6.45), (14.60, 6.60), (16.80, 6.60)])
fu("T", "stove", 14.51, 4.40, 15.09, 5.00); fu("T", "hood", 14.51, 4.35, 14.91, 5.05)
fu("T", "fridge", 14.51, 3.00, 15.21, 3.70)
fu("T", "sink", 15.40, 6.07, 16.20, 6.55)
fu("T", "upper", 14.51, 3.80, 14.86, 6.40)
fu("T", "dtable", 17.30, 2.80, 18.50, 3.60, chairs="NS")
fu("T", "sofa", 19.10, 2.05, 19.95, 4.15, back="W")
fu("T", "ctable", 20.25, 2.70, 20.85, 3.50)
fu("T", "tv", 21.24, 2.30, 21.64, 3.90)
fu("T", "arm", 20.20, 4.15, 20.95, 4.85, back="N")
fu("T", "bed", 21.76, 2.75, 23.76, 4.35, head="W")                  # Rev. M: dormitorio principal B (esquina con ochave mayor), cama queen 1.60
fu("T", "ns", 21.76, 2.30, 22.21, 2.75); fu("T", "ns", 21.76, 4.35, 22.21, 4.80)
fu("T", "closet", 24.00, 4.74, 25.95, 5.34, rod="x")
fu("T", "island", 16.00, 3.70, 16.70, 5.10, seats="E")                    # Rev. K: isla de cocina B
fu("T", "cs", poly="B"); fu("T", "heater", 25.79, 6.25, r=0.24, unit=(25.62, 6.32, 25.96, 6.45))
fu("T", "bed", 18.05, 7.50, 19.95, 8.90, head="W")                  # Rev. K: dormitorio 2 B (con baño privado), cama matrimonial 1.40
fu("T", "ns", 18.05, 7.05, 18.50, 7.50); fu("T", "ns", 18.05, 8.90, 18.50, 9.35)
fu("T", "closet", 20.30, 9.17, 21.94, 9.77, rod="x", back="N")   # dic-2026: clóset de 1.64 m en el muro norte del dormitorio 2 B (antes 0.64 m junto a la puerta del baño)
# Rev. L: baño privado B reacomodado: ducha de 0.90 en la esquina de mayor fondo e inodoro contra el muro norte
fu("T", "wc", 23.42, 8.47, face="S"); fu("T", "lav", 22.45, 7.035, face="N"); fu("T", "shower", 22.06, 8.10, 22.96, 9.40, room="B-06")   # baño privado B
fu("T", "wc", 25.25, 8.20, face="S"); fu("T", "lav", 26.33, 7.20, face="W"); fu("T", "shower", 23.96, 7.55, 24.90, 9.00, room="B-07")  # baño 2 B
# Rev. J (G-05): BAN-1 salía dentro de la columna W1 y BAN-4 dentro de la viga B7–B8; se reubican en los baños
fu("T", "chase", 2.16, 7.68, 2.44, 7.96, tag="BAN-1"); fu("T", "chase", 23.12, 6.81, 23.36, 7.07, tag="BAN-4")
fu("T", "stack", 1.66, 5.72, 2.24, 6.32, face="E"); fu("T", "stack", 24.94, 5.75, 25.54, 6.35, face="W")   # Rev. K: torre lavadora-secadora en C.S.
fu("T", "chase", 2.05, 5.48, 2.25, 5.68, tag="BAN-5"); fu("T", "chase", 25.40, 5.48, 25.60, 5.68, tag="BAN-6")
fu("T", "chase", 11.12, 6.20, 11.34, 6.42, tag="BAN-2", hidden=True); fu("T", "chase", 14.66, 6.20, 14.88, 6.42, tag="BAN-3", hidden=True)
fu("T", "duct", 11.61, 2.60, 11.91, 3.20, tag="DH"); fu("T", "duct", 14.09, 2.60, 14.39, 3.20, tag="DE")
# Rev. K (revisión de distribución): panel de recibidor de lamas junto a la puerta y clóset de blancos en el pasillo
# dic-2026: se quitó el panel de recibidor de lamas (pedido de Luis)
fu("T", "closet", 4.15, 6.24, 6.60, 6.69, rod="x", linen=True); fu("T", "closet", 18.32, 6.24, 20.10, 6.69, rod="x", linen=True)          # Rev. L: empieza después de la columna B6
fu("T", "ext", 11.61, 4.60)                                          # extintor PQS en pasillo común
# --- planta baja (Rev. L: 5 cajones, apto. C, bodegas pequeñas, basura y bombas al ala poniente, cisterna bajo el jardín)
fu("PB", "car", 2.78, 3.45, L=4.00, W=1.70, show="paint:e8e6e1", sedan=False)                         # E-1 compacto (cajón de 2.9 m al frente y 2.3 m al fondo; cortina de 2.20 m)
for cx, show in ((6.55, "paint:8f1d18"), (9.75, None), (16.25, "paint:1f3b5c"), (19.875, None)): fu("PB", "car", cx, 3.60, L=4.60, W=1.85, show=show, sedan=cx < 10)   # show: autos que se modelan en 3D
for y0 in (1.35, 3.55): fu("PB", "moto", 4.30, y0, 5.05, y0 + 2.00)          # 2 motos junto al E-2 (queda 1.0 m libre al fondo hacia las bodegas)
fu("PB", "bikes", 2.15, 5.55, 3.65, 6.60, wall=True)                # 3 bicicletas colgadas al fondo del cajón compacto
for y0 in (7.75, 8.40, 9.05): fu("PB", "bin", 5.87, y0, 6.47, y0 + 0.60)     # cuarto de basura: 3 depósitos fuera del barrido de la puerta
fu("PB", "panel", 14.23, 4.10, 14.39, 4.70, tag="TSC")              # tablero de servicios comunes junto al ducto eléctrico (vestíbulo)
fu("PB", "cistern", 8.80, 7.85, 10.85, 9.70)                        # cisterna bajo el jardín poniente, junto al cuarto de bombas
fu("PB", "pump", 6.98, 8.95, r=0.22); fu("PB", "pump", 7.58, 8.95, r=0.22); fu("PB", "hyd", 7.28, 10.40, r=0.32)
fu("PB", "pbase", 6.68, 8.55, 7.88, 9.35)
# apto. C
fu("PB", "tv", 21.78, 2.60, 22.18, 4.00, back="W")
fu("PB", "sofa", 23.15, 2.60, 24.00, 4.00, back="E")          # Rev. M: sala corrida al poniente (la entrada pasa al ochave)
fu("PB", "ctable", 22.45, 2.95, 22.85, 3.65)
fu("PB", "closet", 21.78, 4.40, 22.38, 5.80, rod="y", linen=True, back="W")   # clóset de blancos y abrigos
fu("PB", "counter", poly=[(23.75, 6.09), (25.95, 6.09), (25.95, 6.69), (23.75, 6.69)])
fu("PB", "fridge", 23.05, 5.99, 23.75, 6.69, back="N")
fu("PB", "sink", 24.05, 6.14, 24.85, 6.62)
fu("PB", "stove", 25.15, 6.09, 25.75, 6.69); fu("PB", "hood", 25.10, 6.29, 25.80, 6.69)
fu("PB", "upper", 23.75, 6.34, 25.95, 6.69)
fu("PB", "island", 23.90, 4.50, 25.30, 5.20, seats="S")             # barra-comedor con 3 bancos
fu("PB", "bed", 18.80, 6.83, 20.20, 8.73, head="S")                 # dormitorio C, cama matrimonial 1.40
fu("PB", "ns", 18.35, 6.83, 18.80, 7.28)
fu("PB", "closet", 20.45, 6.92, 21.64, 7.52, rod="x", back="S")              # clóset de 1.19 m al fondo (deja libre el muro junto a la puerta para el interruptor)
fu("PB", "stack", 23.11, 8.12, 23.69, 8.72, face="E")               # torre lavadora-secadora en el baño
fu("PB", "lav", 24.35, 7.035, face="N"); fu("PB", "wc", 24.90, 8.21, face="S")
fu("PB", "shower", 25.50, 6.75, 30.0, 13.5, room="C-04")
fu("PB", "heater", 23.62, 7.10, r=0.24, unit=(23.47, 6.83, 23.77, 6.96), lab=0.17)
fu("PB", "chase", 2.16, 7.68, 2.44, 7.96, tag="BAN-1"); fu("PB", "chase", 23.12, 6.81, 23.36, 7.07, tag="BAN-4")
fu("PB", "chase", 1.99, 6.44, 2.19, 6.64, tag="BAN-5")   # Rev. L: BAN-5 se desvía bajo la losa de N1 junto a la columna B1 (libra el cajón E-1)
fu("PB", "chase", 25.22, 6.81, 25.42, 7.01, tag="BAN-6")   # Rev. L: BAN-6 se desvía bajo la losa de N1 al baño del apto. C
fu("PB", "chase", 11.12, 6.20, 11.34, 6.42, tag="BAN-2"); fu("PB", "chase", 14.66, 6.20, 14.88, 6.42, tag="BAN-3")
fu("PB", "duct", 11.61, 2.60, 11.91, 3.20, tag="DH"); fu("PB", "duct", 14.09, 2.60, 14.39, 3.20, tag="DE")
fu("PB", "mail", 11.61, 3.60, 11.86, 4.60)
fu("PB", "ext", 11.61, 5.20)
fu("PB", "ext", 21.02, 6.10)

def cs_poly(side):
    """Clóset de servicio al final de cada pasillo (calentador instantáneo de muro + repisas de blancos), con puertas plegables."""
    if side == "A": return Polygon([(wx(5.46), 5.46), (2.34, 5.46), (2.34, 6.69), (wx(6.69), 6.69)])
    return Polygon([(24.80, 5.46), (xe_in(5.46) - 0.06, 5.46), (xe_in(6.45) - 0.06, 6.45), (24.80, 6.45)])   # Rev. K: C.S. B más angosto (puerta del baño 2)


CS_DOOR = {"A": ((2.34, 5.50), (2.34, 6.65)), "B": ((24.80, 5.50), (24.80, 6.41))}   # Rev. K: frente con puertas plegables

# alturas de piso terminado y de cielo por ambiente (para cuadros y secciones)
def npt(level): return LEVELS[level]
SIDEWALK_Y = (-0.0, 1.0)      # franja frontal entre lindero y fachada (acera interna / rampa)

if __name__ == "__main__":
    e = checks()
    print("ERRORES:" if e else "sin errores", *e, sep="\n  ")
    for lv in LEVELS:
        rp = room_polys(lv)
        print(lv, " ".join(f"{r['code']}:{r['area']:.2f}" for r in rp))
    print("huella", round(FLOOR.area, 2), "lote", round(LOTP.area, 2), "patio", round(PATIO.area, 2), "escalera", round(stair_poly().area, 2))
    for f in footings(): print(f["name"], [c["id"] for c in f["cols"]], round(f["poly"].area, 2))

# ------------------------------------------------------------------ Rev. K: mobiliario de la azotea (área común)
ROOF_FURN = [dict(t=t, a=a, **k) for (t, a, k) in [
    ("dtable", (5.05, 3.30, 6.85, 4.20), {}),                                   # comedor bajo pérgola poniente (6 sillas)
    ("sofa", (19.00, 2.45, 20.80, 3.25), {"back": "S"}),                        # sala de estar bajo pérgola oriente
    ("arm", (19.00, 4.45, 19.75, 5.15), {"back": "N"}), ("arm", (20.05, 4.45, 20.80, 5.15), {"back": "N"}),
    ("ctable", (19.45, 3.55, 20.35, 4.15), {}),
    ("grill", (15.90, 5.95, 17.50, 6.55), {"back": "N"}),                       # parrilla con mesón
    ("lounger", (22.55, 2.55, 23.20, 4.45), {"head": "N"}), ("lounger", (23.55, 2.55, 24.20, 4.45), {"head": "N"}),
    ("planter", (9.00, 1.55, 11.00, 1.95), {}), ("planter", (15.00, 1.55, 17.00, 1.95), {}), ("planter", (22.60, 1.55, 23.90, 1.95), {}),
    ("pot", (3.70, 5.65, 0, 0), {"r": 0.25}), ("pot", (8.25, 5.65, 0, 0), {"r": 0.25}), ("pot", (17.85, 5.65, 0, 0), {"r": 0.25}), ("pot", (21.95, 5.65, 0, 0), {"r": 0.25}),
]]

# ------------------------------------------------------------------ Rev. K: jardín común (bancas, pasos, arbustos)
GARDEN_ITEMS = [
    ("bench", (8.30, 10.00, 8.75, 11.40), {"back": "W"}),
] + [("stone", (x, y, 0, 0), {}) for (x, y) in ((16.05, 9.55), (16.55, 9.30), (17.05, 9.00), (17.50, 8.70),     # pasos dentro del patio del apto. C
                                               (10.65, 10.45), (10.10, 10.52), (9.55, 10.58), (9.05, 10.64))] \
  + [("shrub", (x, y, 0, 0), {"r": r}) for (x, y, r) in ((8.60, 11.80, 0.34), (9.25, 11.70, 0.30), (10.85, 11.40, 0.32),
                                                        (15.45, 7.05, 0.30), (15.45, 7.65, 0.30), (15.45, 8.25, 0.30), (15.45, 8.85, 0.30), (15.45, 9.45, 0.30), (15.45, 9.95, 0.30),   # seto del patio privado del apto. C
                                                        (17.05, 8.15, 0.42), (17.40, 10.30, 0.32), (16.55, 10.38, 0.30), (17.50, 7.12, 0.26), (16.00, 7.10, 0.26))]
GARDEN_ITEMS = [dict(t=t, a=a, **k) for (t, a, k) in GARDEN_ITEMS]
TREES_PLAN = [(10.0, 11.25, 0.50)]          # Rev. L: un árbol pequeño en el jardín poniente (a ≥ 1.50 m de la cisterna); el patio del apto. C lleva arbustos


# ------------------------------------------------------------------ Rev. K: mamparas de vidrio de duchas (lados abiertos del plato)
def shower_glass(level="N1"):
    """Segmentos [(p, q)] del contorno de cada ducha que no están contra muro: ahí va la mampara de vidrio templado."""
    from shapely.geometry import LineString
    rooms = room_polys(level); out = []
    for f in FURN[lvkey(level)]:
        if f["t"] != "shower": continue
        g = box(*f["a"]); c = g.centroid
        rp = next((r["poly"] for r in rooms if (f.get("room") and r["code"] == f["room"]) or (not f.get("room") and r["poly"].contains(c))), None)
        if rp is None: continue
        g = g.intersection(rp)
        if g.is_empty or g.geom_type != "Polygon": continue
        edge = rp.exterior.buffer(0.03)
        pts = list(g.exterior.coords)
        for a, b in zip(pts[:-1], pts[1:]):
            seg = LineString([a, b])
            if seg.length < 0.15: continue
            free = seg.difference(edge)
            for sg in getattr(free, "geoms", [free]):
                if not sg.is_empty and sg.length > 0.25: out.append((sg.coords[0], sg.coords[-1]))
    return out

# ------------------------------------------------------------------ Rev. K: velas de sombra en la azotea (HDPE, esquinas alternadas para escurrir lluvia)
SAIL_POSTS = [(11.55, 1.45, 11.95), (11.55, 6.30, 11.40), (14.45, 1.45, 11.95), (14.45, 6.30, 11.40)]   # postes de acero Ø 4" (x, y, z superior)
SAILS = [
    [(7.80, 2.20, 11.30), (11.55, 1.45, 11.95), (11.55, 6.30, 11.40), (7.80, 5.30, 11.20)],     # entre la pérgola poniente y los postes
    [(11.55, 1.45, 11.95), (14.45, 1.45, 11.95), (14.45, 6.30, 11.40), (11.55, 6.30, 11.40)],   # central
    [(18.25, 2.20, 11.30), (14.45, 1.45, 11.95), (14.45, 6.30, 11.40), (18.25, 5.30, 11.20)],   # entre los postes y la pérgola oriente
]
def sail_outline(corners, inset=0.25, sag=0.10, n=12):
    """Contorno en planta de una vela con bordes curvos (catenaria hacia adentro) y esquinas retiradas para los tensores."""
    import math as _m
    P = [(x, y) for x, y, z in corners]; cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    Q = [(x + (cx - x) * inset / max(1e-6, _m.hypot(cx - x, cy - y)), y + (cy - y) * inset / max(1e-6, _m.hypot(cx - x, cy - y))) for x, y in P]
    out = []
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        L = _m.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if (cx - mx) * nx + (cy - my) * ny < 0: nx, ny = -nx, -ny
        for k in range(n):
            t = k / n; s = _m.sin(_m.pi * t) * sag * L
            out.append((a[0] + (b[0] - a[0]) * t + nx * s, a[1] + (b[1] - a[1]) * t + ny * s))
    return out


def sail_area(corners):
    """Área de tela (planta) de una vela, m²."""
    from shapely.geometry import Polygon
    return Polygon(sail_outline(corners)).area


# ------------------------------------------------------------------ Rev. K: rasante con pendiente (dato de campo del propietario)
# El Pje. Quinta Amalia SUBE ≈ 5 % hacia el poniente (hacia el volcán). ±0.00 = vestíbulo; acera frente al vestíbulo −0.10.
# E-3 y E-4 (lado bajo, hacia la esquina) con piso al 5 % siguiendo la calle; E-1 y E-2 al 3 % y motos al 5 % (altura libre ≥ 2.10 bajo
# la viga de fachada en E-1/E-2) con canaleta y rejilla en los accesos; vestíbulo ±0.00; bodegas al nivel de su puerta.
# Rev. L: el apto. C queda a ±0.00 (2.45 m libres bajo vigas y salida sin gradas al jardín); el terreno exterior junto a la
# esquina oriente sigue a −0.45 (3 gradas en la puerta del pasaje). Confirmar con levantamiento topográfico.
STREET_SLOPE = -0.05      # dz/dx de la acera (x hacia el oriente): sube al poniente
AV_SLOPE = 0.03           # Av. Santiago sube ≈ 3 % hacia el norte (reporte de sitio, DEM 30 m; confirmar con levantamiento)
# Terreno/rasante como un plano que cae al sureste: 5 % a lo largo del pasaje (eje x) y 3 % a lo largo de la avenida (eje UAV).
_UAV = (0.22036, 0.97541)
_TY = (AV_SLOPE - STREET_SLOPE * _UAV[0]) / _UAV[1]          # pendiente en y (≈ 0.042)
def terrain(x, y):
    """Nivel de acera / terreno natural aproximado en planta (±0.00 = vestíbulo); acotado a ±100 m."""
    x = min(max(x, -90.0), 100.0); y = min(max(y, -100.0), 100.0)
    return -0.10 + STREET_SLOPE * (x - 13.0) + _TY * y
def acera(x): return terrain(x, 0.0)
PQ_SLOPE_W, PQ_SLOPE_M, PQ_SLOPE_E = 0.03, 0.03, 0.05          # Rev. L: el cajón E-1 (antes motos) sigue al 3 % para dar ≥ 2.05 m bajo la viga de fachada
def zpq(x):
    if x >= 14.45: return -PQ_SLOPE_E * (min(x, 21.70) - 13.0)
    if x >= 3.95: return 0.07 + PQ_SLOPE_M * (11.55 - min(x, 11.55))
    return 0.07 + PQ_SLOPE_M * (11.55 - 3.95) + PQ_SLOPE_W * (3.95 - x)
PQ_ROOMS = ("PB-01", "PB-02", "PB-03", "PB-05", "PB-06")
CM_E = (6.95, 8.25)       # Rev. M: centro de medición (5 + 1 medidores) en la fachada oriente, bajo la V-9 (u = y); se lee desde la acera de la Av. Santiago
def cm_pts():
    """Extremos del gabinete sobre la cara exterior de la fachada oriente y normal hacia afuera."""
    return (xe(CM_E[0]), CM_E[0]), (xe(CM_E[1]), CM_E[1]), (-E_N[0], -E_N[1])
ANDA_BOX = (7.70, 0.35, 8.20, 0.65)   # medidor ANDA en la franja frontal, junto al eje 3 (frente a la cisterna)
Z_EXT_C = -0.45           # nivel del terreno exterior junto a las fachadas del apto. C (retiros sur y oriente)
N_GRADAS_C = 3            # contrahuellas de la puerta P-9 (≈ 0.18 m): 2 huellas de 0.30 m frente al ochave y el umbral
GRADAS_Z = [-0.53, -0.353, -0.177, 0.0]
def gradas_c():
    """Rev. M: gradas de la P-9 sobre el ochave, dentro del lote. Devuelve [(polígono, z superior)] de afuera hacia la puerta."""
    o = next(o for o in OPEN if o["tag"] == "P-9"); e = EDGES["OCH"]; d, n = e["d"], e["n"]
    def pt(u, off): return (e["p"][0] + d[0] * u - n[0] * off, e["p"][1] + d[1] * u - n[1] * off)
    out = []
    for k in range(N_GRADAS_C - 1):
        o0, o1 = 0.30 * (N_GRADAS_C - 1 - k), 0.30 * (N_GRADAS_C - 2 - k)
        out.append((Polygon([pt(o["a"] - 0.05, o0), pt(o["b"] + 0.05, o0), pt(o["b"] + 0.05, o1), pt(o["a"] - 0.05, o1)]), GRADAS_Z[k + 1]))
    return out
NPT_PB = {"PB-07": 0.28, "PB-08": 0.28, "PB-09": 0.28, "PB-10": 0.28, "PB-11": 0.28, "PB-12": 0.28, "PB-13": 0.24, "PB-14": 0.0, "PB-04": 0.0}
Z_WALL_PB = -0.90          # base de muros y columnas de PB (sobrecimiento bajo el piso más bajo)
_PBR = None
def pb_room_at(x, y):
    global _PBR
    from shapely.geometry import Point
    from shapely.prepared import prep
    if _PBR is None: _PBR = [(r["code"], prep(r["poly"].buffer(0.20, join_style=2))) for r in room_polys("PB")]
    pt = Point(x, y)
    for c, pp in _PBR:
        if pp.contains(pt): return c
    return None
def zin(x): return zpq(x) if (x <= 11.55 or x >= 14.45) and x <= 21.70 else (Z_EXT_C if x > 21.70 else 0.0)
def ground_z(x, y):
    """Nivel de terreno/piso terminado en planta (para cortes y fachadas)."""
    from shapely.geometry import Point
    if y < 0.0: return terrain(x, y)
    if FLOOR.buffer(0.01).contains(Point(x, y)): return zfloor(x, y)
    if y < 1.0 and x < 26.11: return acera(x) + (zin(x) - acera(x)) * y
    if x >= xac(y) - 0.01: return terrain(x, y)                       # Av. Santiago y más allá
    if x > 24.0 and y < 9.0:                                            # retiro oriente: del pie de la fachada a la acera de la avenida
        xf, xl_ = min(xe(y), xac(y) - 0.3), xac(y); t = min(max((x - xf) / max(xl_ - xf, 0.1), 0.0), 1.0)
        return Z_EXT_C + (terrain(xl_, y) - Z_EXT_C) * t
    if x < xw(y): return terrain(x, y)       # terreno vecino al poniente (aprox.)
    return -0.05
def zfloor(x, y):
    c = pb_room_at(x, y)
    if c in PQ_ROOMS: return zpq(x)
    return NPT_PB.get(c, 0.0)
def zb_open(o):
    """(base, cabeza) absolutas de un vano de PB con el piso con pendiente."""
    a, b = o["a"], o["b"]
    if o["kind"] == "CORT": return min(zpq(a), zpq(b)), o["head"]
    if o["tag"] in ("P-5", "P-11"):                                   # Rev. L: puertas de bodegas y basura al nivel de su piso
        h = o["host"]; mid = (a + b) / 2
        x, y = (mid, h[1] + 0.35) if h[0] == "Y" else ((h[1] - 0.35 if o["side"] == "-" else h[1] + 0.35), mid)
        z = zfloor(x, y); return z, z + o["head"]
    return o["sill"], o["head"]
def zdesp(poly):
    """Rev. K: cota de desplante de zapata: 1.25 m bajo la acera frente a su eje (la calle baja hacia la esquina), mínimo −1.50."""
    import math as _m
    x = poly.centroid.x
    return min(-1.50, _m.floor((acera(x) - 1.25) * 20) / 20)
