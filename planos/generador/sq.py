"""Planilla de acero (Rev. I): E-14 cimentación y columnas, E-15 vigas, losas, pretiles y resumen de pedido."""
import math
import m, se, sv
from dr import *
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

KG = {"#2": 0.249, "#3": 0.560, "#4": 0.994, "#5": 1.552, "#6": 2.235, "#7": 3.042}
LAP = {"#2": 0.30, "#3": 0.40, "#4": 0.55, "#5": 0.70, "#6": 0.85, "#7": 1.00}
HOOK = {"#2": 0.10, "#3": 0.15, "#4": 0.15, "#5": 0.20, "#6": 0.25, "#7": 0.30}
STOCK = 6.00
r2 = lambda x: round(x + 1e-9, 2)

def pieces(L, bar):
    """Barra corrida de longitud L: piezas de 6.00 m con traslapes; devuelve (n piezas, longitud con traslapes)."""
    if L <= STOCK: return 1, L
    n = math.ceil((L - STOCK) / (STOCK - LAP[bar])) + 1
    return n, L + (n - 1) * LAP[bar]

class Sched:
    def __init__(self): self.rows = []
    def add(self, mark, elem, bar, shape, L, per, n_el, note=""):
        tot = per * n_el
        self.rows.append(dict(mark=mark, elem=elem, bar=bar, shape=shape, L=r2(L), per=per, n=n_el, tot=tot, Lt=r2(L * tot), kg=L * tot * KG[bar], note=note))
    def run(self, mark, elem, bar, Lnet, per, n_el, hooks=2):
        L = Lnet + hooks * HOOK[bar]
        k, Lw = pieces(L, bar)
        self.add(mark, elem, bar, "U" if hooks == 2 else ("L" if hooks == 1 else "R"), Lw, per, n_el, f"{k} pzas, {k - 1} trasl." if k > 1 else "")

# ------------------------------------------------------------------ cimentación y columnas
def mesh_bars(poly, s):
    g = poly.buffer(-0.075, join_style=2); out = []
    x0, y0, x1, y1 = g.bounds
    for vert in (True, False):
        L_ = []; t = (x0 if vert else y0)
        while t <= (x1 if vert else y1) + 1e-6:
            seg = LineString([(t, y0 - 1), (t, y1 + 1)] if vert else [(x0 - 1, t), (x1 + 1, t)]).intersection(g)
            for sg in getattr(seg, "geoms", [seg]):
                if not sg.is_empty and sg.geom_type == "LineString": L_.append(sg.length)
            t += s
        out.append(L_)
    return out

def foundation(S):
    groups = {}
    for f in m.footings():
        b = f["poly"].bounds; key = (f["type"], round(b[2] - b[0], 2), round(b[3] - b[1], 2)) if f["type"] != "ZC" else (f["name"], 0, 0)
        groups.setdefault(key, []).append(f)
    k = 1
    for key in sorted(groups, key=lambda t: (t[0][:2] != "ZC", t[0])):
        fs = groups[key]; f = fs[0]
        bar, s = se.MESH.get(f["type"], ("#5", 0.15))
        lx, ly = mesh_bars(f["poly"], s)
        nm = f["name"] if f["type"] == "ZC" else f"{f['type']} {key[1]:.2f}×{key[2]:.2f}"
        for d, L_ in (("a.s. dir. N–S", lx), ("a.s. dir. E–O", ly)):
            if not L_: continue
            Lm = sum(L_) / len(L_) + 2 * HOOK[bar]
            S.add(f"Z{k}", f"{nm} · parrilla inf. {d}", bar, "U", Lm, len(L_), len(fs))
            k += 1
        if f["type"] == "ZC":
            lx, ly = mesh_bars(f["poly"], 0.20)
            for d, L_ in (("N–S", lx), ("E–O", ly)):
                S.add(f"Z{k}", f"{nm} · parrilla sup. {d}", "#4", "U", sum(L_) / len(L_) + 2 * HOOK["#4"], len(L_), 1); k += 1
    nc = len(m.COLUMNS)
    S.add("P1", "Pedestal 0.55 × 0.70 · estribo #4 + 2 grapas", "#4", "E", 2 * (0.47 + 0.62) + 0.20 + 2 * (0.47 + 0.20), 6, nc)
    # vigas de amarre VA-1 (mismas líneas que las vigas) y de equilibrio VE-1
    lines = beam_lines_all()
    Lva = sum(L for _, L, _ in lines); nst = sum(int(L / 0.15) + 1 for _, L, _ in lines)
    for t, mk in (("sup.", "VA1"), ("inf.", "VA2")):
        tot = sum(pieces(L + 2 * HOOK["#5"], "#5")[1] for _, L, _ in lines)
        S.add(mk, f"VA-1 0.30 × 0.40 · 2 #5 {t} corridas, {len(lines)} ejes", "#5", "U", tot, 2, 1, f"{len(lines)} tramos")
    S.add("VA3", "VA-1 · estribo #3 @0.15", "#3", "E", 2 * (0.22 + 0.32) + 0.15, nst, 1)
    st = se.straps(); Lve = [math.hypot(pb[0] - pa[0], pb[1] - pa[1]) for _, _, pa, pb in st]
    S.add("VE1", f"VE-1 0.30 × 0.60 · 3 #6 sup. ({len(st)} vigas)", "#6", "U", sum(pieces(L + 2 * HOOK["#6"], "#6")[1] for L in Lve), 3, 1, "long. total")
    S.add("VE2", "VE-1 · 2 #5 inf.", "#5", "U", sum(pieces(L + 2 * HOOK["#5"], "#5")[1] for L in Lve), 2, 1, "long. total")
    S.add("VE3", "VE-1 · estribo #3 @0.15", "#3", "E", 2 * (0.22 + 0.52) + 0.15, sum(int(L / 0.15) + 1 for L in Lve), 1)
    walls = unary_union([m.ext_walls("PB"), m.int_walls("PB")]); Lsf = walls.area / 0.15
    S.add("SF1", f"SF-1 0.40 × 0.25 · 4 #4 corridas (≈ {Lsf:.0f} m de muro)", "#4", "R", pieces(Lsf, "#4")[1] + 0.0, 4, 1, "long. total")
    S.add("SF2", "SF-1 · estribo #2 @0.20", "#2", "E", 2 * (0.32 + 0.17) + 0.10, int(Lsf / 0.20) + 1, 1)

def columns(S):
    nc = len(m.COLUMNS)
    laps = [(zb + 1.225 - 0.50, zb + 1.225 + 0.50) for zb in (0.0, 3.0, 6.0)]
    segs = [(-1.40, laps[0][1], 0.40, 0), (laps[0][0], laps[1][1], 0, 0), (laps[1][0], laps[2][1], 0, 0), (laps[2][0], 8.94, 0, 0.30)]
    for i, (a, b, h0, h1) in enumerate(segs):
        sh = "L" if (h0 or h1) else "R"
        S.add(f"C{i + 1}", f"C-1 · 12 #7 tramo {i + 1} ({a:+.2f} a {b:+.2f})", "#7", sh, (b - a) + h0 + h1, 12, nc)
    nset = int((8.95 - (-0.35)) / 0.10) + 1
    S.add("C5", "C-1 · estribo perimetral #4 @0.10", "#4", "E", 2 * (0.32 + 0.47) + 0.20, nset, nc)
    S.add("C6", "C-1 · grapa #4 sentido 0.40 (2 por juego)", "#4", "G", 0.32 + 0.20, 2 * nset, nc)
    S.add("C7", "C-1 · grapa #4 sentido 0.55 (2 por juego)", "#4", "G", 0.47 + 0.20, 2 * nset, nc)
    S.add("CE1", "CE 0.30 × 0.30 (escalera) · 8 #4 tramo inferior", "#4", "L", 4.85 + 0.15, 8, 2)
    S.add("CE2", "CE · 8 #4 tramo superior", "#4", "L", 4.65 + 0.15, 8, 2)
    S.add("CE3", "CE · estribo #3 @0.10 prom.", "#3", "E", 4 * 0.22 + 0.15, 90, 2)

# ------------------------------------------------------------------ vigas
def beam_lines_all():
    L = dict(sv.TRANS_LINES)
    lines = [("Eje A", sv.LONG_LINES[0][1]), ("Eje B", sv.LONG_LINES[1][1]), ("Eje 1", L["Eje 1"]), ("Eje 2", ["A2", "B2"]), ("Eje 3", L["Eje 3"]),
             ("Eje 4", ["A4", "B4"]), ("Eje 5", ["A5", "B5"]), ("Eje 6", L["Eje 6"]), ("Eje 7", L["Eje 7"]), ("Eje 8", L["Eje 8"]),
             ("Eje C oeste", L["Eje C oeste"]), ("Eje C este", L["Eje C este"])]
    out = []
    for nm, ids in lines:
        _, s, w, spans = sv.line_data(ids)
        out.append((nm, (s[-1] - s[0]) + w[0] / 2 + w[-1] / 2 - 0.10, ids))
    return out

def bastones(ids):
    """Réplica de la regla de E-09/E-10: bastones por apoyo, unidos si se traslapan. Devuelve [(nivel, barra, n, L)]."""
    _, s, w, spans = sv.line_data(ids)
    def amax(c):
        c = [x for x in c if x]
        return max(c, key=lambda t: int(t[0]) * sv.AREA["#" + t.split("#")[1]]) if c else None
    bars = []
    for k in range(len(s)):
        adj = [spans[j] for j in (k - 1, k) if 0 <= j < len(spans)]
        d = {z: amax([sp["neg"][z] for sp in adj]) for z in sv.LEVELS}
        if not any(d.values()): continue
        eL = (spans[k - 1]["ln"] if spans[k - 1]["kind"] == "VK" else sv.ceil05(spans[k - 1]["ln"] / 3)) if k > 0 else 0.0
        eR = (spans[k]["ln"] if spans[k]["kind"] == "VK" else sv.ceil05(spans[k]["ln"] / 3)) if k < len(spans) else 0.0
        xa = s[k] - w[k] / 2 - eL if k > 0 else s[k] - w[k] / 2 + 0.05
        xb = s[k] + w[k] / 2 + eR if k < len(s) - 1 else s[k] + w[k] / 2 - 0.05
        if bars and xa <= bars[-1]["b"] + 0.05:
            B = bars[-1]; B["b"] = max(B["b"], xb); B["d"] = {z: amax([B["d"][z], d[z]]) for z in sv.LEVELS}; B["k1"] = k
        else: bars.append(dict(a=xa, b=xb, d=d, k0=k, k1=k))
    out = []
    for B in bars:
        Ltot = (B["b"] - B["a"]) + 0.22 * ((B["k0"] == 0) + (B["k1"] == len(s) - 1))
        for z in sv.LEVELS:
            v = B["d"][z]
            if v: out.append((z, "#" + v.split("#")[1], int(v[0]), Ltot))
    extras = []
    for k, sp in enumerate(spans):
        for z in sv.LEVELS:
            v = sp["pos"][z]
            if v: extras.append((z, "#" + v.split("#")[1], int(v[0]), sp["ln"] + w[k] + w[k + 1] - 0.10))
    stir = 0; st_len = 0.0
    for sp in spans:
        n = 0
        for (u0, u1, st) in sv.stirrup_zones(sp): n += max(1, round((u1 - u0) / st))
        stir += n + 1; st_len = max(st_len, 2 * (0.22 + sp["h"] - 0.08) + 0.15)
    return out, extras, stir, st_len

def beams(S):
    for nm, L, ids in beam_lines_all():
        tag = nm.replace("Eje ", "").replace(" oeste", "o").replace(" este", "e")
        for t in ("sup.", "inf."):
            k, Lw = pieces(L + 2 * HOOK["#6"], "#6")
            S.add(f"V{tag}-{'S' if t == 'sup.' else 'I'}", f"{nm} · 2 #6 {t} corridas (×3 niveles)", "#6", "U", Lw, 2, 3, f"{k} pzas, {k - 1} trasl." if k > 1 else "")
        bs, ex, nst, stl = bastones(ids)
        agg = {}
        for z, bar, n, Lb in bs: agg.setdefault((bar, round(Lb, 2)), []).append((z, n))
        for j, ((bar, Lb), zs) in enumerate(sorted(agg.items())):
            lv = ", ".join(sv.LVL[z] for z in sorted({z for z, _ in zs}))
            S.add(f"V{tag}-b{j + 1}", f"{nm} · bastón {bar} ({lv})", bar, "L", Lb, 1, sum(n for _, n in zs))
        for j, (z, bar, n, Lb) in enumerate(ex):
            S.add(f"V{tag}-x{j + 1}", f"{nm} · adicional inf. {bar} ({sv.LVL[z]})", bar, "U", Lb + 2 * HOOK[bar], n, 1)
        S.add(f"V{tag}-E", f"{nm} · estribos #3 (×3 niveles)", "#3", "E", stl, nst, 3)

def slabs_parapets(S):
    from shapely.geometry import box as bx
    Lt = 0.0
    for nm, L, ids in beam_lines_all():
        if nm in ("Eje A", "Eje B", "Eje C oeste", "Eje C este"): continue
        Lt += L
    nb = int(Lt / 0.70) * 3
    S.add("L1", "Losa · bastón #3 por vigueta sobre vigas N–S (3 niveles)", "#3", "R", 1.30, nb, 1)
    per = Polygon(m.ENV).length + 2 * (m.PATIO_X1 - m.PATIO_X0) + 2 * 6.0
    ncol = int(per / 2.0) + 8
    S.add("PT1", f"Pretil · columneta 4 #3 ({ncol} un.)", "#3", "L", 1.30 + 0.60 + 0.15, 4, ncol)
    S.add("PT2", "Pretil · estribo #2 @0.15 de columneta", "#2", "E", 4 * 0.09 + 0.10, 9, ncol)
    k, Lw = pieces(per, "#3")
    S.add("PT3", f"Pretil · solera de remate 4 #3 corridas ({per:.0f} m)", "#3", "R", Lw, 4, 1, "long. total")
    S.add("PT4", "Pretil · estribo #2 @0.15 de solera", "#2", "E", 4 * 0.09 + 0.10, int(per / 0.15), 1)

def build():
    A = Sched(); foundation(A); columns(A)
    B = Sched(); beams(B); slabs_parapets(B)
    return A, B

SHAPES = {"R": "recta", "L": "1 gancho 90°", "U": "2 ganchos 90°", "E": "estribo 135°", "G": "grapa 135°/90°"}

def shape_icon(fr, x, y, sh, s=0.16):
    c = "#b3261e"
    if sh == "R": fr.plot([x, x + s * 2], [y, y], color=c, lw=0.9)
    elif sh == "L": fr.plot([x, x + s * 2, x + s * 2], [y, y, y + s * 0.6], color=c, lw=0.9)
    elif sh == "U": fr.plot([x, x, x + s * 2, x + s * 2], [y + s * 0.6, y, y, y + s * 0.6], color=c, lw=0.9)
    elif sh == "E":
        fr.add_patch(Rectangle((x + s * 0.4, y - s * 0.35), s * 1.2, s * 0.9, fill=False, ec=c, lw=0.9))
        fr.plot([x + s * 0.4, x + s * 0.7], [y + s * 0.55, y + s * 0.25], color=c, lw=0.9)
    elif sh == "G": fr.plot([x + s * 0.2, x + s * 0.4, x + s * 1.8, x + s * 1.9], [y + s * 0.3, y, y, y + s * 0.3], color=c, lw=0.9)

def sched_table(fr, x, y, S, title, fs=4.6, rh=0.122):
    fr.text(x, y + 0.08, title, fontsize=6.6, fontweight="bold")
    W = [0.48, 3.35, 0.30, 0.42, 0.48, 0.42, 0.38, 0.50, 0.62, 0.60, 0.95]
    rows = [["Marca", "Elemento / posición", "Ø", "Forma", "Long. (m)", "Por elem.", "Elem.", "Cant.", "Long. tot. (m)", "Peso (kg)", "Notas"]]
    for r in S.rows:
        rows.append([r["mark"], r["elem"], r["bar"], "", f"{r['L']:.2f}", f"{r['per']}", f"{r['n']}", f"{r['tot']}", f"{r['Lt']:.1f}", f"{r['kg']:.1f}", r["note"]])
    tot = sum(r["kg"] for r in S.rows)
    rows.append(["", "SUBTOTAL", "", "", "", "", "", "", "", f"{tot:,.0f}", ""])
    yb = table(fr, x, y, W, rows, fs=fs, rh=rh, align=["l", "l", "c", "c", "r", "r", "r", "r", "r", "r", "l"])
    xs = x + sum(W[:3])
    for k, r in enumerate(S.rows): shape_icon(fr, xs + 0.05, y - rh * (k + 1.5) - 0.01, r["shape"], s=0.15)
    return yb, tot

def summary(fr, x, y, scheds):
    tot = {}
    for S in scheds:
        for r in S.rows: tot[r["bar"]] = tot.get(r["bar"], 0.0) + r["kg"]
    rows = [["Ø", "kg/m", "Peso neto (kg)", "+5 % desp. (kg)", "Varillas de 6.00 m", "qq (100 lb)"]]
    G = 0.0
    for bar in ("#2", "#3", "#4", "#5", "#6", "#7"):
        if bar not in tot: continue
        w = tot[bar]; g = w * 1.05; G += g
        rows.append([bar, f"{KG[bar]:.3f}", f"{w:,.0f}", f"{g:,.0f}", f"{math.ceil(g / KG[bar] / 6.0):,}", f"{g / 45.36:,.1f}"])
    rows.append(["Total", "", f"{sum(tot.values()):,.0f}", f"{G:,.0f}", "", f"{G / 45.36:,.1f}"])
    fr.text(x, y + 0.08, "RESUMEN DE PEDIDO POR DIÁMETRO", fontsize=6.6, fontweight="bold")
    return table(fr, x, y, [0.45, 0.5, 0.9, 0.9, 1.0, 0.75], rows, fs=5.2, rh=0.16, align=["c", "r", "r", "r", "r", "r"]), tot, G

def shapes_legend(fr, x, y):
    fr.text(x, y, "FORMAS DE DOBLEZ", fontsize=6.4, fontweight="bold"); y -= 0.22
    for k, (sh, t) in enumerate(SHAPES.items()):
        shape_icon(fr, x, y - 0.02, sh, s=0.16); fr.text(x + 0.45, y, f"{sh} — {t}", fontsize=5.2, va="center"); y -= 0.20
    return y

def E14(pdf):
    A, B = build()
    fig, fr = page("E-14", "Planilla de acero (1): cimentación y columnas", "Sin escala")
    yb, t1 = sched_table(fr, 0.6, 10.35, A, "PLANILLA DE ACERO — CIMENTACIÓN, VIGAS DE AMARRE Y COLUMNAS")
    y = shapes_legend(fr, 10.0, 10.43)
    notes(fr, 10.0, y - 0.2, [
        "NOTAS DE LA PLANILLA",
        "1. Longitudes en metros, medidas por el eje de la barra, con ganchos incluidos (90°: 12 db; estribos 135°: 6 db ≥ 7.5 cm). Pesos según ASTM A615 grado 60.",
        "2. Barras corridas con traslapes en piezas de 6.00 m (#4 0.55, #5 0.70, #6 0.85, #7 1.00); ubicar traslapes según E-09 a E-11.",
        "3. Parrillas de zapatas medidas sobre el polígono real (recubrimiento 7.5 cm); en combinadas ZC se agrega parrilla superior #4 @0.20.",
        "4. Cantidades de referencia del modelo de los planos; el armador verifica en obra antes de cortar. Rige el diseño definitivo firmado.",
        "5. Columnas: 12 #7 en 4 tramos por columna, traslapes de 1.00 m en la mitad central de cada entrepiso (E-11); el tramo 1 arranca con gancho de 0.40 sobre la parrilla.",
    ], fs=5.3, width=95)
    save(pdf, fig)

def E15(pdf):
    A, B = build()
    fig, fr = page("E-15", "Planilla de acero (2): vigas, losas, pretiles y resumen", "Sin escala")
    yb, t2 = sched_table(fr, 0.6, 10.35, B, "PLANILLA DE ACERO — VIGAS (3 NIVELES), LOSAS Y PRETILES", fs=4.5, rh=0.112)
    ys, tot, G = summary(fr, 10.0, 10.35, [A, B])
    notes(fr, 10.0, ys - 0.25, [
        "NOTAS",
        f"1. Total neto {sum(tot.values()):,.0f} kg; con 5 % de desperdicio {G:,.0f} kg ({G / 45.36:,.0f} qq). Escalera, cisterna y huecos de losa se cuantifican con su diseño definitivo (E-07, E-12).",
        "2. Bastones según E-09 / E-10: la cantidad por nivel ya está sumada en la columna «Elem.». Malla electrosoldada 6×6–6/6 y nervios de losa los suministra el fabricante del sistema.",
        "3. Pedir por diámetro con el resumen; cortar con esta planilla y marcar cada paquete con su marca.",
        "4. Varillas de 6.00 m: si se compran de 9.00 m se reducen traslapes y desperdicio; recalcular el pedido.",
    ], fs=5.3, width=95)
    y = shapes_legend(fr, 10.0, 4.6)
    save(pdf, fig)
