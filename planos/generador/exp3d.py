"""Exporta el modelo (m.py) a JSON para el visor 3D / AR (apts2.js), con la secuencia de construcción detallada.
Coordenadas de plano (x, y, z). Cada elemento lleva una unidad de animación 'u' y un tipo 'k'.
Los elementos de obra (excavaciones, armaduras, puntales, andamios, camión, obreros…) van en el grupo 'cv',
que solo se construye para la variante animada."""
import rutas
import json, math, sys, itertools, zlib
import m, mep, furn3d
from shapely.geometry import Polygon, MultiPolygon, LineString, box, Point
from shapely.ops import unary_union

OUT = {"pb": [], "n1": [], "n2": [], "roof": [], "cv": []}
GK = {"PB": "pb", "N1": "n1", "N2": "n2"}
CNT = itertools.count()
GROUND = -0.15            # terreno natural = cara inferior del firme de PB
SOIL = -3.60              # fondo del bloque de terreno (corte de la maqueta animada)
STRIP = 1.25              # ancho de las franjas de colado de losas

def _u(tags):
    u = tags.get("u")
    if u and u.endswith("*"): tags["u"] = u[:-1] + str(next(CNT))
    return tags

def polys(g):
    if g is None or g.is_empty: return []
    if isinstance(g, Polygon): return [g] if g.area > 1e-5 else []
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon) and p.area > 1e-5]

def cells(g, w):
    minx, miny, maxx, maxy = g.bounds; out = []
    for i in range(math.floor(minx / w), math.floor(maxx / w) + 1):
        for j in range(math.floor(miny / w), math.floor(maxy / w) + 1):
            c = g.intersection(box(i * w, j * w, (i + 1) * w, (j + 1) * w))
            if not c.is_empty: out.append(c)
    return out

def xstrips(g, w=STRIP):
    minx, _, maxx, _ = g.bounds; out = []
    for i in range(math.floor(minx / w), math.floor(maxx / w) + 1):
        c = g.intersection(box(i * w, -60, (i + 1) * w, 60))
        if not c.is_empty: out.append((i, c))
    return out

def prism(grp, g, z0, z1, mat, chunk=None, **tags):
    for gg in (cells(g, chunk) if chunk else [g]):
        for p in polys(gg.buffer(0)):
            if z1 - z0 < 1e-3: continue
            ext = [[round(x, 4), round(y, 4)] for x, y in list(p.exterior.coords)[:-1]]
            holes = [[[round(x, 4), round(y, 4)] for x, y in list(h.coords)[:-1]] for h in p.interiors]
            OUT[grp].append(dict(t="prism", p=ext, h=holes, z0=round(z0, 4), z1=round(z1, 4), m=mat, **_u(dict(tags))))

def polyz(grp, pts, zb, mat, **tags):
    OUT[grp].append(dict(t="polyz", p=[[round(x, 4), round(y, 4), round(z, 4)] for x, y, z in pts], zb=round(zb, 4), m=mat, **_u(dict(tags))))

def bx(grp, x0, y0, z0, x1, y1, z1, mat, **tags):
    OUT[grp].append(dict(t="box", a=[round(min(x0, x1), 4), round(min(y0, y1), 4), round(min(z0, z1), 4), round(max(x0, x1), 4), round(max(y0, y1), 4), round(max(z0, z1), 4)], m=mat, **_u(dict(tags))))

def seg(grp, p, q, t, z0, z1, mat, **tags):
    OUT[grp].append(dict(t="seg", p=[round(p[0], 4), round(p[1], 4)], q=[round(q[0], 4), round(q[1], 4)], w=t, z0=round(z0, 4), z1=round(z1, 4), m=mat, **_u(dict(tags))))

def beam3(grp, p, q, w, h, mat, **tags):
    OUT[grp].append(dict(t="beam", p=[round(v, 4) for v in p], q=[round(v, 4) for v in q], w=w, h=h, m=mat, **_u(dict(tags))))

def cyl(grp, x, y, z0, r, h, mat, r2=None, **tags):
    d = dict(t="cyl", c=[round(x, 4), round(y, 4)], z0=round(z0, 4), r=r, h=h, m=mat, **_u(dict(tags)))
    if r2 is not None: d["r2"] = r2
    OUT[grp].append(d)

def cylx(grp, x0, x1, y, z, r, mat, **tags):
    OUT[grp].append(dict(t="cylx", x0=round(x0, 4), x1=round(x1, 4), y=round(y, 4), z=round(z, 4), r=r, m=mat, **_u(dict(tags))))

def cyly(grp, x, y0, y1, z, r, mat, **tags):
    OUT[grp].append(dict(t="cyly", x=round(x, 4), y0=round(y0, 4), y1=round(y1, 4), z=round(z, 4), r=r, m=mat, **_u(dict(tags))))

TOP = {"PB": 2.75, "N1": 5.75, "N2": None}

def host_P(o):
    h = o["host"]
    if h[0] in m.EDGES:
        e = m.EDGES[h[0]]; n = e["n"]
        return (lambda u, off: (m.edge_point(h[0], u)[0] + n[0] * off, m.edge_point(h[0], u)[1] + n[1] * off)), n, m.T_EXT
    if h[0] == "X": x0 = h[1]; return (lambda u, off: (x0 + off - m.T_INT / 2, u)), (1.0, 0.0), m.T_INT
    y0 = h[1]; return (lambda u, off: (u, y0 + off - m.T_INT / 2)), (0.0, 1.0), m.T_INT

# ------------------------------------------------------------------ muros con vanos (en tramos de 2.4 m para que suban como en obra)
WALL_CHUNK = 2.4
def walls(level):
    g = GK[level]; z0 = m.LEVELS[level]
    ext_top = m.Z_PRETIL if level == "N2" else TOP[level]
    int_top = 8.75 if level == "N2" else TOP[level]
    W_ = dict(u=f"w:{level}:*", k="wall", lv=level, chunk=WALL_CHUNK)
    for kind, W, top, mat in (("ext", m.EXTRING, ext_top, "ext"), ("int", m.int_walls(level, with_doors=False), int_top, "wall")):
        ops = [o for o in m.openings(level) if ((o["host"][0] in m.EDGES) == (kind == "ext"))]
        cuts = [m.open_cut(o) for o in ops]
        full = W.difference(unary_union(cuts)) if cuts else W
        prism(g, full, m.Z_WALL_PB if level == "PB" else z0, top, mat, **W_)
        for o in ops:
            part = W.intersection(m.open_cut(o))
            zs_, zh_ = m.zb_open(o) if level == "PB" else (o["sill"], o["head"])
            if level == "PB": prism(g, part, m.Z_WALL_PB, zs_, mat, **W_)
            elif o["sill"] > 0: prism(g, part, z0, z0 + o["sill"], mat, **W_)
            hz = z0 + zh_
            if top - hz > 0.005: prism(g, part, hz, top, mat, **W_)
    if level != "PB":
        band = m.EXTRING.buffer(0.02, join_style=2).difference(m.INT)
        for i, c in xstrips(band): prism(g, c, z0 - 0.25, z0, "base", u=f"slab:{level}:{i}", k="slab", lv=level)

def openings3d(level):
    g = GK[level]; z0 = m.LEVELS[level]
    for o in m.openings(level):
        P, n, t = host_P(o)
        a, b = o["a"], o["b"]; zs, zh = (m.zb_open(o) if level == "PB" else (z0 + o["sill"], z0 + o["head"]))
        zd = zs if level == "PB" and o["kind"] in ("P", "CORT") else z0     # base de puertas y cortinas en PB
        U = dict(u=f"op:{level}:{o['tag']}:{a:.2f}", lv=level, acab=True)
        if o["kind"] == "V":
            U["k"] = "win"; c = t * 0.5
            seg(g, P(a, c), P(b, c), 0.012, zs + 0.03, zh - 0.03, "glass", **U)
            for zz in ((zs, zs + 0.04), (zh - 0.04, zh)): seg(g, P(a, c), P(b, c), 0.06, zz[0], zz[1], "alu", **U)
            nseg = max(2, round((b - a) / 0.9))
            for k in range(nseg + 1):
                u = a + (b - a) * k / nseg; uu = min(max(u - 0.02, a), b - 0.04)
                seg(g, P(uu, c), P(uu + 0.04, c), 0.06, zs, zh, "alu", **U)
            seg(g, P(a - 0.03, -0.02), P(b + 0.03, -0.02), 0.06, zs - 0.05, zs, "white", **U)
            if level == "PB" and o["tag"] in ("V-13", "V-14", "V-15"):          # Rev. L: reja de protección por fuera (barrotes de 1/2" @ 0.12)
                for zz in (zs + 0.06, zh - 0.08): seg(g, P(a + 0.02, -0.04), P(b - 0.02, -0.04), 0.02, zz, zz + 0.02, "black", **U)
                nb = max(2, round((b - a - 0.04) / 0.12))
                for k in range(nb + 1):
                    u = a + 0.02 + (b - a - 0.04) * k / nb
                    seg(g, P(u - 0.006, -0.04), P(u + 0.006, -0.04), 0.012, zs + 0.02, zh - 0.02, "black", **U)
            if o["tag"] in ("V-2", "V-5", "V-10") and level != "PB":
                seg(g, P(a, t + 0.02), P(b, t + 0.02), 0.012, z0 + 0.05, z0 + 1.0, "glass", **U)
                seg(g, P(a, t + 0.02), P(b, t + 0.02), 0.04, z0 + 0.98, z0 + 1.02, "steel", **U)
        elif o["kind"] == "P":
            U["k"] = "door"
            if o.get("dbl"):
                um = (a + b) / 2
                # Rev. L: dos hojas de vidrio con bisagra (antes era un vidrio fijo que no dejaba entrar caminando)
                sgn = 1 if o["side"] == "+" else -1; off = t if sgn > 0 else 0.0; odir = (n[0] * sgn, n[1] * sgn)
                for uh, uo in ((a + 0.03, um), (b - 0.03, um)):
                    H = P(uh, off); C = P(uo, off); L_ = math.hypot(C[0] - H[0], C[1] - H[1]) or 1.0
                    OUT[g].append(dict(t="door", h=[round(H[0], 4), round(H[1], 4)], c=[round((C[0] - H[0]) / L_, 5), round((C[1] - H[1]) / L_, 5)], o=[round(odir[0], 5), round(odir[1], 5)],
                                       w=round(abs(uo - uh) - 0.01, 4), z0=round(zd, 4), z1=round(zh - 0.05, 4), th=0.04, m="glass", open0=False, tag=o["tag"], **_u(dict(U))))
                for u in (a, b): seg(g, P(u - 0.025, t * 0.5), P(u + 0.025, t * 0.5), 0.05, z0, zh, "alu", **U)
                seg(g, P(a, t * 0.5), P(b, t * 0.5), 0.05, zh - 0.05, zh, "alu", **U)
                continue
            sgn = 1 if o["side"] == "+" else -1
            uh, uo = (a, b) if o["hinge"] == "a" else (b, a)
            off = t if sgn > 0 else 0.0
            H = P(uh, off); w = abs(b - a) - 0.02
            C = P(uo, off); L_ = math.hypot(C[0] - H[0], C[1] - H[1]) or 1.0
            cdir = ((C[0] - H[0]) / L_, (C[1] - H[1]) / L_); odir = (n[0] * sgn, n[1] * sgn)
            mat = {"P-5": "porton", "P-7": "porton", "P-8": "porton", "P-9": "porton", "P-11": "porton", "P-10": "glass"}.get(o["tag"], "door")
            # Rev. K: hoja de puerta con bisagra (el visor la abre y la cierra; el AR la deja en su estado inicial)
            OUT[g].append(dict(t="door", h=[round(H[0], 4), round(H[1], 4)], c=[round(cdir[0], 5), round(cdir[1], 5)], o=[round(odir[0], 5), round(odir[1], 5)],
                               w=round(w, 4), z0=round(zd, 4), z1=round(zh - 0.02, 4), th=0.04, m=mat, open0=o["tag"] in ("P-3", "P-4"), tag=o["tag"], **_u(dict(U))))
        elif o["kind"] == "CORT":
            open_ = o["note"].split()[0] in ("E-1", "E-2", "E-4")          # Rev. L: cortinas abiertas donde se modela un auto
            U["k"] = "cortopen" if open_ else "cort"
            if open_: seg(g, P(a, t * 0.55), P(b, t * 0.55), 0.30, zh - 0.32, zh, "porton", **U)
            else: seg(g, P(a, t * 0.55), P(b, t * 0.55), 0.03, zd, zh, "porton", **U)
            G2 = dict(U, u=U["u"] + ":guia", k="door")
            for u in (a, b): seg(g, P(u - 0.03, t * 0.55), P(u + 0.03, t * 0.55), 0.08, m.zpq(u) if level == "PB" else zd, zh, "black", **G2)
        elif o["kind"] == "RJ":
            U["k"] = "door"; seg(g, P(a, t * 0.5), P(b, t * 0.5), 0.05, zs, zh, "alu", **U)

# ------------------------------------------------------------------ estructura
def col_top(level, c):
    if c["id"].startswith("E"): return m.LEVELS[level] + 3.0 if level != "N2" else 7.60
    return m.LEVELS[level] + 3.0

def structure(level):
    g = GK[level]; z0 = m.LEVELS[level]
    for c in m.COLUMNS:
        bx(g, *m.col_poly(c).bounds[:2], m.Z_WALL_PB if level == "PB" else z0, *m.col_poly(c).bounds[2:], col_top(level, c), "concrete", u=f"c:{level}:{c['id']}", k="col", lv=level)
    for c in m.ST_COLS:
        bx(g, *m.col_poly(c).bounds[:2], z0, *m.col_poly(c).bounds[2:], col_top(level, c), "concrete", stair=True, u=f"c:{level}:{c['id']}", k="col", lv=level)
    if level == "PB":
        sp = {r["code"]: r["poly"] for r in m.room_polys("PB") if r["code"] in m.PQ_ROOMS or m.NPT_PB.get(r["code"], 0.0) > 0.0}          # Rev. L: bodegas, pasillo y basura sobre el piso inclinado
        FL_IN = m.FLOOR.buffer(-0.03, join_style=2)                       # Rev. L: el firme no asoma en la cara exterior de los muros
        rest = FL_IN.difference(unary_union([p_.buffer(0.08, join_style=2) for p_ in sp.values()]))
        for i, c in xstrips(rest): prism("pb", c, GROUND, 0.0, "concrete", u=f"slab:PB:{i}", k="slab", lv="PB")
        for kk, (code, p_) in enumerate(sp.items()):        # Rev. K: firmes de PB al nivel de cada local (estacionamientos con pendiente)
            q = p_.buffer(0.08, join_style=2).intersection(FL_IN).simplify(0.01)
            for pp in polys(q):
                pts = [(x, y, m.zfloor(x, y) if code not in m.PQ_ROOMS else m.zpq(x)) for x, y in list(pp.exterior.coords)[:-1]]
                polyz("pb", pts, min(GROUND, min(z for *_, z in pts) - 0.15), "concrete", u=f"slab:PB:{100 + kk}", k="slab", lv="PB")
        # franja de acceso (retiro frontal y oriente) entre la acera con pendiente y los pisos
        xs = [m.xl(0.0) + 0.0] + [x for x in range(1, 22)] + [21.70]
        xs = sorted(set([0.0] + [float(x) for x in range(1, 22)] + [11.55, 14.45, 21.70]))
        zin = m.zin
        for x0_, x1_ in zip(xs[:-1], xs[1:]):
            xb0 = max(x0_, m.xl(1.0))
            polyz("pb", [(x0_, 0.0, m.acera(x0_)), (x1_, 0.0, m.acera(x1_)), (x1_, 1.0, zin(x1_ - 1e-6)), (xb0, 1.0, zin(xb0 + 1e-6))], -1.0, "sidewalk", u=f"site:front:{len([1 for it in OUT['pb'] if str(it.get('u', '')).startswith('site:front:')])}", k="site")
        ZS, ZA = m.Z_EXT_C, m.acera(26.11)          # Rev. L: terreno exterior junto al apto. C (−0.45)
        T_ = lambda x_, y_: m.terrain(x_, y_) + 0.03          # Rev. K: la acera de la Av. Santiago sube 3 % al norte
        polyz("pb", [(21.70, 0.0, m.acera(21.70)), (26.11, 0.0, m.acera(26.11)), (m.xle(1.0), 1.0, T_(m.xle(1.0), 1.0)), (21.70, 1.0, ZS)], -1.0, "sidewalk", u=f"site:front:{len([1 for it in OUT['pb'] if str(it.get('u', '')).startswith('site:front:')])}", k="site")
        GC = m.GRADAS_C                                                 # Rev. L: 3 gradas de la puerta P-9 (2 huellas en el retiro + umbral)
        for (ya, yb_, zt_) in zip(GC["y"][:-1], GC["y"][1:], GC["z"][1:]):
            bx("pb", GC["x0"], ya, -0.90, GC["x1"], yb_ + (0.02 if yb_ >= 1.0 else 0.0), zt_, "concrete", u=f"site:front:{len([1 for it in OUT['pb'] if str(it.get('u', '')).startswith('site:front:')])}", k="site")
        och = [(m.xle(1.0), 1.0, T_(m.xle(1.0), 1.0)), (m.xle(m.OCH_B[1]), m.OCH_B[1], T_(m.xle(m.OCH_B[1]), m.OCH_B[1])), m.OCH_B + (ZS,), m.OCH_A + (ZS,)]
        polyz("pb", och, -1.0, "sidewalk", u=f"site:front:{len([1 for it in OUT['pb'] if str(it.get('u', '')).startswith('site:front:')])}", k="site")
        polyz("pb", [(m.xle(m.OCH_B[1]), m.OCH_B[1], T_(m.xle(m.OCH_B[1]), m.OCH_B[1])), (m.xle(8.72), 8.72, T_(m.xle(8.72), 8.72)), (m.NE[0], m.NE[1], max(ZS, T_(*m.NE) + 0.02)), m.OCH_B + (ZS,)], -1.0, "sidewalk", u=f"site:front:{len([1 for it in OUT['pb'] if str(it.get('u', '')).startswith('site:front:')])}", k="site")
        for i, (a, b, pa, pb_) in enumerate(m.beam_lines()):
            seg("pb", pa, pb_, 0.25, 2.55, 2.75, "concrete", u=f"b:{i}", k="beam", lv="PB")
    zs = {"PB": 3.0, "N1": 6.0, "N2": 9.0}.get(level)
    if zs:
        up = {"PB": "N1", "N1": "N2", "N2": "AZ"}[level]
        for i, c in xstrips(m.FLOOR): prism(GK.get(up, "roof"), c, zs - 0.25, zs, "base", u=f"slab:{up}:{i}", k="slab", lv=up)

FIN_MAT = {"BAN": "tileGray", "COC": "tile", "SOC": "tile", "DOR": "wood", "VES": "tile", "SERV": "concrete", "PB-PQ": "concrete"}
def floors(level):
    g = GK[level]; z0 = m.LEVELS[level]
    for r in m.room_polys(level):
        mat = FIN_MAT.get(r["fin"], "tile")
        if level == "PB" and r["fin"] in ("PB-PQ", "SERV"): continue
        prism(g, r["poly"], z0, z0 + 0.012, mat, acab=True, u=f"fin:{level}:{r['code']}", k="fin", lv=level)

# ------------------------------------------------------------------ escalera
def stair():
    S = m.ST; r = m.R_ESC; t = m.H_ESC
    C = m.CEL                                                            # Rev. K: celosías de lamas verticales (privacidad de V-10 / V-12)
    for i_, xc in enumerate(C["xs"]):
        tgc = dict(stair=True, u=f"cel:{i_}", k="rail", lv="N1")
        for gg, za, zb in (("n1", C["z0"], 6.0), ("n2", 6.0, C["z1"])):
            tgc = dict(stair=True, u=f"cel:{i_}:{gg}", k="rail", lv=gg.upper())
            k = C["y0"]
            while k <= C["y1"] + 1e-6: bx(gg, xc - C["lama"][0] / 2, k - C["lama"][1] / 2, za, xc + C["lama"][0] / 2, k + C["lama"][1] / 2, zb, "steel", **tgc); k += C["paso"]
            for zz in (za, (za + zb) / 2, zb - 0.06): bx(gg, xc - 0.03, C["y0"], zz, xc + 0.03, C["y1"], zz + 0.06, "steel", **tgc)
    for base, g in ((0.0, "pb"), (3.0, "n1"), (6.0, "n2")):
        tg = {"stair": True, "lv": "PB" if base == 0 else "N1"}
        if base == 3.0: tg["stairUp"] = True
        st = lambda i: dict(tg, u=f"st:{base}:{i}", k="step")
        for i in range(8):
            top = base + (i + 1) * r
            bx(g, S["x0"], S["y0"] + i * t, max(base, top - 0.24), S["xm0"], S["y0"] + (i + 1) * t, top, "concrete", **st(i))
            bx(g, S["x0"], S["y0"] + i * t, top, S["xm0"], S["y0"] + (i + 1) * t, top + 0.012, "tile", **st(i))
        zl = base + 9 * r
        bx(g, S["x0"], S["y1"], zl - 0.15, S["x1"], S["y2"], zl, "concrete", **st(8)); bx(g, S["x0"], S["y1"], zl, S["x1"], S["y2"], zl + 0.012, "tile", **st(8))
        bx(g, S["x0"], S["y2"] - 0.25, zl - 0.40, S["x1"], S["y2"], zl - 0.15, "concrete", **st(8))
        for j in range(7):
            top = zl + (j + 1) * r
            bx(g, S["xm1"], S["y1"] - (j + 1) * t, top - 0.24, S["x1"], S["y1"] - j * t, top, "concrete", **st(9 + j))
            bx(g, S["xm1"], S["y1"] - (j + 1) * t, top, S["x1"], S["y1"] - j * t, top + 0.012, "tile", **st(9 + j))
        bx(g, S["xm1"], S["y0"], base + 3.0 - 0.25, S["x1"], S["y0"] + t, base + 3.0, "concrete", **st(16))
        bx(g, S["xm1"], S["y0"], base + 3.0, S["x1"], S["y0"] + t, base + 3.012, "tile", **st(16))
        bx(g, S["xm0"], S["y0"], base, S["xm1"], S["y1"], base + 3.0, "ext", **dict(tg, u=f"stw:{base}", k="stw"))
        R1 = dict(tg, u=f"str:{base}:o", k="rail"); R2 = dict(tg, u=f"str:{base}:e", k="rail"); R3 = dict(tg, u=f"str:{base}:d", k="rail")
        x = S["x0"] + 0.03
        beam3(g, (x, S["y0"], base + 0.95), (x, S["y1"], zl + 0.95), 0.05, 0.05, "steel", **R1)
        k = 0.0
        while k <= S["y1"] - S["y0"]:
            zz = base + r * (1 + int(k / t)); seg(g, (x, S["y0"] + k), (x + 0.001, S["y0"] + k), 0.025, zz, base + 0.95 + (zl - base) * k / (S["y1"] - S["y0"]), "steel", **R1); k += 0.12
        x = S["x1"] - 0.03
        beam3(g, (x, S["y1"], zl + 0.95), (x, S["y0"] + t, base + 3.95), 0.05, 0.05, "steel", **R2)
        k = 0.0
        while k <= S["y1"] - S["y0"] - t:
            yy = S["y1"] - k; zz = zl + r * (1 + int(k / t))
            seg(g, (x, yy), (x + 0.001, yy), 0.025, zz, zl + 0.95 + (3.0 - 9 * r) * k / (S["y1"] - S["y0"] - t), "steel", **R2); k += 0.12
        for (p, q) in (((S["x0"], S["y2"] - 0.03), (S["x1"], S["y2"] - 0.03)), ((S["x0"] + 0.03, S["y1"]), (S["x0"] + 0.03, S["y2"])), ((S["x1"] - 0.03, S["y1"]), (S["x1"] - 0.03, S["y2"]))):
            seg(g, p, q, 0.05, zl + 0.95, zl + 1.0, "steel", **R3)
            L_ = math.dist(p, q); nb = int(L_ / 0.12)
            for kk in range(nb + 1):
                f = kk / max(1, nb); pp = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
                seg(g, pp, (pp[0] + 0.001, pp[1]), 0.025, zl, zl + 0.95, "steel", **R3)
    for g, z, tg in (("roof", 9.0, dict(u="str:9.0:b", k="rail", lv="AZ")), ("n1", 3.0, {"openOnly": True, "u": "openonly", "k": "none"})):
        seg(g, (S["x0"], S["y0"] + 0.03), (S["xm0"], S["y0"] + 0.03), 0.05, z + 0.95, z + 1.0, "steel", **tg)
        xx = S["x0"]
        while xx <= S["xm0"]:
            seg(g, (xx, S["y0"] + 0.03), (xx + 0.001, S["y0"] + 0.03), 0.025, z, z + 0.95, "steel", **tg); xx += 0.12

# ------------------------------------------------------------------ cubierta del edificio
LAM_X0, LAM_W = 0.30, 1.0
def lam_k(x): return int((x - LAM_X0) // LAM_W)
def roof():
    # Rev. D: azotea transitable (la losa N +9.00 la pone structure("N2"))
    prism("roof", m.INT, 9.00, 9.05, "tileGray", acab=True, u="fin:AZ", k="fin", lv="AZ")
    for (x, y) in mep.BALL: bx("roof", x - 0.15, 1.17, 9.05, x + 0.15, 1.47, 9.065, "black", u="garg", k="canal")
    for i, c in xstrips(m.EXTRING.buffer(0.03, join_style=2), 2.5): prism("roof", c, m.Z_PRETIL - 0.05, m.Z_PRETIL + 0.02, "base", u=f"coping:{i}", k="coping")
    for i, c in xstrips(m.EXTRING.buffer(0.02, join_style=2).difference(m.INT), 2.5): prism("roof", c, 8.75, 9.00, "base", u=f"coping:{i}", k="coping")          # banda de la losa de azotea (como las de entrepiso)
    for k_, (x, y) in mep.BAN.items(): cyl("roof", x, y, 9.05, 0.05, 2.10, "white", u="vtr", k="vtr")
    for i, (x0, y0, x1, y1) in enumerate(m.PERGOLAS):
        P = dict(u=f"perg:{i}", k="perg", acab=True)
        for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): bx("roof", px - 0.06, py - 0.06, 9.05, px + 0.06, py + 0.06, 11.25, "woodDark", **P)
        for py in (y0, y1): bx("roof", x0 - 0.15, py - 0.03, 11.05, x1 + 0.15, py + 0.03, 11.25, "woodDark", **P)
        xx = x0 + 0.05
        while xx < x1: bx("roof", xx - 0.025, y0 - 0.20, 11.25, xx + 0.025, y1 + 0.20, 11.40, "wood", **P); xx += 0.40
        # Rev. K: guirnalda de focos bajo las vigas de la pérgola
        for py in (y0 + 0.4, (y0 + y1) / 2, y1 - 0.4):
            n_ = int((x1 - x0) / 0.45)
            for j in range(n_ + 1):
                xb = x0 + j * (x1 - x0) / n_; sag = 0.18 * math.sin(math.pi * j / n_)
                OUT["roof"].append(dict(t="ell", c=[round(xb, 4), round(py, 4), round(10.95 - sag, 4)], s=[0.035, 0.035, 0.045], m="lampshade", u=f"perg:{i}", k="perg", acab=True))
    for i, sc_ in enumerate(m.SAILS):                         # Rev. K: velas de sombra
        OUT["roof"].append(dict(t="sail", p=[[round(x, 3), round(y, 3), round(z, 3)] for x, y, z in sc_], m="sail", u=f"perg:{min(i, 1)}", k="perg", acab=True))
    for (x, y, zt) in m.SAIL_POSTS: cyl("roof", x, y, 9.05, 0.057, zt - 9.05, "steel", u="perg:0", k="perg", acab=True)
    E = furn3d.Emit(OUT, "roof", 9.05, dict(nocv=True, u="roof:furn", k="furn"))
    for f in m.ROOF_FURN: furn3d.draw(E, f)
    Ep = furn3d.Emit(OUT, "roof", 9.05, dict(nocv=True, u="people", k="people"))
    furn3d.person3d(Ep, 7.40, 3.75, (-1, 0), 1.70, 1); furn3d.person3d(Ep, 21.25, 3.85, (-1, 0), 1.62, 2)

def pilasters():
    for level, g in (("PB", "pb"), ("N1", "n1"), ("N2", "n2")):
        z0 = m.LEVELS[level]; z1 = z0 + 3.0 if level != "N2" else m.Z_PRETIL + 0.05
        zb_ = m.Z_WALL_PB if level == "PB" else z0
        for x in (3.95, 7.95, 18.05, 21.70): bx(g, x - 0.20, 0.80, zb_, x + 0.20, 1.0, z1, "ext", u=f"w:{level}:*", k="wall", lv=level)
        for a, b in ((11.25, 11.85), (14.15, 14.75)): bx(g, a, 0.80, zb_, b, 1.0, z1 + (0.05 if level == "N2" else 0), "brick", u=f"w:{level}:*", k="wall", lv=level)

# ------------------------------------------------------------------ mobiliario
H = {"ns": 0.50, "ctable": 0.40, "desk": 0.75, "tv": 0.50, "arm": 0.80, "closet": 2.20, "fridge": 1.80, "washer": 0.85, "shelf": 1.80, "bin": 1.10, "mail": 1.50}
ROOMS_U = {lv: unary_union([r['poly'] for r in m.room_polys(lv)]) for lv in ('PB', 'N1', 'N2')}
def room_at(level, x, y):
    for r in m.room_polys(level):
        if r["poly"].buffer(0.05).contains(Point(x, y)): return r["code"]
    return "misc"
def furniture(level):
    g = GK[level]; z0 = m.LEVELS[level]; lv = "PB" if level == "PB" else "T"
    for f in m.FURN[lv]:
        t, a = f["t"], f["a"]
        if "poly" in f and isinstance(f.get("poly"), list): cx_, cy_ = Polygon(f["poly"]).centroid.x, Polygon(f["poly"]).centroid.y
        elif len(a) >= 4: cx_, cy_ = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
        elif len(a) >= 2: cx_, cy_ = a[0], a[1]
        else: cx_, cy_ = 13.0, 4.0
        z0 = m.zfloor(cx_, cy_) if level == "PB" else m.LEVELS[level]
        U = dict(acab=True, u=f"f:{level}:{room_at(level, cx_, cy_)}", k="furn", lv=level)
        if t == "car": U = dict(U, u=f"car:{cx_:.2f}", k="car")
        if furn3d.draw(furn3d.Emit(OUT, g, z0, U), f): continue
        if t == "counter":
            skip = [ff["a"] for ff in m.FURN[lv] if ff["t"] in ("stove", "washer", "fridge")]
            furn3d.kitchen(furn3d.Emit(OUT, g, z0, U), f, ROOMS_U[level], skip)
        if t == "upper": furn3d.upper(furn3d.Emit(OUT, g, z0, U), f, ROOMS_U[level])
        if t == "bed":
            x0, y0, x1, y1 = a; bx(g, x0, y0, z0, x1, y1, z0 + 0.30, "woodDark", **U); bx(g, x0 + 0.02, y0 + 0.02, z0 + 0.30, x1 - 0.02, y1 - 0.02, z0 + 0.52, "linen", **U)
            hd = f["head"]
            if hd == "E": bx(g, x1 - 0.06, y0, z0, x1, y1, z0 + 1.0, "woodDark", **U); bx(g, x0 + 0.02, y0 + 0.02, z0 + 0.52, x0 + (x1 - x0) * 0.6, y1 - 0.02, z0 + 0.55, "blanket", **U)
            if hd == "W": bx(g, x0, y0, z0, x0 + 0.06, y1, z0 + 1.0, "woodDark", **U); bx(g, x0 + (x1 - x0) * 0.4, y0 + 0.02, z0 + 0.52, x1 - 0.02, y1 - 0.02, z0 + 0.55, "blanket", **U)
        elif t == "screen":                                              # Rev. K: panel de recibidor de lamas; dic-2026: retirado del modelo 3D a pedido de Luis
            continue
            x0, y0, x1, y1 = a; k = y0
            while k < y1 - 0.02: bx(g, x0 - 0.02, k, z0, x1 + 0.02, k + 0.04, z0 + 2.40, "wood", **U); k += 0.10
            bx(g, x0 - 0.02, y0, z0, x1 + 0.02, y1, z0 + 0.06, "woodDark", **U); bx(g, x0 - 0.02, y0, z0 + 2.40, x1 + 0.02, y1, z0 + 2.45, "woodDark", **U)
            sx = -0.22 if x0 < 13 else 0.22; bx(g, min(x0, x0 + sx), y0 + 0.15, z0 + 0.88, max(x1, x1 + sx), y1 - 0.15, z0 + 0.92, "woodDark", **U)
        elif t in H:
            x0, y0, x1, y1 = a; bx(g, x0, y0, z0, x1, y1, z0 + H[t], {"closet": "woodDark", "fridge": "steel", "washer": "white", "tv": "woodDark", "bin": "tank", "mail": "alu"}.get(t, "wood"), **U)
            if t == "tv":
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                bx(g, cx - 0.03, y0 + 0.2, z0 + 0.55, cx + 0.03, y1 - 0.2, z0 + 1.30, "black", **U)
        elif t == "sofa":
            x0, y0, x1, y1 = a; bx(g, x0, y0, z0, x1, y1, z0 + 0.42, "fabricBlue", **U)
            if f["back"] == "E": bx(g, x1 - 0.2, y0, z0, x1, y1, z0 + 0.85, "fabricBlue", **U)
            else: bx(g, x0, y0, z0, x0 + 0.2, y1, z0 + 0.85, "fabricBlue", **U)
        elif t == "dtable":
            x0, y0, x1, y1 = a; bx(g, x0, y0, z0 + 0.72, x1, y1, z0 + 0.76, "wood", **U)
            for (cx, cy) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05)): bx(g, cx - 0.03, cy - 0.03, z0, cx + 0.03, cy + 0.03, z0 + 0.72, "wood", **U)
            for k in range(2):
                cx = x0 + (x1 - x0) * (k + 0.5) / 2
                for (ya, yb) in ((y0 - 0.42, y0 - 0.04), (y1 + 0.04, y1 + 0.42)):
                    bx(g, cx - 0.2, ya, z0 + 0.42, cx + 0.2, yb, z0 + 0.46, "woodDark", **U)
                    bx(g, cx - 0.2, (ya if ya < y0 else yb - 0.04), z0 + 0.46, cx + 0.2, (ya + 0.04 if ya < y0 else yb), z0 + 0.90, "woodDark", **U)
        elif t == "counter":
            prism(g, Polygon(f["poly"]), z0, z0 + 0.86, "white", **U); prism(g, Polygon(f["poly"]), z0 + 0.86, z0 + 0.90, "counter", **U)
        elif t == "upper": x0, y0, x1, y1 = a; bx(g, x0, y0, z0 + 1.50, x1, y1, z0 + 2.20, "white", **U)
        elif t == "stove": x0, y0, x1, y1 = a; bx(g, x0 + 0.02, y0 + 0.02, z0 + 0.90, x1 - 0.02, y1 - 0.02, z0 + 0.92, "black", **U)
        elif t == "sink": x0, y0, x1, y1 = a; bx(g, x0, y0, z0 + 0.86, x1, y1, z0 + 0.91, "steel", **U)
        elif t == "heater":                                  # Rev. K: calentador instantáneo de muro
            x0, y0, x1, y1 = f["unit"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            for (dx, dy), hx in (((1, 0), (x1 - x0) / 2), ((-1, 0), (x1 - x0) / 2), ((0, 1), (y1 - y0) / 2), ((0, -1), (y1 - y0) / 2)):   # dic-2026: de espaldas al muro
                if not ROOMS_U[level].contains(Point(cx + dx * (hx + 0.06), cy + dy * (hx + 0.06))):
                    furn3d.Emit(OUT, g, z0, U).kit("heater", cx + dx * hx, cy + dy * hx, f=(-dx, -dy), W=round(min(0.40, max(x1 - x0, y1 - y0)), 3)); break
        elif t == "cs":                                      # Rev. K: puertas plegables del clóset de servicio
            (dx, dy0), (_, dy1) = m.CS_DOOR[f["poly"]]
            OUT[g].append(dict(t="box", a=[round(dx - 0.02, 4), round(dy0 - 0.03, 4), z0 + 2.10, round(dx + 0.02, 4), round(dy1 + 0.03, 4), z0 + 2.16], m="woodLight", **U))
        elif t == "wc":
            fc = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[f["face"]]
            cyl(g, a[0] + fc[0] * 0.08, a[1] + fc[1] * 0.08, z0, 0.18, 0.42, "ceramic", **U)
            bx(g, a[0] - fc[0] * 0.35 - 0.2 * abs(fc[1]) - 0.09 * abs(fc[0]), a[1] - fc[1] * 0.35 - 0.2 * abs(fc[0]) - 0.09 * abs(fc[1]), z0,
               a[0] - fc[0] * 0.35 + 0.2 * abs(fc[1]) + 0.09 * abs(fc[0]), a[1] - fc[1] * 0.35 + 0.2 * abs(fc[0]) + 0.09 * abs(fc[1]), z0 + 0.82, "ceramic", **U)
        elif t == "lav":
            w, d = 0.55, 0.45
            if f["face"] in ("N", "S"): bx(g, a[0] - w / 2, a[1] - d / 2, z0, a[0] + w / 2, a[1] + d / 2, z0 + 0.85, "white", **U)
            else: bx(g, a[0] - d / 2, a[1] - w / 2, z0, a[0] + d / 2, a[1] + w / 2, z0 + 0.85, "white", **U)
        elif t == "shower":
            gg = box(*a)
            if f.get("room"):
                rp = [r for r in m.room_polys(level) if r["code"] == f["room"]]
                if rp: gg = gg.intersection(rp[0]["poly"])
            prism(g, gg, z0 + 0.012, z0 + 0.05, "white", **U)
            if gg.geom_type == "Polygon":                                # dic-2026: regadera, mezcladora y repisa en el muro más largo de la ducha
                cs = list(gg.exterior.coords); best = None
                for p_, q_ in zip(cs[:-1], cs[1:]):
                    L_ = math.hypot(q_[0] - p_[0], q_[1] - p_[1])
                    if L_ < 0.6: continue
                    mx, my = (p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2; nx, ny = (q_[1] - p_[1]) / L_, -(q_[0] - p_[0]) / L_
                    if gg.contains(Point(mx + nx * 0.05, my + ny * 0.05)): nx, ny = -nx, -ny
                    if ROOMS_U[level].contains(Point(mx + nx * 0.08, my + ny * 0.08)): continue
                    if best is None or L_ < best[0]: best = (L_, mx, my, -nx, -ny)
                if best: furn3d.Emit(OUT, g, z0, U).kit("shower", best[1], best[2], f=(round(best[3], 3), round(best[4], 3)))
        elif t == "moto": furn3d.moto(furn3d.Emit(OUT, g, z0, U), *a, col=["paint:2b2b2b", "paint:b3191c", "paint:1f3b5c"][int(a[0]) % 3])
        elif t == "bikes":
            if f.get("wall"):                                           # Rev. L: 3 bicicletas colgadas del muro del fondo del cajón E-1
                for k_ in range(3): furn3d.bike_wall(furn3d.Emit(OUT, g, z0, U), a[0] + 0.25 + k_ * (a[2] - a[0] - 0.5) / 2, a[3], dz=0.22 * (k_ % 2), col=["paint:1f6fb5", "paint:b3191c", "paint:2f7d4f"][k_])
            else:
                for k_ in range(3): furn3d.bike(furn3d.Emit(OUT, g, z0, U), (a[0] + a[2]) / 2, a[1] + 0.3 + k_ * 0.6)
        elif t == "pump": furn3d.Emit(OUT, g, z0, U).kit("pump", a[0], a[1], f=(0, -1))
        elif t == "hyd": furn3d.Emit(OUT, g, z0, U).kit("hyd", a[0], a[1], r=f["r"])
        elif t == "panel": pass                                         # dic-2026: los tableros salen de mep.PANELS (wall_items)
        elif t == "duct": x0, y0, x1, y1 = a; bx(g, x0, y0, z0, x1, y1, z0 + 2.75, "wall", u=f"w:{level}:*", k="wall", lv=level)
        elif t == "chase" and not f.get("hidden"): x0, y0, x1, y1 = a; bx(g, x0, y0, z0, x1, y1, z0 + 2.75, "wall", u=f"w:{level}:*", k="wall", lv=level)
    # Rev. K: luminarias y ventiladores de techo en 3D
    key = "PB" if level == "PB" else "T"
    for (x, y, t_, c_) in mep.LUM[key]:
        code = room_at(level, x, y)
        if code == "misc": continue
        zc = m.ceiling(level, code)
        zc = zc if zc is not None else 2.75
        E_ = furn3d.Emit(OUT, g, z0, dict(acab=True, u=f"f:{level}:{code}", k="furn", lv=level))
        zc = zc - m.LEVELS[level] if zc > 2.9 else zc          # Rev. L: m.ceiling da la cota absoluta y Emit ya suma el nivel (las luminarias de N1 y N2 quedaban al doble de altura)
        if t_ == "F": furn3d.fan3d(E_, x, y, zc - 0.30)
        else: furn3d.lum3d(E_, x, y, t_, zc)
    z0 = m.LEVELS[level]
    for (p_, q_) in m.shower_glass(level):                    # mamparas de vidrio templado 8 mm h 2.00 (Rev. L: también la del apto. C)
        mx, my = (p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2
        Ug = dict(acab=True, u=f"f:{level}:{room_at(level, mx, my)}", k="furn", lv=level)
        seg(g, p_, q_, 0.01, z0 + 0.05, z0 + 2.00, "glass", **Ug)
        seg(g, p_, q_, 0.03, z0 + 1.97, z0 + 2.00, "alu", **Ug)
    if level != "PB":
        for side, ((dx, y0_), (_, y1_)) in m.CS_DOOR.items():   # puertas de 2 hojas del clóset de servicio
            w_ = (y1_ - y0_) / 2 - 0.01; o_ = (1.0, 0.0) if side == "A" else (-1.0, 0.0)
            for (yh, cy_) in ((y0_, 1.0), (y1_, -1.0)):
                OUT[g].append(dict(t="door", h=[round(dx, 4), round(yh, 4)], c=[0.0, cy_], o=list(o_), w=round(w_, 4), z0=round(z0, 4), z1=round(z0 + 2.10, 4),
                                   th=0.03, m="woodLight", open0=False, tag="CS", u=f"f:{level}:cs{side}", k="furn", acab=True, lv=level))
    wall_items(level, g)
    furn3d.extras(lambda x, y: furn3d.Emit(OUT, g, z0, dict(acab=True, u=f"f:{level}:{room_at(level, x, y)}", k="furn", lv=level)), level,
                  furn3d.Emit(OUT, g, z0, dict(nocv=True, u="people", k="people", lv=level)))

def wall_front(level, x, y, e=0.06):
    """Dic-2026: hacia dónde mira un objeto puesto en la cara de un muro en (x, y): el lado que cae dentro de un ambiente."""
    R = ROOMS_U[level]
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if R.contains(Point(x + dx * e, y + dy * e)) and not R.contains(Point(x - dx * e, y - dy * e)): return (dx, dy)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if R.contains(Point(x + dx * e, y + dy * e)): return (dx, dy)
    return None

def wall_items(level, g):
    """Dic-2026: interruptores, tomacorrientes, intercomunicadores, tableros y centro de medidores en 3D (desde mep)."""
    key = "PB" if level == "PB" else "T"
    def put(kind, x, y, hy, **kw):
        fr = wall_front(level, x, y); kw['y'] = hy
        if fr is None: return
        z0 = m.zfloor(x, y) if level == "PB" else m.LEVELS[level]
        furn3d.Emit(OUT, g, z0, dict(acab=True, u=f"f:{level}:{room_at(level, x, y)}", k="furn", lv=level)).kit(kind, x, y, f=fr, **kw)
    for (x, y, t, c) in mep.SW[key]:
        if t == "S": put("switch", x, y, 2.30, sensor=True)
        else: put("switch", x, y, 1.20, gangs=int(t[0]) if t[0].isdigit() else 1)
    for (x, y, t, c, h) in mep.TO[key]:
        if t == "H": continue
        put("outlet", x, y, round(h + 0.06, 3), type=t)
    for (x, y) in mep.INTERCOM[key]: put("intercom", x, y, 1.45)
    for (tag, x, y) in mep.PANELS[key]:
        if tag == "CM": put("meters", x, y, 1.40, n=3)
        else: put("panel", x, y, 1.55)

# ------------------------------------------------------------------ sitio
GARDEN = m.PATIO.difference(m.stair_poly()).difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
TREES = [(x, y, 3.2) for (x, y, r) in m.TREES_PLAN]          # Rev. L: un árbol pequeño al poniente (el oriente es el patio del apto. C)
HEDGE_X = 15.45
def site():
    front = Polygon([(m.xl(0.0), 0.0), (26.11, 0.0), (26.11 + 1.97 / 8.72, 1.0), (m.xl(1.0), 1.0)]).difference(m.FLOOR)
    # Rev. K: el retiro frontal lo forman las franjas de acceso con pendiente (structure("PB"))
    patio = m.PATIO.difference(m.stair_poly())
    prism("pb", GARDEN, GROUND, -0.05, "grass", acab=True, u="site:garden", k="grass")
    for i, c in xstrips(patio.difference(GARDEN), 2.0): prism("pb", c, GROUND, -0.04, "sidewalk", u=f"site:paving:{i}", k="site")
    east = m.LOTP.difference(m.FLOOR).intersection(box(25.0, 1.0, 30, 15)).difference(front)
    prism("pb", east, -1.20, -0.80, "grass", acab=True, u="site:east", k="grass")     # Rev. K: bajo la franja oriente con pendiente
    north = m.LOTP.difference(m.FLOOR).difference(m.PATIO).difference(east).difference(front).intersection(box(0, 6.0, 30, 15))
    for i, c in xstrips(north, 2.0): prism("pb", c, GROUND, -0.07, "concrete", u=f"site:north:{i}", k="site")
    tap = LineString([(0.0, 0.0), (2.95, 13.36), (28.08, 8.72)]).buffer(0.075, cap_style=2, join_style=2).intersection(m.LOTP).difference(m.FLOOR.buffer(0.02))
    prism("pb", tap, GROUND, 2.50, "ext", chunk=WALL_CHUNK, u="tapia:*", k="tapia", lv="PB")
    for i, (x, y, h) in enumerate(TREES):
        OUT["pb"].append(dict(t="kit", kind="tree", c=[x, y], z=round(m.ground_z(x, y) if hasattr(m, "ground_z") else 0.0, 3), f=[0, -1], h=h + 1.0, seed=7 + i, acab=True, u=f"tree:{i}", k="tree"))   # dic-2026: árbol de dibujo
    # Rev. K: contexto urbano para el AR (acera, cordón, calle y auto estacionado); el visor web usa su propio entorno
    S_ = dict(nocv=True, u="street:ar", k="site")
    # Rev. K: acera, cordón y calle con la pendiente del Pje. Quinta Amalia (sube al poniente)
    xs_ = [-4.0 + 2.0 * i for i in range(18)]
    for x0_, x1_ in zip(xs_[:-1], xs_[1:]):
        T = m.terrain
        polyz("pb", [(x0_, -2.0, T(x0_, -2.0) - 0.02), (x1_, -2.0, T(x1_, -2.0) - 0.02), (x1_, 0.0, T(x1_, 0.0)), (x0_, 0.0, T(x0_, 0.0))], min(T(x0_, -2), T(x1_, -2)) - 0.30, "sidewalk", **S_)
        polyz("pb", [(x0_, -2.15, T(x0_, -2.15) - 0.02), (x1_, -2.15, T(x1_, -2.15) - 0.02), (x1_, -2.0, T(x1_, -2.0) - 0.02), (x0_, -2.0, T(x0_, -2.0) - 0.02)], min(T(x0_, -2.15), T(x1_, -2.15)) - 0.35, "concrete", **S_)
        polyz("pb", [(x0_, -9.0, T(x0_, -9.0) - 0.16), (x1_, -9.0, T(x1_, -9.0) - 0.16), (x1_, -2.15, T(x1_, -2.15) - 0.16), (x0_, -2.15, T(x0_, -2.15) - 0.16)], min(T(x0_, -9), T(x1_, -9)) - 0.40, "asphalt", **S_)
    for xs in range(-3, 29, 3): bx("pb", xs, -5.62, m.terrain(xs + 0.75, -5.55) - 0.16, xs + 1.5, -5.48, m.terrain(xs + 0.75, -5.55) - 0.155, "white", **S_)
    # Rev. K: Av. Santiago con pendiente (sube 3 % al norte): acera junto al lote y calzada, en tramos de 2 m
    U_, N_ = (0.22036, 0.97541), (0.97541, -0.22036)
    avp = lambda s_, o_: (26.11 + U_[0] * s_ + N_[0] * o_, U_[1] * s_ + N_[1] * o_)
    def avq(s0, s1, o0, o1, dz, mat_, zb_):
        pts = [avp(s0, o0), avp(s1, o0), avp(s1, o1), avp(s0, o1)]
        polyz("pb", [(x_, y_, m.terrain(x_, y_) + dz) for x_, y_ in pts], min(m.terrain(x_, y_) for x_, y_ in pts) + zb_, mat_, **S_)
    for s0 in range(-10, 14, 2):
        if s0 >= -2: avq(s0, s0 + 2, 0.0, 2.0, 0.0, "sidewalk", -0.30)
        avq(s0, s0 + 2, 2.15, 8.5, -0.16, "asphalt", -0.40)
    for cx_, col_, sed_, L_ in ((8.0, "paint:d9d9d6", True, 4.40), (20.5, "paint:7a1f2b", False, 4.20)):
        Ec = furn3d.Emit(OUT, "pb", m.terrain(cx_, -3.3) - 0.16, S_)
        furn3d.car3d(furn3d.Emit90(Ec, cx_, -3.3), cx_, -3.3, L_, 1.82, col_, sedan=sed_)
    Eg = furn3d.Emit(OUT, "pb", 0.0, dict(nocv=True, u="site:garden:furn", k="site"))
    hedge = [f for f in m.GARDEN_ITEMS if f["t"] == "shrub" and abs(f["a"][0] - HEDGE_X) < 0.01]
    for f in m.GARDEN_ITEMS:
        if f not in hedge: furn3d.draw(Eg, f)
    if hedge:                                                           # Rev. L: seto de 1.50 m que cierra el patio del apto. C
        ys_ = [f["a"][1] for f in hedge]
        Eg.rbox(HEDGE_X - 0.24, min(ys_) - 0.30, -0.05, HEDGE_X + 0.24, max(ys_) + 0.30, 1.45, "leaves", r=0.12)
    for (x, y, t, c) in mep.LUM["PB"]:
        if t == "B": furn3d.draw(Eg, dict(t="bollard", a=(x, y, 0, 0)))
    ya_, yb_ = m.CM_N                                                   # centro de medición (6 medidores) sobre la pared norte, junto a la esquina nororiente
    seg("pb", (ya_, m.yb(ya_) + 0.09), (yb_, m.yb(yb_) + 0.09), 0.18, 0.15, 1.35, "alu", acab=True, u="site:meter", k="door")
    for k_ in range(3):
        yy = ya_ + (yb_ - ya_) * (k_ + 0.5) / 3
        for zz in (0.50, 1.00): seg("pb", (yy - 0.13, m.yb(yy - 0.13) + 0.19), (yy + 0.13, m.yb(yy + 0.13) + 0.19), 0.02, zz - 0.13, zz + 0.13, "glassDark", acab=True, u="site:meter", k="door")
    ax0, ay0, ax1, ay1 = m.ANDA_BOX; za_ = m.ground_z((ax0 + ax1) / 2, (ay0 + ay1) / 2)
    bx("pb", ax0, ay0, za_ - 0.10, ax1, ay1, za_ + 0.03, "concrete", u="site:anda", k="door")

def lights():
    L = []
    for (x, y) in ((6.0, 3.3), (5.9, 9.6), (10.2, 3.5), (19.6, 3.3), (19.6, 8.3), (15.9, 3.5), (2.4, 3.2), (23.3, 3.2)):
        for z in (3.0, 6.0): L.append([x, y, z + 2.3])
    return L

# ------------------------------------------------------------------ elementos solo de obra (variante 'construccion')
FOOT = m.footings()
def fname(f): return "_".join(c["id"] for c in f["cols"]).replace("'", "p")
PLUGS = {}            # u -> polígono de la excavación (tapón de tierra que se "excava")
LOTIN = m.LOTP.buffer(-0.02, join_style=2)
CIST = box(*next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern"))          # Rev. L: bajo el jardín poniente
PIT_D, CIST_D, TR_D = -1.55, -3.35, -0.55
ALLC = {c["id"]: c for c in m.COLUMNS + m.ST_COLS}

def construction_items():
    cv = "cv"
    # calle y acera pública (contexto del camión y de los carros)
    bx(cv, -4.0, -9.3, -0.30, 32.0, -2.3, -0.25, "asphalt", u="street", k="static")
    bx(cv, -4.0, -2.3, -0.25, 32.0, 0.0, -0.12, "sidewalk", u="street", k="static")
    for x in range(-3, 32, 4): bx(cv, x, -5.85, -0.25, x + 2.0, -5.75, -0.247, "white", u="street", k="static")
    # excavaciones: cisterna, pozos de zapata y zanjas de vigas de amarre (polígonos disjuntos)
    fpolys = unary_union([f["poly"] for f in FOOT])
    cp = CIST.buffer(0.15, join_style=2).difference(fpolys).intersection(LOTIN)
    PLUGS["pit:cist"] = (cp, CIST_D)
    used = cp
    for f in FOOT:
        pit = f["poly"].buffer(0.25, join_style=2).intersection(LOTIN).difference(used)
        PLUGS[f"pit:{fname(f)}"] = (pit, PIT_D); used = used.union(pit)
    VA = m.beam_lines()
    for i, (a, b, pa, pb_) in enumerate(VA):
        tr = LineString([pa, pb_]).buffer(0.225, cap_style=2).intersection(LOTIN).difference(used)
        if tr.area > 0.02: PLUGS[f"tr:{i}"] = (tr, TR_D); used = used.union(tr)
    for u, (g, d) in PLUGS.items(): prism(cv, g, d, GROUND, "dirt", u=u, k="pit")
    # trazo con cal sobre el terreno
    for f in FOOT:
        ring = f["poly"].exterior.coords
        for p, q in zip(ring[:-1], ring[1:]): seg(cv, p, q, 0.05, GROUND, GROUND + 0.012, "lime", u=f"tz:{fname(f)}", k="trazo")
    # zapatas, armaduras de columnas de PB (arranque desde la zapata), pedestales
    for f in FOOT:
        zd_ = m.zdesp(f["poly"])
        prism(cv, f["poly"], zd_, zd_ + 0.40, "concrete", u=f"foot:{fname(f)}", k="foot")
        for c in f["cols"]: bx(cv, c["x"] - 0.20, c["y"] - 0.20, zd_ + 0.40, c["x"] + 0.20, c["y"] + 0.20, -0.10, "concrete", u=f"ped:{c['id']}", k="ped")
    for lv in ("PB", "N1", "N2"):
        for c in ALLC.values():
            z0 = -1.10 if lv == "PB" else m.LEVELS[lv]
            zt = col_top(lv, c) + (0.60 if lv != "N2" else -0.02)
            for dx in (-0.095, 0.095):
                for dy in (-0.095, 0.095):
                    bx(cv, c["x"] + dx - 0.016, c["y"] + dy - 0.016, z0, c["x"] + dx + 0.016, c["y"] + dy + 0.016, zt, "rebar", u=f"cg:{lv}:{c['id']}", k="cage")
            zz = (0.0 if lv == "PB" else m.LEVELS[lv]) + 0.25
            while zz < col_top(lv, c) - 0.1:
                seg(cv, (c["x"] - 0.11, c["y"]), (c["x"] + 0.11, c["y"]), 0.22, zz, zz + 0.014, "rebar", u=f"cg:{lv}:{c['id']}", k="cage"); zz += 0.60
    # cisterna (fondo y paredes de concreto)
    ci = CIST.buffer(-0.15, join_style=2)
    prism(cv, CIST, -3.30, -3.10, "concrete", u="cist", k="cist"); prism(cv, CIST.difference(ci), -3.10, -0.12, "concrete", u="cist", k="cist")
    # relleno compactado: 1) pozos hasta el fondo de las vigas de amarre, 2) resto hasta el terreno
    peds = unary_union([box(c["x"] - 0.20, c["y"] - 0.20, c["x"] + 0.20, c["y"] + 0.20) for f in FOOT for c in f["cols"]])
    vas = unary_union([LineString([pa, pb_]).buffer(0.15, cap_style=2) for (_, _, pa, pb_) in VA])
    for u, (g, d) in PLUGS.items():
        if u.startswith("pit:") and u != "pit:cist": prism(cv, g.difference(peds), -1.10, -0.55, "dirt", u="bf1:" + u[4:], k="bf")
        rest = g.difference(peds).difference(vas) if u != "pit:cist" else g.difference(CIST)
        z0 = -0.55 if u != "pit:cist" else CIST_D
        prism(cv, rest, z0, GROUND, "dirt", u="bf2:" + u.split(":", 1)[1], k="bf")
    # vigas de amarre
    for i, (a, b, pa, pb_) in enumerate(VA): seg(cv, pa, pb_, 0.30, -0.50, -0.12, "concrete", u=f"va:{i}", k="va")
    # puntales con soleras y viguetas de entrepiso (quedan embebidas en la losa)
    for lvl, below in (("N1", "PB"), ("N2", "N1"), ("AZ", "N2")):
        zb = m.LEVELS[below]; zt = zb + 2.75
        free = m.free_space(below).buffer(-0.10)
        for ri, x in enumerate([1.0 + 1.6 * k for k in range(16)]):
            pts = [(x, 1.2 + 1.6 * j) for j in range(8) if free.contains(Point(x, 1.2 + 1.6 * j))]
            if not pts: continue
            for (px, py) in pts: bx(cv, px - 0.045, py - 0.045, zb, px + 0.045, py + 0.045, zt - 0.10, "plywood", u=f"p:{lvl}:{ri}", k="prop", lv=lvl)
            ys = [p[1] for p in pts]
            bx(cv, x - 0.05, min(ys) - 0.4, zt - 0.10, x + 0.05, max(ys) + 0.4, zt, "plank", u=f"p:{lvl}:{ri}", k="prop", lv=lvl)
        ji = 0
        bays = [(None, 3.95), (3.95, 7.95), (7.95, 11.55), (11.55, 14.45), (14.45, 18.05), (18.05, 21.70), (21.70, 24.85)]
        for (xa, xb) in bays:
            for yk in range(8):
                y = 1.50 + yk * 0.70
                x0_ = (m.xw(y) + 0.34) if xa is None else xa + 0.125
                x1_ = xb - 0.125
                if xb == 24.85 and y < 2.4: x1_ = min(x1_, 23.62 + (y - 1.0))
                bx(cv, x0_, y - 0.06, zt + 0.005, x1_, y + 0.06, zt + 0.15, "concrete", u=f"j:{lvl}:{ji}", k="joist", lv=lvl); ji += 1
        for x in [2.6 + 0.70 * k for k in range(8)] + [18.40 + 0.70 * k for k in range(10)]:
            sgm = LineString([(x, 6.72), (x, 13.5)]).intersection(m.INT.buffer(-0.12))
            for s in getattr(sgm, "geoms", [sgm]):
                if s.is_empty or s.length < 0.8: continue
                (xa_, ya_), (xb_, yb_) = s.coords[0], s.coords[-1]
                bx(cv, x - 0.06, min(ya_, yb_), zt + 0.005, x + 0.06, max(ya_, yb_), zt + 0.15, "concrete", u=f"j:{lvl}:{ji}", k="joist", lv=lvl); ji += 1
    # andamios (fachadas sur y oriente) por cuerpos y alturas
    for bi in range(12):
        xa, xb = 0.55 + 1.84 * bi, 0.55 + 1.84 * (bi + 1)
        for li, (za, zb) in enumerate(LIFTS):
            U = dict(u=f"sc:S:{bi}:{li}", k="scaf")
            for xx in (xa, xb):
                for yy in (0.12, 0.70): bx(cv, xx - 0.025, yy - 0.025, za, xx + 0.025, yy + 0.025, zb, "scaff", **U)
            bx(cv, xa, 0.10, zb - 0.05, xb, 0.72, zb, "plank", **U)
            seg(cv, (xa, 0.07), (xb, 0.07), 0.03, za + 1.0, za + 1.04, "scaff", **U)
            beam3(cv, (xa, 0.07, za + 0.05), (xb, 0.07, zb - 0.1), 0.025, 0.025, "scaff", **U)
            seg(cv, (xa, 0.07), (xb, 0.07), 0.025, zb - 0.05, zb + 0.10, "plank", **U)
    for bi in range(4):
        ya, yb = 2.40 + 1.55 * bi, 2.40 + 1.55 * (bi + 1)
        for li, (za, zb) in enumerate(LIFTS):
            U = dict(u=f"sc:E:{bi}:{li}", k="scaf")
            for yy in (ya, yb):
                for xx in (25.18, 25.76): bx(cv, xx - 0.025, yy - 0.025, za, xx + 0.025, yy + 0.025, zb, "scaff", **U)
            bx(cv, 25.15, ya, zb - 0.05, 25.80, yb, zb, "plank", **U)
            seg(cv, (25.83, ya), (25.83, yb), 0.03, za + 1.0, za + 1.04, "scaff", **U)
            beam3(cv, (25.83, ya, za + 0.05), (25.83, yb, zb - 0.1), 0.025, 0.025, "scaff", **U)
    # cerco provisional de lámina (frente con portón y lindero oriente), sanitario portátil, arena y bloques
    for (p, q) in (((0.10, -0.06), (11.6, -0.06)), ((14.4, -0.06), (26.08, -0.06)), ((26.16, 0.05), (28.02, 8.50))):
        seg(cv, p, q, 0.03, GROUND, 2.0, "fence", u="fence", k="fence")
        L_ = math.dist(p, q); n_ = int(L_ / 2.4)
        for kk in range(n_ + 1):
            f = kk / max(1, n_); pp = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
            cyl(cv, pp[0], pp[1] - 0.06, GROUND, 0.04, 2.15, "plank", u="fence", k="fence")
    bx(cv, 25.05, 0.15, GROUND, 26.0, 1.10, 2.15, "toilet", u="wc", k="fence"); bx(cv, 25.0, 0.10, 2.15, 26.05, 1.15, 2.25, "white", u="wc", k="fence")
    cyl(cv, 16.95, 9.75, GROUND, 0.65, 0.75, "sand", r2=0.10, u="sand", k="pal")        # Rev. L: los acopios pasan al lado oriente (la cisterna queda al poniente)
    cyl(cv, 9.70, 11.05, GROUND, 0.85, 1.00, "earth", r2=0.15, u="pile:0", k="pal")      # material de excavación
    cyl(cv, 16.30, 8.30, GROUND, 0.85, 1.05, "earth", r2=0.15, u="pile:1", k="pal")
    for i, (x0, y0) in enumerate(((15.1, 9.55), (15.1, 8.15), (16.35, 7.70))):
        bx(cv, x0, y0, GROUND, x0 + 1.0, y0 + 1.2, GROUND + 0.14, "plank", u=f"pal:{i}", k="pal")
        bx(cv, x0 + 0.02, y0 + 0.02, GROUND + 0.14, x0 + 0.98, y0 + 1.18, GROUND + 1.14, "block", u=f"pal:{i}", k="pal")
    # camión mezclador (en reposo en x≈0 de la calle; se anima con desplazamientos). El tambor es hijo del camión.
    zs = -0.25
    T = dict(u="truck", k="truck")
    bx(cv, -3.6, -6.0, zs + 0.45, 3.6, -4.0, zs + 0.85, "black", **T)
    bx(cv, 1.7, -6.1, zs + 0.85, 3.6, -3.9, zs + 2.75, "truckcab", **T)
    bx(cv, 3.45, -5.95, zs + 1.85, 3.64, -4.05, zs + 2.55, "glass", **T)
    bx(cv, 1.2, -6.0, zs + 0.85, 1.7, -4.0, zs + 1.6, "steel", **T)
    for xw_ in (-2.9, -1.6, 2.6):
        for (ya, yb) in ((-6.15, -5.8), (-4.2, -3.85)): cyly(cv, xw_, ya, yb, zs + 0.5, 0.5, "tire", **T)
    beam3(cv, (-3.55, -5.0, zs + 1.55), (-4.6, -5.0, zs + 1.05), 0.35, 0.08, "steel", **T)
    D = dict(u="truckdrum", k="truck")
    cylx(cv, -3.4, 1.15, -5.0, zs + 2.05, 1.10, "drum", **D)
    for ang in range(0, 360, 60):
        a_ = math.radians(ang); yy, zz = -5.0 + 1.11 * math.sin(a_), zs + 2.05 + 1.11 * math.cos(a_)
        beam3(cv, (-3.3, yy, zz), (1.05, yy, zz), 0.16, 0.06, "drumstripe", **D)
    # obreros (en reposo en el origen de la acera; se animan con desplazamientos)
    for i in range(N_WK):
        W = dict(u=f"wk:{i}", k="worker"); x0, y0 = 0.0, -1.0
        furn3d.person3d(furn3d.Emit(OUT, cv, 0.0, W), x0, y0, (0, 1), 1.72, 0, walk=bool(i % 2), worker=i)
    return VA

LIFTS = [(GROUND, 2.0), (2.0, 4.0), (4.0, 6.0), (6.0, 8.0), (8.0, 10.45)]
N_WK = 7

# ------------------------------------------------------------------ cronograma
EPS = 1e-4
def bbox_items(items):
    xs, ys, zs = [], [], []
    for it in items:
        t = it["t"]
        if t == "prism":
            for x, y in it["p"]: xs.append(x); ys.append(y)
            zs += [it["z0"], it["z1"]]
        elif t == "box": a = it["a"]; xs += [a[0], a[3]]; ys += [a[1], a[4]]; zs += [a[2], a[5]]
        elif t == "seg": xs += [it["p"][0], it["q"][0]]; ys += [it["p"][1], it["q"][1]]; zs += [it["z0"], it["z1"]]
        elif t == "beam": xs += [it["p"][0], it["q"][0]]; ys += [it["p"][1], it["q"][1]]; zs += [it["p"][2], it["q"][2]]
        elif t == "cyl": xs += [it["c"][0] - it["r"], it["c"][0] + it["r"]]; ys += [it["c"][1] - it["r"], it["c"][1] + it["r"]]; zs += [it["z0"], it["z0"] + it["h"]]
        elif t == "cylx": xs += [it["x0"], it["x1"]]; ys += [it["y"] - it["r"], it["y"] + it["r"]]; zs += [it["z"] - it["r"], it["z"] + it["r"]]
        elif t == "cyly": xs += [it["x"] - it["r"], it["x"] + it["r"]]; ys += [it["y0"], it["y1"]]; zs += [it["z"] - it["r"], it["z"] + it["r"]]
        elif t == "roof":
            for x, y in it["p"]: xs.append(x); ys.append(y)
            zs += [m.zr(min(p[1] for p in it["p"])), m.zr(max(p[1] for p in it["p"]))]
        elif t == "sail": xs += [q[0] for q in it["p"]]; ys += [q[1] for q in it["p"]]; zs += [q[2] for q in it["p"]]
        elif t == "polyz": xs += [q[0] for q in it["p"]]; ys += [q[1] for q in it["p"]]; zs += [q[2] for q in it["p"]] + [it["zb"]]
        elif t == "fan": xs += [it["c"][0] - it["r"], it["c"][0] + it["r"]]; ys += [it["c"][1] - it["r"], it["c"][1] + it["r"]]; zs += [it["z"] - 0.2, it["z"] + 0.3]
        elif t == "door":
            h, w = it["h"], it["w"]; xs += [h[0] - w, h[0] + w]; ys += [h[1] - w, h[1] + w]; zs += [it["z0"], it["z1"]]
        elif t == "rbox": a = it["a"]; xs += [a[0], a[3]]; ys += [a[1], a[4]]; zs += [a[2], a[5]]
        elif t == "ell": c = it["c"]; e = it["s"]; xs += [c[0] - e[0], c[0] + e[0]]; ys += [c[1] - e[1], c[1] + e[1]]; zs += [c[2] - e[2], c[2] + e[2]]
        elif t == "person": xs += [it["c"][0] - 0.3, it["c"][0] + 0.3]; ys += [it["c"][1] - 0.3, it["c"][1] + 0.3]; zs += [it["z"], it["z"] + it["h"]]
        elif t == "car": r_ = it["L"] / 2; xs += [it["c"][0] - r_, it["c"][0] + r_]; ys += [it["c"][1] - r_, it["c"][1] + r_]; zs += [it["z"], it["z"] + 1.45]
        elif t == "moto": xs += [it["c"][0] - 0.4, it["c"][0] + 0.4]; ys += [it["c"][1] - 1.0, it["c"][1] + 1.0]; zs += [it["z"], it["z"] + 1.25]
        elif t == "appl": a = it["a"]; xs += [a[0], a[2]]; ys += [a[1], a[3]]; zs += [it["z"], it["z"] + 1.75]
        elif t == "kit": r_ = max(it.get("W", 0.6), it.get("D", 0.6)) / 2 + 0.1; xs += [it["c"][0] - r_, it["c"][0] + r_]; ys += [it["c"][1] - r_, it["c"][1] + r_]; zs += [it["z"] - 1.0, it["z"] + 2.2]
        elif t == "tree": xs += [it["c"][0] - 1.3, it["c"][0] + 1.3]; ys += [it["c"][1] - 1.3, it["c"][1] + 1.3]; zs += [0, it["z"] + 1.6]
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)

def rnd(*a): return (zlib.crc32(repr(a).encode()) % 10007) / 10007.0

class Sched:
    def __init__(self): self.u = {}
    def keys(self, u, pv, keys, rot=None, parent=None):
        ks = sorted(keys, key=lambda k: k[0]); out = []
        for k in ks:
            k = list(k)
            if out and k[0] <= out[-1][0] + 1e-3: k[0] = out[-1][0] + 0.002
            out.append([round(k[0], 3)] + [round(v, 5) for v in k[1:]])
        d = {"pv": pv, "keys": out}
        if rot: d["rot"] = rot
        if parent: d["parent"] = parent
        self.u[u] = d
    def appear(self, u, pv, t0, t1, s0=(EPS, EPS, EPS), d0=(0, 0, 0), remove=None, rs=(1, 1, EPS)):
        k = [[0, EPS, EPS, EPS, *d0], [max(0.001, t0 - 0.004), EPS, EPS, EPS, *d0], [t0, *s0, *d0], [t1, 1, 1, 1, 0, 0, 0]]
        if remove:
            r0, r1 = remove; k += [[r0, 1, 1, 1, 0, 0, 0], [r1, *rs, 0, 0, 0], [r1 + 0.01, EPS, EPS, EPS, 0, 0, 0]]
        self.keys(u, pv, k)
    def rise(self, u, t0, t1, remove=None): self.appear(u, "b", t0, t1, (1, 1, EPS), remove=remove)
    def sweep(self, u, axis, t0, t1):
        if axis == "x": self.appear(u, "w", t0, t1, (EPS, 1, 1))
        else: self.appear(u, "s", t0, t1, (1, EPS, 1))
    def pop(self, u, t0, t1, pv="c", remove=None): self.appear(u, pv, t0, t1, (0.05, 0.05, 0.05), remove=remove, rs=(0.05, 0.05, 0.05))
    def drop(self, u, t0, t1, dz=1.2, remove=None): self.appear(u, "c", t0, t1, (1, 1, 1), d0=(0, 0, dz), remove=remove)
    def roll(self, u, t0, t1): self.appear(u, "t", t0, t1, (1, 1, EPS))
    def dig(self, u, t0, t1, floor=0.03): self.keys(u, "b", [[0, 1, 1, 1, 0, 0, 0], [t0, 1, 1, 1, 0, 0, 0], [t1, 1, 1, floor, 0, 0, 0]])

def schedule(VA):
    S = Sched()
    items = {}
    for g, L in OUT.items():
        for it in L:
            u = it.get("u")
            if u and u not in ("openonly", "roofsolid", "street"): items.setdefault(u, []).append(it)
    BB = {u: bbox_items(v) for u, v in items.items()}
    KIND = {u: v[0].get("k") for u, v in items.items()}
    cx = lambda u: (BB[u][0] + BB[u][3]) / 2
    cyy = lambda u: (BB[u][1] + BB[u][4]) / 2
    U = lambda pref: [u for u in items if u.startswith(pref)]
    ACT = []                                   # (t0, t1, u, z_pie) para los obreros
    def act(u, t0, t1, z): ACT.append((t0, t1, u, z))
    TRIPS = []
    # ---------------- 0. obra preliminar: cerco, sanitario, arena, trazo
    S.rise("fence", 0.2, 1.2, remove=(88.0, 88.8)); S.pop("wc", 0.6, 0.9, pv="b", remove=(87.6, 87.9))
    S.pop("sand", 0.9, 1.3, pv="b")
    fo = sorted(FOOT, key=lambda f: f["poly"].centroid.x + 0.35 * f["poly"].centroid.y)
    t_dig = {fname(f): 2.2 + 0.17 * i for i, f in enumerate(fo)}
    for i, f in enumerate(fo):
        t0 = 1.3 + 0.035 * i; n = fname(f)
        S.keys(f"tz:{n}", "c", [[0, EPS, EPS, EPS, 0, 0, 0], [t0 - 0.004, EPS, EPS, EPS, 0, 0, 0], [t0, 1, 1, 1, 0, 0, 0], [t_dig[n], 1, 1, 1, 0, 0, 0], [t_dig[n] + 0.01, EPS, EPS, EPS, 0, 0, 0]])
        act(f"tz:{n}", t0, t0 + 0.3, GROUND)
    # ---------------- 1. excavación (de poniente a oriente)
    for f in fo:
        n = fname(f); S.dig(f"pit:{n}", t_dig[n], t_dig[n] + 0.8); act(f"pit:{n}", t_dig[n], t_dig[n] + 0.8, PIT_D + 0.05)
    S.dig("pit:cist", 3.0, 6.2); act("pit:cist", 3.0, 6.2, CIST_D + 0.1)
    trs = sorted(U("tr:"), key=lambda u: cx(u) + 0.3 * cyy(u))
    for i, u in enumerate(trs): t0 = 2.9 + 0.08 * i; S.dig(u, t0, t0 + 0.5); act(u, t0, t0 + 0.5, TR_D + 0.02)
    # ---------------- 2. cimentación (camión 1)
    TRIPS.append((4.6, 18.4))
    tfo = {}
    for f in fo:
        n = fname(f); t0 = max(t_dig[n] + 1.4, 5.6 + 0.12 * fo.index(f))
        S.rise(f"foot:{n}", t0, t0 + 0.5); act(f"foot:{n}", t0, t0 + 0.5, PIT_D + 0.05)
        for c in f["cols"]:
            S.rise(f"cg:PB:{c['id']}", t0 + 0.6, t0 + 0.9)
            S.rise(f"ped:{c['id']}", t0 + 1.0, t0 + 1.4); act(f"ped:{c['id']}", t0 + 1.0, t0 + 1.4, -1.10)
        tfo[n] = t0 + 1.4
    S.rise("cist", 7.0, 9.4); act("cist", 7.0, 9.4, CIST_D + 0.25)
    tb1 = max(tfo.values()) + 0.2
    for i, f in enumerate(fo): t0 = tb1 + 0.05 * i; S.rise(f"bf1:{fname(f)}", t0, t0 + 0.45); act(f"bf1:{fname(f)}", t0, t0 + 0.45, -0.55)
    tva = tb1 + 0.05 * len(fo) + 0.4
    vas = sorted(U("va:"), key=lambda u: cx(u) + 0.3 * cyy(u))
    for i, u in enumerate(vas):
        ax_ = "x" if (BB[u][3] - BB[u][0]) >= (BB[u][4] - BB[u][1]) else "y"
        t0 = tva + 0.06 * i; S.sweep(u, ax_, t0, t0 + 0.5); act(u, t0, t0 + 0.5, -0.50)
    tb2 = tva + 0.06 * len(vas) + 0.4
    bf2 = sorted(U("bf2:"), key=lambda u: cx(u))
    for i, u in enumerate(bf2): t0 = tb2 + 0.035 * i; S.rise(u, t0, t0 + 0.45); act(u, t0, t0 + 0.45, GROUND)
    tsl = tb2 + 0.035 * len(bf2) + 0.4
    for i in range(2):
        S.keys(f"pile:{i}", "b", [[0, EPS, EPS, EPS, 0, 0, 0], [2.3 + 0.6 * i, EPS, EPS, EPS, 0, 0, 0], [2.4 + 0.6 * i, 0.25, 0.25, 0.25, 0, 0, 0], [6.6, 1, 1, 1, 0, 0, 0],
                                  [tb1, 1, 1, 1, 0, 0, 0], [tsl - 0.2, 0.3, 0.3, 0.3, 0, 0, 0], [tsl, EPS, EPS, EPS, 0, 0, 0]])
    sl = sorted(U("slab:PB:"), key=lambda u: int(u.split(":")[2]))
    for i, u in enumerate(sl): t0 = tsl + 0.11 * i; S.rise(u, t0, t0 + 0.35); act(u, t0, t0 + 0.35, 0.0)
    t = tsl + 0.11 * len(sl) + 0.35
    TRIPS[-1] = (TRIPS[-1][0], t + 0.3)
    for i in range(3):
        u = f"pal:{i}"
        S.keys(u, "b", [[0, EPS, EPS, EPS, 0, 0, 0], [t - 0.6, EPS, EPS, EPS, 0, 0, 0], [t - 0.2, 1, 1, 1, 0, 0, 0]])
    PAL_T = [t]
    # ---------------- 3. niveles: armaduras, columnas, muros, losa superior, escalera
    WAVE = 0.16
    def wall_wave(lv, z0, tw, D, ztop):
        ends = []
        for u in U(f"w:{lv}:"):
            zt = ztop
            v = (zt - z0) / D
            T0 = tw + WAVE * cx(u)
            ta = T0 + max(0.0, BB[u][2] - z0) / v; tb = T0 + max(0.05, BB[u][5] - z0) / v
            S.rise(u, ta, max(tb, ta + 0.15)); act(u, ta, tb, z0); ends.append(max(tb, ta + 0.15))
        return max(ends)
    def columns(lv, z0, t0):
        cols = sorted(U(f"c:{lv}:"), key=lambda u: (cx(u), cyy(u)))
        for i, u in enumerate(cols):
            ti = t0 + 0.07 * i
            if lv != "PB": S.rise("cg:" + u[2:], ti - 1.2, ti - 0.9)
            S.rise(u, ti, ti + 0.6); act(u, ti, ti + 0.6, z0)
        return t0 + 0.07 * len(cols) + 0.6
    def slab(lv, zb, tp, beams):
        props = sorted(U(f"p:{lv}:"), key=cx)
        for i, u in enumerate(props): S.rise(u, tp + 0.07 * i, tp + 0.07 * i + 0.4); act(u, tp + 0.07 * i, tp + 0.07 * i + 0.4, zb)
        tj = tp + 0.07 * len(props) + 0.2
        if beams:
            bm = sorted(U("b:"), key=lambda u: cx(u) + 0.3 * cyy(u))
            for i, u in enumerate(bm):
                ax_ = "x" if (BB[u][3] - BB[u][0]) >= (BB[u][4] - BB[u][1]) else "y"
                t0 = tp + 0.3 + 0.05 * i; S.sweep(u, ax_, t0, t0 + 0.45); act(u, t0, t0 + 0.45, zb)
            tj = max(tj, tp + 0.3 + 0.05 * len(bm) + 0.3)
        js = sorted(U(f"j:{lv}:"), key=lambda u: (cx(u) // 3.6, cyy(u)))
        for i, u in enumerate(js): t0 = tj + 0.028 * i; S.drop(u, t0, t0 + 0.35, dz=0.8); act(u, t0, t0 + 0.35, zb + 2.75 if rnd(u) < 0.5 else zb)
        tpour = tj + 0.028 * len(js) + 0.5
        sl = sorted(U(f"slab:{lv}:"), key=lambda u: int(u.split(":")[2]))
        for i, u in enumerate(sl): t0 = tpour + 0.11 * i; S.rise(u, t0, t0 + 0.35); act(u, t0, t0 + 0.35, zb + 3.0)
        tend = tpour + 0.11 * len(sl) + 0.35
        TRIPS.append((tpour - 1.9, tend + 0.3))
        return props, tend
    def stairs(base, t0):
        S.rise(f"stw:{base}", t0, t0 + 1.0); act(f"stw:{base}", t0, t0 + 1.0, base)
        for i in range(17): ti = t0 + 0.6 + 0.12 * i; S.rise(f"st:{base}:{i}", ti, ti + 0.3); act(f"st:{base}:{i}", ti, ti + 0.3, base + (i + 1) * m.R_ESC if i < 8 else base + 1.6)
        return t0 + 0.6 + 0.12 * 17 + 0.3
    LV = {}
    # PB
    tc = columns("PB", 0.0, t + 0.2)
    tw = tc - 1.0
    D_PB = 3.6
    tw_end = wall_wave("PB", 0.0, tw, D_PB, 2.75)
    for u in U("tapia:"):
        T0 = tw + 0.6 + WAVE * cx(u); ta, tb = T0, T0 + 3.0
        S.rise(u, ta, tb); act(u, ta, tb, GROUND)
    LV["PB"] = (tw, D_PB)
    props1, t1 = slab("N1", 0.0, tw_end - 1.0, beams=True)
    t_st1 = stairs(0.0, t1 + 0.1)
    # N1
    tc = columns("N1", 3.0, t1 + 1.3)
    tw = tc - 1.0; D_N1 = 3.6
    tw_end = wall_wave("N1", 3.0, tw, D_N1, 5.75)
    LV["N1"] = (tw, D_N1)
    for i, u in enumerate(sorted(props1, key=cx)): S.u[u]["keys"] += [[tw + 2.0 + 0.06 * i, 1, 1, 1, 0, 0, 0], [tw + 2.4 + 0.06 * i, 1, 1, EPS, 0, 0, 0], [tw + 2.41 + 0.06 * i, EPS, EPS, EPS, 0, 0, 0]]
    props2, t2 = slab("N2", 3.0, tw_end - 1.0, beams=False)
    t_st2 = stairs(3.0, t2 + 0.1)
    PAL_T.append(t1 + 0.3); PAL_T.append(t2 + 0.3)
    # N2 (con pretiles)
    tc = columns("N2", 6.0, t2 + 1.3)
    tw = tc - 1.0; D_N2 = 5.0
    tw_end = wall_wave("N2", 6.0, tw, D_N2, m.Z_PRETIL)
    LV["N2"] = (tw, D_N2)
    for i, u in enumerate(sorted(props2, key=cx)): S.u[u]["keys"] += [[tw + 2.0 + 0.06 * i, 1, 1, 1, 0, 0, 0], [tw + 2.4 + 0.06 * i, 1, 1, EPS, 0, 0, 0], [tw + 2.41 + 0.06 * i, EPS, EPS, EPS, 0, 0, 0]]
    # tarimas de bloque: se consumen con cada nivel y se reabastecen
    wall_ends = []
    kp = []
    for i in range(3):
        u = f"pal:{i}"; ks = S.u[u]["keys"]
        T_ = [PAL_T[0], LV["PB"][0] + 6.0, PAL_T[1], LV["N1"][0] + 6.0, PAL_T[2], LV["N2"][0] + 7.0]
        ks += [[T_[1], 1, 1, 0.15 + 0.05 * i, 0, 0, 0], [T_[2] - 0.3, 1, 1, 0.15 + 0.05 * i, 0, 0, 0], [T_[2], 1, 1, 1, 0, 0, 0],
               [T_[3], 1, 1, 0.2, 0, 0, 0], [T_[4] - 0.3, 1, 1, 0.2, 0, 0, 0], [T_[4], 1, 1, 1, 0, 0, 0],
               [T_[5], 1, 1, 0.1, 0, 0, 0], [T_[5] + 0.4, EPS, EPS, EPS, 0, 0, 0]]
        S.keys(u, "b", ks)
    # andamios: cada altura aparece cuando el muro de esa fachada la necesita
    def wave_t(lv, x): return LV[lv][0] + WAVE * x
    for u in U("sc:"):
        _, side, bi, li = u.split(":"); bi, li = int(bi), int(li)
        x = (0.55 + 1.84 * (bi + 0.5)) if side == "S" else 25.0 + 0.3 * bi
        t0 = {0: wave_t("PB", x) + 0.6, 1: wave_t("PB", x) + D_PB - 0.6, 2: wave_t("N1", x) + 1.4, 3: wave_t("N2", x) - 0.2, 4: wave_t("N2", x) + 2.2}[li]
        S.u.pop(u, None)
        S.rise(u, t0, t0 + 0.45)
        act(u, t0, t0 + 0.45, max(GROUND, LIFTS[li][0]) if li else GROUND)
    # ---------------- 4. azotea: puntales, viguetas, losa, escalera, impermeabilización, pérgolas
    props3, t3 = slab("AZ", 6.0, tw_end - 1.0, beams=False)
    t_st3 = stairs(6.0, t3 + 0.1)
    for i, u in enumerate(sorted(props3, key=cx)): S.u[u]["keys"] += [[t3 + 6.0 + 0.06 * i, 1, 1, 1, 0, 0, 0], [t3 + 6.4 + 0.06 * i, 1, 1, EPS, 0, 0, 0], [t3 + 6.41 + 0.06 * i, EPS, EPS, EPS, 0, 0, 0]]
    t = t3 + 0.5
    cop = sorted(U("coping:"), key=lambda u: int(u.split(":")[1]))
    for i, u in enumerate(cop): t0 = t + 0.08 * i; S.rise(u, t0, t0 + 0.3)
    S.sweep("fin:AZ", "x", t + 1.2, t + 3.2); act("fin:AZ", t + 1.2, t + 3.2, 9.05)
    S.pop("garg", t + 1.0, t + 1.3); S.rise("vtr", t + 1.4, t + 1.9)
    for i, u in enumerate(sorted(U("perg:"))): t0 = t + 3.4 + 0.8 * i; S.rise(u, t0, t0 + 1.0); act(u, t0, t0 + 1.0, 9.05)
    t_roof = max(t + 5.4, t_st3)
    # ---------------- 5. ventanas, puertas, barandas, cortinas (desde abajo)
    t = t_roof - 1.0
    wins = sorted([u for u in items if KIND.get(u) == "win"], key=lambda u: (BB[u][2] // 3, cx(u)))
    for i, u in enumerate(wins): t0 = t + 0.085 * i; S.pop(u, t0, t0 + 0.35); act(u, t0, t0 + 0.35, 3.0 * (BB[u][2] // 3))
    t = t + 0.085 * len(wins)
    drs = sorted([u for u in items if KIND.get(u) == "door"], key=lambda u: (BB[u][2] // 3, cx(u)))
    for i, u in enumerate(drs): t0 = t + 0.05 * i; S.pop(u, t0, t0 + 0.3); act(u, t0, t0 + 0.3, max(GROUND, 3.0 * (BB[u][2] // 3)))
    for u in items:
        if KIND.get(u) == "cortopen": S.pop(u, t + 0.3, t + 0.7)
    t = t + 0.05 * len(drs)
    rails = sorted([u for u in items if KIND.get(u) == "rail"], key=lambda u: BB[u][2])
    for i, u in enumerate(rails): t0 = t + 0.25 * i; S.rise(u, t0, t0 + 0.5); act(u, t0, t0 + 0.5, 3.0 * (BB[u][2] // 3))
    t_open = t + 0.25 * len(rails) + 0.3
    # ---------------- 6. desmontaje de andamios (de arriba hacia abajo)
    t_sc = t_roof + 1.0
    for u in U("sc:"):
        _, side, bi, li = u.split(":"); bi, li = int(bi), int(li)
        r0 = t_sc + 0.75 * (4 - li) + 0.04 * bi
        S.u[u]["keys"] += [[r0, 1, 1, 1, 0, 0, 0], [r0 + 0.4, 1, 1, EPS, 0, 0, 0], [r0 + 0.41, EPS, EPS, EPS, 0, 0, 0]]
    # ---------------- 7. acabados: pisos, sitio, jardín, muebles, carros
    t = max(t_open, t_sc + 1.0)
    fins = sorted([u for u in items if KIND.get(u) == "fin"], key=lambda u: (BB[u][2], cx(u)))
    for i, u in enumerate(fins): t0 = t + 0.075 * i; S.sweep(u, "x", t0, t0 + 0.6); act(u, t0, t0 + 0.6, BB[u][2])
    t_fin = t + 0.075 * len(fins) + 0.6
    tsite = t_sc + 3.6
    for pref, d in (("site:north:", 0.0), ("site:paving:", 0.8), ("site:front:", 1.6)):
        for i, u in enumerate(sorted(U(pref), key=lambda u: int(u.split(":")[2]))):
            t0 = tsite + d + 0.12 * i; S.rise(u, t0, t0 + 0.35); act(u, t0, t0 + 0.35, GROUND)
    S.rise("site:anda", tsite + 2.4, tsite + 2.7)
    S.u["sand"]["keys"] += [[tsite - 0.9, 1, 1, 1, 0, 0, 0], [tsite - 0.5, EPS, EPS, EPS, 0, 0, 0]]
    S.rise("site:garden", tsite + 3.0, tsite + 4.2); S.rise("site:east", tsite + 3.4, tsite + 4.6)
    for u in U("tree:"):
        tt = tsite + 3.8 + 0.5 * int(u.split(":")[1])
        S.keys(u, "b", [[0, EPS, EPS, EPS, 0, 0, 0], [tt - 0.004, EPS, EPS, EPS, 0, 0, 0], [tt, 0.15, 0.15, 0.15, 0, 0, 0], [tt + 3.0, 1, 1, 1, 0, 0, 0]])
    fur = sorted([u for u in items if KIND.get(u) == "furn"], key=lambda u: (BB[u][2] // 3, cx(u)))
    tfu = t_fin - 1.5
    for i, u in enumerate(fur): t0 = tfu + 0.09 * i; S.drop(u, t0, t0 + 0.45, dz=0.6)
    t_fur = tfu + 0.09 * len(fur) + 0.45
    # entrega: se retira el cerco, entran los carros, bajan las cortinas
    t_end = max(t_fur, tsite + 7.0) + 0.6
    S.u["fence"]["keys"] = [k for k in S.u["fence"]["keys"] if k[0] < 50] + [[t_end, 1, 1, 1, 0, 0, 0], [t_end + 0.8, 1, 1, EPS, 0, 0, 0], [t_end + 0.81, EPS, EPS, EPS, 0, 0, 0]]
    S.u["wc"]["keys"] = [k for k in S.u["wc"]["keys"] if k[0] < 50] + [[t_end - 0.4, 1, 1, 1, 0, 0, 0], [t_end - 0.1, 0.05, 0.05, 0.05, 0, 0, 0], [t_end - 0.09, EPS, EPS, EPS, 0, 0, 0]]
    for i, u in enumerate(sorted(U("car:"))):
        t0 = t_end + 1.0 + 0.7 * i
        S.keys(u, "c", [[0, EPS, EPS, EPS, 0, -9, -0.25], [t0 - 0.004, EPS, EPS, EPS, 0, -9, -0.25], [t0 + 0.3, 1, 1, 1, 0, -9, -0.25],
                        [t0 + 1.3, 1, 1, 1, 0, -2.6, -0.08], [t0 + 2.1, 1, 1, 1, 0, 0, 0]])
    t_cars = t_end + 1.0 + 0.7 * max(1, len(U("car:")) - 1) + 2.1
    for u in items:
        if KIND.get(u) == "cort": S.roll(u, t_cars + 0.2, t_cars + 1.2)
    END = round(t_cars + 7.5, 1)
    # ---------------- 8. camión mezclador: un viaje por colado
    kt = [[0, EPS, EPS, EPS, 0.6, 0, 0]]; rot = [[0, 0]]
    PARK = 16.5
    for (ta, tb) in TRIPS:
        ta -= 2.0
        kt += [[ta - 0.01, EPS, EPS, EPS, 0.6, 0, 0], [ta + 0.3, 1, 1, 1, 0.6, 0, 0], [ta + 1.9, 1, 1, 1, PARK, 0, 0], [tb, 1, 1, 1, PARK, 0, 0],
               [tb + 1.4, 1, 1, 1, 28.4, 0, 0], [tb + 1.7, EPS, EPS, EPS, 28.4, 0, 0], [tb + 1.72, EPS, EPS, EPS, 0.6, 0, 0]]
        a = rot[-1][1]; tt = ta
        while tt < tb + 1.7: tt += 0.5; a += 90; rot.append([round(tt, 3), a])
    S.keys("truck", "b", kt); S.keys("truckdrum", "c", [], rot={"axis": "x", "keys": rot}, parent="truck")
    # ---------------- 9. obreros
    ACT.sort()
    occ = {}
    floor_ok = {0: m.LOTP.buffer(-0.4), 1: m.FLOOR.buffer(-0.35)}
    def place(u, z, wi, t):
        ux, uy = cx(u), cyy(u)
        k_ = KIND.get(u)
        ang = 2 * math.pi * rnd(u, wi, round(t, 1)); r = 0.25 if k_ in ("pit", "foot", "ped", "bf") else 0.55 + 0.35 * rnd(wi, u)
        nx, ny = ux + r * math.cos(ang), uy + r * math.sin(ang)
        if k_ in ("pit", "foot", "ped", "bf") and z < -0.3:
            g_ = PLUGS[u][0] if u in PLUGS else PLUGS.get("pit:" + u.split(":", 1)[1], (None,))[0]
            if g_ is not None and not g_.is_empty:
                gi = g_.buffer(-0.2) if g_.buffer(-0.2).area > 0.05 else g_
                if not gi.contains(Point(nx, ny)): q = gi.representative_point(); nx, ny = q.x, q.y
            return nx, ny, z
        if k_ in ("vt", "pur", "lam"):
            inner = m.INT.buffer(-0.4)
            if not inner.contains(Point(nx, ny)): q = inner.exterior.interpolate(inner.exterior.project(Point(nx, ny))); nx, ny = q.x, q.y
            return nx, ny, (z if z < 7 else m.zr(ny) + 0.03)
        if z > 0.5 and not k_ in ("scaf", "step", "stw", "rail"):
            inner = floor_ok[1]
            if not inner.contains(Point(nx, ny)): q = inner.exterior.interpolate(inner.exterior.project(Point(nx, ny))); nx, ny = q.x, q.y
        elif k_ == "scaf":
            nx, ny = ux + (r - 0.7) * 0.5, (0.41 if u.startswith("sc:S") else uy);
            if u.startswith("sc:E"): nx = 25.47
            z = LIFTS[int(u.split(":")[3])][1] if int(u.split(":")[3]) < 4 else 8.0
            z = min(z, 8.0)
        else:
            if not floor_ok[0].contains(Point(nx, ny)): q = floor_ok[0].exterior.interpolate(floor_ok[0].exterior.project(Point(nx, ny))); nx, ny = q.x, q.y
        return nx, ny, z
    for wi in range(N_WK):
        x0, y0 = 7.5 + 1.25 * wi, -1.2
        pos = (x0, y0, -0.12)
        P = lambda p: (p[0] - 0.0, p[1] + 1.0, p[2] - 0.0)
        keys = [[0, 1, 1, 1, *P(pos)]]
        t = 0.8 + 0.2 * wi
        while t < t_end - 0.5:
            cand = [a for a in ACT if a[0] - 0.4 <= t <= a[1] + 0.8]
            if cand:
                best = min(cand, key=lambda a: math.dist((cx(a[2]), cyy(a[2])), pos[:2]) + 2.5 * abs(a[3] - pos[2]) + 5.0 * occ.get((a[2], round(t, 1)), 0) + 4.0 * rnd(a[2], wi, round(t, 1)))
                occ[(best[2], round(t, 1))] = occ.get((best[2], round(t, 1)), 0) + 1
                new = place(best[2], best[3], wi, t)
                if abs(new[2] - pos[2]) > 1.6:
                    keys += [[t, 1, 1, 1, *P(pos)], [t + 0.2, EPS, EPS, EPS, *P(pos)], [t + 0.3, EPS, EPS, EPS, *P(new)], [t + 0.55, 1, 1, 1, *P(new)]]
                else:
                    keys += [[t, 1, 1, 1, *P(pos)], [t + 0.9, 1, 1, 1, *P(new)]]
                pos = new
            t += 1.5
        fin = (18.6 + 1.1 * wi, -1.15, -0.12)
        if pos[2] > 1.0: keys += [[t_end, 1, 1, 1, *P(pos)], [t_end + 0.2, EPS, EPS, EPS, *P(pos)], [t_end + 0.3, EPS, EPS, EPS, *P((13.0, 0.4, 0.0))], [t_end + 0.5, 1, 1, 1, *P((13.0, 0.4, 0.0))]]
        else: keys += [[t_end + 0.5, 1, 1, 1, *P(pos)]]
        keys += [[t_end + 2.2, 1, 1, 1, *P(fin)]]
        S.keys(f"wk:{wi}", "b", keys)
    return S, END, dict(PB=LV["PB"], N1=LV["N1"], N2=LV["N2"], roof=t_roof, open=t_open, end=t_end)

def main():
    for lv in ("PB", "N1", "N2"):
        walls(lv); openings3d(lv); structure(lv); floors(lv); furniture(lv)
    stair(); roof(); pilasters(); site(); VA = construction_items()
    S, END, MARK = schedule(VA)
    holes = unary_union([g for (g, d) in PLUGS.values()])
    hp = polys(holes)
    data = dict(groups=OUT, lights=lights(), lot=[[x, y] for x, y in m.LOT], sched=dict(end=END, units=S.u),
                ground=dict(top=GROUND, bottom=SOIL, holes=[[[round(x, 4), round(y, 4)] for x, y in list(p.exterior.coords)[:-1]] for p in hp],
                            islands=[[[round(x, 4), round(y, 4)] for x, y in list(r.coords)[:-1]] for p in hp for r in p.interiors],
                            street=[-4.0, -9.3, 32.0, 0.0]))
    # Rev. K: plano para el minimapa del recorrido
    def rp(g): return [[round(x, 2), round(y, 2)] for x, y in list(g.exterior.coords)[:-1]]
    mp = {}
    for lv in ("PB", "N1", "N2"):
        mp[lv] = dict(z=m.LEVELS[lv], out=rp(m.FLOOR), rooms=[dict(n=r["name"], p=rp(r["poly"]), **({"a": r["apt"]} if r.get("apt") else {})) for r in m.room_polys(lv) if r["poly"].geom_type == "Polygon"])
    mp["AZ"] = dict(z=9.05, out=rp(m.FLOOR), rooms=[dict(n="Azotea", p=rp(m.INT))])
    data["map"] = dict(levels=mp, lot=[[x, y] for x, y in m.LOT], stair=rp(m.stair_poly()) if m.stair_poly().geom_type == "Polygon" else [])
    s = json.dumps(data, separators=(",", ":"))
    open(rutas.tmp("model3d.json"), "w").write(s)
    units = set(it.get("u") for L in OUT.values() for it in L)
    miss = sorted(u for u in units if u and u not in S.u and u not in ("openonly", "roofsolid", "street"))
    print({k: len(v) for k, v in OUT.items()}, round(len(s) / 1024), "KB · unidades", len(S.u), "· sin cronograma:", miss[:20], len(miss), "· fin", END)
    print({k: (round(v[0], 1), v[1]) if isinstance(v, tuple) else round(v, 1) for k, v in MARK.items()}, "islas", len(data["ground"]["islands"]))

if __name__ == "__main__":
    main()
