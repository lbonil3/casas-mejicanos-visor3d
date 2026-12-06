"""Modelo 3D de marcos (OpenSeesPy) del edificio de 4 apartamentos, Rev. E — análisis PRELIMINAR.
Unidades: t, m, s.  Geometría tomada de m.py (misma fuente que los planos)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import rutas
import sys, math, json
import m, se
import numpy as np
from shapely.geometry import Point, LineString, Polygon, box
import openseespy.opensees as ops

G = 9.81
# ------------------------------------------------------------------ materiales y secciones
FC = 210.0                                   # kg/cm²
E_C = 15100 * math.sqrt(FC) * 10.0           # t/m²  (1 kg/cm² = 10 t/m²)
G_C = E_C / 2.3
GAMMA = 2.4                                  # t/m³

def params(variant="base"):
    """Secciones por variante (para iterar)."""
    P = dict(col=(0.40, 0.40), v1=(0.25, 0.45), v2=(0.25, 0.50), va=(0.30, 0.40),
             icr_col=0.70, icr_beam=0.35, long_extra=set(), bars=(8, 1.905), walls=[], icr_wall=0.50)
    if variant == "c45_v30x50":
        P.update(col=(0.45, 0.45), v1=(0.30, 0.50), v2=(0.30, 0.55), bars=(12, 1.905))
    if variant == "c50_v30x55":
        P.update(col=(0.50, 0.50), v1=(0.30, 0.55), v2=(0.30, 0.60), bars=(12, 1.905))
    if variant == "c50_v30x50":
        P.update(col=(0.50, 0.50), v1=(0.30, 0.50), v2=(0.30, 0.55), bars=(12, 1.905))
    if variant == "c45_v30x55":
        P.update(col=(0.45, 0.45), v1=(0.30, 0.55), v2=(0.30, 0.60), bars=(12, 1.905))
    if variant == "c45_v30x50_b7":
        P.update(col=(0.45, 0.45), v1=(0.30, 0.50), v2=(0.30, 0.55), bars=(12, 2.222))
    if variant == "c50_v30x50_b7":
        P.update(col=(0.50, 0.50), v1=(0.30, 0.50), v2=(0.30, 0.55), bars=(12, 2.222))
    if variant.startswith("dual"):
        # muros de concreto en Y sobre los ejes 4 y 5, entre la puerta (y 2.50) y la columna B (cara 6.35)
        W_ = [(11.55, 2.65, 6.35, 0.20), (14.45, 2.65, 6.35, 0.20)]
        P.update(walls=W_, v1=(0.30, 0.45), v2=(0.30, 0.50))
        if variant == "dual_c40_8":  P.update(col=(0.40, 0.40), bars=(8, 1.905))
        if variant == "dual_c40_12": P.update(col=(0.40, 0.40), bars=(12, 1.905))
        if variant == "dual_c45_12": P.update(col=(0.45, 0.45), bars=(12, 1.905))
        if variant.startswith("dualP"):
            W_ = [(m.xw(4.5) + 0.19, 2.70, 6.30, 0.20), (21.70, 1.40, 5.40, 0.20)]     # muros en eje 1 (colindancia poniente) y eje 7
            P.update(walls=W_, col=(0.40, 0.40) if "c40" in variant else (0.45, 0.45), bars=(12, 2.222 if "b7" in variant else 1.905))
        if variant == "dual_c40_12_t25": P.update(col=(0.40, 0.40), bars=(12, 1.905), walls=[(x, a, b, 0.25) for x, a, b, t in W_])
    if variant.startswith("rect"):
        bx, hy = {"rect40x55": (0.40, 0.55), "rect40x60": (0.40, 0.60), "rect45x55": (0.45, 0.55)}[variant.split("_")[0]]
        P.update(col=(bx, hy), v1=(0.30, 0.50), v2=(0.30, 0.55), bars=(12, 2.222 if "b7" in variant else 1.905))
    if variant == "vigas30x55":
        P.update(v1=(0.30, 0.55), v2=(0.30, 0.60))
    if variant == "vigas30x55_col45":
        P.update(v1=(0.30, 0.55), v2=(0.30, 0.60), col=(0.45, 0.45))
    if variant == "vigas30x50":
        P.update(v1=(0.30, 0.50), v2=(0.30, 0.55))
    return P

# ------------------------------------------------------------------ cargas (servicio, t/m² y t/m)
D_ENT, D_AZ = 0.585, 0.485                   # E-01 (incluye 0.15 de divisiones en entrepiso)
L_APT, L_COM, L_AZ = 0.17, 0.35, 0.35
W_MURO = 0.22                                # bloque 15 cm + repellos, t/m²
H_MURO = 3.0 - 0.45                          # altura libre entre losas
F_VANOS = 0.85                               # descuento medio por vanos
H_PRETIL = m.Z_PRETIL - 9.0
LEVELS = [3.0, 6.0, 9.0]
Z_BASE, Z_VA = -1.10, -0.20                  # cara superior de zapata (empotramiento) y vigas de amarre

def long_pairs():
    L = set(se.LONG) | {("B7", "B8"), ("C7", "C8")}    # Rev. E: claros de 4.7–5.0 m → V-2
    return L

def joist_dir(x, y):
    """Dirección de viguetas: franja sur E-O (L-1); alas norte A y B N-S (L-2)."""
    if y > 6.70 and (x < m.PATIO_X0 + 0.05 or x > m.PATIO_X1 - 0.05): return "y"
    return "x"

def build(variant="base", with_mass=True):
    P = params(variant)
    ops.wipe(); ops.model("basic", "-ndm", 3, "-ndf", 6)
    cols = m.COLUMNS
    C = {c["id"]: (c["x"], c["y"]) for c in cols}
    tag = [0]
    def node(x, y, z):
        tag[0] += 1; ops.node(tag[0], x, y, z); return tag[0]
    N = {}                                   # (col, z) -> node
    for c in cols:
        for z in [Z_BASE, Z_VA] + LEVELS:
            N[(c["id"], z)] = node(c["x"], c["y"], z)
        ops.fix(N[(c["id"], Z_BASE)], 1, 1, 1, 1, 1, 1)
    ops.geomTransf("Linear", 1, 1.0, 0.0, 0.0)       # columnas (vertical)
    ops.geomTransf("Linear", 2, 0.0, 0.0, 1.0)       # vigas (horizontal): eje local z = vertical
    b, h = P["col"]; A = b * h; J = 0.2 * min(b, h) ** 3 * max(b, h)
    Icy = P["icr_col"] * h * b ** 3 / 12      # flexión en X (eje local y = Y global): peralte b (dimensión en X)
    Icz = P["icr_col"] * b * h ** 3 / 12      # flexión en Y (eje local z = X global): peralte h (dimensión en Y)
    ELE = {"col": [], "beam": []}; et = [0]
    def ele(i, j, A_, Iy, Iz, J_, tr):
        et[0] += 1; ops.element("elasticBeamColumn", et[0], i, j, A_, E_C, G_C, J_, Iy, Iz, tr); return et[0]
    zs = [Z_BASE, Z_VA] + LEVELS
    for c in cols:
        for z0, z1 in zip(zs[:-1], zs[1:]):
            e = ele(N[(c["id"], z0)], N[(c["id"], z1)], A, Icy, Icz, J, 1)
            ELE["col"].append(dict(tag=e, col=c["id"], z0=z0, z1=z1))
    # vigas subdivididas
    LP = long_pairs()
    BEAMS = []
    beamlines = [(a, bb, pa, pb) for a, bb, pa, pb in m.beam_lines()]
    for z in [Z_VA] + LEVELS:
        lines = beamlines + ([(a, bb, pa, pb) for a, bb, pa, pb in se.straps() if not any({a, bb} == {x[0], x[1]} for x in beamlines)] if z == Z_VA else [])
        for a, bb, pa, pb in lines:
            if z == Z_VA: sec = P["va"]; kind = "VA"
            else:
                isl = (a, bb) in LP or (bb, a) in LP
                sec = P["v2"] if isl else P["v1"]; kind = "V-2" if isl else "V-1"
            Lb = math.dist(pa, pb); n = max(2, int(round(Lb / 0.5)))
            ids = [N[(a, z)]]
            for k in range(1, n):
                t = k / n; ids.append(node(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, z))
            ids.append(N[(bb, z)])
            bw, hb = sec; Ab = bw * hb; Iy = P["icr_beam"] * bw * hb ** 3 / 12; Iz = P["icr_beam"] * hb * bw ** 3 / 12; Jb = 0.1 * bw ** 3 * hb
            etags = [ele(i, j, Ab, Iy, Iz, Jb, 2) for i, j in zip(ids[:-1], ids[1:])]
            BEAMS.append(dict(a=a, b=bb, z=z, pa=pa, pb=pb, L=Lb, nodes=ids, eles=etags, sec=sec, kind=kind))
    ELE["beam"] = BEAMS
    WALLS = []
    for k, (wx, wy0, wy1, wt) in enumerate(P["walls"]):
        Lw = wy1 - wy0; ym = (wy0 + wy1) / 2
        ids = []
        for z in zs:
            nd = node(wx, ym, z); ids.append(nd)
        ops.fix(ids[0], 1, 1, 1, 1, 1, 1)
        Aw = wt * Lw; Iz = P["icr_wall"] * wt * Lw ** 3 / 12; Iy = P["icr_wall"] * Lw * wt ** 3 / 12; Jw = Lw * wt ** 3 / 3
        etags = []
        for i, j in zip(ids[:-1], ids[1:]):
            et[0] += 1
            ops.element("ElasticTimoshenkoBeam", et[0], i, j, E_C, G_C, Aw, Jw, Iy, Iz, 5 / 6 * Aw, 5 / 6 * Aw, 1)
            etags.append(et[0])
        WALLS.append(dict(name=f"M-{k + 1}", x=wx, y0=wy0, y1=wy1, t=wt, L=Lw, nodes=ids, eles=etags, zs=list(zs)))
    ELE["wall"] = WALLS
    return dict(P=P, N=N, ELE=ELE, BEAMS=BEAMS, C=C, ntag=tag, variant=variant, WALLS=WALLS)

# ------------------------------------------------------------------ cargas gravitacionales a nodos de vigas (losa en una dirección)
def slab_poly(z): return m.FLOOR
_SLAB_CACHE = {}
def slab_loads(M, case):
    """Losa → nodos de vigas (una dirección, regla de la palanca). Se guarda en caché (depende solo de la geometría)."""
    import os, pickle
    key = rutas.estr(f"slab_{case}.pkl")
    if case in _SLAB_CACHE: return _SLAB_CACHE[case]
    if os.path.exists(key): _SLAB_CACHE[case] = pickle.load(open(key, "rb")); return _SLAB_CACHE[case]
    out = {}
    def add(n, f): out[n] = out.get(n, 0.0) + f
    step = 0.20
    for z in LEVELS:
        beams = [bm for bm in M["BEAMS"] if bm["z"] == z]
        segs = [(bm, LineString([bm["pa"], bm["pb"]])) for bm in beams]
        poly = slab_poly(z)
        x0, y0, x1, y1 = poly.bounds
        for x in np.arange(x0 + step / 2, x1, step):
            for y in np.arange(y0 + step / 2, y1, step):
                p = Point(x, y)
                if not poly.contains(p): continue
                if z == 9.0: q = D_AZ if case == "D" else L_AZ
                else:
                    if case == "D": q = D_ENT
                    else: q = L_COM if (11.55 <= x <= 14.45 and y <= 6.75) else L_APT
                F = q * step * step
                d = joist_dir(x, y)
                ray = LineString([(x - 40, y), (x + 40, y)]) if d == "x" else LineString([(x, y - 40), (x, y + 40)])
                hits = []
                for bm, s_ in segs:
                    I = ray.intersection(s_)
                    if I.is_empty or I.geom_type != "Point": continue
                    t = (I.x - x) if d == "x" else (I.y - y)
                    hits.append((t, bm, I))
                neg = [h for h in hits if h[0] <= 0]; pos = [h for h in hits if h[0] > 0]
                hn = max(neg, key=lambda h: h[0]) if neg else None; hp = min(pos, key=lambda h: h[0]) if pos else None
                if hn and hp:
                    a, bb = -hn[0], hp[0]; tgt = [(hn, bb / (a + bb)), (hp, a / (a + bb))]
                elif hn or hp: tgt = [((hn or hp), 1.0)]
                else:
                    bm, s_ = min(segs, key=lambda s: s[1].distance(p)); tgt = [((0, bm, s_.interpolate(s_.project(p))), 1.0)]
                for (t, bm, I), w in tgt:
                    s = LineString([bm["pa"], bm["pb"]]).project(I) / bm["L"]
                    k = int(round(s * (len(bm["nodes"]) - 1)))
                    add(bm["nodes"][k], -F * w)
    _SLAB_CACHE[case] = out; pickle.dump(out, open(key, "wb"))
    return out

def gravity_nodal(M, case):
    """Devuelve {nodo: Fz(t)} para 'D' o 'L' (servicio)."""
    out = dict(slab_loads(M, case))
    def add(n, f): out[n] = out.get(n, 0.0) + f
    if case == "L": return out
    ext = m.FLOOR.exterior
    for z in LEVELS:
        for bm in [bm for bm in M["BEAMS"] if bm["z"] == z]:
            seg = LineString([bm["pa"], bm["pb"]])
            on_edge = seg.distance(ext) < 0.45 and seg.centroid.distance(ext) < 0.45
            wl = (W_MURO * H_MURO * F_VANOS if z < 9.0 else W_MURO * H_PRETIL) if on_edge else 0.0
            bw, hb = bm["sec"]; wl += bw * (hb - 0.25) * GAMMA
            n = len(bm["nodes"]); dl = bm["L"] / (n - 1)
            for k, nd in enumerate(bm["nodes"]): add(nd, -wl * dl * (0.5 if k in (0, n - 1) else 1.0))
    b, h = M["P"]["col"]; wc = b * h * GAMMA
    zs = [Z_BASE, Z_VA] + LEVELS
    for cid in M["C"]:
        for z0, z1 in zip(zs[:-1], zs[1:]):
            Wc = wc * (z1 - z0); add(M["N"][(cid, z0)], -Wc / 2); add(M["N"][(cid, z1)], -Wc / 2)
    for bm in [bb for bb in M["BEAMS"] if bb["z"] == Z_VA]:
        bw, hb = bm["sec"]; wl = bw * hb * GAMMA; n = len(bm["nodes"]); dl = bm["L"] / (n - 1)
        for k, nd in enumerate(bm["nodes"]): add(nd, -wl * dl * (0.5 if k in (0, n - 1) else 1.0))
    for w in M.get("WALLS", []):
        for (z0, z1), i, j in zip(zip(w["zs"][:-1], w["zs"][1:]), w["nodes"][:-1], w["nodes"][1:]):
            Ww = w["t"] * w["L"] * (z1 - z0) * GAMMA; add(i, -Ww / 2); add(j, -Ww / 2)
    return out

def level_of(M, nd):
    return round(ops.nodeCoord(nd, 3), 3)

def masses(M, D, L):
    """Peso sísmico W = D + 0.25 L por nivel, centro de masa y momento polar."""
    lv = {}
    for nd, f in D.items():
        z = level_of(M, nd)
        if z not in LEVELS: continue
        x, y = ops.nodeCoord(nd, 1), ops.nodeCoord(nd, 2)
        w = -f + 0.25 * (-L.get(nd, 0.0))
        d = lv.setdefault(z, dict(W=0.0, Sx=0.0, Sy=0.0, pts=[]))
        d["W"] += w; d["Sx"] += w * x; d["Sy"] += w * y; d["pts"].append((x, y, w))
    for z, d in lv.items():
        d["cx"], d["cy"] = d["Sx"] / d["W"], d["Sy"] / d["W"]
        # inercia polar: distribuida como la planta (área) alrededor del CM
        poly = m.FLOOR
        Ip = polar_inertia(poly, d["cx"], d["cy"])
        d["Jm"] = d["W"] / G * Ip / poly.area
    return lv

def polar_inertia(poly, cx, cy, step=0.1):
    x0, y0, x1, y1 = poly.bounds; s = 0.0
    for x in np.arange(x0 + step / 2, x1, step):
        for y in np.arange(y0 + step / 2, y1, step):
            if poly.contains(Point(x, y)): s += ((x - cx) ** 2 + (y - cy) ** 2) * step * step
    return s

def add_diaphragms(M, lv):
    master = {}
    for z in LEVELS:
        d = lv[z]
        mn = M["ntag"][0] + 1; M["ntag"][0] = mn
        ops.node(mn, d["cx"], d["cy"], z)
        ops.fix(mn, 0, 0, 1, 1, 1, 0)
        ops.mass(mn, d["W"] / G, d["W"] / G, 0.0, 0.0, 0.0, d["Jm"])
        slaves = [nd for nd in ops.getNodeTags() if nd != mn and abs(ops.nodeCoord(nd, 3) - z) < 1e-6]
        ops.rigidDiaphragm(3, mn, *slaves)
        master[z] = mn
    M["master"] = master
    return master
