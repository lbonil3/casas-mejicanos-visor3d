"""Rev. J: hojas nuevas de coordinación y concepto (G-03, G-04, G-05)."""
import math
import m, mep, plans, elev
from dr import *
from shapely.geometry import Point, LineString, Polygon, box, MultiPoint
from shapely.ops import unary_union
import se

AFC, ACC, ANC = "#1f5fa8", "#c0392b", "#7a4a1e"
RED = "#b3261e"

# ------------------------------------------------------------------ datos de coordinación
def beams():
    """Vigas con huella en planta, peralte y zonas de 2h junto a cada columna."""
    cm = {c["id"]: c for c in m.COLUMNS + m.ST_COLS}
    out = []
    for a, b, pa, pb in m.beam_lines():
        bw, h = m.beam_sec(a, b)
        L = LineString([pa, pb]); g = L.buffer(bw / 2, cap_style=2)
        z2 = []
        for cid in (a, b):
            c = cm.get(cid)
            if not c: continue
            cp = m.col_poly(c)
            z2.append(g.intersection(cp.buffer(2 * h, join_style=2)).difference(cp))
        out.append(dict(a=a, b=b, pa=pa, pb=pb, bw=bw, h=h, line=L, poly=g, z2=unary_union(z2) if z2 else Polygon(), typ=se.beam_type(a, b)))
    return out

ROOMS = None
def room_at(x, y):
    global ROOMS
    if ROOMS is None: ROOMS = m.room_polys("N1")
    P = Point(x, y)
    return min(ROOMS, key=lambda r: r["poly"].distance(P))

def ceil_rel(x, y):
    return m.CEIL_REL.get(room_at(x, y)["code"])

def crossings():
    """Cruces de tuberías de agua (AF/AC) y de drenajes con vigas, clasificados."""
    B = beams(); out = []
    def scan(routes, kind):
        for pl in routes:
            for p, q in zip(pl[:-1], pl[1:]):
                if p == q: continue
                seg = LineString([p, q])
                for bm in B:
                    I = seg.intersection(bm["line"])
                    if I.is_empty or I.geom_type != "Point": continue
                    x, y = I.x, I.y
                    in2h = bm["z2"].buffer(0.02).contains(Point(x, y))
                    # ambientes a ambos lados del cruce
                    d = (q[0] - p[0], q[1] - p[1]); n = math.hypot(*d); d = (d[0] / n, d[1] / n)
                    r1 = ceil_rel(x - d[0] * 0.30, y - d[1] * 0.30); r2 = ceil_rel(x + d[0] * 0.30, y + d[1] * 0.30)
                    low = (r1 is not None and r1 < 2.40) or (r2 is not None and r2 < 2.40)
                    if kind == "AN": sol, ok = "rediseñar: un drenaje no cruza vigas", False
                    elif low: sol, ok = "pasa bajo la viga a +2.38 (cielo +2.30)", True
                    elif not in2h: sol, ok = "camisa PVC Ø 2\" a media altura del peralte", True
                    else: sol, ok = "conflicto: zona de 2h", False
                    out.append(dict(kind=kind, x=x, y=y, beam=f"{bm['a']}–{bm['b']}", typ=bm["typ"], in2h=in2h, low=low, sol=sol, ok=ok,
                                    code=("U" if (low and kind != "AN") else ("S" if ok else "X"))))
    scan(mep.AF["T"], "AF"); scan(mep.AC["T"], "AC"); scan(mep.AN_T, "AN")
    # un solo registro por punto (AF y AC paralelas cuentan juntas)
    uniq = []
    for c in out:
        dup = next((u for u in uniq if math.hypot(u["x"] - c["x"], u["y"] - c["y"]) < 0.35 and u["beam"] == c["beam"] and u["code"] == c["code"]), None)
        if dup: dup["kind"] = "AF + AC" if {dup["kind"], c["kind"]} == {"AF", "AC"} else dup["kind"]
        else: uniq.append(c)
    uniq.sort(key=lambda c: ({"X": 0, "S": 1, "U": 2}[c["code"]], c["x"]))
    n = {"S": 0, "U": 0, "X": 0}
    for c in uniq:
        n[c["code"]] += 1; c["id"] = f"{c['code']}-{n[c['code']]}"
    return uniq

# viguetas nominales (@0.70 a partir de la cara de la viga + 0.35; el fabricante ajusta el modulado)
def joist_lines():
    L = []
    for x0, x1 in ((0.54, 3.95), (3.95, 7.95), (7.95, 11.55), (11.55, 14.45), (14.45, 18.05), (18.05, 21.70), (21.70, 26.36)):
        y = 1.15 + 0.15 + 0.35
        while y < 6.60 - 0.15 - 0.20:
            L.append(("x", y, x0, x1)); y += 0.70
    x = 7.80 - 0.35
    while x > 1.5:
        L.append(("y", x, 6.60, 12.6)); x -= 0.70
    for x0, x1 in ((18.05, 21.70), (21.70, 26.70)):
        x = x0 + 0.15 + 0.35
        while x < x1 - 0.15 - 0.15:
            L.append(("y", x, 6.60, 9.9)); x += 0.70
    fl = m.FLOOR
    segs = []
    for d, v, a, b in L:
        g = (LineString([(a, v), (b, v)]) if d == "x" else LineString([(v, a), (v, b)])).intersection(fl)
        for gg in getattr(g, "geoms", [g]):
            if gg.length > 0.3: segs.append(gg)
    bp = unary_union([bm["poly"] for bm in beams()])
    return [s.difference(bp) for s in segs]

FIXD = {"wc": ('Ø 4"', 0.055), "shower": ('Ø 2"', 0.030), "lav": ('Ø 1½"', 0.024), "sink": ('Ø 2"', 0.030), "washer": ('Ø 2"', 0.030), "stack": ('Ø 2"', 0.030)}
FIXN = {"wc": "inodoro", "shower": "ducha", "lav": "lavamanos", "sink": "fregadero", "washer": "lavadora", "stack": "lavadora-secadora"}
def penetrations():
    """Perforaciones de losa (bajantes y desagües de artefactos): contra vigas, columnas y el modulado nominal de viguetas."""
    import shi
    J = unary_union(joist_lines())
    BP = unary_union([bm["poly"] for bm in beams()] + [m.col_poly(c) for c in m.COLUMNS + m.ST_COLS])
    fx = shi.fixtures()
    P = [(k, x, y, 'Ø 4"', 0.055) for k, (x, y) in mep.BAN.items()]
    for pl in mep.AN_T:
        x, y = pl[0]
        t = shi.near_fixture((x, y), fx, tol=1.3) or "lav"
        if any(math.hypot(x - q[1], y - q[2]) < 0.05 for q in P): continue
        P.append((FIXN[t], x, y) + FIXD[t])
    out = []
    for i, (nm, x, y, d, r) in enumerate(P):
        c_ = Point(x, y)
        onb = BP.intersects(c_.buffer(r + 0.03))
        clear = J.distance(c_) - 0.06 - r                       # vigueta de 0.12 de ancho
        out.append(dict(id=f"P-{i + 1}", name=nm, x=x, y=y, d=d, r=r, clear=clear, onbeam=onb, ok=(clear >= 0.045 and not onb)))
    return out

# ------------------------------------------------------------------ G-05
def zone_fill(ax):
    for r in m.room_polys("N1"):
        rel = m.CEIL_REL.get(r["code"])
        if rel is None: continue
        shp(ax, r["poly"], fc=("#dfeaf6" if rel > 2.40 else "#fbe7c6"), ec="none", z=0.5)

def G05(pdf):
    fig, fr = page("G-05", "Coordinación de instalaciones y estructura (típica N1 y N2)", "1:100 / 1:20 / 1:10")
    ax = sax(fig, 0.55, 4.55, (-0.6, 27.6), (0.3, 13.6), 100)
    zone_fill(ax)
    plans.draw_walls(ax, "N1", fade=True)
    for s_ in joist_lines():
        for g in getattr(s_, "geoms", [s_]):
            if g.length > 0.2: line(ax, list(g.coords), c="#9aa7b4", lw=0.25, z=1.2)
    B = beams()
    for bm in B:
        shp(ax, bm["poly"], fc="#ececec", ec="#555", lw=0.35, z=2)
        shp(ax, bm["z2"], fc="none", ec=RED, lw=0.0, hatch="////", z=2.1)
    for c in m.COLUMNS + m.ST_COLS: shp(ax, m.col_poly(c), fc="k", ec="k", lw=0.3, z=3)
    for pl in mep.AF["T"]:
        if len(pl) > 1: line(ax, pl, c=AFC, lw=1.0, z=5)
    for pl in mep.AC["T"]: line(ax, pl, c=ACC, lw=0.8, ls=(0, (4, 1.5)), z=5)
    for pl in mep.AN_T: line(ax, pl, c=ANC, lw=1.1, z=4.5)
    for k, (x, y) in mep.BAN.items():
        ax.add_patch(Circle((x, y), 0.11, fc="white", ec=ANC, lw=0.8, zorder=6)); txt(ax, x + 0.18, y + 0.22, k, fs=3.6, color=ANC, ha="left", z=9)
    shp(ax, box(11.61, 2.6, 11.91, 3.2), fc="white", ec="k", lw=0.4, z=6, hatch="xxxx"); txt(ax, 11.76, 3.42, "DH", fs=3.6, z=9)
    C = crossings()
    for c in C:
        col = {"S": "#1d7a3a", "U": "#8a5a00", "X": RED}[c["code"]]
        if c["code"] == "S":
            ax.add_patch(Circle((c["x"], c["y"]), 0.16, fc="white", ec=col, lw=0.9, zorder=8))
        elif c["code"] == "U":
            ax.add_patch(RegularPolygon((c["x"], c["y"]), 4, radius=0.20, orientation=math.pi / 4, fc="white", ec=col, lw=0.9, zorder=8))
        else:
            ax.add_patch(RegularPolygon((c["x"], c["y"]), 3, radius=0.22, fc="white", ec=col, lw=1.0, zorder=8))
        txt(ax, c["x"], c["y"], c["id"].split("-")[1], fs=3.2, color=col, bold=True, z=9)
    Pn = penetrations()
    for p in Pn:
        col = "#1d7a3a" if p["ok"] else RED
        ax.add_patch(Circle((p["x"], p["y"]), max(p["r"], 0.05) + 0.04, fc="none", ec=col, lw=0.7, ls=(0, (2, 1)), zorder=7.5))
    txt(ax, 24.6, 12.9, "", fs=3)
    plans.axes(ax, "N1", fs=4.4, r=0.20, top=13.0)
    north(ax, 26.6, 11.9, r=0.35)
    dtitle(fr, 0.6, 4.33, 1, "PLANTA DE COORDINACIÓN — TÍPICA N1 Y N2", "1:100", "vigas con zonas de 2h, viguetas @0.70, rutas de agua y drenajes, cruces y perforaciones", fs=7.2)

    # ---------------- leyenda y reglas (columna derecha)
    x0, y = 12.05, 10.48
    fr.text(x0, y, "LEYENDA", fontsize=6.6, fontweight="bold"); y -= 0.21
    def sw(fc, ec, t, hatch=None):
        nonlocal y
        fr.add_patch(Rectangle((x0, y - 0.06), 0.34, 0.12, fc=fc, ec=ec, lw=0.4, hatch=hatch)); fr.text(x0 + 0.45, y, t, fontsize=5.2, va="center"); y -= 0.18
    def ln_(c, lw, ls, t):
        nonlocal y
        fr.plot([x0, x0 + 0.34], [y, y], color=c, lw=lw, ls=ls); fr.text(x0 + 0.45, y, t, fontsize=5.2, va="center"); y -= 0.18
    sw("#dfeaf6", "none", "Cielo a +2.45 (cocinas y pasillo común): tubería por el plenum, eje +2.70")
    sw("#fbe7c6", "none", "Cielo a +2.30 (pasillos y baños): tubería bajo las vigas, eje +2.38")
    sw("#ececec", "#555", "Viga V-1 / V-2 (0.30 × 0.50 / 0.55)")
    sw("white", RED, "Zona de 2h junto a columna: prohibido perforar la viga", hatch="////")
    ln_("#9aa7b4", 0.6, "-", "Viguetas, modulado nominal @0.70 (el fabricante lo ajusta)")
    ln_(AFC, 1.0, "-", "Agua fría (PVC)"); ln_(ACC, 0.8, (0, (4, 1.5)), "Agua caliente (CPVC)"); ln_(ANC, 1.1, "-", "Drenaje bajo losa, al bajante BAN")
    fr.add_patch(Circle((x0 + 0.17, y), 0.065, fc="white", ec="#1d7a3a", lw=0.8)); fr.text(x0 + 0.45, y, "S — camisa en viga (dejar antes del colado)", fontsize=5.2, va="center"); y -= 0.18
    fr.add_patch(RegularPolygon((x0 + 0.17, y), 4, radius=0.08, orientation=math.pi / 4, fc="white", ec="#8a5a00", lw=0.8)); fr.text(x0 + 0.45, y, "U — paso bajo la viga, dentro del cielo de +2.30", fontsize=5.2, va="center"); y -= 0.18
    fr.add_patch(Circle((x0 + 0.17, y), 0.07, fc="none", ec="#1d7a3a", lw=0.7, ls=(0, (2, 1)))); fr.text(x0 + 0.45, y, "Perforación de losa en bovedilla (roja si cae sobre vigueta)", fontsize=5.2, va="center"); y -= 0.26
    nS = sum(1 for c in C if c["code"] == "S"); nU = sum(1 for c in C if c["code"] == "U"); nX = sum(1 for c in C if c["code"] == "X")
    nP = len(Pn); nPx = sum(1 for p in Pn if not p["ok"])
    y = notes(fr, x0, y, [
        "REGLAS DE COORDINACIÓN",
        f"1. Resultado por nivel: {nS} camisas en vigas, {nU} pasos bajo vigas, {nX} conflictos; {nP} perforaciones de losa, {nPx} a reubicar.",
        "2. No se perfora ninguna viga en las zonas de 2h ni en los nudos. Las camisas van en el tercio medio del peralte, separadas ≥ 0.30 m y a ≥ 2h de la cara de la columna; se dejan antes del colado y las aprueba el ingeniero (visitas 4 a 6).",
        "3. Ningún drenaje cruza una viga: cada ramal llega a su bajante dentro del mismo paño, con pendiente de 2 %.",
        "4. Perforaciones de losa solo por bovedilla, a ≥ 5 cm de la vigueta; antes de pedir la losa, el fabricante ajusta el modulado a estas posiciones.",
        "5. Conduit eléctrico por la capa de compresión hasta Ø 1\"; cajas de luminaria en bovedilla, no sobre viguetas.",
        "6. Sobre el tablero TA queda libre la franja de 0.30 m de ancho hasta la losa: ninguna tubería de agua pasa por encima.",
    ], fs=5.2, width=82)

    # ---------------- tabla de cruces y perforaciones
    rows = [["ID", "Tipo", "x, y (m)", "Viga / elemento", "Verificación", "Solución"]]
    for c in C:
        rows.append([c["id"], c["kind"], f"{c['x']:.2f}, {c['y']:.2f}", f"{c['typ']} {c['beam']}", "en 2h" if c["in2h"] else "fuera de 2h", c["sol"]])
    yb = table(fr, x0, y - 0.12, [0.32, 0.5, 0.62, 0.85, 0.6, 1.66], rows, fs=4.6, rh=0.14, align=["c", "c", "c", "l", "c", "l"])
    fr.text(x0, y - 0.04, "CRUCES DE TUBERÍAS CON VIGAS (POR NIVEL)", fontsize=5.8, fontweight="bold")
    bad = [p for p in Pn if not p["ok"]]
    onb = [p for p in Pn if p["onbeam"]]
    txt_ = (f"PERFORACIONES DE LOSA ({nP} por nivel): ninguna cae sobre viga o columna. " if not onb else f"PERFORACIONES: {len(onb)} sobre viga o columna (reubicar). ") + \
           ("Con el modulado nominal todas caen en bovedilla." if not [p for p in bad if not p["onbeam"]] else
            "Con el modulado nominal caen sobre vigueta: " + ", ".join(f"{p['name']} ({p['x']:.2f}, {p['y']:.2f})" for p in bad if not p["onbeam"]) + ": el fabricante corre esas viguetas o las duplica a los lados del hueco (E-12, detalle 6).")
    notes(fr, x0, yb - 0.12, [txt_], fs=5.0, width=88)

    # ---------------- detalle 2: sección de pasillo 1:20
    ax2 = sax(fig, 0.70, 1.75, (-1.07, 1.30), (2.05, 3.12), 20)
    corridor_section(ax2)
    dtitle(fr, 0.6, 1.58, 2, "PASO BAJO VIGA EN PASILLO", "1:20", "corte por el eje del pasillo", fs=7.0)
    # ---------------- detalle 3: camisa en viga 1:10 (elevación de viga)
    ax3 = sax(fig, 5.65, 1.75, (-0.25, 1.85), (2.30, 3.08), 20)
    sleeve_detail(ax3)
    dtitle(fr, 5.5, 1.58, 3, "CAMISA EN VIGA (ELEVACIÓN)", "1:20", "ejes 4 y 5, y = 3.40", fs=7.0)
    # ---------------- detalle 4: perforación en losa 1:20 (planta)
    ax4 = sax(fig, 10.05, 1.75, (-0.10, 1.12), (-0.10, 0.82), 20)
    hole_detail(ax4)
    dtitle(fr, 9.9, 1.58, 4, "PERFORACIÓN EN BOVEDILLA (PLANTA)", "1:20", None, fs=7.0)
    save(pdf, fig)
    return C, Pn

def corridor_section(ax):
    """Corte longitudinal del pasillo en el cruce con la viga del eje 3: la tubería pasa bajo la viga, sobre el cielo de +2.30."""
    for x0, x1 in ((-1.05, -0.15), (0.15, 1.05)):
        rect(ax, x0, 2.75, x1, 2.95, fc="white", ec="k", lw=0.45, z=3)                       # bovedilla
        rect(ax, x0, 2.95, x1, 3.00, fc=elev.CONC, ec="k", lw=0.4, z=4)                       # capa de compresión
        for xb in (x0 + 0.27, x0 + 0.62):
            if xb < x1 - 0.05: line(ax, [(xb, 2.75), (xb, 2.95)], c="#888", lw=0.3, z=3.5)
    rect(ax, -0.15, 2.45, 0.15, 3.00, fc=elev.CONC, ec="k", lw=0.6, z=4)                      # viga V-2 cortada
    rect(ax, -1.05, 2.29, 1.05, 2.30, fc="#d9d9d9", ec="k", lw=0.6, z=5)                       # cielo tablayeso
    for x in (-0.80, -0.35, 0.35, 0.80): line(ax, [(x, 2.30), (x, 2.75 if abs(x) > 0.2 else 2.45)], c="#777", lw=0.35, z=3)
    line(ax, [(-1.05, 2.385), (1.05, 2.385)], c=AFC, lw=1.6, z=6)                              # AF
    line(ax, [(-1.05, 2.355), (1.05, 2.355)], c=ACC, lw=1.1, ls=(0, (4, 1.6)), z=6)           # AC
    for x in (-0.55, 0.55): rect(ax, x - 0.03, 2.335, x + 0.03, 2.41, fc="none", ec="#555", lw=0.4, z=6.5)   # abrazaderas
    line(ax, [(-1.05, 2.975), (1.05, 2.975)], c="#7a7a7a", lw=0.6, ls=(0, (2, 1.2)), z=6)      # conduit en capa de compresión
    leader(ax, (0.62, 2.385), (0.62, 2.18), "AF Ø 3/4\" y AC Ø 1/2\" a +2.38", fs=4.4)
    leader(ax, (-0.10, 2.62), (-0.95, 2.62), "viga V-2 (eje 3)", fs=4.4)
    leader(ax, (-0.62, 2.30), (-0.95, 2.16), "cielo tablayeso RH 1/2\" +2.30", fs=4.4)
    leader(ax, (0.80, 2.85), (0.42, 3.06), "vigueta y bovedilla h 0.25", fs=4.4)
    leader(ax, (-0.80, 2.975), (-0.95, 3.06), "conduit ≤ Ø 1\"", fs=4.4)
    for z, t in ((2.30, "+2.30"), (2.45, "+2.45"), (2.75, "+2.75"), (3.00, "+3.00")):
        line(ax, [(1.08, z), (1.14, z)], c="k", lw=0.4, z=5); txt(ax, 1.16, z, t, fs=4.0, ha="left", z=6)

def sleeve_detail(ax):
    """Tramo de viga junto a la columna: zona de 2h, estribos y camisa a media altura."""
    rect(ax, -0.25, 2.30, 0.0, 3.08, fc=elev.CONC, ec="k", lw=0.5, z=3)                       # columna
    rect(ax, 0.0, 2.45, 1.85, 3.00, fc="white", ec="k", lw=0.6, z=3)
    rect(ax, 0.0, 2.45, 1.10, 3.00, fc="none", ec=RED, lw=0.0, hatch="////", z=3.1)
    for x in [0.05 + 0.10 * k for k in range(11)] + [1.30, 1.50, 1.70]: line(ax, [(x, 2.49), (x, 2.96)], c="#555", lw=0.35, z=4)
    for z in (2.50, 2.95): line(ax, [(0.0, z), (1.85, z)], c="k", lw=0.6, z=4)
    ax.add_patch(Circle((1.40, 2.72), 0.0254, fc="white", ec="#1d7a3a", lw=1.2, zorder=6))
    dim(ax, (0.0, 2.36), (1.10, 2.36), 0, "zona 2h = 1.10", fs=4.2, ext=False)
    dim(ax, (1.40, 2.45), (1.40, 2.72), 0.30, "0.27", fs=4.0)
    leader(ax, (1.42, 2.74), (1.55, 2.98), "camisa PVC Ø 2\" (eje +2.70)", fs=4.4)
    txt(ax, -0.12, 2.75, "columna", fs=4.0, rot=90, color="white", z=6)

def hole_detail(ax):
    """Planta: viguetas @0.70, bovedilla y perforación de Ø 4\" a ≥ 5 cm de la vigueta."""
    for x in (0.0, 0.70):
        rect(ax, x - 0.06, -0.10, x + 0.06, 0.82, fc=elev.CONC, ec="k", lw=0.3, z=3)
    for x0 in (0.06, 0.76):
        for k in range(4): rect(ax, x0, -0.10 + k * 0.23, x0 + 0.58, -0.10 + (k + 1) * 0.23, fc="white", ec="#999", lw=0.3, z=2)
    ax.add_patch(Circle((0.35, 0.36), 0.057, fc="white", ec=ANC, lw=1.0, zorder=5))
    dim(ax, (0.06, 0.58), (0.293, 0.58), 0, "≥ 0.05", fs=4.0, ext=False)
    leader(ax, (0.39, 0.33), (0.80, 0.12), "Ø 4\" por\nbovedilla", fs=4.4)
    leader(ax, (0.70, 0.70), (0.80, 0.76), "vigueta", fs=4.4)

# ================================================================== G-03 concepto
USE = {"apA": ("#257de0", "Apartamentos A"), "apB": ("#00b894", "Apartamentos B"), "apC": ("#e0603a", "Apartamento C (PB)"), "circ": ("#f2a600", "Circulación común"),
       "park": ("#b9b9b9", "Estacionamiento"), "serv": ("#8e8e8e", "Servicios y bodegas"), "terr": ("#9cc184", "Azotea transitable y patio")}

def use_of(r, level):
    if level == "PB":
        if r["fin"] == "PB-PQ": return "park"
        if r["code"] == "PB-04": return "circ"
        if r.get("apt") == "C": return "apC"          # Rev. L
        return "serv"
    if r["code"] == "H": return "circ"
    return "apA" if r.get("apt") == "A" else "apB"

def program_rows():
    S = __import__("sa").site_numbers()
    out = {}
    for lv, k in (("PB", 1), ("N1", 2)):
        for r in m.room_polys(lv):
            u = use_of(r, lv); out[u] = out.get(u, 0.0) + r["area"] * k
    stair = m.stair_poly().area * 3
    out["circ"] += stair
    out["terr"] = m.INT.difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20)).area + S["garden"]
    return out

def G03(pdf):
    import sf
    fig, fr = page("G-03", "Concepto y estrategia de diseño", "Sin escala / 1:150 / 1:250")
    fr.text(0.7, 10.45, "Un patio, una escalera abierta", fontsize=16, fontweight="bold", va="top")
    fr.text(0.7, 10.02, "y cinco apartamentos en tres plantas", fontsize=16, fontweight="bold", va="top", color="#666")
    y = notes(fr, 0.7, 9.50, [
        "El edificio ocupa la esquina con un bloque compacto de tres plantas que libera un patio-jardín al norte. "
        "Una sola escalera, abierta y al centro, sirve a los cuatro apartamentos de arriba: ventila, se ilumina sola y evita un ascensor.",
        "La planta baja guarda cinco autos, los servicios y un apartamento de un dormitorio con entrada propia y salida al jardín; los dos niveles superiores son para vivir, con dormitorios y baños hacia el patio "
        "y salas hacia la calle. La azotea con pérgolas es el área común del edificio.",
    ], fs=6.4, width=82, lh=1.38)
    ideas = [("1", "Esquina y retiro", "Lote catastral de 262.6 m²: la fachada sigue el pasaje y deja un jardín frontal de hasta 1.60 m; ochave amplio en la esquina, con la entrada del apto. C."),
             ("2", "Patio al norte", "Luz y ventilación para baños y dormitorios; jardín sobre suelo natural."),
             ("3", "Escalera abierta", "Circulación ventilada, sin costos de ascensor ni de presurización."),
             ("4", "Apilado simple", "Baños y cocinas uno sobre otro: bajantes rectos y cuatro ductos."),
             ("5", "Azotea útil", "Terraza común con pérgolas en lugar de un techo que nadie usa.")]
    y -= 0.18
    for n, t, d in ideas:
        fr.add_patch(Circle((0.86, y - 0.02), 0.13, fc="#1c1c1c", ec="none")); fr.text(0.86, y - 0.02, n, fontsize=6.4, color="white", ha="center", va="center", fontweight="bold")
        fr.text(1.10, y + 0.05, t, fontsize=6.4, fontweight="bold", va="center"); fr.text(1.10, y - 0.13, d, fontsize=5.5, va="center", color="#444"); y -= 0.42
    # ---------------- sección diagrama: luz y ventilación (corte C-C) 1:150
    axs = sax(fig, 0.95, 1.90, (-1.4, 13.6), (-0.4, 12.2), 150)
    elev.section(axs, ("x", 6.0), +1, (-0.5, 13.5), labels=False)
    for z in (1.6, 4.6, 7.6):
        arrow(axs, (-1.2, z), (11.9, z), lw=0.9, c="#257de0", hw=0.25)
    a = math.radians(52.9); x1, z1 = 0.4, 9.05; axs.plot([x1 - 2.4 * math.cos(a), x1], [z1 + 2.4 * math.sin(a), z1], color="#f2a600", lw=1.2, zorder=9)
    txt(axs, x1 - 1.4, z1 + 2.75, "21 dic · 53°", fs=4.6, color="#8a5a00", z=10)
    a = math.radians(80.3); x1, z1 = 12.6, 9.05; axs.plot([x1 + 2.6 * math.cos(a), x1], [z1 + 2.6 * math.sin(a), z1], color="#f2a600", lw=1.2, zorder=9)
    txt(axs, x1 - 0.3, z1 + 2.85, "21 jun · 80° (norte)", fs=4.6, color="#8a5a00", z=10, ha="right")
    txt(axs, 5.6, 10.9, "brisa del sur (marzo a octubre): ventilación cruzada de la calle al patio", fs=4.6, color="#1f5fa8", z=10)
    title_under(fr, axs, "LUZ Y VENTILACIÓN — CORTE C-C", "1:150 · apartamento A; calle a la izquierda, patio a la derecha", dy=0.20, fs=6.6)
    # ---------------- axonometría explotada de usos
    ax = fig.add_axes([5.35 / PW, 3.95 / PH, 5.75 / PW, 6.55 / PH]); ax.axis("off"); ax.set_aspect("equal")
    items = []
    lift = {"PB": 0.0, "N1": 13.0, "N2": 26.0}
    for lv in ("PB", "N1", "N2"):
        zb = lift[lv]
        for r in m.room_polys("PB" if lv == "PB" else "N1"):
            u = use_of(r, "PB" if lv == "PB" else "N1")
            items.append((r["poly"].buffer(-0.05, join_style=2), zb, zb + 0.35, USE[u][0], 1.0))
        items.append((m.stair_poly().buffer(-0.05, join_style=2), zb, zb + 0.35, USE["circ"][0], 1.0))
    zt = 39.0
    roof = m.INT.difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20))
    items.append((roof.buffer(-0.05, join_style=2), zt, zt + 0.25, USE["terr"][0], 1.0))
    for (x0, y0, x1, y1) in m.PERGOLAS:
        for k in range(7):
            yy = y0 + (y1 - y0) * k / 6
            items.append((box(x0, yy - 0.04, x1, yy + 0.04), zt + 2.2, zt + 2.3, "#8b5e3c", 1.0))
    g = m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
    items.append((g, -0.02, 0.05, USE["terr"][0], 1.0))
    (x0, x1, y0, y1), proj = sf.render(ax, items, az=-38, el=22, lw=0.25)
    for zb in (13.0, 26.0, 39.0):
        for (px, py) in ((0.32, 1.0), (25.58, 2.17), (26.97, 8.33)):
            a_, b_ = proj((px, py, zb - 13.0 + 0.35))[0], proj((px, py, zb))[0]
            ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color="#a0a0a0", lw=0.4, ls=(0, (2, 2)), zorder=1)
    labs = ((0.35, "PLANTA BAJA", "5 autos, vestíbulo, servicios y apto. C"), (13.35, "NIVEL 1", "apartamentos A y B"),
            (26.35, "NIVEL 2", "apartamentos A y B"), (39.25, "AZOTEA", "terraza común con pérgolas"))
    for zb, t, d in labs:
        (px, py), _ = proj((0.32, 1.0, zb))
        ax.plot([px, x0 - 0.6], [py, py + 0.5], color="#555", lw=0.4, zorder=20)
        ax.text(x0 - 0.9, py + 0.75, t, fontsize=6.0, fontweight="bold", ha="right", va="bottom", zorder=20)
        ax.text(x0 - 0.9, py + 0.25, d, fontsize=5.2, ha="right", va="top", color="#555", zorder=20)
    ax.set_xlim(x0 - 12.0, x1 + 0.4); ax.set_ylim(y0 - 0.4, y1 + 0.6)
    dtitle(fr, 5.35, 3.72, 1, "USOS POR NIVEL — AXONOMETRÍA EXPLOTADA", "sin escala", "desde el sureste", fs=7.0)
    # ---------------- programa (barra única con etiquetas directas)
    P = program_rows(); tot = sum(P.values())
    lx, ly = 5.45, 3.05
    fr.text(lx, ly + 0.12, f"PROGRAMA — {tot:,.0f} m² ENTRE ÁREAS ÚTILES, CIRCULACIÓN Y AZOTEA", fontsize=6.4, fontweight="bold", va="bottom")
    order = ["apA", "apB", "apC", "circ", "park", "serv", "terr"]
    xx = lx; Wb = 5.5
    for k in order:
        w = Wb * P[k] / tot
        fr.add_patch(Rectangle((xx, ly - 0.24), max(w - 0.03, 0.01), 0.24, fc=USE[k][0], ec="none")); xx += w
    ly -= 0.42
    for i, k in enumerate(order):
        cx = lx + (i % 2) * 2.85; cy = ly - (i // 2) * 0.20
        fr.add_patch(Rectangle((cx, cy - 0.055), 0.20, 0.11, fc=USE[k][0], ec="none"))
        fr.text(cx + 0.28, cy, f"{USE[k][1]}  ·  {P[k]:.0f} m² ({P[k] / tot * 100:.0f} %)", fontsize=5.4, va="center")
    # ---------------- plantas diagrama 1:250: accesos (PB) y zonas (N1)
    for i, (lv, t) in enumerate((("PB", "ACCESOS Y CIRCULACIÓN — PB"), ("N1", "ZONAS DEL APARTAMENTO — N1 Y N2"))):
        axp = sax(fig, 11.65, 7.85 - i * 3.05, (-0.8, 28.6), (-2.0, 13.6), 250)
        for r in m.room_polys(lv):
            if lv == "PB": fc = USE[use_of(r, "PB")][0]
            else: fc = {"SOC": "#f6c89a", "COC": "#f6c89a", "DOR": "#b8d4f0", "BAN": "#9fd8cb", "VES": USE["circ"][0]}.get(r["fin"], "#ddd")
            shp(axp, r["poly"], fc=fc, ec="white", lw=0.3, z=2, alpha=0.95)
        shp(axp, unary_union([m.ext_walls(lv), m.int_walls(lv)]), fc="#444", ec="none", z=3)
        shp(axp, m.stair_poly(), fc=USE["circ"][0], ec="white", lw=0.3, z=2)
        plans.draw_lot(axp, fade=True)
        if lv == "PB":
            arrow(axp, (13.0, -1.8), (13.0, 6.4), lw=1.2, c="#c0392b", hw=0.35)
            for xc in (2.30, 5.95, 9.70, 16.25, 19.85): arrow(axp, (xc, -1.8), (xc, 2.8), lw=0.9, c="#1c1c1c", hw=0.3)
            arrow(axp, (22.55, -1.8), (22.55, 1.6), lw=1.0, c="#c0392b", hw=0.3)          # Rev. L: entrada propia del apto. C
        else:
            for (x, y_, t_) in ((6.3, 3.3, "social"), (19.3, 3.3, "social"), (6.0, 9.6, "privado"), (19.8, 8.2, "privado"), (2.9, 9.9, "húmedo"), (24.2, 7.5, "húmedo")):
                txt(axp, x, y_, t_, fs=5.0, bold=True)
        title_under(fr, axp, t, "1:250", dy=0.20, fs=6.4)
    ly = 1.95
    fr.add_patch(FancyArrowPatch((11.75, ly + 0.38), (12.2, ly + 0.38), arrowstyle="-|>,head_width=0.07,head_length=0.11", lw=1.1, color="#c0392b"))
    fr.text(12.3, ly + 0.38, "peatones: calle → vestíbulo → escalera abierta; el apto. C entra por su puerta al pasaje", fontsize=5.3, va="center")
    fr.add_patch(FancyArrowPatch((11.75, ly + 0.19), (12.2, ly + 0.19), arrowstyle="-|>,head_width=0.07,head_length=0.11", lw=0.9, color="#1c1c1c"))
    fr.text(12.3, ly + 0.19, "autos: entrada directa a cada cajón desde el Pje. Quinta Amalia", fontsize=5.3, va="center")
    for k, (c, t) in enumerate((("#f6c89a", "social"), ("#b8d4f0", "privado"), ("#9fd8cb", "húmedo"), (USE["circ"][0], "circulación común"))):
        fr.add_patch(Rectangle((11.75 + k * 1.15, ly - 0.055), 0.20, 0.11, fc=c, ec="none")); fr.text(12.0 + k * 1.15, ly, t, fontsize=5.1, va="center")
    save(pdf, fig)

# ================================================================== G-04 sitio y parámetros urbanos
LAT = 13.69
def sun_pos(decl, hour):
    """Altura y azimut (desde el norte, en grados) del sol para la latitud del sitio; hora solar."""
    phi, d = math.radians(LAT), math.radians(decl); H = math.radians(15 * (hour - 12))
    alt = math.asin(math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.cos(H))
    cosA = (math.sin(d) - math.sin(alt) * math.sin(phi)) / (math.cos(alt) * math.cos(phi))
    A = math.degrees(math.acos(max(-1, min(1, cosA))))
    if hour > 12: A = 360 - A
    return math.degrees(alt), A

def sun_chart(ax):
    """Carta solar polar (equidistante): r = 90° − altura."""
    for alt in (0, 30, 60):
        ax.add_patch(Circle((0, 0), 90 - alt, fill=False, ec="#c9c9c9", lw=0.4, zorder=1))
        if alt: ax.text(0.6, 90 - alt + 1, f"{alt}°", fontsize=4.2, color="#777", zorder=2)
    for az in range(0, 360, 30):
        a = math.radians(az); ax.plot([0, 90 * math.sin(a)], [0, 90 * math.cos(a)], color="#e2e2e2", lw=0.35, zorder=1)
        lab = {0: "N", 90: "E", 180: "S", 270: "O"}.get(az, f"{az}°")
        ax.text(98 * math.sin(a), 98 * math.cos(a), lab, fontsize=5.2 if az % 90 == 0 else 4.2, ha="center", va="center", fontweight="bold" if az % 90 == 0 else "normal", color="#333")
    for decl, t, c in ((23.44, "21 jun", "#c0392b"), (0.0, "21 mar / 23 sep", "#f2a600"), (-23.44, "21 dic", "#257de0")):
        pts = []
        for k in range(0, 241):
            h = 5 + k * 0.058
            alt, A = sun_pos(decl, h)
            if alt < 0: continue
            r = 90 - alt; pts.append((r * math.sin(math.radians(A)), r * math.cos(math.radians(A))))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=1.2, zorder=3)
        for h in range(6, 19):
            alt, A = sun_pos(decl, h)
            if alt <= 0: continue
            r = 90 - alt; x, y = r * math.sin(math.radians(A)), r * math.cos(math.radians(A))
            ax.add_patch(Circle((x, y), 1.2, fc="white", ec=c, lw=0.6, zorder=4))
            if decl < 0: ax.text(x, y - 5, f"{h}", fontsize=3.9, ha="center", va="center", color="#555", zorder=5)
        alt, A = sun_pos(decl, 12.0)
        ax.text(*(lambda r: ((r + 3) * math.sin(math.radians(A)) + 3, (r + 3) * math.cos(math.radians(A)) + (6 if decl > 0 else -7)))(90 - alt), t,
                fontsize=4.6, color=c, ha="left", va="center", fontweight="bold", zorder=6)
    ax.set_xlim(-104, 104); ax.set_ylim(-104, 104); ax.set_aspect("equal"); ax.axis("off")


FACADES = [("Sur (Pje. Quinta Amalia)", 180.0), ("Oriente (Av. Santiago)", 102.7), ("Norte (colindancia)", 10.5), ("Poniente (colindancia)", 282.5)]
def facade_hours(normal_az, decl):
    h, tot = 5.0, 0.0
    while h <= 19.0:
        alt, A = sun_pos(decl, h)
        if alt > 0 and math.cos(math.radians(A - normal_az)) > 0.0: tot += 0.1
        h += 0.1
    return tot

def sun_matrix(fr, x, y, w=5.95):
    meses = ["E", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    days = [21, 52, 80, 111, 141, 172, 202, 233, 264, 294, 325, 355]
    decl = [23.44 * math.sin(math.radians(360 / 365 * (284 + n))) for n in days]
    lw_ = 1.55; cw = (w - lw_) / 12; rh = 0.22
    fr.text(x, y + 0.10, "HORAS DE SOL DIRECTO SOBRE CADA FACHADA (DÍA 21 DE CADA MES)", fontsize=6.4, fontweight="bold", va="bottom")
    for j, mo in enumerate(meses): fr.text(x + lw_ + (j + 0.5) * cw, y - 0.10, mo, fontsize=5.2, ha="center", va="center", color="#444")
    import matplotlib.colors as mc
    ramp = mc.LinearSegmentedColormap.from_list("sol", ["#fff7e6", "#f9c86a", "#e08a00", "#9a5800"])
    for i, (name, az) in enumerate(FACADES):
        yy = y - 0.24 - i * rh
        fr.text(x, yy - rh / 2, name, fontsize=5.3, va="center")
        for j, d in enumerate(decl):
            hrs = facade_hours(az, d)
            c = ramp(min(1.0, hrs / 12.0))
            fr.add_patch(Rectangle((x + lw_ + j * cw + 0.01, yy - rh + 0.01), cw - 0.02, rh - 0.02, fc=c, ec="none"))
            fr.text(x + lw_ + (j + 0.5) * cw, yy - rh / 2, f"{hrs:.0f}", fontsize=4.9, ha="center", va="center", color=("white" if hrs > 7.5 else "#191919"))
    fr.text(x, y - 0.30 - 4 * rh, "Horas en que el sol está del lado exterior de la fachada (sin sombras de vecinos); hora solar, latitud 13.69° N.", fontsize=4.8, va="top", color="#666")

def G04(pdf):
    import sa
    fig, fr = page("G-04", "Análisis del sitio y parámetros urbanos", "1:150")
    ax = sax(fig, 0.55, 2.55, (-5.0, 32.2), (-6.5, 19.5), 150)
    # contexto
    shp(ax, m.LOTP, fc="#f7f5f0", ec="none", z=0)
    rect(ax, -5.0, -6.5, 32.2, -0.30, fc="#e3e3e3", ec="none", z=0)
    ax.add_patch(MPoly([(26.11, -0.30), (28.08, 8.72), (31.4, 19.5), (32.2, 19.5), (32.2, -6.5), (26.0, -6.5)], closed=True, fc="#e3e3e3", ec="none", zorder=0))
    for poly, t, at in (([(-5.0, -0.3), (0.3, -0.3), m.LOT_SW, m.LOT_NW, (-5.0, 15.0)], "colindancia poniente\n(vivienda existente)", (-2.4, 4.0)),
                        ([m.LOT_NW, m.LOT_NE, (31.4, 19.5), (-5.0, 19.5), (-5.0, 15.0)], "colindancia norte (viviendas existentes)", (5.5, 16.4))):
        ax.add_patch(MPoly(poly, closed=True, fc="#eeeeee", ec="#bdbdbd", lw=0.4, hatch="////", zorder=0))
        txt(ax, at[0], at[1], t, fs=4.8, color="#666", bg="white")
    plans.draw_lot(ax)
    shp(ax, m.FLOOR, fc="#d6d2c8", ec="#333", lw=0.7, z=3)
    shp(ax, m.PATIO.intersection(m.LOTP), fc="#cfe3bd", ec="#7b9a6e", lw=0.4, z=3)
    txt(ax, 13.0, 4.0, "EDIFICIO\n3 plantas + azotea", fs=5.6, bold=True, z=9)
    txt(ax, 13.0, 9.9, "patio-jardín", fs=5.0, color="#2e5d1f", z=9)
    txt(ax, 8.0, -3.4, "PJE. QUINTA AMALIA", fs=6.4, style="italic", color="#555"); txt(ax, 31.0, 6.0, "AV. SANTIAGO", fs=6.4, rot=72.3, style="italic", color="#555")
    # viento
    for (x, y), lab, c in (((17.5, 18.2), "Nortes (nov. a feb.)", "#257de0"), ((19.5, -5.6), "Brisa del sur (mar. a oct., por la tarde)", "#00b894")):
        d = -1 if y > 10 else 1
        for k in (-3.0, 0.0, 3.0):
            arrow(ax, (x + k, y), (x + k, y + d * 2.6), lw=1.3, c=c, hw=0.35)
        txt(ax, x, y - d * 0.65, lab, fs=5.2, color=c, bold=True, bg="white")
    # ruido de Av. Santiago
    for k, al in enumerate((0.30, 0.20, 0.10)):
        off = 0.8 + k * 1.2
        band = LineString([(26.11 + 0.4, -0.3), (28.08 + 0.4, 8.72)]).parallel_offset(off, "left").buffer(0.6, cap_style=2)
        shp(ax, band, fc="#c0392b", ec="none", alpha=al, z=2)
    txt(ax, 25.2, 10.3, "ruido de tránsito\n(mayor en Av. Santiago)", fs=4.8, color="#8b1f15", z=9)
    # sol: salida y puesta en solsticios
    c0 = (13.0, 6.5)
    for decl, c, dd in ((23.44, "#c0392b", "21 jun"), (-23.44, "#257de0", "21 dic")):
        for h, vb in ((6.0, "sale"), (18.0, "se pone")):
            alt, A = sun_pos(decl, h)
            a = math.radians(A); p = (c0[0] + 15.5 * math.sin(a), c0[1] + 15.5 * math.cos(a)); q = (c0[0] + 12.0 * math.sin(a), c0[1] + 12.0 * math.cos(a))
            arrow(ax, p, q, lw=0.9, c=c, hw=0.3)
            txt(ax, p[0], p[1] + (0.45 if decl > 0 else -0.45), f"sol {vb} {dd}", fs=4.4, color=c, bg="white")
    txt(ax, -3.6, 9.6, "sol de la tarde\nsobre muro ciego\n(colindancia)", fs=4.6, color="#8a5a00")
    # accesos
    for (x, t, c) in ((13.0, "peatonal", "#c0392b"), (5.95, "autos", "#1c1c1c"), (16.25, "autos", "#1c1c1c")):
        arrow(ax, (x, -2.4), (x, 0.9), lw=1.0, c=c, hw=0.3); txt(ax, x + 0.3, -2.0, t, fs=4.6, ha="left", color=c)
    arrow(ax, (13.0, 11.5), (13.0, 7.2), lw=0.6, c="#7b9a6e", hw=0.25); txt(ax, 13.4, 11.9, "lluvia del patio a la calle (H-07)", fs=4.4, ha="left", color="#2e5d1f")
    north(ax, -3.4, 17.6, r=0.7)
    scalebar(ax, -4.2, -5.9, L=10, step=2)
    dtitle(fr, 0.6, 2.32, 1, "ANÁLISIS DEL SITIO", "1:150", "sol, viento, ruido, accesos y colindancias", fs=7.2)
    # carta solar
    axs = fig.add_axes([10.55 / PW, 6.95 / PH, 3.2 / PW, 3.2 / PH]); sun_chart(axs)
    fr.text(10.55, 10.40, f"CARTA SOLAR — LATITUD {LAT:.2f}° N", fontsize=6.6, fontweight="bold")
    notes(fr, 13.95, 10.25, [
        "LECTURA PARA EL DISEÑO",
        "1. De marzo a septiembre el sol de mediodía pasa casi encima (76° a 80°); en diciembre baja a 53° por el sur.",
        "2. Fachada sur (Pje. Quinta Amalia): sol de octubre a febrero. Aleros y antepechos de 0.60 m sombrean las ventanas.",
        "3. Fachada oriente (Av. Santiago): sol de la mañana todo el año; ventanas medianas.",
        "4. Poniente y norte son colindancias ciegas: el sol de la tarde no entra a los apartamentos.",
        "5. Brisa del sur de marzo a octubre: ventanas a la calle y al patio permiten ventilación cruzada.",
        "Fuentes: posición solar calculada para la latitud del sitio (hora solar). Vientos: MARN, “Los vientos superficiales en El Salvador”.",
    ], fs=5.1, width=52)
    # parámetros urbanos
    S = sa.site_numbers()
    rows = [["Parámetro", "Proyecto", "Norma aplicable"],
            ["Área del lote", f"{S['lot']:.1f} m²", "Levantamiento topográfico firmado"],
            ["Uso", "Habitacional multifamiliar, 5 viviendas", "Calificación de lugar (OPAMSS)"],
            ["Factor de ocupación del suelo (FOS)", f"{S['fos']:.2f}", "Por confirmar con la calificación de lugar"],
            ["Factor de ocupación total (FOT)", f"{S['fot']:.2f}", "Por confirmar con la calificación de lugar"],
            ["Altura", "3 plantas; 10.30 m al pretil", "Por confirmar con la calificación de lugar"],
            ["Retiros", "0 a 1.60 m al Pje. Quinta Amalia; 0.75 a 1.25 m a la Av. Santiago; 0 en colindancias", "Línea de construcción de OPAMSS"],
            ["Área permeable", f"{S['perm']:.0f} m² ({S['perm'] / S['lot'] * 100:.0f} %)", "Por confirmar con la calificación de lugar"],
            ["Densidad", f"5 viviendas ({5 / S['lot'] * 10000:.0f} viv/ha)", "Por confirmar con la calificación de lugar"],
            ["Estacionamientos", "5 autos (1 compacto) + 2 motos + 3 bicicletas", "Art. VI.33-A (referencial)"]]
    fr.text(10.55, 6.62, "PARÁMETROS URBANOS", fontsize=6.6, fontweight="bold")
    yb = table(fr, 10.55, 6.52, [1.95, 2.1, 1.95], rows, fs=5.0, rh=0.165, wrap=[40, 42, 38], align=["l", "l", "l"])
    yn_ = notes(fr, 10.55, yb - 0.12, ["Los límites dependen de la calificación de lugar del inmueble; se solicita a OPAMSS junto con la línea de construcción antes del diseño final (ver G-01)."], fs=5.0, width=112)
    sun_matrix(fr, 10.55, min(yn_ - 0.35, 3.05))
    save(pdf, fig)
