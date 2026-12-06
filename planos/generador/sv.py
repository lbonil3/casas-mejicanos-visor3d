"""Hojas de detalle estructural (Rev. H): E-09 y E-10 despiece de vigas, E-11 columna y nudos, E-12 losa, juntas y pretil."""
import rutas
import math, pickle
import m
from dr import *
from sc import crect, CON, BLK

RED = "#b3261e"; BLUE = "#1f5fa8"; GREY = "#f1f1f1"
REV = pickle.load(open(rutas.estr("rev_rect40x55_b7.pkl"), "rb"))
LEVELS = (3.0, 6.0, 9.0)
LVL = {3.0: "N+3", 6.0: "N+6", 9.0: "N+9"}
AREA = {"#3": 0.71, "#4": 1.27, "#5": 1.98, "#6": 2.85, "#7": 3.88}
DB = {"#3": 0.0095, "#4": 0.0127, "#5": 0.0159, "#6": 0.0191, "#7": 0.0222}
CONT = 2 * AREA["#6"]                     # 2 #6 corridas arriba y abajo en todas las vigas

def colmap(): return {c["id"]: c for c in m.COLUMNS + m.ST_COLS}

def recs():
    d = {}
    for b in REV["beams"]: d[(frozenset((b["a"], b["b"])), b["z"])] = b
    return d

def extra(as_req):
    """Bastón adicional a las 2 #6 corridas para cubrir As requerido (cm²)."""
    need = as_req - CONT
    if need <= 0.02: return None
    for n, bar in ((1, "#5"), (1, "#6"), (2, "#5"), (2, "#6")):
        if n * AREA[bar] >= need - 1e-6: return f"{n}{bar}"
    return "2#6"

def bars_of(s):
    """'2#6+1#5' → área total."""
    tot = 0.0
    for p in s.split("+"):
        n, b = p.split("#"); tot += int(n) * AREA["#" + b]
    return tot

def ceil05(x): return math.ceil(x / 0.05 - 1e-9) * 0.05

def lvl_lines(d):
    """{3:'1#6', 6:'1#5', 9:'1#5'} → ['1 #6 (N+3)', '1 #5 (N+6, N+9)']."""
    groups = {}
    for z in LEVELS:
        if d.get(z): groups.setdefault(d[z], []).append(LVL[z])
    out = []
    for bar, ls in groups.items():
        b = bar.replace("#", " #")
        out.append(b + (" (todos)" if len(ls) == 3 else f" ({', '.join(ls)})"))
    return out

def lvl_txt(d):
    """{3:'1#5', 6:'1#5', 9:None} → '+1 #5 (N+3, N+6)'."""
    groups = {}
    for z in LEVELS:
        if d.get(z): groups.setdefault(d[z], []).append(LVL[z])
    if not groups: return None
    out = []
    for bar, ls in groups.items():
        b = bar.replace("#", " #")
        out.append(f"+{b}" + ("" if len(ls) == 3 else f" ({', '.join(ls)})"))
    return " · ".join(out)

# ------------------------------------------------------------------ ejes con escala distinta en H y V
def dax(fig, x0, y0, xlim, ylim, sh, sv):
    w = (xlim[1] - xlim[0]) * K / sh; h = (ylim[1] - ylim[0]) * K / sv
    ax = fig.add_axes([x0 / PW, y0 / PH, w / PW, h / PH]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    ax._scale = sh; ax._scale_v = sv; ax._clip = True
    return ax, w, h

def hdim(ax, a, b, y, t, fs=3.9, tick=0.05, above=True, col="k"):
    """Cota horizontal en ejes distorsionados (ticks verticales cortos)."""
    ax.plot([a, b], [y, y], color=col, lw=0.3, zorder=6)
    for x in (a, b): ax.plot([x, x], [y - tick, y + tick], color=col, lw=0.5, zorder=6)
    ax.text((a + b) / 2, y + (0.035 if above else -0.035), t, fontsize=fs, ha="center", va="bottom" if above else "top", zorder=7, color=col)

# ------------------------------------------------------------------ elevación de una línea de vigas
def line_data(ids):
    C = colmap(); R = recs()
    pts = [(C[i]["x"], C[i]["y"]) for i in ids]
    s = [0.0]
    for p, q in zip(pts[:-1], pts[1:]): s.append(s[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    # ancho de columna proyectado en la dirección de la línea
    w = []
    for k in range(len(ids)):
        dirs = []
        for a, b in ((k - 1, k), (k, k + 1)):
            if 0 <= a and b < len(ids):
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]; L = math.hypot(dx, dy); dirs.append((abs(dx) / L, abs(dy) / L))
        ux = sum(d[0] for d in dirs) / len(dirs); uy = sum(d[1] for d in dirs) / len(dirs); n = math.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        w.append(round(min(m.COL_X * ux + m.COL_Y * uy, 0.62) / 0.05) * 0.05 if ids[k][0] != "E" else 0.30)
    spans = []
    for k in range(len(ids) - 1):
        rr = {z: R[(frozenset((ids[k], ids[k + 1])), z)] for z in LEVELS}
        r0 = rr[3.0]; h = r0["sec"][1]
        short = (ids[k], ids[k + 1]) in m.BEAM_SHORT or (ids[k + 1], ids[k]) in m.BEAM_SHORT
        kind = "VK" if short else r0["kind"]
        ln = s[k + 1] - s[k] - w[k] / 2 - w[k + 1] / 2
        spans.append(dict(a=ids[k], b=ids[k + 1], h=h, kind=kind, ln=ln, L=s[k + 1] - s[k], rr=rr,
                          neg={z: extra(rr[z]["As_neg"]) if bars_of(rr[z]["bars_neg"]) > CONT + 0.01 else None for z in LEVELS},
                          pos={z: extra(rr[z]["As_pos"] if rr[z]["As_pos"] > CONT else bars_of(rr[z]["bars_pos"])) if bars_of(rr[z]["bars_pos"]) > CONT + 0.01 else None for z in LEVELS}))
    return pts, s, w, spans

def stirrup_zones(sp):
    """Lista de (x0, x1, s) relativa a la cara izquierda, sobre la luz libre."""
    ln, h = sp["ln"], sp["h"]
    if sp["kind"] == "VK": return [(0.0, ln, 0.075)]
    Lz = 2 * h
    if ln - 2 * Lz < 0.40: return [(0.0, ln, 0.10)]
    return [(0.0, Lz, 0.10), (Lz, ln - Lz, 0.20), (ln - Lz, ln, 0.10)]

def beam_elev(fig, fr, x0, y0, ids, num, ttl, sub=None, sh=75, sv=30, axis_lbl=None):
    pts, s, w, spans = line_data(ids)
    hmax = max(sp["h"] for sp in spans)
    zt, zb = 0.66, -hmax - 0.55
    xl = (s[0] - w[0] / 2 - 0.45, s[-1] + w[-1] / 2 + 0.45)
    ax, W, H = dax(fig, x0, y0, xl, (zb, zt), sh, sv)
    # columnas (tramo inferior y superior, con línea de corte)
    for k, (sk, wk) in enumerate(zip(s, w)):
        rect(ax, sk - wk / 2, -hmax - 0.28, sk + wk / 2, 0.20, fc=GREY, ec="k", lw=0.45, z=2)
        for zc in (-hmax - 0.28, 0.20):
            ax.plot([sk - wk / 2 - 0.05, sk - 0.03, sk + 0.03, sk + wk / 2 + 0.05], [zc, zc + 0.02, zc - 0.02, zc], color="k", lw=0.4, zorder=3)
        txt(ax, sk, 0.595, ids[k].replace("'", "′"), fs=5.0, bold=True, color=RED, z=9)
        for dx in (-wk / 2 + 0.06, -wk / 6, wk / 6, wk / 2 - 0.06):
            line(ax, [(sk + dx, -hmax - 0.26), (sk + dx, 0.18)], c=RED, lw=0.35, z=4, alpha=0.55)
        for zz in [z_ for z_ in [i * 0.10 - hmax - 0.25 for i in range(int((hmax + 0.5) / 0.10) + 1)] if z_ < 0.18]:
            line(ax, [(sk - wk / 2 + 0.04, zz), (sk + wk / 2 - 0.04, zz)], c=RED, lw=0.25, z=4, alpha=0.55)
    # vigas
    for k, sp in enumerate(spans):
        a = s[k] + w[k] / 2; b = s[k + 1] - w[k + 1] / 2; h = sp["h"]
        rect(ax, a, -h, b, 0.0, fc="white", ec="k", lw=0.6, z=3)
        for (u0, u1, st) in stirrup_zones(sp):
            n = max(1, int(round((u1 - u0 - 0.05 * (u0 == 0) - 0.05 * (abs(u1 - sp["ln"]) < 1e-6)) / st)))
            xs_ = [a + u0 + (0.05 if u0 == 0 else st) + i * st for i in range(n + 1)]
            for xx in xs_:
                if a + u0 - 1e-6 <= xx <= a + u1 + 1e-6 and a + 0.04 <= xx <= b - 0.04:
                    line(ax, [(xx, -h + 0.04), (xx, -0.04)], c=RED, lw=0.28, z=5, alpha=0.8)
        # barras inferiores corridas (2 #6), anclaje a través del nudo
        lo = s[k] - w[k] / 2 + 0.05; hi = s[k + 1] + w[k + 1] / 2 - 0.05
        line(ax, [(lo, -h + 0.05), (hi, -h + 0.05)], c=RED, lw=0.9, z=6)
        if k == 0: line(ax, [(lo, -h + 0.05), (lo, -h + 0.05 + 0.30)], c=RED, lw=0.9, z=6)
        if k == len(spans) - 1: line(ax, [(hi, -h + 0.05), (hi, -h + 0.05 + 0.30)], c=RED, lw=0.9, z=6)
        # adicional inferior
        lt = lvl_txt(sp["pos"])
        if lt:
            line(ax, [(lo + 0.03, -h + 0.10), (hi - 0.03, -h + 0.10)], c=BLUE, lw=0.9, z=6)
            txt(ax, (a + b) / 2, -h + 0.15, lt.lstrip("+") + " inf.", fs=4.0, color=BLUE, bg="white", z=8)
        # rótulo del tramo
        lab = f"{sp['kind']} {m.V1[0]:.2f}×{h:.2f}" if True else ""
        txt(ax, (a + b) / 2, -0.20 if lt else -h / 2, lab, fs=4.4, bold=True, bg="white", z=8)
    # barras superiores corridas (2 #6) con ganchos en extremos
    lo = s[0] - w[0] / 2 + 0.05; hi = s[-1] + w[-1] / 2 - 0.05
    line(ax, [(lo, -0.35), (lo, -0.05), (hi, -0.05), (hi, -0.35)], c=RED, lw=0.9, z=6)
    # bastones superiores por apoyo (máximo de tramos adyacentes, por nivel); se unen los que se traslapan
    def amax(cands):
        cands = [c for c in cands if c]
        return max(cands, key=lambda c: int(c[0]) * AREA["#" + c.split("#")[1]]) if cands else None
    bars = []
    for k in range(len(s)):
        adj = [spans[j] for j in (k - 1, k) if 0 <= j < len(spans)]
        d = {z: amax([sp["neg"][z] for sp in adj]) for z in LEVELS}
        if not any(d.values()): continue
        eL = (spans[k - 1]["ln"] if spans[k - 1]["kind"] == "VK" else ceil05(spans[k - 1]["ln"] / 3)) if k > 0 else 0.0
        eR = (spans[k]["ln"] if spans[k]["kind"] == "VK" else ceil05(spans[k]["ln"] / 3)) if k < len(spans) else 0.0
        x_a = s[k] - w[k] / 2 - eL if k > 0 else s[k] - w[k] / 2 + 0.05
        x_b = s[k] + w[k] / 2 + eR if k < len(s) - 1 else s[k] + w[k] / 2 - 0.05
        if bars and x_a <= bars[-1]["b"] + 0.05:
            B = bars[-1]; B["b"] = max(B["b"], x_b); B["d"] = {z: amax([B["d"][z], d[z]]) for z in LEVELS}; B["k1"] = k
        else: bars.append(dict(a=x_a, b=x_b, d=d, k0=k, k1=k))
    lab_w = 0.68 / (K / sh)
    xs_lab = []
    for B in bars:
        ext0 = B["k0"] == 0; ext1 = B["k1"] == len(s) - 1
        pts_ = [(B["a"], -0.11), (B["b"], -0.11)]
        if ext0: pts_ = [(B["a"], -0.33)] + pts_
        if ext1: pts_ = pts_ + [(B["b"], -0.33)]
        line(ax, pts_, c=BLUE, lw=0.9, z=6)
        B["L"] = (B["b"] - B["a"]) + 0.22 * (ext0 + ext1)
        cx = (B["a"] + B["b"]) / 2
        cx = min(max(cx, xl[0] + lab_w / 2), xl[1] - lab_w / 2)
        xs_lab.append(cx)
    for i in range(1, len(xs_lab)):          # separar rótulos que chocan
        if xs_lab[i] - xs_lab[i - 1] < lab_w * 1.05:
            mid = (xs_lab[i] + xs_lab[i - 1]) / 2; xs_lab[i - 1] = mid - lab_w * 0.53; xs_lab[i] = mid + lab_w * 0.53
    for B, cx in zip(bars, xs_lab):
        ls_ = lvl_lines(B["d"]) + [f"L = {B['L']:.2f}"]
        txt(ax, cx, 0.40, "\n".join(ls_), fs=4.5, color=BLUE, bg="white", z=8)
        ax.plot([cx, cx], [0.40 - 0.05 * len(ls_), -0.11], color=BLUE, lw=0.25, zorder=7, ls=(0, (2, 1.5)))
    # cotas: zonas de estribos y luces entre ejes
    yA = -hmax - 0.12
    for k, sp in enumerate(spans):
        a = s[k] + w[k] / 2
        for (u0, u1, st) in stirrup_zones(sp):
            t = f"@{st:.3f}".rstrip("0") if st < 0.1 else f"@{st:.2f}"
            hdim(ax, a + u0, a + u1, yA, t if (u1 - u0) > 0.36 else "", fs=4.1, tick=0.025, above=False)
    yB = -hmax - 0.40
    for k in range(len(spans)):
        hdim(ax, s[k], s[k + 1], yB, f"{spans[k]['L']:.2f}", fs=4.4, tick=0.04)
    for sk in s: ax.plot([sk, sk], [yB - 0.06, -hmax - 0.30], color="k", lw=0.2, ls=(0, (3, 2)), zorder=2)
    lvl_lbl = axis_lbl
    dtitle(fr, x0 - 0.1, y0 - 0.22, num, ttl, f"H 1:{sh} · V 1:{sv}", sub, fs=7.2)
    return ax, W, H

# ------------------------------------------------------------------ cuadro de bastones (todas las vigas)
def baston_rows(lines):
    rows = [["Línea", "Tramo", "Tipo", "Luz libre", "Bastón sup. por apoyo (N+3 / N+6 / N+9)", "Inferior adicional", "Estribos #3"]]
    for nm, ids in lines:
        _, s, w, spans = line_data(ids)
        for k, sp in enumerate(spans):
            z_ = []
            for z in LEVELS:
                v = sp["neg"][z]; z_.append(v.replace("#", " #") if v else "—")
            p = lvl_txt(sp["pos"]) or "—"
            zs = stirrup_zones(sp)
            et = "@0.075 toda la luz" if sp["kind"] == "VK" else ("@0.10 toda la luz" if len(zs) == 1 else f"@0.10 en {2 * sp['h']:.2f} / @0.20 centro")
            if all(v == "—" for v in z_) and p == "—" and sp["kind"] != "VK": continue
            rows.append([nm, f"{sp['a']}–{sp['b']}", sp["kind"], f"{sp['ln']:.2f}", " / ".join(z_), p.lstrip("+"), et])
    return rows

LONG_LINES = [("Eje A", ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A7'", "A8"]), ("Eje B", ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"])]
TRANS_LINES = [("Eje 1", ["A1", "B1", "W1", "C1"]), ("Eje 3", ["A3", "B3", "C3"]), ("Eje 6", ["A6", "B6", "C6"]), ("Eje 7", ["A7", "B7", "C7"]),
               ("Ejes 2, 4, 5", ["A2", "B2"]), ("Eje 8", ["A8", "B8", "C8"]), ("Eje C oeste", ["C1", "C2", "C3"]), ("Eje C este", ["C6", "C7", "C8"])]

def stirrup_detail(ax):
    """Estribo cerrado con gancho sísmico 135° (sección de viga 0.30 × 0.50) a 1:10."""
    crect(ax, -0.15, -0.50, 0.15, 0.0)
    c = 0.04
    rect(ax, -0.15 + c, -0.50 + c, 0.15 - c, -c, fc="none", ec=RED, lw=1.0, z=7)
    # ganchos 135° en la esquina superior izquierda
    x, y = -0.15 + c, -c
    line(ax, [(x + 0.012, y - 0.01), (x + 0.075, y - 0.075)], c=RED, lw=1.0, z=8)
    line(ax, [(x + 0.01, y - 0.012), (x + 0.07, y - 0.08)], c=RED, lw=1.0, z=8)
    for (px, py) in ((-0.15 + 0.057, -0.057), (0.15 - 0.057, -0.057), (-0.15 + 0.057, -0.443), (0.15 - 0.057, -0.443)):
        ax.add_patch(Circle((px, py), 0.0095, fc=RED, zorder=9))
    leader(ax, (x + 0.06, y - 0.06), (0.22, -0.10), "gancho 135°\nextensión 6 db ≥ 0.075", fs=4.6)
    leader(ax, (0.15 - c, -0.30), (0.22, -0.30), "estribo #3\nrecubrimiento 0.04", fs=4.6)
    leader(ax, (0.15 - 0.057, -0.443), (0.22, -0.46), "2 #6 corridas\n(+ adicionales)", fs=4.6)

def E09(pdf):
    fig, fr = page("E-09", "Despiece de vigas — ejes longitudinales A y B", "H 1:75 · V 1:30 / 1:10")
    sub = "2 #6 corridas sup. e inf. en N +3.00, N +6.00 y N +9.00; sin bastones (As req. ≤ 2 #6)"
    beam_elev(fig, fr, 0.85, 7.75, LONG_LINES[0][1], 1, "ELEVACIÓN DE VIGAS — EJE A", sub)
    beam_elev(fig, fr, 0.85, 4.75, LONG_LINES[1][1], 2, "ELEVACIÓN DE VIGAS — EJE B", sub)
    ax = sax(fig, 0.85, 1.95, (-0.20, 0.55), (-0.53, 0.0), 10)
    stirrup_detail(ax)
    dtitle(fr, 0.75, 1.72, 3, "ESTRIBO TÍPICO DE VIGA", "1:10", "V-1 0.30 × 0.50 (V-2: h 0.55)", fs=7.2)
    # simbología de despiece
    y = 3.32; x = 4.6
    fr.text(x, y, "SIMBOLOGÍA", fontsize=6.3, fontweight="bold"); y -= 0.22
    for c, lw_, t in ((RED, 0.9, "Barras corridas 2 #6 sup. e inf. y refuerzo de columna"), (BLUE, 0.9, "Bastones y barras adicionales (ver texto por nivel)"),
                      (RED, 0.3, "Estribos #3 (dibujados a su separación)")):
        fr.plot([x, x + 0.35], [y, y], color=c, lw=lw_ * 1.4); fr.text(x + 0.45, y, t, fontsize=5.4, va="center"); y -= 0.19
    notes(fr, x, y - 0.06, [
        "Dimensiones de cada tramo: luz libre entre caras de columna; cotas inferiores entre ejes de columnas.",
        "Zonas de estribos: @0.10 en 2h desde cada cara (primer estribo a 0.05); @0.20 en el centro; VK @0.075 en toda la luz.",
    ], fs=5.2, width=70)
    notes(fr, 9.9, 3.32, [
        "NOTAS DE DESPIECE",
        "1. Armados del análisis preliminar Rev. G (E-08): rige la memoria firmada del ingeniero estructural.",
        "2. Traslapes de las barras corridas: superiores en el tercio central del claro, inferiores fuera de nudos y de las zonas 2h; #6 0.85 m, #5 0.70 m, con estribos @0.10 en todo el traslape. Máx. 50 % de barras traslapadas por sección.",
        "3. En columnas extremas las barras terminan con gancho de 90° (extensión 12 db = 0.25) dentro del núcleo confinado, a 0.05 de la cara exterior (E-11).",
        "4. Bastones: longitud ≥ luz libre / 3 desde la cara de apoyo, redondeada a 0.05; la cota L es la longitud total de la barra (incluye gancho en apoyos extremos).",
        "5. Los niveles N +3.00, N +6.00 y N +9.00 se arman igual salvo lo indicado por nivel en los bastones.",
        "6. Recubrimiento libre 4 cm; separación libre mínima entre barras 2.5 cm o db.",
    ], fs=5.2, width=92)
    save(pdf, fig)

def E10(pdf):
    fig, fr = page("E-10", "Despiece de vigas — ejes transversales 1 a 8 y eje C", "H 1:75 · V 1:30")
    rows_y = [7.71, 4.78, 1.85]
    plan = [[("Eje 1", 1, "EJE 1 (A1–B1–W1–C1)"), ("Eje 3", 2, "EJE 3 (A3–B3–C3)")],
            [("Eje 6", 3, "EJE 6 (A6–B6–C6)"), ("Eje 7", 4, "EJE 7 (A7–B7–C7)"), ("Ejes 2, 4, 5", 5, "EJES 2, 4 Y 5 (A–B) — se muestra eje 2")],
            [("Eje 8", 6, "EJE 8 (A8–B8–C8)"), ("Eje C oeste", 7, "EJE C OESTE (C1–C2–C3)"), ("Eje C este", 8, "EJE C ESTE (C6–C7–C8)")]]
    L = dict(TRANS_LINES)
    for ry, row in zip(rows_y, plan):
        x = 0.85
        for key, num, ttl in row:
            sub = "eje 4 igual; eje 5 con 1 #5 en N+3" if key.startswith("Ejes") else None
            ax, W, H = beam_elev(fig, fr, x, ry, L[key], num, ttl, sub)
            x += W + 0.55
    save(pdf, fig)

# ------------------------------------------------------------------ E-11 columna típica y nudos
CB = 0.275 - 0.04 - 0.0127 - 0.0111          # eje de barra extrema, cara de 0.55
CB4 = 0.20 - 0.04 - 0.0127 - 0.0111           # cara de 0.40

def col_face_bars(ax, xc, half, z0, z1, n=4, lw=0.9, shift=0.0):
    xs = [xc - half + k * 2 * half / (n - 1) for k in range(n)]
    for x in xs: line(ax, [(x + shift, z0), (x + shift, z1)], c=RED, lw=lw, z=6)
    return xs

def hoops(ax, xc, w, z0, z1, s, c=0.04, lw=0.45):
    z = z0
    while z <= z1 + 1e-6:
        line(ax, [(xc - w / 2 + c, z), (xc + w / 2 - c, z)], c=RED, lw=lw, z=6); z += s

def beam_stub(ax, x0, x1, zt, h, face, s_first=0.05, s=0.10, lw=0.9, top_hook=False, bot_hook=False, hook_x=None, stirrups=True):
    """Viga de x0 a x1 (cara de columna en 'face'), barras sup./inf.; ganchos al final si se indican."""
    crect(ax, min(x0, x1), zt - h, max(x0, x1), zt)
    sg = 1 if x1 > x0 else -1
    if stirrups:
        x = face + sg * s_first
        while (x - x1) * sg < -0.02:
            line(ax, [(x, zt - h + 0.04), (x, zt - 0.04)], c=RED, lw=0.4, z=6); x += sg * s

def brk(ax, x, z0, z1):
    zm = (z0 + z1) / 2; d = (z1 - z0)
    ax.plot([x, x, x + 0.04, x - 0.04, x, x], [z0 - 0.05, zm - 0.05, zm - 0.01, zm + 0.01, zm + 0.05, z1 + 0.05], color="k", lw=0.5, zorder=8)

def brkh(ax, z, x0, x1):
    xm = (x0 + x1) / 2
    ax.plot([x0 - 0.05, xm - 0.05, xm - 0.01, xm + 0.01, xm + 0.05, x1 + 0.05], [z, z, z + 0.04, z - 0.04, z, z], color="k", lw=0.5, zorder=8)

def column_elev(ax):
    W = m.COL_Y; xc = 0.0
    # fundación
    rect(ax, -1.25, -1.62, 1.25, 0.0, fc="none", ec="none", hatch="////", z=0)
    line(ax, [(-1.25, 0.0), (-0.40, 0.0)], lw=0.9, z=6); line(ax, [(0.40, 0.0), (1.25, 0.0)], lw=0.9, z=6)
    rect(ax, -1.05, -1.55, 1.05, -1.50, fc="#bbb", ec="k", lw=0.3, z=4)
    crect(ax, -1.0, -1.50, 1.0, -1.05); crect(ax, -0.35, -1.05, 0.35, -0.40)
    line(ax, [(-0.93, -1.42), (0.93, -1.42)], c=RED, lw=0.9, z=7)
    for k in range(13): ax.add_patch(Circle((-0.90 + k * 0.15, -1.40), 0.012, fc=RED, ec="none", zorder=7))
    # VA-1 de amarre y losa de piso
    for sgn in (-1, 1): crect(ax, sgn * 0.35, -0.40, sgn * 1.15, 0.0); brk(ax, sgn * 1.15, -0.40, 0.0)
    # columna
    crect(ax, -W / 2, -0.40, W / 2, 9.0)
    for zt in (3.0, 6.0, 9.0):
        for sgn in (-1, 1):
            crect(ax, sgn * W / 2, zt - 0.55, sgn * 1.15, zt); brk(ax, sgn * 1.15, zt - 0.55, zt)
            line(ax, [(sgn * W / 2, zt - 0.25), (sgn * 1.15, zt - 0.25)], c="#666", lw=0.3, ls=(0, (3, 2)), z=5)
    # barras longitudinales con traslapes en la mitad central de cada entrepiso
    laps = []
    for zb in (0.0, 3.0, 6.0):
        zc = zb + (2.45 / 2); laps.append((zc - 0.50, zc + 0.50))
    segs = [(-1.40, laps[0][1])] + [(laps[i][0], laps[i + 1][1]) for i in range(2)] + [(laps[2][0], 9.0 - 0.06)]
    for j, (a, b) in enumerate(segs):
        sh_ = 0.018 * (1 if j % 2 else -1)
        for x in col_face_bars(ax, xc, CB, a, b, shift=sh_):
            pass
    xs = [xc - CB + k * 2 * CB / 3 for k in range(4)]
    for x in xs:                                   # gancho inferior 90° sobre la parrilla
        line(ax, [(x - 0.018, -1.40), (x - 0.018 + (0.40 if x < 0 else -0.40), -1.40)], c=RED, lw=0.9, z=7)
    for x in xs:                                   # gancho superior hacia el núcleo
        sh_ = 0.018 * (1 if len(segs) % 2 == 0 else -1) * (1 if (len(segs) - 1) % 2 else -1)
        line(ax, [(x + 0.018, 9.0 - 0.06), (x + 0.018 + (0.27 if x < 0 else -0.27), 9.0 - 0.06)], c=RED, lw=0.9, z=7)
    # estribos #4 4 ramas @0.10 en toda la altura; en pedestal también
    hoops(ax, xc, 0.70, -0.98, -0.45, 0.10)
    hoops(ax, xc, W, -0.35, 8.95, 0.10, lw=0.35)
    # arranques de columneta de pretil
    for x in (-0.05, 0.05): line(ax, [(x, 8.6), (x, 9.45)], c=BLUE, lw=0.8, z=7)
    crect(ax, -0.075, 9.0, 0.075, 9.50, "b"); brkh(ax, 9.50, -0.075, 0.075)
    # niveles
    for z, t in ((-1.50, "desplante −1.50 a −2.05"), (0.0, "NPT ±0.00"), (3.0, "NPT +3.00"), (6.0, "NPT +6.00"), (9.0, "N +9.00")):
        lvl_elev(ax, -1.25, z, t, side="R", fs=4.8, L=0.75) if False else None
        ax.plot([-1.62, -1.20], [z, z], color="k", lw=0.35, zorder=8)
        ax.add_patch(MPoly([(-1.45, z), (-1.53, z + 0.13), (-1.37, z + 0.13)], fc="k", ec="k", lw=0.3, zorder=9))
        ax.text(-1.62, z + 0.18, t, fontsize=4.6, ha="left", va="bottom", zorder=9)
    # cotas de traslapes y zonas
    for (a, b) in laps:
        dim(ax, (0.42, a), (0.42, b), 0.0, "1.00", fs=4.4, ext=False)
    # rótulos
    L = [((CB, 2.0), (1.35, 1.65), "12 #7 (4 por cara)\ncorridas por entrepiso"),
         ((CB - 0.018, laps[1][1] - 0.10), (1.35, 4.95), "traslape 1.00 m de las 12 barras\nen la mitad central de la\naltura libre (2.45 m)"),
         ((0.10, 7.7), (1.35, 7.55), "estribo #4 de 4 ramas @0.10\nen toda la altura y dentro\ndel nudo (cubre L0 = 0.55)"),
         ((-0.20, 8.94), (1.35, 8.85), "gancho 90° (0.30) hacia el\nnúcleo en N +9.00"),
         ((0.05, 9.3), (1.35, 9.40), "arranques 4 #3 de columneta\nde pretil (0.15 × 0.15)"),
         ((0.20, -0.75), (1.35, -0.55), "pedestal 0.55 × 0.70\n12 #7 + est. #4 @0.10"),
         ((0.30, -1.40), (1.35, -1.25), "gancho 90° de 0.40 apoyado\nsobre la parrilla de la zapata")]
    for p, q, t in L: leader(ax, p, q, t, fs=4.5)

def nudo_elev(ax, kind="int", top=False):
    """Nudo en elevación (plano N–S): columna 0.55, vigas V-2 0.30 × 0.55, z de la cara superior = 0."""
    W = m.COL_Y; h = 0.55; L = 0.95
    zc0 = -h - 0.70; zc1 = 0.0 if top else 0.65
    crect(ax, -W / 2, zc0, W / 2, zc1)
    brkh(ax, zc0, -W / 2, W / 2)
    if not top: brkh(ax, zc1, -W / 2, W / 2)
    sides = (-1, 1) if kind == "int" else (1,)
    for sg in sides:
        beam_stub(ax, sg * W / 2, sg * (W / 2 + L), 0.0, h, sg * W / 2)
        brk(ax, sg * (W / 2 + L), -h, 0.0)
    # barras de columna
    zb1 = 0.0 - 0.06 if top else zc1
    xs = [-CB + k * 2 * CB / 3 for k in range(4)]
    for x in xs: line(ax, [(x, zc0), (x, zb1)], c=RED, lw=0.9, z=6)
    if top:
        for x in xs: line(ax, [(x, zb1), (x + (0.25 if x < 0 else -0.25), zb1)], c=RED, lw=0.9, z=7)
    # estribos de columna (también dentro del nudo)
    hoops(ax, 0.0, W, zc0 + 0.05, zc1 - 0.04 if not top else -0.08, 0.10, lw=0.45)
    # barras de viga
    xin = -W / 2 + 0.05 if kind != "int" else -(W / 2 + L)
    if kind == "int":
        line(ax, [(-(W / 2 + L), -0.06), ((W / 2 + L), -0.06)], c=RED, lw=1.0, z=7)
        line(ax, [(-(W / 2 + L), -h + 0.06), ((W / 2 + L), -h + 0.06)], c=RED, lw=1.0, z=7)
        line(ax, [(-(W / 2 + 0.55), -0.10), ((W / 2 + 0.55), -0.10)], c=BLUE, lw=1.0, z=7)
    else:
        x0 = -W / 2 + 0.06
        line(ax, [(x0, -0.06 - 0.30), (x0, -0.06), (W / 2 + L, -0.06)], c=RED, lw=1.0, z=7)
        line(ax, [(x0 + 0.03, -h + 0.06 + 0.30), (x0 + 0.03, -h + 0.06), (W / 2 + L, -h + 0.06)], c=RED, lw=1.0, z=7)
        line(ax, [(x0 + 0.06, -0.10 - 0.25), (x0 + 0.06, -0.10), (W / 2 + 0.55, -0.10)], c=BLUE, lw=1.0, z=7)
        dim(ax, (-W / 2, -h - 0.02), (W / 2, -h - 0.02), -0.10, "0.55 ≥ ldh 0.30", fs=4.4)
    if top:
        line(ax, [(-0.05, 0.0 - 0.30), (-0.05, 0.45)], c=BLUE, lw=0.8, z=7); line(ax, [(0.05, -0.30), (0.05, 0.45)], c=BLUE, lw=0.8, z=7)
        crect(ax, -0.075, 0.0, 0.075, 0.50, "b"); brkh(ax, 0.50, -0.075, 0.075)

def nudo_esquina(ax):
    """Planta de nudo de esquina (A1): columna 0.40 × 0.55, vigas en X (eje A) y en Y (eje 1)."""
    bx, by = m.COL_X, m.COL_Y
    crect(ax, -bx / 2, -by / 2, bx / 2, by / 2)
    crect(ax, bx / 2, -0.15, bx / 2 + 0.95, 0.15); brk(ax, bx / 2 + 0.95, -0.15, 0.15)
    crect(ax, -0.15, by / 2, 0.15, by / 2 + 0.95); brkh(ax, by / 2 + 0.95, -0.15, 0.15)
    rect(ax, -bx / 2 + 0.04, -by / 2 + 0.04, bx / 2 - 0.04, by / 2 - 0.04, fc="none", ec=RED, lw=0.8, z=7)
    for x in (-CB4 + k * 2 * CB4 / 3 for k in range(4)):
        for y in (-CB, CB): ax.add_patch(Circle((x, y), 0.011, fc=RED, zorder=8))
    for y in (-CB + 2 * CB / 3, CB - 2 * CB / 3):
        for x in (-CB4, CB4): ax.add_patch(Circle((x, y), 0.011, fc=RED, zorder=8))
    # barras superiores de viga eje A (X) con gancho hacia abajo (se dibuja el doblez en planta)
    for y in (-0.09, 0.09):
        line(ax, [(bx / 2 + 0.95, y), (-bx / 2 + 0.06, y)], c=RED, lw=1.0, z=9)
        ax.add_patch(Circle((-bx / 2 + 0.06, y), 0.014, fc="white", ec=RED, lw=0.8, zorder=10))
    for x in (-0.09, 0.09):
        line(ax, [(x, by / 2 + 0.95), (x, -by / 2 + 0.06)], c=BLUE, lw=1.0, z=9)
        ax.add_patch(Circle((x, -by / 2 + 0.06), 0.014, fc="white", ec=BLUE, lw=0.8, zorder=10))

def E11(pdf):
    fig, fr = page("E-11", "Columna típica C-1, nudos y anclajes", "1:50 / 1:25")
    ax = sax(fig, 0.75, 1.85, (-1.65, 3.10), (-1.60, 9.58), 50)
    column_elev(ax)
    dtitle(fr, 0.65, 1.62, 1, "COLUMNA TÍPICA C-1 (ELEVACIÓN N–S)", "1:50", "cara de 0.55; cara de 0.40 igual", fs=7.2)
    # nudos
    X = [4.85, 8.65, 12.45]
    ax = sax(fig, X[0], 7.15, (-1.30, 1.30), (-1.32, 0.72), 25)
    nudo_elev(ax, "int")
    leader(ax, (0.6, -0.06), (0.75, 0.40), "2 #6 sup. corridas a través del nudo", fs=4.6)
    leader(ax, (-0.95, -0.10), (-1.25, 0.25), "bastón (E-10)", fs=4.6, c=BLUE)
    leader(ax, (0.8, -0.49), (0.55, -1.05), "2 #6 inf. corridas (traslape fuera del nudo)", fs=4.6)
    leader(ax, (0.0, -0.30), (-1.25, -1.05), "estribos de columna @0.10\ncontinúan dentro del nudo", fs=4.6)
    dtitle(fr, X[0] - 0.1, 6.9, 2, "NUDO INTERIOR", "1:25", "vigas a ambos lados", fs=7.2)
    ax = sax(fig, X[1], 7.15, (-0.75, 1.85), (-1.32, 0.72), 25)
    nudo_elev(ax, "ext")
    leader(ax, (-0.215, -0.20), (0.45, 0.40), "gancho 90° hacia el nudo,\next. 12 db = 0.25 (sup. abajo,\ninf. arriba)", fs=4.6)
    leader(ax, (1.0, -0.49), (0.65, -1.05), "inf. 2 #6 + gancho 90°", fs=4.6)
    dtitle(fr, X[1] - 0.1, 6.9, 3, "NUDO DE BORDE (FACHADA)", "1:25", "barras de viga ancladas dentro del núcleo", fs=7.2)
    ax = sax(fig, X[2], 7.15, (-0.75, 1.85), (-1.32, 0.72), 25)
    nudo_elev(ax, "ext", top=True)
    leader(ax, (-0.10, -0.06), (0.55, 0.30), "12 #7 con gancho 90° (0.25)\nhacia el núcleo", fs=4.6)
    leader(ax, (0.05, 0.38), (0.55, 0.62), "columneta de pretil 4 #3", fs=4.6, c=BLUE)
    dtitle(fr, X[2] - 0.1, 6.9, 4, "NUDO DE AZOTEA (N +9.00)", "1:25", "columna extrema superior", fs=7.2)
    ax = sax(fig, X[0], 3.25, (-0.75, 1.55), (-0.75, 1.40), 25)
    nudo_esquina(ax)
    leader(ax, (-0.14, -0.09), (0.55, -0.55), "viga eje A: 2 #6 sup. con gancho 90°\nhacia abajo (círculo = doblez)", fs=4.6)
    leader(ax, (0.09, 0.9), (0.30, 1.20), "viga eje 1: idem, por debajo\nde las barras del eje A", fs=4.6, c=BLUE)
    dtitle(fr, X[0] - 0.1, 3.0, 5, "NUDO DE ESQUINA (PLANTA, A1)", "1:25", None, fs=7.2)
    rows = [["Barra", "ld recta", "ldh gancho 90°", "Traslape clase B", "Gancho 90° (12 db)", "Gancho estribo 135°"],
            ["#3", "0.40", "0.20", "0.40", "0.15", "0.075"], ["#4", "0.45", "0.25", "0.55", "0.15", "0.075"],
            ["#5", "0.55", "0.30", "0.70", "0.20", "—"], ["#6", "0.65", "0.35", "0.85", "0.25", "—"], ["#7", "0.80", "0.40", "1.00", "0.30", "—"]]
    yb_ = table(fr, 8.55, 4.55, [0.55, 0.75, 1.05, 1.1, 1.1, 1.15], rows, fs=5.3, rh=0.17, align=["c"] * 6)
    fr.text(8.55, 4.66, "LONGITUDES DE DESARROLLO Y TRASLAPE (f'c 210, fy 4200; m)", fontsize=6.0, fontweight="bold")
    notes(fr, 8.55, yb_ - 0.15, [
        "NOTAS DE COLUMNAS Y NUDOS",
        "1. Columnas C-1 0.40 × 0.55 con 12 #7 en todos los entrepisos; lado de 0.55 en dirección norte–sur (E-02 / E-06).",
        "2. Traslapes solo en la mitad central de la altura libre, 100 % de barras, con estribos @0.10 en todo el traslape (ACI 318, 21.4.3.2). Alternativa: unión mecánica tipo 2.",
        "3. Estribos #4 de 4 ramas (perimetral + 2 grapas por sentido) @0.10 en toda la altura y dentro de los nudos; primer estribo a 0.05 de la cara de viga o losa.",
        "4. No se permite cortar, doblar en sitio ni calentar barras de columna; no perforar nudos para instalaciones.",
        "5. Colar columnas hasta 0.05 bajo el fondo de viga; el nudo se cuela con la viga y la losa. Limpiar la junta y aplicar adhesivo epóxico o lechada.",
    ], fs=5.2, width=86)
    save(pdf, fig)

# ------------------------------------------------------------------ E-12 losa, juntas y pretil
def sdim(ax, p, q, off, t, fs=4.6):
    """Cota con marcas y desfase en pulgadas de papel (para detalles a 1:10 y 1:20)."""
    u = getattr(ax, "_scale", 10) / K           # m por pulgada de papel
    (x1, y1), (x2, y2) = p, q; L_ = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L_, (y2 - y1) / L_; nx, ny = -uy, ux
    o = off * u
    a = (x1 + nx * o, y1 + ny * o); b = (x2 + nx * o, y2 + ny * o)
    ax.plot([a[0], b[0]], [a[1], b[1]], color="k", lw=0.35, zorder=8)
    for (px, py), (cx, cy) in ((p, a), (q, b)):
        ax.plot([px + nx * 0.02 * u * (1 if off > 0 else -1), cx + nx * 0.03 * u * (1 if off > 0 else -1)], [py + ny * 0.02 * u * (1 if off > 0 else -1), cy + ny * 0.03 * u * (1 if off > 0 else -1)], color="k", lw=0.25, zorder=8)
        d = 0.03 * u
        ax.plot([cx - (ux + nx) * d, cx + (ux + nx) * d], [cy - (uy + ny) * d, cy + (uy + ny) * d], color="k", lw=0.6, zorder=8)
    ang = math.degrees(math.atan2(uy, ux))
    if ang > 90.1 or ang < -89.9: ang += 180
    sg = 1 if off >= 0 else -1
    ax.text((a[0] + b[0]) / 2 + nx * 0.07 * u * sg, (a[1] + b[1]) / 2 + ny * 0.07 * u * sg, t, fontsize=fs, ha="center", va="center", rotation=ang, zorder=9)

def bov(ax, x0, x1, z0=-0.25, h=0.20):
    rect(ax, x0, z0, x1, z0 + h, fc="#fbf3e4", ec="k", lw=0.45, z=4)
    for k in range(3):                            # celdas de la bovedilla
        a = x0 + 0.035 + k * (x1 - x0 - 0.07) / 3; b = a + (x1 - x0 - 0.07) / 3 - 0.03
        rect(ax, a, z0 + 0.04, b, z0 + h - 0.04, fc="white", ec="#888", lw=0.3, z=5)

def vig(ax, xc, z0=-0.25):
    """Vigueta pretensada (sección en T invertida) + concreto colado en sitio."""
    ax.add_patch(MPoly([(xc - 0.06, z0), (xc + 0.06, z0), (xc + 0.06, z0 + 0.04), (xc + 0.025, z0 + 0.05), (xc + 0.025, z0 + 0.12),
                        (xc - 0.025, z0 + 0.12), (xc - 0.025, z0 + 0.05), (xc - 0.06, z0 + 0.04)], fc="#bdbdbd", ec="k", lw=0.5, zorder=6))
    for dx in (-0.035, 0.035): ax.add_patch(Circle((xc + dx, z0 + 0.02), 0.005, fc=RED, zorder=7))
    ax.add_patch(Circle((xc, z0 + 0.10), 0.005, fc=RED, zorder=7))

def slab_section(ax):
    S = 0.70
    crect(ax, -0.15, -0.25, 0.85, 0.0)
    for xc in (0.0, S): vig(ax, xc)
    bov(ax, 0.06, S - 0.06); bov(ax, -0.15, -0.06); bov(ax, S + 0.06, 0.85)
    for x in (-0.15, 0.85): brk(ax, x, -0.25, 0.0)
    line(ax, [(-0.15, -0.025), (0.85, -0.025)], c=BLUE, lw=0.6, ls=(0, (6, 1.5)), z=8)
    sdim(ax, (0.0, -0.25), (S, -0.25), -0.12, "0.70 (s/ fabricante)")
    sdim(ax, (-0.15, -0.25), (-0.15, -0.05), 0.12, "0.20"); sdim(ax, (-0.15, -0.05), (-0.15, 0.0), 0.12, "0.05")
    for p, q, t, c in (((0.55, -0.025), (0.98, 0.00), "malla electrosoldada 6×6–6/6 al centro\nde la capa de compresión e = 0.05", BLUE),
                       ((0.70, -0.09), (0.98, -0.085), "concreto f'c 210 colado en sitio", "k"),
                       ((0.35, -0.15), (0.98, -0.16), "bovedilla 0.58 × 0.20 (concreto o EPS)", "k"),
                       ((0.725, -0.21), (0.98, -0.25), "vigueta pretensada (peralte y cuantía\nsegún fabricante y claro)", "k")):
        leader(ax, p, q, t, fs=4.8, c=c)

def support_section(ax):
    """Apoyo de viguetas sobre viga interior (izq.) — sección a lo largo de la vigueta."""
    crect(ax, -0.15, -0.55, 0.15, 0.0)
    for sg in (-1, 1):
        crect(ax, sg * 0.15, -0.05, sg * 0.95, 0.0)
        rect(ax, sg * 0.21, -0.25, sg * 0.95, -0.05, fc="#fbf3e4", ec="k", lw=0.4, z=4)
        ax.add_patch(Rectangle((min(sg * 0.10, sg * 0.95), -0.25), abs(sg * 0.95 - sg * 0.10), 0.04, fc="#bdbdbd", ec="k", lw=0.4, zorder=6))
        brk(ax, sg * 0.95, -0.25, 0.0)
    rect(ax, -0.21, -0.25, -0.15, -0.05, fc="#d9d9d9", ec="none", z=5); rect(ax, 0.15, -0.25, 0.21, -0.05, fc="#d9d9d9", ec="none", z=5)
    line(ax, [(-0.95, -0.025), (0.95, -0.025)], c=BLUE, lw=0.6, ls=(0, (6, 1.5)), z=8)
    line(ax, [(-0.65, -0.04), (0.65, -0.04)], c=BLUE, lw=1.0, z=8)
    line(ax, [(-0.11, -0.06), (0.11, -0.06)], c=RED, lw=1.0, z=8); line(ax, [(-0.11, -0.49), (0.11, -0.49)], c=RED, lw=1.0, z=8)
    rect(ax, -0.11, -0.51, 0.11, -0.04, fc="none", ec=RED, lw=0.6, z=8)
    leader(ax, (0.45, -0.04), (0.35, 0.10), "bastón #3 por vigueta, L = 1.30 (0.50 a cada lado del paño)", fs=4.8, c=BLUE)
    leader(ax, (-0.13, -0.24), (-0.85, -0.42), "vigueta entra 0.05 en la viga\n(apuntalar a L/2 hasta 7 días)", fs=4.8)
    leader(ax, (0.0, -0.40), (0.30, -0.42), "viga V-1 / V-2 (E-09, E-10)", fs=4.8)

def rib_section(ax):
    crect(ax, -0.45, -0.25, 0.45, 0.0)
    for sg in (-1, 1): bov(ax, sg * 0.10 if sg > 0 else -0.45, 0.45 if sg > 0 else -0.10, -0.25, 0.20)
    for x in (-0.45, 0.45): brk(ax, x, -0.25, 0.0)
    rect(ax, -0.10, -0.25, 0.10, -0.05, fc="#d9d9d9", ec="none", z=5, hatch="..")
    rect(ax, -0.065, -0.215, 0.065, -0.085, fc="none", ec=RED, lw=0.6, z=7)
    for z in (-0.20, -0.10): ax.add_patch(Circle((0.0, z), 0.0065, fc=RED, zorder=8))
    line(ax, [(-0.45, -0.025), (0.45, -0.025)], c=BLUE, lw=0.6, ls=(0, (6, 1.5)), z=8)
    sdim(ax, (-0.10, -0.25), (0.10, -0.25), -0.10, "0.20")
    leader(ax, (0.0, -0.10), (0.52, -0.06), "1 #4 sup. + 1 #4 inf.,\ngancho #2 @0.30", fs=4.8)

def joint_plan(ax):
    """Planta: junta entre muro de bloque y columna (cara de 0.40)."""
    crect(ax, -0.30, -0.20, 0.0, 0.20)
    rect(ax, 0.02, -0.075, 0.62, 0.075, fc="#efefef", ec="k", lw=0.5, z=4, hatch="////")
    rect(ax, 0.0, -0.075, 0.02, 0.075, fc="#ffe9a8", ec="#7a5a00", lw=0.4, z=5)
    for y in (-0.075, 0.075): ax.add_patch(Rectangle((-0.005, y - 0.006), 0.03, 0.012, fc="#444", ec="none", zorder=6))
    rect(ax, 0.045, -0.055, 0.155, 0.055, fc="#d9d9d9", ec="k", lw=0.3, z=5)
    ax.add_patch(Circle((0.10, 0.0), 0.0048, fc=RED, zorder=8))
    line(ax, [(-0.08, 0.0), (0.30, 0.0)], c=BLUE, lw=1.0, z=8)
    rect(ax, 0.0, -0.007, 0.13, 0.007, fc="none", ec=BLUE, lw=0.4, z=8)
    leader(ax, (0.01, 0.075), (0.05, 0.18), "junta 2 cm: respaldo de espuma + sello elástico en ambas caras", fs=4.8)
    leader(ax, (0.20, 0.0), (0.33, -0.15), "conector #2 liso anclado con epóxico a la columna, con camisa\nplástica en el muro, cada 3 hiladas (0.60): restringe fuera del plano", fs=4.8, c=BLUE)
    leader(ax, (0.12, 0.04), (0.40, 0.10), "celda extrema llena con grout + 1 #3 vertical", fs=4.8)
    leader(ax, (-0.15, -0.10), (-0.28, -0.25), "columna C-1", fs=4.8)

def joint_top(ax):
    """Sección: remate de muro bajo viga."""
    crect(ax, -0.15, -0.55, 0.15, -0.30); brkh(ax, -0.30, -0.15, 0.15)
    rect(ax, -0.075, -1.05, 0.075, -0.77, fc="#efefef", ec="k", lw=0.5, z=4, hatch="////")
    crect(ax, -0.075, -0.77, 0.075, -0.57)
    rect(ax, -0.075, -0.57, 0.075, -0.55, fc="#ffe9a8", ec="#7a5a00", lw=0.4, z=5)
    rect(ax, -0.05, -0.745, 0.05, -0.595, fc="none", ec=RED, lw=0.5, z=7)
    for x in (-0.035, 0.035):
        for z in (-0.73, -0.61): ax.add_patch(Circle((x, z), 0.0048, fc=RED, zorder=8))
    for sg in (-1, 1):
        ax.plot([sg * 0.075, sg * 0.115, sg * 0.115], [-0.55, -0.55, -0.66], color="#333", lw=0.9, zorder=8)
    brkh(ax, -0.97, -0.075, 0.075)
    leader(ax, (0.0, -0.56), (0.22, -0.50), "junta 2 cm con espuma compresible + sello elástico", fs=4.8)
    leader(ax, (0.115, -0.63), (0.22, -0.66), "ángulo L 1½\" × 1½\" × 3/16\" galv. @0.60 a cada lado,\nanclado a la viga con taco expansivo (sin fijar al muro)", fs=4.8)
    leader(ax, (0.035, -0.73), (0.22, -0.84), "solera de cerramiento 0.15 × 0.20, 4 #3, est. #2 @0.15", fs=4.8)
    leader(ax, (0.0, -0.42), (0.22, -0.40), "viga V-1 / V-2", fs=4.8)

def parapet(ax):
    """Pretil con columneta (sección), sobre viga de borde en N +9.00."""
    crect(ax, -0.15, -0.55, 0.15, 0.0)
    crect(ax, 0.15, -0.25, 0.85, 0.0); brk(ax, 0.85, -0.25, 0.0)
    rect(ax, 0.15, 0.0, 0.85, 0.06, fc="#cfcfcf", ec="k", lw=0.3, z=4)
    rect(ax, -0.15, 0.0, 0.0, 1.15, fc="#efefef", ec="k", lw=0.5, z=4, hatch="////")
    crect(ax, -0.15, 1.15, 0.0, 1.30)
    ax.add_patch(MPoly([(-0.18, 1.30), (0.03, 1.30), (0.03, 1.33), (-0.18, 1.35)], fc="#bbb", ec="k", lw=0.4, zorder=6))
    for x in (-0.11, -0.04):
        line(ax, [(x, -0.45), (x, 1.26)], c=RED, lw=0.8, z=7)
        line(ax, [(x, -0.45), (x + 0.12, -0.45)], c=RED, lw=0.8, z=7)
    for z in [0.05 + 0.15 * k for k in range(8)]: line(ax, [(-0.125, z), (-0.025, z)], c=RED, lw=0.35, z=7)
    for z in (1.19, 1.26):
        for x in (-0.11, -0.04): ax.add_patch(Circle((x, z), 0.006, fc=RED, zorder=8))
    rect(ax, 0.0, 0.0, 0.04, 0.30, fc="#333", ec="none", z=5)
    lvl = [(0.06, "piso terminado N +9.05"), (1.30, "remate N +10.30")]
    for z, t in lvl:
        ax.plot([0.88, 1.05], [z, z], color="k", lw=0.3, zorder=8); ax.text(0.88, z + 0.03, t, fontsize=4.6, va="bottom")
    sdim(ax, (-0.15, 0.06), (-0.15, 1.30), 0.12, "1.25", fs=4.8)
    leader(ax, (-0.075, 0.70), (0.25, 0.80), "columneta 0.15 × 0.15, 4 #3, est. #2 @0.15,\n@2.00 máx., en esquinas y en extremos del vano", fs=4.8)
    leader(ax, (-0.075, 1.22), (0.25, 1.12), "solera de remate 0.15 × 0.15, 4 #3,\nbotaguas con gotero", fs=4.8)
    leader(ax, (-0.04, -0.30), (0.25, -0.40), "arranque 4 #3 con gancho, anclado\nen la viga de borde (colar con la losa)", fs=4.8)
    leader(ax, (0.02, 0.20), (0.25, 0.22), "membrana APP sube 0.30 con media caña", fs=4.8)
    leader(ax, (-0.075, 0.35), (0.25, 0.55), "bloque 15 × 20 × 40, #3 @0.40 vertical con grout", fs=4.8)

def hole_plan(ax):
    """Planta de hueco para ductos en losa de vigueta."""
    rect(ax, -0.75, -0.65, 0.75, 0.65, fc="#f7f7f7", ec="none", z=1)
    for x in (-0.70, 0.70): vig_line = line(ax, [(x, -0.65), (x, 0.65)], c="#999", lw=0.6, z=2)
    rect(ax, -0.35, -0.30, 0.35, 0.30, fc="white", ec="k", lw=0.8, z=4)
    rect(ax, -0.50, -0.45, 0.50, 0.45, fc="none", ec="k", lw=0.4, ls=(0, (4, 2)), z=3)
    for y in (-0.38, 0.38): line(ax, [(-0.75, y), (0.75, y)], c=RED, lw=0.9, z=6)
    for x in (-0.43, 0.43): line(ax, [(x, -0.65), (x, 0.65)], c=RED, lw=0.9, z=6)
    for sx in (-1, 1):
        for sy in (-1, 1): line(ax, [(sx * 0.40, sy * 0.35), (sx * 0.70, sy * 0.62)], c=BLUE, lw=0.9, z=6)
    txt(ax, 0.0, 0.0, "HUECO\nDH / DE", fs=5.0)
    leader(ax, (0.43, -0.55), (0.80, -0.55), "2 #3 perimetrales por lado,\n0.40 más allá de las esquinas", fs=4.8)
    leader(ax, (0.58, 0.50), (0.80, 0.50), "1 #3 diagonal L = 0.80\nen cada esquina", fs=4.8, c=BLUE)
    leader(ax, (-0.50, 0.42), (-0.30, 0.78), "nervio perimetral 0.15 colado en sitio", fs=4.8)

def E12(pdf):
    fig, fr = page("E-12", "Losa de vigueta y bovedilla, juntas de muros y pretil", "1:10 / 1:20 / 1:25")
    ax = sax(fig, 0.8, 8.95, (-0.26, 1.40), (-0.33, 0.04), 10)
    slab_section(ax)
    dtitle(fr, 0.7, 8.72, 1, "SECCIÓN DE LOSA L-1 / L-2", "1:10", "h = 0.25 (0.20 + 0.05)", fs=7.2)
    ax = sax(fig, 7.6, 8.95, (-1.00, 1.00), (-0.60, 0.14), 20)
    support_section(ax)
    dtitle(fr, 7.5, 8.72, 2, "APOYO DE VIGUETAS SOBRE VIGA", "1:20", "en vigas de borde el bastón termina con gancho", fs=7.2)
    ax = sax(fig, 0.8, 6.15, (-0.48, 1.00), (-0.31, 0.04), 10)
    rib_section(ax)
    dtitle(fr, 0.7, 5.92, 3, "NERVIO DE REPARTICIÓN", "1:10", "claros > 4.0 m: uno al centro; > 6.0 m: a tercios", fs=7.2)
    ax = sax(fig, 7.6, 5.95, (-0.32, 0.95), (-0.27, 0.21), 10)
    joint_plan(ax)
    dtitle(fr, 7.5, 5.72, 4, "JUNTA MURO–COLUMNA (PLANTA)", "1:10", "muros de cerramiento desligados del marco", fs=7.2)
    ax = sax(fig, 0.8, 1.85, (-0.18, 1.05), (-0.98, -0.28), 10)
    joint_top(ax)
    dtitle(fr, 0.7, 1.62, 5, "REMATE DE MURO BAJO VIGA", "1:10", None, fs=7.2)
    ax = sax(fig, 7.35, 1.85, (-0.80, 1.75), (-0.68, 0.85), 25)
    hole_plan(ax)
    dtitle(fr, 7.25, 1.62, 6, "HUECO EN LOSA PARA DUCTOS", "1:25", None, fs=7.2)
    ax = sax(fig, 12.55, 1.85, (-0.30, 1.40), (-0.55, 1.42), 20)
    parapet(ax)
    dtitle(fr, 12.45, 1.62, 7, "PRETIL DE AZOTEA", "1:20", "h 1.25 sobre piso terminado", fs=7.2)
    notes(fr, 13.55, 10.45, [
        "NOTAS DE LOSA Y MUROS",
        "1. Losa de vigueta pretensada y bovedilla h 0.25: vigueta, separación y contraflecha según el fabricante para el claro y la carga (entrepisos CV 200 kg/m², azotea 350 kg/m²); presentar su memoria antes de pedir material.",
        "2. Apuntalar las viguetas a L/2 (a tercios en claros > 5 m) hasta 7 días y 70 % de f'c. Mojar la bovedilla antes de colar.",
        "3. Muros de bloque desligados de columnas y vigas (detalles 4 y 5) para que no rigidicen el marco; la junta no se repella ni se rellena con material rígido.",
        "4. Tuberías por la capa de compresión solo hasta Ø 1\"; ductos mayores por huecos detallados (6). No cortar viguetas.",
        "5. Pretiles: columnetas @2.00 m máx. y en esquinas; arranques colados con la viga de borde (E-11, detalle 4).",
    ], fs=5.2, width=60)
    save(pdf, fig)

# ------------------------------------------------------------------ E-13 isométrico estructural
def _prism(poly, z0, z1):
    """Caras (lista de polígonos 3D + normal) de un prisma vertical."""
    P = list(poly.exterior.coords)[:-1]
    if Polygon(P).exterior.is_ccw is False: P = P[::-1]
    faces = [([(x, y, z1) for x, y in P], (0, 0, 1))]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6: continue
        faces.append(([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], ((y1 - y0) / L, -(x1 - x0) / L, 0)))
    return faces

def iso_scene():
    """Elementos estructurales como (caras, color, alpha, grupo)."""
    from shapely.geometry import LineString as LS, box as bx
    C = colmap(); E = []
    for f in m.footings():
        z0_ = m.zdesp(f["poly"]); z1 = z0_ + {"Z-1": 0.40, "Z-2": 0.45, "Z-3": 0.40, "Z-4": 0.45, "Z-5": 0.50, "Z-6": 0.50, "ZC": 0.50, "ZE": 0.25}.get(f["type"], 0.45)
        E.append((_prism(f["poly"], z0_, z1), "#b9b4aa", 1.0, "zap"))
    for c in m.COLUMNS:
        E.append((_prism(bx(c["x"] - 0.275, c["y"] - 0.35, c["x"] + 0.275, c["y"] + 0.35), -1.05, -0.40), "#b9b4aa", 1.0, "zap"))
    beams_va = set()
    for (a, b) in list(m.BEAM_LONG) + [(f"A{i}", f"B{i}") for i in range(1, 8)] + [("A8", "B8"), ("B8", "C8"), ("B1", "W1"), ("W1", "C1"), ("C1", "C2"), ("C2", "C3"), ("B6", "C6"), ("C6", "C7"), ("B7", "C7")]:
        key = frozenset((a, b))
        if key in beams_va or a not in C or b not in C: continue
        beams_va.add(key)
    for key in beams_va:
        a, b = tuple(key); pa = (C[a]["x"], C[a]["y"]); pb = (C[b]["x"], C[b]["y"])
        g = LS([pa, pb]).buffer(0.15, cap_style=2)
        E.append((_prism(g, -0.40, 0.0), "#9aa3ab", 1.0, "va"))
        for zt in LEVELS:
            r = recs().get((key, zt)); h = r["sec"][1] if r else 0.50
            E.append((_prism(g, zt - h, zt), "#5b84b1", 1.0, "viga"))
    for a, b, pa, pb in __import__("se").straps():
        E.append((_prism(LS([pa, pb]).buffer(0.15, cap_style=2), -1.50 + 0.40, -1.50 + 1.0), "#cfe0f3", 1.0, "va"))
    for c in m.COLUMNS + m.ST_COLS:
        top = 9.0 if c in m.COLUMNS else 7.60
        E.append((_prism(m.col_poly(c), -0.40, top), "#c0504d", 1.0, "col"))
    for zt in LEVELS:
        g = m.FLOOR if zt < 9 else Polygon(m.ENV).difference(bx(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20))
        for p in (getattr(g, "geoms", [g])):
            E.append((_prism(p.buffer(0), zt - 0.25, zt), "#e8e4da", 0.20 if zt < 9 else 0.14, "losa"))
    return E

def iso_draw(ax, az=-38, el=32, groups=None, explode=0.0):
    v = (math.cos(math.radians(az + 180)), math.sin(math.radians(az + 180)))      # dirección de vista (horizontal)
    R = (v[1], -v[0]); ce, se_ = math.cos(math.radians(el)), math.sin(math.radians(el))
    L = (-0.45, 0.35, 0.82); n_ = math.sqrt(sum(c * c for c in L)); L = [c / n_ for c in L]
    def proj(p):
        x, y, z = p; d = x * v[0] + y * v[1]
        return (x * R[0] + y * R[1], z * ce + d * se_), d * ce - z * se_
    polys = []
    for faces, col, alpha, grp in iso_scene():
        if groups and grp not in groups: continue
        dz = {"zap": -explode * 1.0, "va": -explode * 0.5}.get(grp, 0.0)
        for pts, n in faces:
            cam = (-v[0] * ce, -v[1] * ce, se_)
            if n[0] * cam[0] + n[1] * cam[1] + n[2] * cam[2] <= 1e-6: continue
            P = [proj((x, y, z + dz)) for x, y, z in pts]
            depth = sum(p[1] for p in P) / len(P)
            sh = 0.62 + 0.38 * max(0.0, n[0] * L[0] + n[1] * L[1] + n[2] * L[2])
            polys.append((depth, [p[0] for p in P], col, sh, alpha, grp))
    import matplotlib.colors as mc
    for depth, P, col, sh, alpha, grp in sorted(polys, key=lambda t: -t[0]):
        rgb = [min(1, c * sh) for c in mc.to_rgb(col)]
        ax.add_patch(MPoly(P, closed=True, fc=rgb, ec=("#555" if grp != "losa" else "#9a968c"), lw=(0.25 if grp != "losa" else 0.3), alpha=alpha, zorder=2))
    xs = [x for _, P, *_ in polys for x, y in P]; ys = [y for _, P, *_ in polys for x, y in P]
    return (min(xs), max(xs), min(ys), max(ys)), proj

def E13(pdf):
    fig, fr = page("E-13", "Isométrico estructural", "Sin escala")
    ax = fig.add_axes([0.5 / PW, 1.95 / PH, 10.6 / PW, 8.65 / PH]); ax.axis("off"); ax.set_aspect("equal")
    (x0, x1, y0, y1), proj = iso_draw(ax, az=-38, el=30)
    ax.set_xlim(x0 - 0.5, x1 + 0.5); ax.set_ylim(y0 - 0.5, y1 + 0.5)
    for zt, t in ((-1.50, "desplante −1.50 a −2.05"), (0.0, "NPT ±0.00"), (3.0, "N +3.00"), (6.0, "N +6.00"), (9.0, "azotea +9.00")):
        (px, py), _ = proj((0.32, 1.0, zt)); ax.annotate(t, (px, py), (px - 2.2, py), fontsize=5.6, va="center", ha="right",
                                                           arrowprops=dict(arrowstyle="-", lw=0.4, color="#555"), zorder=20)
    dtitle(fr, 0.6, 1.72, 1, "ISOMÉTRICO ESTRUCTURAL DESDE EL SURESTE", "sin escala", "losas en transparencia; se omiten escalera, pretiles y muros", fs=7.6)
    ax2 = fig.add_axes([11.35 / PW, 6.15 / PH, 5.1 / PW, 4.35 / PH]); ax2.axis("off"); ax2.set_aspect("equal")
    (x0, x1, y0, y1), _ = iso_draw(ax2, az=140, el=28, groups=("zap", "va", "col"), explode=0.0)
    ax2.set_xlim(x0 - 0.3, x1 + 0.3); ax2.set_ylim(y0 - 0.3, y1 + 0.3)
    dtitle(fr, 11.3, 5.92, 2, "CIMENTACIÓN Y COLUMNAS DESDE EL NOROESTE", "sin escala", "zapatas, pedestales, VA-1 y VE-1", fs=7.0)
    # cuadro de elementos
    from shapely.geometry import box as bx
    vz = sum(f["poly"].area * {"Z-1": 0.40, "Z-2": 0.45, "Z-3": 0.40, "Z-4": 0.45, "Z-5": 0.50, "Z-6": 0.50, "ZC": 0.50, "ZE": 0.25}.get(f["type"], 0.45) for f in m.footings())
    nc = len(m.COLUMNS); vc = nc * m.COL_X * m.COL_Y * 9.40; vp = nc * 0.55 * 0.70 * 0.65
    vb = 0.0; lb = 0.0; C = colmap()
    for b in REV["beams"]:
        L_ = b["L"] - m.COL_Y; vb += 0.30 * b["sec"][1] * L_; lb += L_
    area_l = sum((m.FLOOR.area if zt < 9 else Polygon(m.ENV).difference(bx(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20)).area) for zt in LEVELS)
    rows = [["Elemento", "Color", "Cant.", "Sección / espesor", "Volumen aprox."],
            ["Zapatas aisladas, excéntricas y combinadas", "", f"{len(m.footings())}", "h 0.40–0.50", f"{vz:.1f} m³"],
            ["Pedestales", "", f"{nc}", "0.55 × 0.70", f"{vp:.1f} m³"],
            ["Columnas C-1 (+ 2 CE de escalera)", "", f"{nc} + 2", "0.40 × 0.55", f"{vc:.1f} m³"],
            ["Vigas V-1 / V-2 / VK (3 niveles)", "", f"{len(REV['beams'])}", "0.30 × 0.50 / 0.55", f"{vb:.1f} m³ ({lb:.0f} m)"],
            ["Losas de vigueta y bovedilla", "", "3", "h 0.25", f"{area_l:.0f} m²"]]
    yb_ = table(fr, 11.35, 5.2, [2.2, 0.45, 0.45, 1.05, 1.0], rows, fs=5.0, rh=0.18, align=["l", "c", "c", "c", "c"])
    for k, c in enumerate(("#b9b4aa", "#b9b4aa", "#c0504d", "#5b84b1", "#e8e4da")):
        fr.add_patch(Rectangle((11.35 + 2.2 + 0.12, 5.2 - 0.18 * (k + 1) - 0.135), 0.21, 0.11, fc=c, ec="#333", lw=0.3))
    notes(fr, 11.35, yb_ - 0.18, ["NOTAS", "1. Geometría tomada del modelo de los planos (E-02, E-04, E-05, E-06); volúmenes de referencia, sin desperdicio.",
                                  "2. Vigas de amarre VA-1 (gris) en todos los ejes a −0.40; vigas de equilibrio VE-1 (celeste) en zapatas de lindero.",
                                  "3. Rige la memoria de cálculo firmada; ver despiece en E-09 a E-12 y planilla de acero en E-14."], fs=5.1, width=72)
    save(pdf, fig)
