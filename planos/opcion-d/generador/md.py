# -*- coding: utf-8 -*-
"""Opción D — edificio mixto de esquina (Mejicanos). Modelo único: fuente de verdad de todos los planos.

Coordenadas en metros: x hacia el oriente, a lo largo del lindero norte (de NW a NE); Y hacia el norte.
El lindero norte queda en Y = YT. Las medidas se escriben como «ys» (distancia hacia el sur desde el
lindero norte), que es como se piensa el lote desde la calle, y se convierten con Yn() y B().
Niveles en metros (NPT); ±0.00 = piso del acceso de los apartamentos.
"""
import math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union, substring

YT = 12.50
def Yn(ys): return YT - ys
def B(x0, ys0, x1, ys1): return box(x0, YT - ys1, x1, YT - ys0)

# ------------------------------------------------------------------ lote: parcela catastral 0608U180097 (KMZ, WGS 84)
CLAVE_CAT = "0608U180097"
LL = [(-89.221930786, 13.731315635), (-89.221927865, 13.731315983), (-89.221922503, 13.731317007),
      (-89.221919757, 13.731317805), (-89.221917011, 13.731318612), (-89.221911438, 13.731320913),
      (-89.221905543, 13.731324263), (-89.221900202, 13.731328480), (-89.221896535, 13.731332461),
      (-89.221893828, 13.731336479), (-89.221892741, 13.731338627), (-89.221892646, 13.731338828),
      (-89.221875431, 13.731374866), (-89.222106894, 13.731442566), (-89.222135209, 13.731337473),
      (-89.222041705, 13.731312904)]
LAT0, LON0 = 13.731366445, -89.222017011
_a, _f = 6378137.0, 1 / 298.257223563
_e2 = _f * (2 - _f); _phi = math.radians(LAT0)
_M = _a * (1 - _e2) / (1 - _e2 * math.sin(_phi) ** 2) ** 1.5
_N = _a / math.sqrt(1 - _e2 * math.sin(_phi) ** 2)
EN = [((lo - LON0) * _N * math.cos(_phi) * math.pi / 180, (la - LAT0) * _M * math.pi / 180) for lo, la in LL]   # este, norte (m)
_NW, _NE = EN[13], EN[12]
_L = math.hypot(_NE[0] - _NW[0], _NE[1] - _NW[1])
_d = ((_NE[0] - _NW[0]) / _L, (_NE[1] - _NW[1]) / _L)
_n = (_d[1], -_d[0])
def _uv(p): return ((p[0] - _NW[0]) * _d[0] + (p[1] - _NW[1]) * _d[1], (p[0] - _NW[0]) * _n[0] + (p[1] - _NW[1]) * _n[1])
_ORDER = [13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 15, 14]              # NW, NE, curva del ochave, quiebre sur, SW
RING = [(u, YT - v) for u, v in (_uv(EN[i]) for i in _ORDER)]
LOT = Polygon(RING)
ring = LineString(RING + [RING[0]])
P_NW, P_NE, P_C, P_D, P_E, P_F = RING[0], RING[1], RING[2], RING[13], RING[14], RING[15]
AZ_NORTE = (math.degrees(math.atan2(_d[0], _d[1])) - 90) % 360                 # azimut de la dirección +Y del plano (≈ 16.7°)
T_EXT, T_INT, T_PAT = 0.20, 0.12, 0.15
INT = LOT.buffer(-T_EXT, join_style=2)
WEST = LineString([P_F, P_NW])
def _len(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
SIDES = dict(norte=_len(P_NW, P_NE), oriente=_len(P_NE, P_C), ochave=LineString(RING[2:14]).length,
             sur2=_len(P_D, P_E), sur1=_len(P_E, P_F), poniente=_len(P_F, P_NW))
def azimut(a, b):
    """Azimut verdadero del tramo a→b (grados desde el norte, sentido horario)."""
    return (math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) + AZ_NORTE) % 360
def rumbo(a, b):
    z = azimut(a, b)
    q = [("N", "E", z), ("S", "E", 180 - z), ("S", "W", z - 180), ("N", "W", 360 - z)][int(z // 90) % 4]
    g = int(q[2]); mnt = int(round((q[2] - g) * 60))
    if mnt == 60: g, mnt = g + 1, 0
    return f"{q[0]} {g:02d}°{mnt:02d}' {q[1]}"

def pt_at_x(x):
    """Punto del lindero a calle (sur, ochave) para una x dada."""
    g = LineString([(x, -2.5), (x, YT - 2.0)]).intersection(ring)
    pts = [g] if g.geom_type == "Point" else list(g.geoms)
    return min(((p.x, p.y) for p in pts), key=lambda p: p[1])
def pt_at_ys(ys):
    """Punto del lindero oriente (Av. Santiago) para una ys dada."""
    g = LineString([(15.0, YT - ys), (28.0, YT - ys)]).intersection(ring)
    pts = [g] if g.geom_type == "Point" else list(g.geoms)
    return max(((p.x, p.y) for p in pts), key=lambda p: p[0])
def ys_edge(x): return YT - pt_at_x(x)[1]
def xl(ys): return P_NW[0] + (P_F[0] - P_NW[0]) * ys / (YT - P_F[1])            # lindero poniente

def R(x0, ys0, x1, ys1): return B(x0, ys0, x1, ys1).intersection(INT)
def RL(x0, ys0, x1, ys1): return B(x0, ys0, x1, ys1).intersection(LOT).difference(WEST.buffer(T_EXT))

FRONT = substring(ring, ring.project(Point(P_NE)), ring.project(Point(P_F)))       # frente a calle: de NE a SW
S_F = ring.project(Point(P_F))
def s_front(p):
    """Abscisa a lo largo del frente a calle, de poniente (SW = 0) a oriente y norte (NE)."""
    return S_F - ring.project(Point(p))
S_E, S_D, S_C, S_NE = s_front(P_E), s_front(P_D), s_front(P_C), s_front(P_NE)

# ------------------------------------------------------------------ niveles y alturas
NPT = {"PB": 0.00, "N2": 3.40, "N3": 6.46, "AZ": 9.52}
LEVELS = [("PB", "Planta baja"), ("N2", "Nivel 2"), ("N3", "Nivel 3"), ("AZ", "Azotea")]
H_PB, H_T = 3.40, 3.06                    # entrepisos
LOSA, VIGA, CIELO = 0.25, 0.55, 2.50      # losa de vigueta y bovedilla, peralte de vigas (con la losa), cielo falso
PRETIL, H_PERG = 1.20, 2.50
NPT_LOCAL, NPT_JARDIN = -0.35, -0.10
X_REF = 15.15                             # eje del acceso: la acera frente a la puerta queda a -0.05
def z_acera(s):
    """Nivel de la acera a lo largo del frente a calle (s desde SW). El pasaje sube 5 % al poniente; la avenida, 3 % al norte."""
    x_like = lambda s_: P_F[0] + s_ if s_ <= S_E else P_E[0] + (s_ - S_E) * (P_D[0] - P_E[0]) / (S_D - S_E)
    if s <= S_D: return -0.05 - 0.05 * (x_like(s) - X_REF)
    return -0.05 - 0.05 * (P_D[0] - X_REF) + 0.03 * (s - S_D)
def z_acera_x(x): return -0.05 - 0.05 * (x - X_REF)
def z_parq(x, ys):
    """Piso del estacionamiento: sigue la acera en el acceso y sube 1 % hacia el fondo (drena a la calle)."""
    return z_acera_x(x) + 0.02 + 0.01 * max(0.0, ys_edge(min(max(x, 0.45), 22.0)) - ys)

# ------------------------------------------------------------------ patio, galería y escalera
CT = (4.90, 0.20, 17.35, 3.90)            # patio libre: 12.45 × 3.70
ST = (12.60, 0.20, 17.35, 2.70)           # caja de escalera abierta
GA = (6.20, 2.70, 17.35, 3.90)            # galería de acceso (1.20)
TREAD, RISER, FLIGHT_W, LAND = 0.29, 0.17, 1.20, 1.20
X_LAND_E = ST[2] - LAND - 0.03            # 16.12: arranque del descanso oriente
STAIR = {"PB": dict(r1=11, r2=9, x1a=X_LAND_E - 10 * TREAD, x2b=ST[0] + LAND),      # tramo 1 (carril norte, sube al oriente) y tramo 2 (carril sur, sube al poniente)
         "T": dict(r1=9, r2=9, x1a=ST[0] + LAND, x2b=ST[0] + LAND)}
COURT, STAIRB, GALL = B(*CT), B(*ST), B(*GA)
VOID = COURT.difference(STAIRB).difference(GALL)

rooms = {"PB": [], "T": [], "AZ": []}
def add(lv, code, name, geom, cls, unit=None, hab=False, lab=None, short=None, piso=None, npt=None):
    if lab: lab = (lab[0], YT - lab[1])
    rooms[lv].append(dict(code=code, name=name, g=geom, cls=cls, unit=unit, hab=hab, lab=lab, short=short or name, piso=piso, npt=npt))
def room(lv, code): return next(r for r in rooms[lv] if r["code"] == code)

# ------------------------------------------------------------------ PLANTA TIPO (niveles 2 y 3)
T = "T"
add(T, "A1", "Sala · comedor · cocina", R(3.65, 4.05, 7.55, 13), "liv", "A", True, lab=(5.95, 8.35))
add(T, "A2", "Dormitorio 2", R(0, 8.00, 3.53, 13), "bed", "A", True, lab=(2.75, 11.05))
add(T, "A3", "Pasillo", R(2.58, 4.05, 3.53, 7.88), "circ", "A", lab=(3.06, 5.55))
add(T, "A4", "Baño 2", R(0, 5.70, 2.46, 7.88), "wet", "A", lab=(1.95, 7.55))
add(T, "A5", "Lavado", R(0, 4.05, 2.46, 5.58), "wet", "A", lab=(1.75, 5.2))
add(T, "A6", "Dormitorio 1", R(1.85, 0, 4.75, 3.90), "bed", "A", True, lab=(3.3, 2.75))
add(T, "A7", "Baño 1", R(0, 0, 1.73, 2.40), "wet", "A", lab=(1.3, 2.2))
add(T, "A8", "Clóset", R(0, 2.52, 1.73, 3.90), "circ", "A", lab=(1.0, 3.2))
add(T, "B1", "Dormitorio 2", R(7.70, 7.90, 10.60, 13), "bed", "B", True, lab=(10.0, 10.9))
add(T, "B2", "Baño 2", R(7.70, 6.00, 10.60, 7.78), "wet", "B", lab=(9.4, 7.3))
add(T, "B3", "Lavado", R(7.70, 4.05, 10.60, 5.88), "wet", "B", lab=(9.55, 5.2))
add(T, "B4", "Sala · comedor · cocina", R(10.72, 4.05, 14.22, 13), "liv", "B", True, lab=(12.45, 8.55))
add(T, "B5", "Dormitorio 1", R(14.34, 6.60, 17.35, 13), "bed", "B", True, lab=(16.05, 7.2))
add(T, "B6", "Clóset", R(14.34, 4.05, 15.50, 6.48), "circ", "B", lab=(14.92, 5.3))
add(T, "B7", "Baño 1", R(15.62, 4.05, 17.35, 6.48), "wet", "B", lab=(16.85, 5.35))
C_OPEN = unary_union([B(17.50, 0, 20.18, 2.72), B(17.50, 2.60, 20.30, 5.28), B(20.25, 3.52, 20.50, 5.28),
                      B(20.25, 2.42, 22.18, 3.40), B(20.42, 3.52, 27, 13)]).intersection(INT)
add(T, "C1", "Sala · comedor · cocina", C_OPEN, "liv", "C", True, lab=(22.45, 4.75))
add(T, "C2", "Dormitorio 2", R(17.50, 5.40, 20.30, 13), "bed", "C", True, lab=(18.85, 7.8))
add(T, "C3", "Baño", R(20.30, 0, 22.18, 2.30), "wet", "C", lab=(20.95, 1.55))
add(T, "C4", "Dormitorio 1", R(22.30, 0, 27, 3.40), "bed", "C", True, lab=(24.15, 2.85))
add(T, "P1", "Patio (vacío a cielo abierto)", VOID, "void", lab=(8.9, 1.45), short="Patio")
add(T, "P2", "Galería de acceso", GALL, "gal", lab=(9.4, 3.3), short="Galería")
add(T, "P3", "Escalera abierta", STAIRB, "stair", lab=(13.2, 1.45), short="Escalera")

# ------------------------------------------------------------------ PLANTA BAJA
P = "PB"
X_LOB = (14.40, 15.90)                    # acceso de apartamentos (1.50 libres)
X_LOC = 16.10                             # cara interior poniente del local
PARK = unary_union([RL(0, 6.00, 10.39, 13), RL(10.38, 5.65, 14.25, 13)])
STALLS = [("E1", B(0.90, 6.70, 3.40, 11.70), False), ("E2", B(3.95, 6.70, 6.45, 11.70), False),
          ("E3", B(7.88, 6.70, 10.38, 11.70), False), ("E4", B(10.38, 5.70, 13.88, 10.70), True)]
AISLE = B(12.88, 5.70, 13.88, 10.70)      # franja de transferencia de la plaza accesible
MOTOS = B(6.45, 6.70, 7.42, 11.70)
RAMPAS = [(0.90, 6.45, "Rampa de acera 5.55"), (7.88, 13.88, "Rampa de acera 6.00")]
add(P, "K1", "Estacionamiento cubierto", PARK, "park", lab=(9.35, 6.33), short="Estacionamiento")
_BW = (10.26 - 0.50 - 4 * T_INT) / 5
BOD_X = [0.50 + i * (_BW + T_INT) for i in range(5)]
for i, x0 in enumerate(BOD_X):
    add(P, f"S{i+1}", f"Bodega {i+1}", R(x0 if i else 0, 4.05, x0 + _BW, 5.85), "serv", short=f"B{i+1}")
add(P, "S6", "Cuarto de basura", R(10.38, 4.05, 14.25, 5.50), "serv", lab=(13.3, 4.3), short="Basura")
add(P, "S7", "Cisterna y bombas", R(0, 0, 4.75, 3.90), "serv", lab=(2.0, 3.5), short="Bombas")
GARDEN = B(4.90, 0.20, 12.00, 3.90)
_st = STAIR["PB"]
STAIR_PB = B(_st["x1a"], ST[1], ST[2], ST[1] + FLIGHT_W).union(B(_st["x2b"], ST[3] - FLIGHT_W, ST[2], ST[3])).union(B(X_LAND_E, ST[1], ST[2], ST[3]))
STAIR_PB = STAIR_PB.union(B(_st["x2b"], ST[1] + FLIGHT_W, X_LAND_E, ST[3] - FLIGHT_W))
VEST = COURT.difference(GARDEN).difference(STAIR_PB)
add(P, "G1", "Jardín (suelo permeable)", GARDEN, "green", lab=(8.4, 2.0), short="Jardín")
add(P, "G2", "Vestíbulo", VEST, "gal", lab=(14.6, 3.3))
add(P, "G3", "Escalera abierta", STAIR_PB, "stair", lab=(12.62, 2.0), short="Escalera")
LOBBY = B(X_LOB[0], 3.90, X_LOB[1], 13).intersection(LOT)
add(P, "G4", "Acceso", LOBBY, "gal", lab=(15.15, 7.0))
TA, TB = pt_at_x(20.30), pt_at_ys(2.20)   # frente del local hacia la terraza (cuerda del ochave)
_vx, _vy = TB[0] - TA[0], TB[1] - TA[1]
_nx, _ny = _vy, -_vx                       # normal hacia el sureste (fuera del local)
if _nx - _ny < 0: _nx, _ny = -_nx, -_ny
_k = 40 / math.hypot(_nx, _ny)
_HALF = Polygon([(TA[0] - _vx * 3, TA[1] - _vy * 3), (TB[0] + _vx * 3, TB[1] + _vy * 3),
                 (TB[0] + _vx * 3 + _nx * _k, TB[1] + _vy * 3 + _ny * _k), (TA[0] - _vx * 3 + _nx * _k, TA[1] - _vy * 3 + _ny * _k)])
TERR = LOT.intersection(_HALF)
LOC_ALL = unary_union([B(X_LOC, 4.05, 17.60, 13), B(17.50, 0, 27, 13)]).intersection(INT).difference(TERR.buffer(T_EXT, join_style=2))
LBATH = R(17.50, 0, 19.30, 2.20)
LOCAL = LOC_ALL.difference(B(17.0, 0, 19.30 + T_INT, 2.20 + T_INT))
add(P, "L1", "Local comercial", LOCAL, "com", lab=(19.0, 8.2), npt=NPT_LOCAL)
add(P, "L2", "Baño del local", LBATH, "wet", lab=(18.4, 1.75), short="Baño", npt=NPT_LOCAL)
add(P, "L3", "Terraza cubierta", TERR, "terr", lab=(23.8, 5.75), short="Terraza", npt=NPT_LOCAL - 0.03)

# ------------------------------------------------------------------ AZOTEA
Z = "AZ"
ROOF = INT.difference(B(CT[0] - T_PAT, 0, CT[2] + T_PAT, CT[3] + T_PAT))
add(Z, "Z1", "Área técnica", ROOF.intersection(B(0, 0, 5.6, 13)), "serv", lab=(2.6, 9.9))
add(Z, "Z2", "Tendederos y lavaderos", ROOF.intersection(B(5.6, 0, 10.7, 13)), "circ", lab=(8.15, 10.9), short="Tendederos")
add(Z, "Z3", "Terraza común", ROOF.intersection(B(10.7, 0, 27, 13)), "terr", lab=(14.4, 9.2))
add(Z, "Z4", "Patio (vacío)", VOID, "void", lab=(8.9, 1.45), short="Patio")
add(Z, "Z5", "Llegada", GALL, "gal", lab=(9.4, 3.3))
add(Z, "Z6", "Escalera abierta", STAIRB, "stair", lab=(13.2, 1.45), short="Escalera")
PERG = [B(17.75, 0.45, 25.0, 3.35).intersection(INT.buffer(-0.25)), B(18.2, 4.5, 22.3, 7.4).intersection(INT.buffer(-0.25))]

# ------------------------------------------------------------------ columnas (predimensionamiento coordinado con las plantas)
COL_A, COL_B = 0.40, 0.55                 # sección de columna (predimensionamiento, como en la Rev. M)
def _cs(x): return ys_edge(x + (COL_A / 2 if x > P_E[0] else 0.0)) - 0.02 - COL_B / 2      # centro de una columna de la fachada sur
def _c(eje, n, x, ys, larga="y"):
    wx, wy = (COL_A, COL_B) if larga == "y" else (COL_B, COL_A)
    return dict(eje=eje, n=n, x=x, ys=ys, wx=wx, wy=wy, g=B(x - wx / 2, ys - wy / 2, x + wx / 2, ys + wy / 2))
EJES_X = [("1", 0.45), ("2", 3.70), ("3", 4.82), ("4", 7.62), ("5", 10.66), ("6", 14.28), ("7", 17.42), ("8", 20.36), ("9", 22.24), ("10", 25.45)]
EJES_Y = [("A", 0.22), ("B", 3.975), ("C", 5.93), ("D", 11.55)]
_YA = 0.02 + COL_A / 2
COLS = [
    _c("A", "1", xl(_YA) + 0.02 + COL_B / 2, _YA, "x"), _c("A", "3", 4.82, _YA, "x"), _c("A", "4", 7.62, _YA, "x"), _c("A", "5'", 12.30, _YA, "x"),
    _c("A", "7", 17.42, _YA, "x"), _c("A", "9", 22.24, _YA, "x"), _c("A", "10", 25.775, _YA, "x"),
    _c("B", "1", xl(3.975) + 0.02 + COL_B / 2, 3.975, "x"), _c("B", "3", 4.82, 3.975, "x"), _c("B", "4", 7.62, 3.975, "x"), _c("B", "5", 10.66, 3.975, "x"),
    _c("B", "6", 14.28, 3.975, "x"), _c("B", "7", 17.42, 3.975, "x"),
    _c("C", "1", xl(5.93) + 0.02 + COL_A / 2, 5.93), _c("C", "2", 3.70, 5.93), _c("C", "4", 7.62, 5.93), _c("C", "6", 14.28, 5.93),
    _c("C", "8", 20.36, 5.34), _c("C", "9", 22.24, 3.62), _c("C", "10", 25.32, 3.62),
    _c("D", "1", xl(11.72) + 0.02 + COL_A / 2, _cs(0.62)), _c("D", "2", 3.70, _cs(3.70)), _c("D", "4", 7.62, _cs(7.62)), _c("D", "6", 14.28, _cs(14.28)),
    _c("D", "7", 17.42, _cs(17.42)), _c("D", "8", 20.36, _cs(20.36)), _c("D", "9", 22.06, _cs(22.06)),
]
def col_poly(c): return c["g"]

# ------------------------------------------------------------------ puertas
# (nivel, eje del muro, inicio, ancho, cara0, cara1, bisagra, giro, tipo). Eje 'h': muro a lo largo de x; 'v': a lo largo de ys.
_D = [
    (T, "h", 6.35, 0.95, 3.90, 4.05, "r", "s", "P-1"), (T, "h", 2.63, 0.85, 3.90, 4.05, "l", "n", "P-2"),
    (T, "v", 6.25, 0.80, 2.46, 2.58, "t", "w", "P-3"), (T, "v", 4.40, 0.80, 2.46, 2.58, "b", "w", "P-3"),
    (T, "h", 2.63, 0.85, 7.88, 8.00, "r", "s", "P-2"), (T, "v", 1.18, 0.70, 1.73, 1.85, "b", "e", "P-4"),
    (T, "h", 10.98, 0.95, 3.90, 4.05, "l", "s", "P-1"), (T, "v", 8.20, 0.85, 10.60, 10.72, "t", "w", "P-2"),
    (T, "v", 6.45, 0.80, 10.60, 10.72, "b", "w", "P-3"), (T, "v", 5.05, 0.80, 10.60, 10.72, "t", "w", "P-3"),
    (T, "v", 6.85, 0.85, 14.22, 14.34, "b", "e", "P-2"), (T, "h", 16.45, 0.80, 6.48, 6.60, "r", "n", "P-3"),
    (T, "v", 2.72, 0.95, 17.35, 17.50, "t", "e", "P-1"), (T, "h", 19.25, 0.85, 5.28, 5.40, "r", "s", "P-2"),
    (T, "h", 20.40, 0.80, 2.30, 2.42, "l", "n", "P-3"), (T, "v", 2.48, 0.80, 22.18, 22.30, "b", "e", "P-3"),
    (P, "v", 0.90, 0.90, 4.75, 4.90, "t", "e", "P-6"), (P, "v", 4.45, 0.90, 14.25, 14.40, "t", "w", "P-6"),
    (P, "v", 7.60, 0.90, 14.25, 14.40, "b", "w", "P-6"), (P, "h", 18.25, 0.90, 2.20, 2.20 + T_INT, "l", "s", "P-7"),
    (P, "h", 1.00, 0.80, 5.85, 6.00, "l", "n", "P-5"), (P, "h", 2.60, 0.80, 5.85, 6.00, "l", "n", "P-5"),
    (P, "h", 4.95, 0.80, 5.85, 6.00, "l", "n", "P-5"), (P, "h", 6.55, 0.80, 5.85, 6.00, "l", "n", "P-5"),
    (P, "h", 8.90, 0.80, 5.85, 6.00, "l", "n", "P-5"),
]
def _mk_door(lv, ax, s, w, f0, f1, hg, sw, tipo):
    n = 12; ts = [math.pi / 2 * i / n for i in range(n + 1)]
    if ax == "h":
        gap = B(s, f0, s + w, f1); hx = s if hg == "l" else s + w; dx = 1 if hg == "l" else -1
        yb = f1 if sw == "s" else f0; sg = 1 if sw == "s" else -1
        arc = [(hx + dx * w * math.sin(t), YT - (yb + sg * w * math.cos(t))) for t in ts]; hinge = (hx, YT - yb)
        mid = (s + w / 2, YT - (f0 + f1) / 2)
    else:
        gap = B(f0, s, f1, s + w); hy = s if hg == "t" else s + w; dy = 1 if hg == "t" else -1
        xb = f1 if sw == "e" else f0; sg = 1 if sw == "e" else -1
        arc = [(xb + sg * w * math.cos(t), YT - (hy + dy * w * math.sin(t))) for t in ts]; hinge = (xb, YT - hy)
        mid = ((f0 + f1) / 2, YT - (s + w / 2))
    return dict(lv=lv, ax=ax, w=w, gap=gap, hinge=hinge, arc=arc, sweep=Polygon([hinge] + arc), tipo=tipo, mid=mid, sw=sw, h=2.10)
DOORS = [_mk_door(*d) for d in _D]
# pasos sin puerta (clósets con corrediza, paso sala–pasillo, salidas a la azotea)
OPENINGS = [(T, B(3.53, 6.45, 3.65, 7.35), "paso"), (T, B(1.73, 2.78, 1.85, 3.60), "corrediza"), (T, B(14.52, 6.48, 15.32, 6.60), "corrediza"),
            (Z, B(11.10, 3.90, 13.90, 4.05), "paso"), (Z, B(6.25, 3.90, 7.30, 4.05), "paso")]
PORTON = (LineString([pt_at_x(X_LOB[0] + 0.02), pt_at_x(X_LOB[1] - 0.02)]), "PT-1")   # portón peatonal del acceso, sobre el lindero

# ------------------------------------------------------------------ ventanas
WKIND = {"v": ("Ventana corrediza", 1.00, 2.20), "b": ("Puerta-ventana con baranda", 0.05, 2.20), "k": ("Ventana de cocina al patio", 1.10, 2.20),
         "a": ("Ventana alta a galería", 1.75, 2.25), "p": ("Ventana al patio", 1.00, 2.20), "vt": ("Vitrina fija", 0.30, 2.80),
         "pv": ("Puerta de vidrio", 0.00, 2.40)}
WINDOWS = []
def _fwin(lv, a, b, kind, host="calle"):
    da, db = ring.project(Point(a)), ring.project(Point(b))
    if da > db: da, db = db, da
    sub = substring(ring, da, db)
    best = None
    for side in (1, -1):
        g = sub.buffer(side * (T_EXT + 0.02), cap_style=2, single_sided=True)
        ar = g.intersection(LOT).area
        if best is None or ar > best[0]: best = (ar, g, side)
    mid = sub.parallel_offset(T_EXT / 2, "left" if best[2] == 1 else "right")
    WINDOWS.append(dict(lv=lv, kind=kind, host=host, a=a, b=b, sub=sub, gap=best[1].intersection(LOT.buffer(0.02)), mid=list(mid.coords) if mid.geom_type == "LineString" else [a, b],
                        L=sub.length, sill=WKIND[kind][1], head=WKIND[kind][2]))
def _owin(lv, x0, ys0, x1, ys1, kind, host):
    g = B(x0, ys0, x1, ys1); horiz = (x1 - x0) > (ys1 - ys0)
    mid = [(x0, YT - (ys0 + ys1) / 2), (x1, YT - (ys0 + ys1) / 2)] if horiz else [((x0 + x1) / 2, YT - ys0), ((x0 + x1) / 2, YT - ys1)]
    WINDOWS.append(dict(lv=lv, kind=kind, host=host, a=mid[0], b=mid[1], sub=LineString(mid), gap=g.buffer(0.011, join_style=2), mid=mid,
                        L=max(x1 - x0, ys1 - ys0), sill=WKIND[kind][1], head=WKIND[kind][2]))
def _segwin(lv, a, b, kind, host):
    ln = LineString([a, b])
    WINDOWS.append(dict(lv=lv, kind=kind, host=host, a=a, b=b, sub=ln, gap=ln.buffer(T_EXT / 2 + 0.012, cap_style=2), mid=[a, b], L=ln.length,
                        sill=WKIND[kind][1], head=WKIND[kind][2]))
for xa, xb, k_ in [(0.95, 3.00, "v"), (4.15, 7.05, "b"), (8.15, 10.20, "v"), (11.15, 13.80, "b"), (14.75, 16.95, "v"), (17.95, 19.90, "v"), (20.75, 21.75, "b")]:
    _fwin(T, pt_at_x(xa), pt_at_x(xb), k_)
_fwin(T, pt_at_x(22.45), pt_at_ys(3.98), "b")                    # ventanal del ochave (sala del apto. C)
_fwin(T, pt_at_ys(0.85), pt_at_ys(2.90), "v")
_owin(T, 5.15, 3.90, 6.30, 4.05, "k", "patio"); _owin(T, 4.75, 0.95, 4.90, 2.95, "p", "patio")
_owin(T, 8.25, 3.90, 9.60, 4.05, "a", "galería"); _owin(T, 12.25, 3.90, 13.55, 4.05, "a", "galería"); _owin(T, 16.05, 3.90, 16.95, 4.05, "a", "galería")
_fwin(P, pt_at_x(16.30), pt_at_x(17.12), "vt"); _fwin(P, pt_at_x(17.75), pt_at_x(20.05), "vt"); _fwin(P, pt_at_ys(0.85), pt_at_ys(1.95), "vt")
_TW = LineString([TA, TB])
def _twp(t): p = _TW.interpolate(t, normalized=True); return (p.x, p.y)
_segwin(P, _twp(0.07), _twp(0.36), "vt", "terraza"); _segwin(P, _twp(0.40), _twp(0.62), "pv", "terraza"); _segwin(P, _twp(0.66), _twp(0.93), "vt", "terraza")
# marcas de tipo por clase y ancho
def _tags():
    seen = {}; n = 0
    for w in sorted(WINDOWS, key=lambda w_: (["b", "v", "p", "k", "a", "vt", "pv"].index(w_["kind"]), -round(w_["L"], 1))):
        key = (w["kind"], round(w["L"] * 20) / 20)
        if key not in seen: n += 1; seen[key] = f"V-{n}"
        w["tag"] = seen[key]; w["Lr"] = key[1]
_tags()

# ------------------------------------------------------------------ mobiliario y artefactos
FURN = {"PB": [], "T": [], "AZ": []}
def F(lv, t, x0, ys0, x1, ys1, **kw): FURN[lv].append(dict(t=t, a=(x0, YT - ys1, x1, YT - ys0), g=B(x0, ys0, x1, ys1), **kw))
def WC(lv, wall, cs, face):
    """Inodoro: 'wall' es la coordenada de la cara del muro del tanque; 'cs', el centro a lo largo de ese muro."""
    if face == "E": c = (wall + 0.35, YT - cs); g = box(wall, c[1] - 0.22, wall + 0.67, c[1] + 0.22)
    elif face == "W": c = (wall - 0.35, YT - cs); g = box(wall - 0.67, c[1] - 0.22, wall, c[1] + 0.22)
    elif face == "S": c = (cs, YT - wall - 0.35); g = box(cs - 0.22, YT - wall - 0.67, cs + 0.22, YT - wall)
    else: c = (cs, YT - wall + 0.35); g = box(cs - 0.22, YT - wall, cs + 0.22, YT - wall + 0.67)
    FURN[lv].append(dict(t="wc", c=c, face=face, g=g))
def LAV(lv, wall, cs, face, w=0.55, d=0.45):
    if face == "E": c = (wall + d / 2, YT - cs); g = box(wall, c[1] - w / 2, wall + d, c[1] + w / 2)
    elif face == "W": c = (wall - d / 2, YT - cs); g = box(wall - d, c[1] - w / 2, wall, c[1] + w / 2)
    elif face == "S": c = (cs, YT - wall - d / 2); g = box(cs - w / 2, YT - wall - d, cs + w / 2, YT - wall)
    else: c = (cs, YT - wall + d / 2); g = box(cs - w / 2, YT - wall, cs + w / 2, YT - wall + d)
    FURN[lv].append(dict(t="lav", c=c, face=face, g=g, w=w, d=d))
def SHOWER(lv, x0, ys0, x1, ys1): FURN[lv].append(dict(t="shower", g=B(x0, ys0, x1, ys1).intersection(INT), a=None))
def DUCT(lv, x0, ys0, s=0.30): F(lv, "duct", x0, ys0, x0 + s, ys0 + s)

# --- Apto. A
F(T, "counter", 3.65, 4.05, 6.35, 4.65); F(T, "counter", 3.65, 4.65, 4.25, 5.55); F(T, "sink", 5.30, 4.10, 6.10, 4.60)
F(T, "stove", 3.67, 4.80, 4.23, 5.40); F(T, "fridge", 6.85, 5.02, 7.55, 5.64)
F(T, "dtable", 5.25, 6.75, 6.65, 7.55)
F(T, "sofa", 3.70, 8.55, 4.60, 10.55, back="W"); F(T, "ctable", 5.20, 9.05, 5.70, 10.05); F(T, "tv", 7.20, 8.85, 7.53, 10.25, back="E")
F(T, "bed", 0.64, 9.30, 2.54, 10.70, head="W"); F(T, "ns", 0.64, 8.86, 1.04, 9.26); F(T, "ns", 0.66, 10.74, 1.06, 11.14)
F(T, "closet", 0.60, 8.02, 2.50, 8.62, rod="x")
SHOWER(T, 0, 5.70, 1.42, 6.55); WC(T, xl(6.95) + T_EXT, 6.95, "E"); LAV(T, xl(7.58) + T_EXT, 7.58, "E"); DUCT(T, 2.14, 5.72)
F(T, "stack", 0.75, 4.08, 1.40, 4.73, face="E"); F(T, "pila", 1.45, 4.08, 1.90, 4.55); F(T, "heater", 2.05, 4.08, 2.40, 4.30)
F(T, "bed", 2.62, 0.22, 4.12, 2.12, head="N"); F(T, "ns", 2.18, 0.22, 2.58, 0.62); F(T, "ns", 4.14, 0.22, 4.53, 0.62)
F(T, "tv", 3.55, 3.52, 4.50, 3.88, back="S")
SHOWER(T, 0, 0.20, 1.73, 1.08); WC(T, xl(1.50) + T_EXT, 1.50, "E"); LAV(T, xl(2.10) + T_EXT, 2.10, "E"); DUCT(T, 1.41, 0.22)
F(T, "shelf", 0.32, 2.54, 0.72, 3.75); F(T, "shelf", 0.72, 2.54, 1.36, 2.92)
# --- Apto. B
F(T, "counter", 12.10, 4.05, 14.22, 4.65); F(T, "counter", 13.62, 4.65, 14.22, 5.60); F(T, "sink", 12.45, 4.10, 13.25, 4.60)
F(T, "stove", 13.64, 4.80, 14.20, 5.40); F(T, "fridge", 13.37, 5.68, 14.07, 6.38)
F(T, "dtable", 11.45, 6.95, 12.85, 7.75)
F(T, "sofa", 10.77, 9.25, 11.67, 11.05, back="W"); F(T, "ctable", 12.15, 9.60, 12.65, 10.50); F(T, "tv", 13.88, 8.35, 14.20, 9.65, back="E")
F(T, "bed", 7.72, 9.35, 9.62, 10.75, head="W"); F(T, "ns", 7.72, 8.91, 8.12, 9.31); F(T, "ns", 7.72, 10.79, 8.12, 11.19)
F(T, "closet", 7.72, 7.92, 9.66, 8.52, rod="x")
SHOWER(T, 7.70, 6.00, 8.60, 7.78); WC(T, 6.00, 9.02, "S"); LAV(T, 6.00, 9.76, "S"); DUCT(T, 10.28, 7.46)
F(T, "stack", 7.95, 4.08, 8.60, 4.73, face="E"); F(T, "pila", 8.70, 4.08, 9.30, 4.58); F(T, "heater", 9.45, 4.08, 9.80, 4.30); F(T, "shelf", 7.72, 4.90, 8.10, 5.62)
F(T, "bed", 14.36, 8.00, 16.26, 9.40, head="W"); F(T, "ns", 14.36, 9.44, 14.76, 9.84)
F(T, "tv", 17.00, 7.30, 17.33, 8.50, back="E")
F(T, "shelf", 14.50, 4.20, 14.80, 5.60); F(T, "shelf", 15.10, 4.08, 15.48, 6.10)
SHOWER(T, 15.62, 4.05, 17.35, 4.95); LAV(T, 15.62, 5.30, "E"); WC(T, 15.62, 5.98, "E"); DUCT(T, 17.03, 4.98)
# --- Apto. C
F(T, "counter", 17.50, 0.20, 20.18, 0.80); F(T, "sink", 18.45, 0.25, 19.25, 0.75); F(T, "stove", 19.40, 0.23, 20.00, 0.77)
F(T, "stack", 17.52, 0.88, 18.17, 1.53, face="E"); F(T, "fridge", 17.52, 1.72, 18.22, 2.42)
F(T, "dtable", 18.65, 3.25, 19.85, 4.05)
F(T, "sofa", 20.47, 5.70, 21.37, 7.50, back="W"); F(T, "ctable", 22.05, 5.90, 22.55, 6.80); F(T, "tv", 22.75, 3.54, 24.15, 3.88, back="N")
F(T, "arm", 23.55, 4.75, 24.35, 5.55, back="E")
F(T, "bed", 17.52, 6.75, 19.42, 8.15, head="W"); F(T, "ns", 17.52, 6.31, 17.92, 6.71); F(T, "ns", 17.52, 8.19, 17.92, 8.59)
F(T, "closet", 17.55, 5.42, 19.15, 6.02, rod="x")
SHOWER(T, 20.30, 0.20, 22.18, 1.10); WC(T, 22.18, 1.45, "W"); LAV(T, 22.18, 2.02, "W", w=0.50); DUCT(T, 20.32, 1.14)
F(T, "bed", 23.40, 0.22, 24.90, 2.12, head="N"); F(T, "ns", 22.96, 0.22, 23.36, 0.62); F(T, "ns", 24.94, 0.22, 25.34, 0.62)
F(T, "closet", 22.32, 0.45, 22.90, 2.20, rod="y")
# --- Planta baja
F(P, "counter", 19.55, 0.20, 24.60, 0.80); F(P, "sink", 23.55, 0.25, 24.45, 0.75); F(P, "stove", 20.50, 0.23, 21.30, 0.77); F(P, "stove", 22.60, 0.23, 23.40, 0.77)
F(P, "fridge", 19.57, 0.22, 20.32, 0.92); F(P, "counter", 19.9, 2.30, 23.3, 2.85)
for (x0, ys0) in [(16.55, 5.2), (16.55, 7.3), (18.45, 4.6), (18.45, 6.6), (20.9, 4.35)]:
    F(P, "dtable", x0, ys0, x0 + 0.80, ys0 + 0.75)
F(P, "rtable", 22.55, 6.5, 23.2, 7.15); F(P, "rtable", 24.45, 4.05, 25.1, 4.7)
WC(P, 0.20, 17.98, "S"); LAV(P, 19.30, 1.55, "W", w=0.50)
F(P, "cistern", 0.55, 0.45, 3.25, 3.05); F(P, "pump", 3.55, 0.45, 4.45, 1.05); F(P, "pump", 3.55, 1.20, 4.45, 1.80); F(P, "hyd", 3.70, 2.25, 4.40, 2.95)
for k in range(3): F(P, "bin", 10.55 + k * 0.72, 4.32, 11.20 + k * 0.72, 4.97)
F(P, "meters", 14.42, 8.75, 14.62, 9.85); F(P, "mail", 15.70, 6.4, 15.88, 7.6)
for i, x0 in enumerate(BOD_X): F(P, "shelf", (x0 if i else 0.72) + 0.05, 4.22, x0 + _BW - 0.05, 4.57)
F(P, "moto", 6.52, 7.2, 7.32, 9.1); F(P, "bikes", 6.48, 9.7, 7.40, 11.4, wall=True)
# --- Azotea
F(Z, "dtable", 19.2, 1.35, 21.4, 2.25); F(Z, "grill", 22.6, 0.45, 24.2, 1.05, back="N"); F(Z, "sofa", 18.4, 6.3, 20.4, 7.2, back="S")
F(Z, "ctable", 19.0, 5.2, 20.0, 5.7); F(Z, "lounger", 21.2, 4.7, 21.9, 6.6, head="N")
F(Z, "tank", 1.2, 5.2, 2.9, 6.9); F(Z, "tank", 1.2, 7.3, 2.9, 9.0)
for k in range(4): F(Z, "solar", 0.9 + (k % 2) * 2.15, 0.6 + (k // 2) * 1.25, 2.9 + (k % 2) * 2.15, 1.65 + (k // 2) * 1.25)
F(Z, "pila", 8.3, 4.15, 9.0, 4.70); F(Z, "pila", 9.2, 4.15, 9.9, 4.70)
for k in range(5): F(Z, "line", 6.0, 6.2 + k * 0.55, 10.3, 6.22 + k * 0.55)

FIXED = ("counter", "sink", "stove", "fridge", "stack", "pila", "heater", "wc", "lav", "shower", "duct", "cistern", "pump", "hyd", "meters", "tank", "solar")

# ------------------------------------------------------------------ acabados por clase de ambiente
ACAB = {"liv": ("Porcelanato 60 × 60 rectificado", "Repello, afinado y pintura látex", "Tabla yeso a 2.50"),
        "bed": ("Porcelanato 60 × 60 símil madera", "Repello, afinado y pintura látex", "Tabla yeso a 2.50"),
        "wet": ("Cerámica antideslizante 30 × 30", "Cerámica 30 × 60 a 2.10 m; pintura epóxica arriba", "Tabla yeso resistente a la humedad a 2.40"),
        "circ": ("Porcelanato 60 × 60", "Repello, afinado y pintura látex", "Tabla yeso a 2.40"),
        "gal": ("Concreto estampado antideslizante", "Repello y pintura para exterior", "Losa vista pintada"),
        "stair": ("Concreto martelinado con nariz antideslizante", "Repello y pintura para exterior", "Losa vista pintada"),
        "park": ("Concreto escobillado f'c 210, juntas a 3.00 m", "Columnas y muros pintados, zócalo de protección", "Losa vista pintada"),
        "serv": ("Concreto pulido", "Repello y pintura látex", "Losa vista"),
        "com": ("Porcelanato 60 × 60 de alto tránsito", "Repello, afinado y pintura; enchape en zona de cocina", "Losa vista o cielo del inquilino"),
        "terr": ("Concreto estampado antideslizante", "Repello y pintura para exterior", "Losa vista pintada o pérgola"),
        "green": ("Grama y arbustos sobre suelo natural", "Muro de colindancia repellado y pintado", "A cielo abierto"),
        "void": ("—", "Muros repellados y pintados", "A cielo abierto")}

# ------------------------------------------------------------------ verificaciones
def checks():
    errs = []
    for lv, rs in rooms.items():
        for r in rs:
            g = r["g"]
            if g.is_empty: errs.append(f"{lv}/{r['code']} vacío"); continue
            if g.difference(LOT.buffer(1e-6)).area > 1e-6: errs.append(f"{lv}/{r['code']} sale del lote")
            if g.geom_type != "Polygon": errs.append(f"{lv}/{r['code']} no es un solo polígono ({g.geom_type})")
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                ov = a["g"].intersection(b["g"]).area
                if ov > 1e-6: errs.append(f"{lv}: {a['code']} y {b['code']} se traslapan {ov:.3f} m²")
    for nm, g, acc in STALLS:
        if g.difference(PARK.buffer(1e-6)).area > 1e-6: errs.append(f"plaza {nm} sale del estacionamiento o del lote")
        w, h = g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]
        if w < (3.5 if acc else 2.5) - 1e-9 or h < 5.0 - 1e-9: errs.append(f"plaza {nm} menor que la norma ({w:.2f} × {h:.2f})")
    for c in COLS:
        cp = c["g"]; nm_ = f"{c['eje']}-{c['n']}"
        if cp.difference(LOT).area > 1e-6: errs.append(f"columna {nm_} sale del lote ({cp.difference(LOT).area:.3f} m²)")
        for nm, g, acc in STALLS:
            if cp.intersection(g).area > 1e-6: errs.append(f"columna {nm_} dentro de la plaza {nm}")
        if cp.intersection(MOTOS.buffer(-0.01)).area > 1e-6 or cp.intersection(LOBBY.buffer(-0.19)).area > 1e-6: errs.append(f"columna {nm_} estorba motos o acceso")
        if cp.intersection(STAIRB).area > 0.06: errs.append(f"columna {nm_} invade la escalera")
        for d in DOORS:
            if cp.intersection(d["gap"]).area > 1e-6 or cp.intersection(d["sweep"]).area > 0.02: errs.append(f"columna {nm_} choca con puerta {d['tipo']} ({d['lv']})")
        for w_ in WINDOWS:
            if cp.intersection(w_["gap"]).area > 1e-4: errs.append(f"columna {nm_} choca con ventana {w_['tag']} ({w_['lv']})")
        for lv_, g_, k_ in OPENINGS:
            if cp.intersection(g_).area > 1e-6: errs.append(f"columna {nm_} choca con un paso ({lv_})")
    cw, ch = CT[2] - CT[0], CT[3] - CT[1]
    if min(cw, ch) < 3.35 - 1e-9: errs.append("patio menor de 3.35 m")
    if GA[3] - GA[1] < 1.20 - 1e-9: errs.append("galería menor de 1.20 m")
    for k, s in STAIR.items():
        H = H_PB if k == "PB" else H_T
        if abs((s["r1"] + s["r2"]) * RISER - H) > 1e-6: errs.append(f"escalera {k}: contrahuellas no suman el entrepiso")
        if abs((X_LAND_E - s["x1a"]) - (s["r1"] - 1) * TREAD) > 1e-6: errs.append(f"escalera {k}: tramo 1 mal trazado")
        if (X_LAND_E - s["x2b"]) < (s["r2"] - 1) * TREAD - 1e-6: errs.append(f"escalera {k}: tramo 2 no cabe")
    if RISER > 0.17 + 1e-9 or TREAD < 0.29 - 1e-9: errs.append("escalera fuera de 17/29")
    if ST[2] - X_LAND_E < LAND - 1e-9: errs.append("descanso oriente menor de 1.20")
    # ambientes habitables: ventana a calle o patio y dimensiones mínimas de dormitorio
    for r in rooms[T]:
        if r["hab"]:
            if not any(w["lv"] == T and w["host"] in ("calle", "patio") and w["sub"].distance(r["g"]) < 0.26 for w in WINDOWS): errs.append(f"{r['code']} {r['name']} sin ventana a calle o patio")
            if r["cls"] == "bed":
                mrr = r["g"].minimum_rotated_rectangle; xs, ys_ = mrr.exterior.coords.xy
                e1 = math.hypot(xs[1] - xs[0], ys_[1] - ys_[0]); e2 = math.hypot(xs[2] - xs[1], ys_[2] - ys_[1])
                if r["g"].area < 9.0: errs.append(f"{r['code']} dormitorio menor de 9 m²")
                if min(e1, e2) < 2.70: errs.append(f"{r['code']} dormitorio con lado menor de 2.70")
    for w in WINDOWS:
        if w["host"] == "calle" and (w["sub"].distance(LineString([P_NW, P_NE])) < 0.5 and w["sub"].centroid.x < 25.0): errs.append("ventana sobre el lindero norte")
        if w["host"] == "calle" and w["sub"].distance(WEST) < 0.3: errs.append("ventana sobre el lindero poniente")
    # puertas sobre muro; mobiliario dentro de su ambiente, sin traslapes y fuera del giro de las puertas
    for lv in (T, P, Z):
        clear = unary_union([r["g"] for r in rooms[lv]]); walls = LOT.difference(clear)
        for d in DOORS:
            if d["lv"] != lv: continue
            if d["gap"].intersection(walls).area < 0.85 * d["gap"].area: errs.append(f"puerta {d['tipo']} en {lv} ({d['mid'][0]:.2f}, {YT - d['mid'][1]:.2f}) no está sobre muro")
            if d["sweep"].difference(clear.buffer(0.02)).area > 0.01: errs.append(f"puerta {d['tipo']} en {lv} ({d['mid'][0]:.2f}) abate sobre un muro")
        fs = [f for f in FURN[lv] if f["t"] not in ("duct", "line", "solar")]
        for i, f in enumerate(fs):
            g = f["g"]
            host = [r for r in rooms[lv] if r["g"].buffer(0.02).contains(g)]
            if not host: errs.append(f"{lv}: {f['t']} en ({g.centroid.x:.2f}, {YT - g.centroid.y:.2f}) no cabe en un ambiente")
            for d in DOORS:
                if d["lv"] == lv and g.intersection(d["sweep"]).area > 0.004: errs.append(f"{lv}: {f['t']} en ({g.centroid.x:.2f}, {YT - g.centroid.y:.2f}) invade el giro de {d['tipo']}")
            for lv_, g_, k_ in OPENINGS:
                if lv_ == lv and g.intersection(g_.buffer(0.35)).area > 0.004: errs.append(f"{lv}: {f['t']} en ({g.centroid.x:.2f}, {YT - g.centroid.y:.2f}) tapa un paso")
            if lv in (T, P) and f["t"] not in ("cistern", "counter"):          # las mesas de cocina se construyen alrededor de la columna
                for c in COLS:
                    ov = g.intersection(c["g"]).area
                    if ov > (0.16 if f["t"] == "shower" else 0.004): errs.append(f"{lv}: {f['t']} en ({g.centroid.x:.2f}, {YT - g.centroid.y:.2f}) choca con la columna {c['eje']}-{c['n']}")
            for f2 in fs[i + 1:]:
                if {f["t"], f2["t"]} <= {"counter", "sink", "stove"} or "counter" in (f["t"], f2["t"]) and {f["t"], f2["t"]} & {"sink", "stove", "fridge"}: continue
                if {f["t"], f2["t"]} == {"cistern", "pump"}: continue
                if g.intersection(f2["g"]).area > 0.004: errs.append(f"{lv}: {f['t']} y {f2['t']} se traslapan en ({g.centroid.x:.2f}, {YT - g.centroid.y:.2f})")
    return errs

def info():
    u = {}
    for r in rooms[T]:
        if r["unit"]: u[r["unit"]] = u.get(r["unit"], 0.0) + r["g"].area
    A = lambda lv, code: room(lv, code)["g"].area
    d = dict(lot=LOT.area, perim=LOT.length, units=u, court=COURT.area, void=VOID.area, garden=GARDEN.area,
             huella=LOT.area - B(CT[0], 0, CT[2], CT[3]).area, local=LOCAL.area + LBATH.area, terr=TERR.area, park=PARK.area,
             acceso=LOBBY.area + VEST.area, bodegas=sum(A(P, f"S{i}") for i in range(1, 6)), basura=A(P, "S6"), bombas=A(P, "S7"),
             galesc=A(T, "P2") + A(T, "P3"), rterr=A(Z, "Z3"), rtend=A(Z, "Z2"), rtec=A(Z, "Z1"))
    d["util"] = 2 * sum(u.values()); d["constr"] = 3 * d["huella"]
    return d

if __name__ == "__main__":
    e = checks()
    print("OBSERVACIONES:", e if e else "ninguna")
    for k, v in info().items(): print(f"  {k}: {v}")
    print("  lados:", {k: round(v, 2) for k, v in SIDES.items()}, "| azimut +Y:", round(AZ_NORTE, 2))
    for lv in (P, T):
        walls = LOT.difference(unary_union([r["g"] for r in rooms[lv]]))
        ex = [f"{c['eje']}-{c['n']}" for c in COLS if c["g"].intersection(walls).area < 0.3 * c["g"].area]
        print(f"  columnas exentas en {lv}:", ex)
    print("  ventanas:", sorted({(w['tag'], w['kind'], w['Lr']) for w in WINDOWS}))
