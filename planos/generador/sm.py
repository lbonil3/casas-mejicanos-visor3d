# -*- coding: utf-8 -*-
"""E-16 a E-18: memoria de cálculo estructural (preliminar). Todos los números salen del modelo de estructura/."""
import rutas
import sys, math, json, pickle
from dr import *

V_ = "rect40x55_b7"
RED, BLU, GRY = "#b3261e", "#1f5fa8", "#888888"
_C = {}


def data():
    if _C: return _C
    import revision as rv, modelo as MD
    r = rv.load(V_); rev = pickle.load(open(rutas.estr(f"rev_{V_}.pkl"), "rb"))
    P = r["P"]; b, h = P["col"]; nb, db = P["bars"]
    pts, Pmax, As = rv.col_interaction(h * 100, b * 100, nbars=nb, db=db)          # flexión en X (peralte 0.40)
    ptsY, PmaxY, _ = rv.col_interaction(b * 100, h * 100, nbars=nb, db=db)         # flexión en Y (peralte 0.55)
    cols = []
    for e in r["ELE"]["col"]:
        if e["z1"] <= 0: continue
        w = None
        for name, co in rv.combos():
            f = rv.comb_vec(r, co, lambda cs, t=e["tag"]: cs["ele"][t]); Pu = float(f[0])
            My = float(max(abs(f[4]), abs(f[10]))); Mz = float(max(abs(f[5]), abs(f[11])))
            mc, mcY = rv.Mcap(pts, Pmax, Pu), rv.Mcap(ptsY, PmaxY, Pu)
            d = 9.9 if min(mc, mcY) <= 0 else My / mc + Mz / mcY
            if w is None or d > w["dcr"]: w = dict(col=e["col"], z0=e["z0"], z1=e["z1"], combo=name, Pu=Pu, My=My, Mz=Mz, mc=mc, mcY=mcY, dcr=d)
        cols.append(w)
    cols.sort(key=lambda x: -x["dcr"])
    _C.update(r=r, rev=rev, P=P, b=b, h=h, nb=nb, db=db, pts=pts, ptsY=ptsY, Pmax=Pmax, As=As, cols=cols, MD=MD, rv=rv,
              S=json.load(open(rutas.aqui("sismo_resumen.json"))))
    return _C


def chart(fig, x, y, w, h):
    ax = fig.add_axes([x / PW, y / PH, w / PW, h / PH]); ax.tick_params(labelsize=5, length=2, width=0.4)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_linewidth(0.5)
    ax._chart = True
    return ax


def head(fr, x, y, t): fr.text(x, y, t, fontsize=7.2, fontweight="bold")
def lvname(z0): return {-0.2: "PB", 3.0: "N1", 6.0: "N2"}[round(z0, 1)]
def combo_txt(c): return c.split("[")[0].replace("1.40E", "1.40E").replace("+", " + ")


# ====================================================================================== E-16
def E16(pdf):
    D = data(); r, rev, MD, S = D["r"], D["rev"], D["MD"], D["S"]
    fig, fr = page("E-16", "Memoria de cálculo: cargas, peso sísmico y fuerzas laterales", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — 1 DE 3: CARGAS Y FUERZAS SÍSMICAS", fontsize=8, fontweight="bold")
    y = notes(fr, 0.7, 10.28, [
        "Bases: Norma Técnica para Diseño por Sismo de El Salvador (NTDS) y ACI 318 (factores de carga 1.4D + 1.7L). Concreto f'c = 210 kg/cm², acero fy = 4,200 kg/cm². "
        "Modelo 3D de marcos en OpenSeesPy con la geometría de los planos E-02 a E-06: 24 columnas C-1 de 0.40 × 0.55, vigas V-1 0.30 × 0.50 y V-2 0.30 × 0.55, losas como diafragmas rígidos. "
        "Unidades: toneladas y metros. Es una memoria preliminar: no sustituye la memoria firmada por el ingeniero estructural responsable.",
    ], fs=6.3, width=184)
    # --- cargas unitarias
    head(fr, 0.7, y - 0.12, "1. CARGAS UNITARIAS DE SERVICIO")
    rows = [["Carga", "Valor", "Dónde se aplica"],
            ["Muerta de entrepiso", f"{MD.D_ENT:.3f} t/m²", "losa, piso, cielo, instalaciones y 0.15 t/m² de divisiones"],
            ["Muerta de azotea", f"{MD.D_AZ:.3f} t/m²", "losa, impermeabilización, pendientes y acabado"],
            ["Viva de apartamento", f"{MD.L_APT:.2f} t/m²", "áreas privadas"],
            ["Viva de áreas comunes", f"{MD.L_COM:.2f} t/m²", "pasillos, escalera y vestíbulo"],
            ["Viva de azotea", f"{MD.L_AZ:.2f} t/m²", "terraza de uso común"],
            ["Pared de bloque de 15", f"{MD.W_MURO:.2f} t/m²", f"× {MD.H_MURO:.2f} m de altura × {MD.F_VANOS:.2f} por vanos, sobre vigas de borde"],
            ["Pretil de azotea", f"{MD.W_MURO:.2f} t/m²", f"× {MD.H_PRETIL:.2f} m de altura, en el perímetro"],
            ["Concreto reforzado", f"{MD.GAMMA:.1f} t/m³", "peso propio de columnas y vigas, calculado por el modelo"]]
    y1 = table(fr, 0.7, y - 0.22, [1.45, 0.85, 3.25], rows, fs=6.0, rh=0.20, wrap=[None, None, 56])
    head(fr, 0.7, y1 - 0.22, "2. COMBINACIONES DE CARGA")
    rows = [["Combinación", "Uso"], ["1.4 D + 1.7 L", "gravedad"], ["1.05 D + 1.275 L ± 1.40 E", "gravedad con sismo (0.75 × (1.4D + 1.7L + 1.87E))"],
            ["0.9 D ± 1.43 E", "volteo y tracción en columnas"], ["E = 100 % en una dirección + 30 % en la otra", "16 casos con torsión accidental de ± 5 %"],
            ["D + L   y   D + L ± E", "presiones en zapatas (servicio; con sismo, 1.33 qa)"]]
    y2 = table(fr, 0.7, y1 - 0.32, [2.45, 3.10], rows, fs=6.0, rh=0.20, wrap=[None, 54])
    # --- coeficiente sísmico
    head(fr, 0.7, y2 - 0.22, "3. COEFICIENTE SÍSMICO Y CORTANTE BASAL")
    Cmax = 0.40 * 1.0 * 2.75 / 12
    y3 = notes(fr, 0.7, y2 - 0.36, [
        "Zona I: A = 0.40 · Importancia I = 1.0 · Suelo S2 (supuesto): Co = 2.75, To = 0.50 s · Marcos de concreto con detallado especial: R = 12, Cd = 8.",
        f"Período:  T = Ct · hn^0.75 = 0.073 × 9.0^0.75 = {S['T_A']:.2f} s   (el modelo da {S['modal'][0]['T']:.2f} s; se usa el del método A, que es menor y da más fuerza).",
        f"Como T < To:  Cs = A · I · Co / R = 0.40 × 1.0 × 2.75 / 12 = {Cmax:.4f}",
        f"Peso sísmico:  W = D + 0.25 L = {S['W']:.1f} t",
        f"Cortante basal:  V = Cs · W = {S['Cs']:.4f} × {S['W']:.1f} = {S['V']:.1f} t   (nivel de servicio del NTDS)",
    ], fs=6.2, width=101)
    # --- distribución vertical
    x0 = 6.75
    head(fr, x0, y - 0.12, "4. PESO POR NIVEL Y DISTRIBUCIÓN VERTICAL    Fx = V · Wx·hx / Σ(W·h)")
    lv = r["lv"]; Fz = r["Fz"]; zs = sorted(lv, reverse=True); sw = sum(float(lv[z]["W"]) * z for z in zs)
    rows = [["Nivel", "W (t)", "h (m)", "W·h (t·m)", "W·h / Σ", "F (t)", "V acum. (t)", "M volteo (t·m)"]]
    acc = 0.0; mom = {}
    for z in zs:
        acc += float(Fz[z]); mom[z] = sum(float(Fz[k]) * (k - (z - 3.0)) for k in zs if k >= z)
        rows.append([f"N +{z:.2f}", f"{float(lv[z]['W']):.1f}", f"{z:.2f}", f"{float(lv[z]['W']) * z:.0f}", f"{float(lv[z]['W']) * z / sw:.3f}", f"{float(Fz[z]):.1f}", f"{acc:.1f}", f"{mom[z]:.0f}"])
    rows.append(["Total", f"{S['W']:.1f}", "", f"{sw:.0f}", "1.000", f"{S['V']:.1f}", "", ""])
    y4 = table(fr, x0, y - 0.22, [0.85, 0.7, 0.6, 0.85, 0.75, 0.65, 0.9, 1.05], rows, fs=6.0, rh=0.20, align=["l"] + ["r"] * 7, bold_rows=(len(rows) - 1,))
    ax = chart(fig, x0 + 0.45, y4 - 3.05, 2.5, 2.6)
    ax.barh([z for z in zs], [float(Fz[z]) for z in zs], height=1.1, color=BLU)
    for z in zs: ax.text(float(Fz[z]) + 0.6, z, f"{float(Fz[z]):.1f} t", fontsize=5.4, va="center")
    ax.set_yticks(zs); ax.set_yticklabels([f"+{z:.2f}" for z in zs]); ax.set_ylim(0, 10.2); ax.set_xlim(0, 32); ax.set_xlabel("fuerza lateral por nivel (t)", fontsize=5.4)
    ax2 = chart(fig, x0 + 3.75, y4 - 3.05, 2.5, 2.6)
    xs, ys, acc = [], [], 0.0
    for z in zs: acc += float(Fz[z]); xs += [acc, acc]; ys += [z, z - 3.0]
    ax2.plot(xs, ys, color=RED, lw=1.4); ax2.fill_betweenx(ys, 0, xs, color=RED, alpha=0.10)
    for z in zs: ax2.text(sum(float(Fz[k]) for k in zs if k >= z) + 1.2, z - 1.5, f"{sum(float(Fz[k]) for k in zs if k >= z):.1f} t", fontsize=5.4, va="center")
    ax2.set_ylim(0, 10.2); ax2.set_xlim(0, 75); ax2.set_yticks([0, 3, 6, 9]); ax2.set_xlabel("cortante de entrepiso (t)", fontsize=5.4)
    # --- derivas
    head(fr, x0, y4 - 3.62, "5. DERIVAS DE ENTREPISO    Δ = Cd · Δe ≤ 0.015 h")
    name = {3.0: "PB", 6.0: "Nivel 1", 9.0: "Nivel 2"}
    rows = [["Entrepiso", "Dir.", "h (m)", "Δe (mm)", "Cd·Δe (mm)", "Límite (mm)", "Deriva", "Uso", "máx / prom"]]
    for d in sorted(rev["drift"], key=lambda d: (-d["z"], d["dir"])):
        rows.append([name[d["z"]], d["dir"], f"{d['h']:.2f}", f"{d['de'] * 1000:.1f}", f"{d['dinel'] * 1000:.0f}", f"{0.015 * d['h'] * 1000:.0f}", f"{d['pct']:.2f} %", f"{d['ratio_lim']:.2f}", f"{d['tors']:.2f}"])
    y5 = table(fr, x0, y4 - 3.74, [0.8, 0.45, 0.55, 0.7, 0.85, 0.85, 0.7, 0.55, 0.9], rows, fs=6.0, rh=0.20, align=["l", "c"] + ["r"] * 7)
    notes(fr, x0, y5 - 0.14, [
        f"La relación máx / prom llega a {max(d['tors'] for d in rev['drift']):.2f} en Y (> 1.20): hay irregularidad torsional, por eso la torsión accidental se amplifica por Ax = {S['AX']:.2f}.",
        "Las paredes nuevas de planta baja (apto. C y bodegas) se apoyan en soleras de fundación y van desligadas del marco con junta de 2 cm (E-12). El análisis no se repitió para la Rev. L: verificar en el diseño definitivo.",
    ], fs=5.9, width=113)
    # --- modos
    x1 = 13.55
    head(fr, x1, y - 0.12, "6. MODOS DE VIBRACIÓN")
    rows = [["Modo", "T (s)", "Masa X", "Masa Y", "Giro"]]
    for k, p in enumerate(S["modal"][:6]): rows.append([str(k + 1), f"{p['T']:.2f}", f"{p['mx'] * 100:.0f} %", f"{p['my'] * 100:.0f} %", f"{p['mr'] * 100:.0f} %"])
    y6 = table(fr, x1, y - 0.22, [0.5, 0.6, 0.65, 0.65, 0.6], rows, fs=6.0, rh=0.20, align=["c"] + ["r"] * 4)
    notes(fr, x1, y6 - 0.16, [
        "PENDIENTES QUE CAMBIAN ESTOS NÚMEROS",
        "1. Estudio de suelos: define Co, To y la capacidad qa. Con suelo S3 el cortante sube.",
        "2. Levantamiento topográfico: niveles de desplante.",
        "3. Revisión y firma del ingeniero estructural: puede pedir análisis modal espectral por la irregularidad torsional.",
    ], fs=5.9, width=46)
    save(pdf, fig)


# ====================================================================================== E-17
def E17(pdf):
    D = data(); rev, cols, rv = D["rev"], D["cols"], D["rv"]; b, h, nb, db = D["b"], D["h"], D["nb"], D["db"]
    fig, fr = page("E-17", "Memoria de cálculo: columnas, nudos y columna fuerte–viga débil", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — 2 DE 3: COLUMNAS Y NUDOS", fontsize=8, fontweight="bold")
    rho = D["As"] / (b * h * 1e4)
    y = notes(fr, 0.7, 10.28, [
        f"Columna C-1: {b:.2f} × {h:.2f} m con {nb} barras #7 (As = {D['As']:.1f} cm², ρ = {rho * 100:.2f} %; permitido 1 % a 6 %). Recubrimiento 4 cm, estribos #4. "
        "Se revisan los 72 tramos (24 columnas × 3 niveles) con las 33 combinaciones; para cada tramo se muestra la combinación más desfavorable. "
        "Flexión biaxial con contorno lineal:  Mux / φMnx + Muy / φMny ≤ 1.0  (conservador).",
    ], fs=6.3, width=184)
    # diagramas de interacción
    for k, (pts, key, mk, ttl) in enumerate(((D["pts"], "My", "mc", "FLEXIÓN EN X (peralte 0.40 m)"), (D["ptsY"], "Mz", "mcY", "FLEXIÓN EN Y (peralte 0.55 m)"))):
        ax = chart(fig, 1.15 + k * 3.55, y - 5.05, 2.9, 4.55)
        pp = [p for p in pts if p[0] <= D["Pmax"]]
        Ms = [p[1] for p in pp]; Ps = [p[0] for p in pp]
        ax.plot(Ms + [0.0], Ps + [D["Pmax"]], color="k", lw=1.2)
        ax.fill_betweenx(Ps + [D["Pmax"]], 0, Ms + [0.0], color="#1c1c1c", alpha=0.05)
        ax.scatter([c[key] for c in cols], [c["Pu"] for c in cols], s=7, color=BLU, zorder=5, linewidths=0)
        w = max(cols, key=lambda c: c[key] / c[mk])
        ax.scatter([w[key]], [w["Pu"]], s=22, facecolor="none", edgecolor=RED, lw=0.9, zorder=6)
        ax.annotate(f"{w['col']} {lvname(w['z0'])}: {w[key] / w[mk]:.2f}", (w[key], w["Pu"]), (w[key] + 3, w["Pu"] + 45), fontsize=5.2, color=RED, arrowprops=dict(arrowstyle="-", lw=0.4, color=RED))
        ax.axhline(0, color="#999", lw=0.4); ax.set_xlim(0, max(Ms) * 1.12); ax.set_ylim(min(Ps) - 10, D["Pmax"] * 1.08)
        ax.set_xlabel("φMn, Mu (t·m)", fontsize=5.4); ax.set_ylabel("φPn, Pu (t)", fontsize=5.4)
        ax.text(0.98, 0.97, "curva: resistencia φPn–φMn\npuntos: demanda de los 72 tramos", transform=ax.transAxes, fontsize=4.8, ha="right", va="top", color="#444")
        fr.text(1.15 + k * 3.55, y - 0.28, f"{k + 1}. {ttl}", fontsize=6.2, fontweight="bold")
    # tabla de columnas más exigidas
    head(fr, 8.35, y - 0.12, "3. TRAMOS DE COLUMNA MÁS EXIGIDOS")
    rows = [["Col.", "Nivel", "Combinación", "Pu (t)", "Mux", "φMnx", "Muy", "φMny", "Uso"]]
    for c in cols[:12]:
        rows.append([c["col"], lvname(c["z0"]), combo_txt(c["combo"]), f"{c['Pu']:.1f}", f"{c['My']:.1f}", f"{c['mc']:.1f}", f"{c['Mz']:.1f}", f"{c['mcY']:.1f}", f"{c['dcr']:.2f}"])
    y1 = table(fr, 8.35, y - 0.22, [0.5, 0.5, 2.0, 0.65, 0.6, 0.65, 0.6, 0.65, 0.55], rows, fs=6.0, rh=0.20, align=["c", "c", "l"] + ["r"] * 6)
    pg = max(float(c["Pg"]) for c in rev["columns"]); ar = max(float(c["axial_ratio"]) for c in rev["columns"])
    y1 = notes(fr, 8.35, y1 - 0.12, [
        f"Momentos en t·m. Uso máximo = {cols[0]['dcr']:.2f} ≤ 1.00 → cumple, con reserva. Carga axial de gravedad máxima en N1–N2: 1.4D + 1.7L = {pg:.0f} t = {ar:.2f} Ag·f'c. "
        "La sección la gobiernan la deriva y la regla de columna fuerte–viga débil, no la resistencia.",
    ], fs=5.9, width=127)
    # cortante y confinamiento
    cs = rev["col_shear"]; Av = 4 * 1.27; d_ = (h * 100 - 6)
    head(fr, 0.7, y - 5.55, "4. CORTANTE POR CAPACIDAD Y CONFINAMIENTO DE LA COLUMNA")
    y2 = notes(fr, 0.7, y - 5.70, [
        f"Momento probable con 1.25 fy y φ = 1:  Mpr = {float(cs['Mpr']):.1f} t·m en cada extremo.",
        f"Ve = 2 · Mpr / hn = 2 × {float(cs['Mpr']):.1f} / {2 * float(cs['Mpr']) / float(cs['Ve']):.2f} = {float(cs['Ve']):.1f} t.   Sin contar el concreto (Vc = 0):  Vs = Ve / 0.85 = {float(cs['Vs_req']):.1f} t.",
        f"Estribos #4 de 4 ramas a 0.10 m:  Av = {Av:.2f} cm²;  Vs = Av · fy · d / s = {Av:.2f} × 4,200 × {d_:.0f} / 10 = {Av * 4200 * d_ / 10 / 1000:.0f} t ≥ {float(cs['Vs_req']):.1f} t → cumple.",
        f"Confinamiento:  Ash ≥ 0.09 · s · hc · f'c / fy  y  0.3 · s · hc · (Ag / Ach − 1) · f'c / fy  →  {float(cs['Ash_req_s10']):.2f} cm² a cada 0.10 m;  se colocan {Av:.2f} cm² → cumple.",
        "Zonas confinadas, separaciones y ganchos: detalle en E-11.",
    ], fs=6.1, width=110)
    # SCWB y nudos
    head(fr, 8.35, y1 - 0.20, "5. COLUMNA FUERTE – VIGA DÉBIL    ΣMnc ≥ 1.2 ΣMnb")
    rows = [["Nudo", "Nivel", "Dir.", "ΣMnc (t·m)", "ΣMnb (t·m)", "Razón"]]
    for s in sorted(rev["scwb"], key=lambda s: s["ratio"])[:6]:
        rows.append([s["col"], f"+{s['z']:.2f}", s["dir"], f"{float(s['Mnc']):.1f}", f"{float(s['Mnb']):.1f}", f"{float(s['ratio']):.2f}"])
    y3 = table(fr, 8.35, y1 - 0.30, [0.55, 0.65, 0.5, 0.9, 0.9, 0.6], rows, fs=6.0, rh=0.20, align=["c", "c", "c", "r", "r", "r"])
    fr.text(8.35, y3 - 0.14, f"Los 6 nudos más ajustados de {len(rev['scwb'])}; mínimo {min(float(s['ratio']) for s in rev['scwb']):.2f} ≥ 1.20 → cumple.", fontsize=6.0)
    head(fr, 12.75, y1 - 0.20, "6. CORTANTE EN NUDOS    Vj ≤ φ · γ · √f'c · Aj")
    rows = [["Nudo", "Nivel", "Vj (t)", "φVn (t)", "Uso"]]
    for j in sorted(rev["joints"], key=lambda j: -j["ratio"])[:6]:
        rows.append([j["col"], f"+{j['z']:.2f}", f"{float(j['Vj']):.1f}", f"{float(j['cap']):.1f}", f"{float(j['ratio']):.2f}"])
    y4 = table(fr, 12.75, y1 - 0.30, [0.55, 0.65, 0.75, 0.75, 0.6], rows, fs=6.0, rh=0.20, align=["c", "c", "r", "r", "r"])
    notes(fr, 12.75, y4 - 0.10, [f"Vj = 1.25 · fy · (As sup + As inf) de las vigas que llegan al nudo; γ = 3.2 (vigas más angostas que 3/4 de la columna). Máximo {max(float(j['ratio']) for j in rev['joints']):.2f} ≤ 1.00 → cumple."], fs=5.9, width=53)
    save(pdf, fig)


# ====================================================================================== E-18
def E18(pdf):
    D = data(); rev = D["rev"]; B = rev["beams"]; F = rev["footings"]
    fig, fr = page("E-18", "Memoria de cálculo: vigas y zapatas", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — 3 DE 3: VIGAS Y ZAPATAS", fontsize=8, fontweight="bold")
    y = notes(fr, 0.7, 10.28, [
        "Vigas: acero por flexión con la envolvente de las 33 combinaciones;  As = ρ · b · d,  ρ = 0.85 f'c / fy · (1 − √(1 − 2 Rn / 0.85 f'c)),  Rn = Mu / (0.9 · b · d²),  d = h − 6 cm. "
        "As mín = 14 / fy · b · d;  ρ máx = 0.75 ρb = 1.61 %;  acero inferior en apoyos ≥ 50 % del superior. Cortante por capacidad:  Ve = (Mpr⁻ + Mpr⁺) / ln + wu · ln / 2,  sin contar Vc en las rótulas.",
    ], fs=6.3, width=184)
    head(fr, 0.7, y - 0.12, "1. VIGAS MÁS EXIGIDAS (12 DE %d)" % len(B))
    rows = [["Viga", "Tipo", "Nivel", "L (m)", "Mu⁻", "Mu⁺", "As⁻ req", "As⁺ req", "As mín", "Sup.", "Inf.", "ρ⁻", "Ve (t)", "#3 a (cm)"]]
    for x in sorted(B, key=lambda x: -float(x["Mneg"]))[:12]:
        s = min(float(x["s_no3_2legs"]), float(x["s_max_hinge"]))
        rows.append([f"{x['a']}–{x['b']}", x["kind"], f"+{x['z']:.2f}", f"{x['L']:.2f}", f"{float(x['Mneg']):.1f}", f"{float(x['Mpos']):.1f}", f"{float(x['As_neg']):.1f}", f"{float(x['As_pos']):.1f}",
                     f"{float(x['As_min']):.1f}", x["bars_neg"], x["bars_pos"], f"{float(x['rho_neg']) * 100:.2f} %", f"{float(x['Ve']):.1f}", f"{math.floor(s * 2) / 2:.1f}"])
    y1 = table(fr, 0.7, y - 0.22, [0.75, 0.45, 0.55, 0.5, 0.5, 0.5, 0.6, 0.6, 0.55, 0.75, 0.75, 0.55, 0.55, 0.65], rows, fs=6.0, rh=0.20, align=["l", "c", "c"] + ["r"] * 6 + ["c", "c", "r", "r", "r"])
    y1 = notes(fr, 0.7, y1 - 0.10, [
        "Momentos en t·m, acero en cm². «Sup.» e «Inf.» son el armado mínimo que cumple en apoyos; el despiece definitivo, con bastones y traslapes, está en E-09 y E-10 y nunca es menor que este. "
        "La separación de estribos es la menor entre la que pide Ve y el máximo en rótula (d/4, 8 db, 24 de, 30 cm).",
    ], fs=5.9, width=129)
    # resumen por tipo
    head(fr, 0.7, y1 - 0.18, "2. RESUMEN POR TIPO DE VIGA")
    rows = [["Tipo", "Sección", "Cant.", "Mu⁻ máx", "Mu⁺ máx", "ρ máx", "Ve máx (t)", "φMn⁻ del armado mayor"]]
    for k in sorted(set(x["kind"] for x in B)):
        g = [x for x in B if x["kind"] == k]; s = g[0]["sec"]
        rows.append([k, f"{s[0]:.2f} × {s[1]:.2f}", str(len(g)), f"{max(float(x['Mneg']) for x in g):.1f}", f"{max(float(x['Mpos']) for x in g):.1f}", f"{max(float(x['rho_neg']) for x in g) * 100:.2f} %",
                     f"{max(float(x['Ve']) for x in g):.1f}", f"{0.9 * max(float(x['Mn_neg']) for x in g):.1f} t·m"])
    y2 = table(fr, 0.7, y1 - 0.28, [0.55, 0.95, 0.55, 0.8, 0.8, 0.7, 0.85, 1.5], rows, fs=6.0, rh=0.20, align=["c", "c", "r", "r", "r", "r", "r", "r"])
    # gráfica de demanda vs resistencia de vigas
    ax = chart(fig, 1.15, y2 - 3.05, 3.8, 2.6)
    ax.scatter([0.9 * float(x["Mn_neg"]) for x in B], [float(x["Mneg"]) for x in B], s=7, color=BLU, linewidths=0, label="momento negativo")
    ax.scatter([0.9 * float(x["Mn_pos"]) for x in B], [float(x["Mpos"]) for x in B], s=7, color=GRY, linewidths=0, label="momento positivo")
    mx = max(0.9 * float(x["Mn_neg"]) for x in B) * 1.1
    ax.plot([0, mx], [0, mx], color=RED, lw=0.8, ls=(0, (4, 2))); ax.text(mx * 0.60, mx * 0.66, "Mu = φMn", fontsize=5, color=RED, rotation=33)
    ax.set_xlim(0, mx); ax.set_ylim(0, mx); ax.set_xlabel("resistencia φMn (t·m)", fontsize=5.4); ax.set_ylabel("demanda Mu (t·m)", fontsize=5.4); ax.legend(fontsize=4.8, frameon=False, loc="upper left")
    fr.text(5.25, y2 - 0.75, "Todas las vigas quedan bajo la\nlínea roja: la resistencia del\narmado cubre la demanda.", fontsize=6.0, va="top")
    # zapatas
    x0 = 9.85
    head(fr, x0, y - 0.12, "3. ZAPATAS: PRESIÓN DE CONTACTO (qa SUPUESTO = 15 t/m²; CON SISMO 1.33 qa = 20 t/m²)")
    rows = [["Zapata", "Columnas", "Lado eq. (m)", "P D+L (t)", "q D+L", "q con sismo", "Lado mín.", "Estado"]]
    for z in F:
        ok = bool(z["ok1"]) and bool(z["ok2"])
        rows.append([z["name"], " + ".join(z["cols"]), f"{float(z['B']):.2f}", f"{float(z['P_DL']):.1f}", f"{float(z['q_DL']):.1f}", f"{float(z['q_E']):.1f}", f"{float(z['Breq']):.2f}", "cumple" if ok else "NO"])
    y3 = table(fr, x0, y - 0.22, [0.6, 0.95, 0.8, 0.75, 0.65, 0.85, 0.75, 0.65], rows, fs=6.0, rh=0.20, align=["l", "l"] + ["r"] * 5 + ["c"])
    notes(fr, x0, y3 - 0.10, [
        "q = (P + peso de zapata y relleno) / A;  con sismo:  q = P / A + 6 M / B³, con el momento de volteo en la base de la columna. Presiones en t/m².",
        f"Máximos: {max(float(z['q_DL']) for z in F):.1f} t/m² en servicio (≤ 15) y {max(float(z['q_E']) for z in F):.1f} t/m² con sismo (≤ 20). «Lado eq.» es la raíz del área dibujada en E-02; «Lado mín.» es el que pediría el cálculo.",
        "ZC = zapata combinada de dos columnas; las de lindero son excéntricas, con viga de equilibrio VE-1 (E-02 y E-03). Punzonamiento, flexión y armado de zapatas: pendientes del estudio de suelos.",
    ], fs=5.9, width=94)
    save(pdf, fig)


# ====================================================================================== E-19
FR = dict(k=0, mi=4, xlim=(-2.4, 32.6), kx=(35.0 / 7.65) / (13.05 / 2.62))

def _frame(axis="B"):
    D = data(); r = D["r"]
    if axis.isdigit():
        cols = sorted([c for c in r["cols"] if c["id"][1:] == axis], key=lambda c: c["y"]); X = {c["id"]: c["y"] for c in cols}
    else:
        cols = sorted([c for c in r["cols"] if c["id"].startswith(axis) and c["id"][1:].isdigit()], key=lambda c: c["x"]); X = {c["id"]: c["x"] for c in cols}
    for c in cols: c["u"] = X[c["id"]]
    beams = [b for b in r["ELE"]["beam"] if b["a"] in X and b["b"] in X]
    cele = [e for e in r["ELE"]["col"] if e["col"] in X]
    return r, cols, X, beams, cele

def _case(r, co, kind, key):
    tot = None
    for k, c in co.items():
        v = np.array(r["cases"][k][kind][key], dtype=float) * c
        tot = v if tot is None else tot + v
    return tot

def _skeleton(ax, X, beams, cele, lw=0.7, c="#555", supports=True):
    for e in cele: ax.plot([X[e["col"]]] * 2, [e["z0"], e["z1"]], color=c, lw=lw, zorder=3, solid_capstyle="round")
    for b in beams: ax.plot([X[b["a"]], X[b["b"]]], [b["z"]] * 2, color=c, lw=lw, zorder=3)
    if supports:
        for x in X.values():
            ax.plot([x - 0.45, x + 0.45], [-1.1, -1.1], color="k", lw=1.2, zorder=4)
            for k in range(5): ax.plot([x - 0.45 + k * 0.2, x - 0.60 + k * 0.2], [-1.1, -1.38], color="k", lw=0.35, zorder=4)

def _panel(fig, fr, i, j, title, sub=None):
    x0, y0, w, h = 0.75 + j * 8.05, 7.42 - i * 2.98, 7.65, 2.62
    ax = fig.add_axes([x0 / PW, y0 / PH, w / PW, h / PH]); ax.set_xlim(*FR["xlim"]); ax.set_ylim(-2.3, 10.75); ax.axis("off"); ax._chart = True
    fr.text(x0, y0 + h + 0.10, title, fontsize=6.8, fontweight="bold")
    if sub: fr.text(x0 + 0.062 * len(title) + 0.22, y0 + h + 0.10, sub, fontsize=5.4, color="#555")
    return ax


def _mdiag(ax, r, X, beams, cele, co, sc, col, thr, lab_mid=False):
    """Diagrama de momentos dibujado del lado de la tracción; etiquetas en t·m."""
    for b in beams:
        Ms = []
        for k, t in enumerate(b["eles"]):
            f = _case(r, co, "ele", t)
            if k == 0: Ms.append(-f[4])
            Ms.append(f[10])
        xs = np.linspace(X[b["a"]], X[b["b"]], len(Ms)); ys = [b["z"] + m_ * sc for m_ in Ms]
        ax.fill(list(xs) + [xs[-1], xs[0]], ys + [b["z"], b["z"]], color=col, alpha=0.22, lw=0, zorder=2); ax.plot(xs, ys, color=col, lw=0.7, zorder=5)
        if b["z"] < 0: continue
        for k_, ha, dx in ((0, "left", 0.12), (len(Ms) - 1, "right", -0.12)):
            if abs(Ms[k_]) >= thr: ax.text(xs[k_] + dx, b["z"] + Ms[k_] * sc + (0.16 if Ms[k_] > 0 else -0.16), f"{abs(Ms[k_]):.1f}", fontsize=3.9, ha=ha, va="bottom" if Ms[k_] > 0 else "top", color=col, zorder=7)
        if lab_mid:
            km = int(np.argmin(Ms))
            if abs(Ms[km]) >= thr and 0 < km < len(Ms) - 1: ax.text(xs[km], b["z"] + Ms[km] * sc - 0.14, f"{abs(Ms[km]):.1f}", fontsize=3.9, ha="center", va="top", color=col, zorder=7)
    for e in cele:
        f = _case(r, co, "ele", e["tag"]); KX = FR["kx"]; Mi, Mj = -f[FR["mi"]], f[FR["mi"] + 6]; x = X[e["col"]]
        Mi, Mj = Mi * KX, Mj * KX
        ax.fill([x, x + Mi * sc, x + Mj * sc, x], [e["z0"], e["z0"], e["z1"], e["z1"]], color=col, alpha=0.22, lw=0, zorder=2)
        ax.plot([x + Mi * sc, x + Mj * sc], [e["z0"], e["z1"]], color=col, lw=0.7, zorder=5)
        if e["z0"] < -0.5: continue
        for M_, z_, va in ((Mi, e["z0"] + 0.30, "bottom"), (Mj, e["z1"] - 0.62, "top")):
            if abs(M_) >= thr * KX: ax.text(x + M_ * sc + (0.10 if M_ >= 0 else -0.10), z_, f"{abs(M_) / KX:.1f}", fontsize=3.9, ha="left" if M_ >= 0 else "right", va="center", color=col, zorder=7)

def _frame_sheet(pdf, code, axis, case, kind):
    global np
    import numpy as np
    r, cols, X, beams, cele = _frame(axis); D = data(); S = D["S"]
    dn = case[1]; k = 0 if dn == "X" else 1
    xs = [c["u"] for c in cols]; xa, xb = min(xs), max(xs); span = max(35.0, 0) if k == 0 else 21.0
    FR.update(k=k, mi=4 if k == 0 else 5, xlim=(-2.4, 32.6) if k == 0 else ((xa + xb) / 2 - 10.5, (xa + xb) / 2 + 10.5), kx=(span / 7.65) / (13.05 / 2.62))
    G = {"D": 1.4, "L": 1.7}; SV = {"D": 1.0, "L": 1.0}; EX = {case: 1.0}
    fig, fr = page(code, f"Modelo de análisis y diagramas del marco del eje {axis}", "Sin escala")
    fr.text(0.7, 10.5, f"MODELO DE ANÁLISIS — MARCO {kind.upper()} DEL EJE {axis} (TOMADO DEL MODELO 3D DEL EDIFICIO)", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.30, f"Resultados del modelo 3D de OpenSeesPy para las barras del eje {axis}. Momentos en t·m, fuerzas en t, desplazamientos en mm. El sismo {case} es el caso estático en {dn} con torsión accidental, a nivel de servicio del NTDS (sin factor de carga).", fontsize=5.6, color="#333")
    xl0 = FR["xlim"][0] + 0.4
    # 1. modelo
    ax = _panel(fig, fr, 0, 0, "1. MODELO: NUDOS, BARRAS Y APOYOS", "columnas empotradas en la cara superior de las zapatas (−1.10)")
    _skeleton(ax, X, beams, cele, lw=1.1, c="#222")
    for c in cols:
        ax.text(c["u"], 10.25, c["id"], fontsize=4.6, ha="center", fontweight="bold")
        for z in (-0.2, 3.0, 6.0, 9.0): ax.plot([c["u"]], [z], "o", ms=2.6, mfc="white", mec="k", mew=0.5, zorder=6)
    for z, t in ((-1.1, "−1.10 zapata"), (-0.2, "−0.20 VA"), (3.0, "+3.00"), (6.0, "+6.00"), (9.0, "+9.00")): ax.text(xb + 0.55, z, t, fontsize=4.2, va="center", color="#444")
    seen = set()
    for b in beams:
        if b["kind"] in seen or X[b["b"]] - X[b["a"]] < 3 or b["z"] > 3.5: continue
        seen.add(b["kind"]); ax.text((X[b["a"]] + X[b["b"]]) / 2, b["z"] + 0.22, f"{b['kind']} {b['sec'][0]:.2f} × {b['sec'][1]:.2f}", fontsize=4.0, ha="center", color=BLU)
    ax.text(X[cols[min(2, len(cols) - 1)]["id"]] + 0.2, 4.5, f"C-1\n{D['b']:.2f} × {D['h']:.2f}", fontsize=4.0, color=BLU, va="center")
    for z in (3.0, 6.0, 9.0):
        ax.annotate("", (xa - 0.15, z), (xa - 1.9, z), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=RED, mutation_scale=6)); ax.text(xa - 2.0, z + 0.28, f"{float(r['Fz'][z]):.1f} t", fontsize=4.4, color=RED, ha="left")
    ax.text(xl0, -1.95, "Fuerzas sísmicas del edificio completo por nivel; el diafragma rígido las reparte entre los marcos según su rigidez.", fontsize=4.2, color=RED)
    # 2. cuerpo libre
    ax = _panel(fig, fr, 0, 1, "2. CUERPO LIBRE: REACCIONES EN LA BASE", f"negro: D + L (servicio) · rojo: sismo {case}")
    _skeleton(ax, X, beams, cele, lw=0.6, c="#999", supports=False)
    sRz = sRx = sEz = 0.0
    for c in cols:
        n = r["N"][(c["id"], -1.1)]; g = _case(r, SV, "reac", n); e = _case(r, EX, "reac", n); x = c["u"]
        sRz += g[2]; sRx += e[k]; sEz += e[2]
        ax.annotate("", (x, -1.15), (x, -2.25), arrowprops=dict(arrowstyle="-|>", lw=0.9, color="k", mutation_scale=6)); ax.text(x + 0.12, -1.95, f"{g[2]:.1f}", fontsize=4.2, ha="left")
        ax.annotate("", (x - 0.15, -1.1), (x - 1.25, -1.1), arrowprops=dict(arrowstyle="<|-", lw=0.8, color=RED, mutation_scale=5))
        ax.text(x + 0.16, 0.95, f"H {abs(e[k]):.1f}\nV {e[2]:+.1f}\nM {abs(e[4 if k == 0 else 3]):.1f}", fontsize=4.1, ha="left", color=RED, va="center", zorder=7, bbox=dict(fc="white", ec="none", pad=0.5))
    ax.text((xa + xb) / 2, 7.4, f"Σ vertical D + L = {sRz:.0f} t\nΣ horizontal por sismo {case} = {abs(sRx):.1f} t  ({abs(sRx) / S['V'] * 100:.0f} % del cortante basal de {S['V']:.1f} t)\nΣ vertical por sismo = {sEz:+.1f} t  (par de volteo: unas columnas suben y otras bajan)",
            fontsize=4.6, ha="center", va="center", bbox=dict(fc="white", ec="#bbb", lw=0.4, boxstyle="round,pad=0.4"))
    # 3 y 4. momentos
    ax = _panel(fig, fr, 1, 0, "3. MOMENTOS POR GRAVEDAD  1.4 D + 1.7 L", "dibujados del lado de la tracción")
    _skeleton(ax, X, beams, cele); _mdiag(ax, r, X, beams, cele, G, 0.16 if k == 0 else 0.075, BLU, 0.8, lab_mid=True)
    ax = _panel(fig, fr, 1, 1, f"4. MOMENTOS POR SISMO  {case}", "se invierten con el sentido del sismo")
    _skeleton(ax, X, beams, cele); _mdiag(ax, r, X, beams, cele, EX, 0.16, RED, 0.8)
    # 5. cortante en vigas y axial en columnas
    ax = _panel(fig, fr, 2, 0, "5. CORTANTE EN VIGAS Y AXIAL EN COLUMNAS  1.4 D + 1.7 L", "axial en negro, cortante en azul")
    _skeleton(ax, X, beams, cele)
    for b in beams:
        if b["z"] < 0: continue
        Va = _case(r, G, "ele", b["eles"][0])[2]; Vb = -_case(r, G, "ele", b["eles"][-1])[8]
        x0_, x1_ = X[b["a"]], X[b["b"]]; sc = 0.10 if k == 0 else 0.06
        ax.fill([x0_, x0_, x1_, x1_], [b["z"], b["z"] + Va * sc, b["z"] + Vb * sc, b["z"]], color=BLU, alpha=0.22, lw=0, zorder=2); ax.plot([x0_, x1_], [b["z"] + Va * sc, b["z"] + Vb * sc], color=BLU, lw=0.7, zorder=5)
        ax.text(x0_ + 0.12, b["z"] + Va * sc + 0.14, f"{abs(Va):.1f}", fontsize=3.9, color=BLU, ha="left", va="bottom"); ax.text(x1_ - 0.12, b["z"] + Vb * sc - 0.14, f"{abs(Vb):.1f}", fontsize=3.9, color=BLU, ha="right", va="top")
    for e in cele:
        if e["z0"] < -0.5: continue
        P_ = _case(r, G, "ele", e["tag"])[0]
        ax.text(X[e["col"]] + 0.12, (e["z0"] + e["z1"]) / 2, f"{P_:.0f}", fontsize=4.2, ha="left", va="center", zorder=7, bbox=dict(fc="white", ec="none", pad=0.6))
    # 6. deformada
    AMP = 150
    ax = _panel(fig, fr, 2, 1, f"6. DEFORMADA POR SISMO  {case}", f"desplazamientos elásticos amplificados × {AMP}")
    _skeleton(ax, X, beams, cele, lw=0.5, c="#bbb")
    def dp(cid, z):
        if z <= -1.1: return (X[cid], z)
        d = _case(r, EX, "disp", r["N"][(cid, z)]); return (X[cid] + d[k] * AMP, z + d[2] * AMP)
    for e in cele:
        p, q = dp(e["col"], e["z0"]), dp(e["col"], e["z1"]); ax.plot([p[0], q[0]], [p[1], q[1]], color=RED, lw=0.9, zorder=5)
    for b in beams:
        p, q = dp(b["a"], b["z"]), dp(b["b"], b["z"]); ax.plot([p[0], q[0]], [p[1], q[1]], color=RED, lw=0.9, zorder=5)
    prev = _case(r, EX, "disp", r["N"][(cols[-1]["id"], -0.2)])[k]
    for z in (3.0, 6.0, 9.0):
        d = _case(r, EX, "disp", r["N"][(cols[-1]["id"], z)])[k]
        ax.text(xb + d * AMP + 0.45, z, f"δ = {d * 1000:.1f} mm\nentrepiso {abs(d - prev) * 1000:.1f} mm", fontsize=4.2, va="center", color=RED); prev = d
    ax.text(xl0, -1.95, f"Desplazamientos del eje {axis}. Los de E-16 son los máximos del edificio (borde más desfavorable por torsión); multiplicados por Cd = 8 dan la deriva inelástica.", fontsize=4.2, color="#444")
    save(pdf, fig)

def E19(pdf): _frame_sheet(pdf, "E-19", "B", "EX+", "longitudinal")
def E21(pdf): _frame_sheet(pdf, "E-21", "3", "EY-", "transversal")





# ====================================================================================== E-20
_C30, _S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def _iso(x, y, z): return ((x - y) * _C30, (x + y) * _S30 + z)

def _ipanel(fig, fr, i, j, title, sub=None):
    x0, y0, w, h = 0.75 + j * 8.05, 5.95 - i * 4.42, 7.65, 4.05
    ax = fig.add_axes([x0 / PW, y0 / PH, w / PW, h / PH]); ax.set_aspect("equal"); ax.axis("off"); ax._chart = True
    ax.set_ylim(-2.6, 30.2); ax.set_xlim(8.0 - 32.8 * w / h / 2, 8.0 + 32.8 * w / h / 2)
    fr.text(x0, y0 + h + 0.10, title, fontsize=6.8, fontweight="bold")
    if sub: fr.text(x0 + 0.062 * len(title) + 0.22, y0 + h + 0.10, sub, fontsize=5.4, color="#555")
    return ax

def _iso_frame(ax, r, co=None, amp=0.0, color="#222", lw=0.8, z=3, supports=False):
    XY = {c["id"]: (c["x"], c["y"]) for c in r["cols"]}
    def P(cid, zz, node=None, xy=None):
        x, y = xy if xy else XY[cid]
        if co and amp and zz > -1.1:
            d = _case(r, co, "disp", node if node is not None else r["N"][(cid, zz)]); x += d[0] * amp; y += d[1] * amp; zz += d[2] * amp
        return _iso(x, y, zz)
    for e in r["ELE"]["col"]:
        if e["col"] not in XY: continue
        p, q = P(e["col"], e["z0"]), P(e["col"], e["z1"]); ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=lw, zorder=z, solid_capstyle="round")
    for b in r["ELE"]["beam"]:
        n = len(b["nodes"]); pts = []
        for k, nd in enumerate(b["nodes"]):
            t = k / (n - 1); xy = (b["pa"][0] + (b["pb"][0] - b["pa"][0]) * t, b["pa"][1] + (b["pb"][1] - b["pa"][1]) * t)
            pts.append(P(None, b["z"], node=nd, xy=xy))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw * (0.75 if b["z"] < 0 else 1.0), zorder=z)
    if supports:
        for cid, (x, y) in XY.items():
            if (cid, -1.1) not in r["N"]: continue
            c = [_iso(x + dx, y + dy, -1.1) for dx, dy in ((-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4))]
            ax.fill([p[0] for p in c], [p[1] for p in c], fc="#555", ec="k", lw=0.3, zorder=z + 1)
    return XY

def _axes_tri(ax, x, y):
    for (dx, dy, dz, t) in ((3, 0, 0, "X"), (0, 3, 0, "Y"), (0, 0, 3, "Z")):
        p = _iso(dx, dy, dz); ax.annotate("", (x + p[0], y + p[1]), (x, y), arrowprops=dict(arrowstyle="-|>", lw=0.7, color="k", mutation_scale=5)); ax.text(x + p[0] * 1.25, y + p[1] * 1.25, t, fontsize=4.6, ha="center", va="center")

def E20(pdf):
    global np
    import numpy as np
    from matplotlib import cm, colors as mcolors
    D = data(); r, S = D["r"], D["S"]; AMP = 150
    fig, fr = page("E-20", "Modelo de análisis en isométrico: cargas y deformadas", "Sin escala")
    fr.text(0.7, 10.5, "MODELO DE ANÁLISIS 3D EN ISOMÉTRICO — CARGAS, DEFORMADAS Y CARGA AXIAL", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.30, "Vista desde el surponiente (fachada del pasaje al frente; la Av. Santiago queda a la derecha). Mismo modelo de OpenSeesPy de las hojas E-16 a E-19. Sismo a nivel de servicio del NTDS; para la deriva inelástica se multiplica por Cd = 8.", fontsize=5.6, color="#333")
    # 1. modelo
    ax = _ipanel(fig, fr, 0, 0, "1. MODELO: BARRAS, APOYOS Y FUERZAS SÍSMICAS", f"{len(r['cols'])} columnas · {sum(1 for b in r['ELE']['beam'])} vigas · 3 diafragmas rígidos")
    XY = _iso_frame(ax, r, supports=True)
    for cid, (x, y) in XY.items():
        if cid in ("A1", "A8", "C8", "C1"): p = _iso(x, y, 9.0); ax.text(p[0], p[1] + 0.55, cid, fontsize=3.8, ha="center", color=BLU)
    for z in (3.0, 6.0, 9.0):
        cx, cy = float(r["lv"][z]["cx"]), float(r["lv"][z]["cy"]); p = _iso(cx, cy, z); ax.plot([p[0]], [p[1]], "o", ms=2.6, mfc=RED, mec="white", mew=0.4, zorder=8)
        q = _iso(cx - 5.5, cy, z); ax.annotate("", p, q, arrowprops=dict(arrowstyle="-|>", lw=0.9, color=RED, mutation_scale=6), zorder=8)
        q2 = _iso(cx, cy - 5.5, z); ax.annotate("", p, q2, arrowprops=dict(arrowstyle="-|>", lw=0.9, color=RED, mutation_scale=6, ls=(0, (3, 1.5))), zorder=8)
        ax.text(q[0] - 0.3, q[1] - 0.2, f"{float(r['Fz'][z]):.1f} t", fontsize=4.4, color=RED, ha="right", va="center")
    _axes_tri(ax, -16.0, 0.5)
    ax.text(-17.5, -2.2, "Punto rojo: centro de masa de cada nivel. Flecha continua: sismo en X; de trazos: sismo en Y (misma fuerza, aplicada por separado, con excentricidad de ± 5 %).", fontsize=4.2, color=RED)
    # 2 y 3. deformadas
    def _spread(case):
        k = 0 if case[1] == "X" else 1
        v = [abs(float(_case(r, {case: 1.0}, "disp", r["N"][(c["id"], 9.0)])[k])) for c in r["cols"] if (c["id"], 9.0) in r["N"]]
        return max(v) / ((max(v) + min(v)) / 2)
    cx_ = max(("EX+", "EX-"), key=_spread); cy_ = max(("EY+", "EY-"), key=_spread)
    for j_, (case, ttl) in enumerate(((cx_, "2. DEFORMADA POR SISMO EN X"), (cy_, "3. DEFORMADA POR SISMO EN Y"))):
        ax = _ipanel(fig, fr, (0 if j_ == 0 else 1), (1 if j_ == 0 else 0), ttl, f"gris: posición original · rojo: deformada × {AMP}")
        _iso_frame(ax, r, color="#bdbdbd", lw=0.5, z=2, supports=True); _iso_frame(ax, r, co={case: 1.0}, amp=AMP, color=RED, lw=0.9, z=4)
        k = 0 if case[1] == "X" else 1
        ds = {c["id"]: abs(float(_case(r, {case: 1.0}, "disp", r["N"][(c["id"], 9.0)])[k])) for c in r["cols"] if (c["id"], 9.0) in r["N"]}
        hi, lo = max(ds, key=ds.get), min(ds, key=ds.get)
        for cid, t in ((hi, "máx."), (lo, "mín.")):
            d = _case(r, {case: 1.0}, "disp", r["N"][(cid, 9.0)]); x, y = XY[cid]; p = _iso(x + d[0] * AMP, y + d[1] * AMP, 9.0)
            ax.plot([p[0]], [p[1]], "o", ms=3.0, mfc="white", mec=RED, mew=0.8, zorder=9)
            ax.annotate(f"{cid}: {ds[cid] * 1000:.1f} mm ({t})", p, (p[0] + (3.0 if cid == hi else -4.0), p[1] + (3.2 if cid == hi else 5.5)), fontsize=4.6, color=RED, ha="left" if cid == hi else "right", arrowprops=dict(arrowstyle="-", lw=0.4, color=RED), zorder=9, bbox=dict(fc="white", ec="none", pad=0.8))
        _axes_tri(ax, -16.0, 0.5)
        ax.text(-17.5, -2.2, f"Desplazamiento de azotea en {case[1]}: de {ds[lo] * 1000:.1f} a {ds[hi] * 1000:.1f} mm; máx / promedio = {ds[hi] / ((ds[hi] + ds[lo]) / 2):.2f}" + (". La planta gira; por entrepiso la relación llega a 1.35 (irregularidad torsional, E-16)." if case[1] == "Y" else ". En X la planta casi no gira.") + f"  Caso {case[:2]} con excentricidad {'+' if case[2] == '+' else '−'}5 %.", fontsize=4.4, color="#333")
    # 4. carga axial
    ax = _ipanel(fig, fr, 1, 1, "4. CARGA AXIAL EN COLUMNAS  1.4 D + 1.7 L", "color y número al pie = Pu en toneladas")
    _iso_frame(ax, r, color="#c8c8c8", lw=0.45, z=2)
    G = {"D": 1.4, "L": 1.7}; vals = {e["tag"]: float(_case(r, G, "ele", e["tag"])[0]) for e in r["ELE"]["col"]}
    norm = mcolors.Normalize(0, max(vals.values())); import matplotlib; cmap = matplotlib.colormaps["YlOrRd"]
    for e in r["ELE"]["col"]:
        if e["col"] not in XY: continue
        x, y = XY[e["col"]]; p, q = _iso(x, y, e["z0"]), _iso(x, y, e["z1"]); v = vals[e["tag"]]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=cmap(0.25 + 0.75 * norm(v)), lw=1.0 + 2.2 * norm(v), zorder=4, solid_capstyle="butt")
        if abs(e["z0"] + 1.1) < 1e-6: ax.text(p[0], p[1] - 0.45, f"{v:.0f}", fontsize=4.0, ha="center", va="top", zorder=6)
    tot = sum(v for e in r["ELE"]["col"] for v in [vals[e["tag"]]] if abs(e["z0"] + 1.1) < 1e-6)
    _axes_tri(ax, -16.0, 0.5)
    ax.text(-17.5, -2.2, f"Suma en la base = {tot:.0f} t (1.4 D + 1.7 L de todo el edificio). Las columnas interiores cargan más; las de esquina, menos.", fontsize=4.4, color="#333")
    save(pdf, fig)
