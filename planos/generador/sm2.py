# -*- coding: utf-8 -*-
"""E-22 a E-24: memoria de cálculo de zapatas, losa de vigueta, escalera y cisterna (preliminar)."""
import math
import numpy as np
import m, se
from dr import *
from sm import data, chart, head, _case, RED, BLU, GRY

FC, FY = 210.0, 4200.0
AB = {"#3": 0.71, "#4": 1.27, "#5": 1.98, "#6": 2.85}


def as_req(Mu, b, d, fc=FC):
    """Mu t·m, b y d en cm → As cm²."""
    Rn = Mu * 1e5 / (0.9 * b * d * d); disc = 1 - 2 * Rn / (0.85 * fc)
    return 0.85 * fc / FY * (1 - math.sqrt(max(disc, 0.0))) * b * d


def sketch(fig, x, y, w, h, xlim, ylim):
    ax = fig.add_axes([x / PW, y / PH, w / PW, h / PH]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off"); ax._chart = True
    return ax


# ====================================================================================== E-22 zapatas
REF = {"Z-1": ("#5", 0.15), "Z-2": ("#5", 0.15), "Z-4": ("#5", 0.12), "Z-5": ("#5", 0.12), "Z-6": ("#6", 0.15), "Z-3": ("#5", 0.15), "ZC": ("#5", 0.12), "ZE": ("#3", 0.15)}
C1, C2 = 0.55, 0.70                      # pedestal (E-03)

def footing_rows():
    D = data(); r = D["r"]; out = []
    for f in m.footings():
        ids = [c["id"] for c in f["cols"]]
        if not all((i, -1.1) in r["N"] for i in ids): continue
        Pu = sum(float(_case(r, {"D": 1.4, "L": 1.7}, "reac", r["N"][(i, -1.1)])[2]) for i in ids)
        A = f["poly"].area; x0, y0, x1, y1 = f["poly"].bounds; h = f["h"]; d = h - 0.075 - 0.02
        typ = f["name"] if f["name"] in REF else ("ZC" if f["name"].startswith("ZC") else f["name"])
        bar, s = REF.get(typ, ("#5", 0.15)); qu = Pu / A
        row = dict(name=f["name"], cols=ids, A=A, Lx=x1 - x0, Ly=y1 - y0, h=h, d=d, Pu=Pu, qu=qu, bar=bar, s=s, n=len(ids), ecc=f["ecc"])
        if len(ids) == 1:
            B = math.sqrt(A)
            bo = 2 * (C1 + d) + 2 * (C2 + d); Vp = Pu - qu * (C1 + d) * (C2 + d); pVp = 0.85 * 1.06 * math.sqrt(FC) * bo * 100 * d * 100 / 1000
            l = (B - C1) / 2; V1 = qu * B * max(l - d, 0); pV1 = 0.85 * 0.53 * math.sqrt(FC) * B * 100 * d * 100 / 1000
            Mu = qu * B * l * l / 2; As = as_req(Mu, B * 100, d * 100); Asmin = 0.0018 * B * 100 * h * 100
            Ap = AB[bar] * (B / s)
            row.update(B=B, bo=bo, Vp=Vp, pVp=pVp, l=l, V1=V1, pV1=pV1, Mu=Mu, As=As, Asmin=Asmin, Ap=Ap, use=max(Vp / pVp, V1 / pV1, max(As, Asmin) / Ap))
        out.append(row)
    return out

def E22(pdf):
    R = footing_rows(); iso = [x for x in R if x["n"] == 1]; comb = [x for x in R if x["n"] > 1]
    fig, fr = page("E-22", "Memoria de cálculo: diseño de zapatas", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — ZAPATAS: PUNZONAMIENTO, CORTANTE Y FLEXIÓN", fontsize=8, fontweight="bold")
    y = notes(fr, 0.7, 10.28, [
        "Carga última de cada columna: Pu = 1.4 D + 1.7 L (reacción del modelo 3D). Presión última qu = Pu / A. Pedestal de 0.55 × 0.70 (E-03). Peralte efectivo d = h − 0.075 (recubrimiento) − 0.02. "
        "f'c = 210 kg/cm², fy = 4,200 kg/cm². El tamaño en planta lo define la presión de servicio (E-18); aquí se revisa el peralte y el acero.",
    ], fs=6.2, width=185)
    head(fr, 0.7, y - 0.12, "1. ZAPATAS AISLADAS")
    rows = [["Zapata", "Col.", "B (m)", "h (m)", "Pu (t)", "qu (t/m²)", "Vu punz.", "φVc punz.", "Vu viga", "φVc viga", "Mu (t·m)", "As req", "As mín", "Armado E-03", "As col.", "Uso"]]
    for x in sorted(iso, key=lambda x: -x["use"]):
        rows.append([x["name"], x["cols"][0], f"{x['B']:.2f}", f"{x['h']:.2f}", f"{x['Pu']:.1f}", f"{x['qu']:.1f}", f"{x['Vp']:.1f}", f"{x['pVp']:.1f}", f"{x['V1']:.1f}", f"{x['pV1']:.1f}",
                     f"{x['Mu']:.1f}", f"{x['As']:.1f}", f"{x['Asmin']:.1f}", f"{x['bar']} @ {x['s']:.2f}", f"{x['Ap']:.1f}", f"{x['use']:.2f}"])
    y1 = table(fr, 0.7, y - 0.22, [0.55, 0.5, 0.55, 0.55, 0.6, 0.7, 0.7, 0.75, 0.65, 0.7, 0.7, 0.6, 0.6, 0.95, 0.6, 0.5], rows, fs=5.8, rh=0.19, align=["l", "c"] + ["r"] * 11 + ["c", "r", "r"])
    w = max(iso, key=lambda x: x["use"]); mx = max(x["use"] for x in iso)
    y1 = notes(fr, 0.7, y1 - 0.12, [
        f"Fuerzas en t, acero en cm² (total en el ancho B). «Uso» es la mayor de las tres relaciones demanda / resistencia. Máximo {mx:.2f} en {w['name']} ({w['cols'][0]})" + (" → todas cumplen." if mx <= 1.0 else " → NO cumple: aumentar peralte o acero."),
    ], fs=6.0, width=160)
    # ejemplo desarrollado
    head(fr, 0.7, y1 - 0.18, f"2. EJEMPLO DESARROLLADO: {w['name']} (COLUMNA {w['cols'][0]})")
    y2 = notes(fr, 0.7, y1 - 0.32, [
        f"Datos:  B = {w['B']:.2f} m,  h = {w['h']:.2f} m,  d = {w['d']:.3f} m,  Pu = {w['Pu']:.1f} t   →   qu = {w['Pu']:.1f} / {w['B']:.2f}² = {w['qu']:.1f} t/m²",
        f"Punzonamiento (a d/2 del pedestal):  bo = 2 (0.55 + d) + 2 (0.70 + d) = {w['bo']:.2f} m;   Vu = Pu − qu (0.55 + d)(0.70 + d) = {w['Vp']:.1f} t",
        f"     φVc = 0.85 × 1.06 √f'c · bo · d = 0.85 × 1.06 × √210 × {w['bo'] * 100:.0f} × {w['d'] * 100:.1f} / 1000 = {w['pVp']:.1f} t   →   uso {w['Vp'] / w['pVp']:.2f}",
        f"Cortante como viga (a d de la cara):  voladizo l = (B − 0.55) / 2 = {w['l']:.3f} m;   Vu = qu · B · (l − d) = {w['V1']:.1f} t;   φVc = 0.85 × 0.53 √f'c · B · d = {w['pV1']:.1f} t   →   uso {w['V1'] / w['pV1']:.2f}",
        f"Flexión (en la cara del pedestal):  Mu = qu · B · l² / 2 = {w['Mu']:.1f} t·m   →   As = {w['As']:.1f} cm²;   As mín = 0.0018 · B · h = {w['Asmin']:.1f} cm²",
        f"Armado de E-03: {w['bar']} @ {w['s']:.2f} en ambos sentidos = {w['Ap']:.1f} cm²  ≥  {max(w['As'], w['Asmin']):.1f} cm²   →   uso {max(w['As'], w['Asmin']) / w['Ap']:.2f}",
    ], fs=6.1, width=170)
    # croquis de secciones críticas
    ax = sketch(fig, 11.6, y1 - 3.05, 4.6, 2.75, (-1.55, 2.6), (-1.35, 1.35))
    B = w["B"]; d = w["d"]
    rect(ax, -B / 2, -B / 2, B / 2, B / 2, fc="#f3f1ec", ec="k", lw=0.8, z=2); rect(ax, -C1 / 2, -C2 / 2, C1 / 2, C2 / 2, fc="#bbb", ec="k", lw=0.6, z=4)
    rect(ax, -(C1 + d) / 2, -(C2 + d) / 2, (C1 + d) / 2, (C2 + d) / 2, fc="none", ec=RED, lw=0.9, ls=(0, (4, 2)), z=5)
    line(ax, [(C1 / 2 + d, -B / 2), (C1 / 2 + d, B / 2)], c=BLU, lw=0.9, ls=(0, (4, 2)), z=5); line(ax, [(C1 / 2, -B / 2), (C1 / 2, B / 2)], c="#2e7d32", lw=0.9, ls=(0, (1, 1.5)), z=5)
    for yy, c_, t_ in ((1.0, RED, "perímetro de punzonamiento (a d/2)"), (0.6, BLU, "sección de cortante (a d)"), (0.2, "#2e7d32", "sección de momento (cara del pedestal)")):
        line(ax, [(B / 2 + 0.15, yy), (B / 2 + 0.45, yy)], c=c_, lw=0.9, ls=(0, (4, 2)), z=5); txt(ax, B / 2 + 0.52, yy, t_, fs=4.6, ha="left")
    txt(ax, 0, 0, "pedestal\n0.55 × 0.70", fs=3.8); txt(ax, 0, -B / 2 - 0.15, f"B = {B:.2f}", fs=4.6)
    # combinadas
    head(fr, 0.7, y2 - 0.18, "3. ZAPATAS COMBINADAS Y DE LINDERO")
    rows = [["Zapata", "Columnas", "Dimensiones (m)", "h (m)", "Pu total (t)", "qu (t/m²)", "Mu⁺ entre columnas (t·m)", "As sup. req (cm²)", "Armado E-03"]]
    for x in comb:
        L = max(x["Lx"], x["Ly"]); Bt = min(x["Lx"], x["Ly"]); D_ = data(); r = D_["r"]
        cs = {c["id"]: c for c in r["cols"]}; a, b_ = cs[x["cols"][0]], cs[x["cols"][1]]; sep = math.hypot(a["x"] - b_["x"], a["y"] - b_["y"])
        wl = x["qu"] * Bt; Mu = wl * sep * sep / 8 - wl * ((L - sep) / 2) ** 2 / 2; As = as_req(max(Mu, 0.01), Bt * 100, x["d"] * 100)
        rows.append([x["name"], " + ".join(x["cols"]), f"{L:.2f} × {Bt:.2f}", f"{x['h']:.2f}", f"{x['Pu']:.1f}", f"{x['qu']:.1f}", f"{Mu:.1f}", f"{max(As, 0.0018 * Bt * 100 * x['h'] * 100):.1f}", "#5 @ 0.12 inf. y #4 @ 0.20 sup."])
    y3 = table(fr, 0.7, y2 - 0.28, [0.6, 0.9, 1.25, 0.55, 0.95, 0.8, 1.75, 1.3, 1.9], rows, fs=5.8, rh=0.19, align=["l", "l", "c"] + ["r"] * 5 + ["l"])
    notes(fr, 0.7, y3 - 0.12, [
        "Las combinadas se revisan como viga invertida sobre el suelo: el momento entre columnas tensa la cara superior (por eso llevan parrilla superior). Cálculo aproximado con presión uniforme.",
        "Zapatas de lindero Z-3: la excentricidad la toma la viga de equilibrio VE-1 (E-03); su diseño y el de las combinadas con presión no uniforme quedan para el diseño definitivo, con el estudio de suelos.",
    ], fs=6.0, width=175)
    save(pdf, fig)


# ====================================================================================== E-23 losa
def E23(pdf):
    import modelo as MD
    fig, fr = page("E-23", "Memoria de cálculo: losa de vigueta y bovedilla", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — LOSA DE VIGUETA PRETENSADA Y BOVEDILLA", fontsize=8, fontweight="bold")
    S_V = 0.70
    y = notes(fr, 0.7, 10.28, [
        f"Losa h = 0.25 m (bovedilla de 0.20 + capa de compresión de 0.05) con malla 6 × 6 – 6/6. Viguetas a cada {S_V:.2f} m entre ejes (separación típica; confirmar con el fabricante). "
        "Cada vigueta se revisa como simplemente apoyada: la hoja da el momento y el cortante que debe resistir, para escoger la vigueta en las tablas del fabricante. No se diseña aquí el presfuerzo.",
    ], fs=6.2, width=185)
    cases = [("Entrepiso, apartamento", MD.D_ENT, MD.L_APT), ("Entrepiso, pasillo común", MD.D_ENT, MD.L_COM), ("Azotea", MD.D_AZ, MD.L_AZ)]
    head(fr, 0.7, y - 0.12, "1. CARGAS POR VIGUETA")
    rows = [["Zona", "D (t/m²)", "L (t/m²)", "Servicio D + L", "Última 1.4D + 1.7L", "wu por vigueta (t/m)"]]
    for n, D_, L_ in cases: rows.append([n, f"{D_:.3f}", f"{L_:.2f}", f"{D_ + L_:.3f}", f"{1.4 * D_ + 1.7 * L_:.3f}", f"{(1.4 * D_ + 1.7 * L_) * S_V:.3f}"])
    y1 = table(fr, 0.7, y - 0.22, [1.9, 0.8, 0.8, 1.1, 1.3, 1.45], rows, fs=6.0, rh=0.20, align=["l"] + ["r"] * 5)
    # paños (de E-04)
    panels = [("L-1", f"ejes {a}–{b}", x1 - x0, "oriente–poniente") for (a, b), (x0, x1) in zip(((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)),
              ((0.9, 3.95), (3.95, 7.95), (7.95, 11.55), (11.55, 14.45), (14.45, 18.05), (18.05, 21.70), (21.70, 26.30)))]
    panels += [("L-2", "ala A (poniente), norte–sur", 5.90, "norte–sur"), ("L-1", "ala B, norte–sur", 9.2 - 7.0, "norte–sur")]
    wu = (1.4 * MD.D_ENT + 1.7 * MD.L_APT) * S_V; ws = (MD.D_ENT + MD.L_APT) * S_V; wa = (1.4 * MD.D_AZ + 1.7 * MD.L_AZ) * S_V
    head(fr, 0.7, y1 - 0.22, "2. MOMENTO Y CORTANTE REQUERIDOS POR VIGUETA    Mu = wu · L² / 8     Vu = wu · L / 2")
    rows = [["Losa", "Paño", "Claro L (m)", "Mu entrepiso (t·m)", "Vu entrepiso (t)", "Mu azotea (t·m)", "Vu azotea (t)", "L / h", "Flecha admisible L/360 (mm)"]]
    for t_, n_, L, d_ in panels:
        rows.append([t_, n_, f"{L:.2f}", f"{wu * L * L / 8:.2f}", f"{wu * L / 2:.2f}", f"{wa * L * L / 8:.2f}", f"{wa * L / 2:.2f}", f"{L / 0.25:.0f}", f"{L * 1000 / 360:.0f}"])
    y2 = table(fr, 0.7, y1 - 0.32, [0.55, 1.9, 0.85, 1.25, 1.1, 1.15, 1.0, 0.6, 1.75], rows, fs=6.0, rh=0.20, align=["c", "l"] + ["r"] * 7)
    Lmax1 = max(p[2] for p in panels if p[0] == "L-1")
    y2 = notes(fr, 0.7, y2 - 0.12, [
        f"El claro mayor de L-1 es {Lmax1:.2f} m (ejes 7–8) y el de L-2 es 5.90 m. La azotea gobierna: pide más que el entrepiso por la carga viva de 0.35 t/m².",
        "Para el claro de 5.90 m, L / h = 24: está en el límite usual de las tablas de vigueta para h = 0.25. Por eso E-04 deja abierta la opción h = 0.30 en el ala A; la decide el fabricante con su tabla.",
        "Apuntalar las viguetas al centro del claro (a los tercios en L-2) hasta que la capa de compresión alcance el 70 % de f'c.",
    ], fs=6.0, width=150)
    # gráfica Mu vs claro
    ax = chart(fig, 11.7, y1 - 3.05, 4.3, 2.75)
    Ls = np.linspace(2.0, 6.2, 60)
    ax.plot(Ls, wa * Ls ** 2 / 8, color=RED, lw=1.2, label="azotea"); ax.plot(Ls, wu * Ls ** 2 / 8, color=BLU, lw=1.2, label="entrepiso")
    for t_, n_, L, d_ in panels: ax.plot([L], [wa * L * L / 8], "o", ms=3, mfc="white", mec=RED, mew=0.7); ax.plot([L], [wu * L * L / 8], "o", ms=3, mfc="white", mec=BLU, mew=0.7)
    ax.set_xlabel("claro de la vigueta (m)", fontsize=5.6); ax.set_ylabel("Mu por vigueta (t·m)", fontsize=5.6); ax.legend(fontsize=5.2, frameon=False, loc="upper left"); ax.set_xlim(2, 6.2); ax.set_ylim(0, None)
    fr.text(11.7, y1 - 0.20, "Momento último por vigueta según el claro (círculos: paños del proyecto)", fontsize=6.0, fontweight="bold")
    # capa de compresión y diafragma
    head(fr, 0.7, y2 - 0.18, "3. CAPA DE COMPRESIÓN Y DIAFRAGMA")
    Ast = 0.0018 * 100 * 5; Am = math.pi * 0.488 ** 2 / 4 / 0.1524 * 1.0
    S = data()["S"]; Lx = float(data()["r"]["Lx"]); Ly = float(data()["r"]["Ly"]); F9 = float(data()["r"]["Fz"][9.0])
    vu = 1.43 * F9 / 2 / Ly; pvc = 0.85 * 0.53 * math.sqrt(FC) * 100 * 5 / 1000
    notes(fr, 0.7, y2 - 0.32, [
        f"Acero por temperatura en la capa de 5 cm:  As = 0.0018 × 100 × 5 = {Ast:.2f} cm²/m.   Malla 6 × 6 – 6/6 (alambre de 4.88 mm a cada 15.2 cm) = {Am:.2f} cm²/m  ≥  {Ast:.2f}  →  cumple.",
        f"Diafragma (orden de magnitud): la fuerza sísmica mayor es la de azotea, {F9:.1f} t. Repartida en los dos bordes cortos ({Ly:.1f} m):  vu = 1.43 × {F9:.1f} / 2 / {Ly:.1f} = {vu:.2f} t/m.",
        f"     Resistencia de la capa de 5 cm sin contar la malla:  φvc = 0.85 × 0.53 √f'c × 100 × 5 = {pvc:.2f} t/m   →   uso {vu / pvc:.2f}.",
        "La planta tiene forma de U (patio al norte): en las esquinas entrantes del patio se concentra el esfuerzo; se recomienda reforzar ahí la capa de compresión con bastones anclados a las vigas (colectores). Revisión formal pendiente (E-08).",
    ], fs=6.0, width=175)
    save(pdf, fig)


# ====================================================================================== E-24 escalera y cisterna
def E24(pdf):
    fig, fr = page("E-24", "Memoria de cálculo: escalera y cisterna", "Sin escala")
    fr.text(0.7, 10.5, "MEMORIA DE CÁLCULO ESTRUCTURAL (PRELIMINAR) — ESCALERA Y CISTERNA", fontsize=8, fontweight="bold")
    # ---------- escalera
    S = m.ST; R, H = m.R_ESC, 0.28; e = 0.15
    Lt = S["y1"] - S["y0"]; Ld = S["y2"] - S["y1"]; L = (S["y2"] - 0.125) - (S["y0"] - 0.075); th = math.atan(R / H)
    wl = e * 2.4 / math.cos(th); ws = R / 2 * 2.4; wf = 0.10; D_ = wl + ws + wf; L_ = 0.35; wu = 1.4 * D_ + 1.7 * L_
    Mu = wu * L * L / 8; Vu = wu * L / 2; d = e * 100 - 2.5 - 0.65; As = as_req(Mu, 100, d); Ap = AB["#4"] / 0.15; Asm = 0.0018 * 100 * e * 100
    pVc = 0.85 * 0.53 * math.sqrt(FC) * 100 * d / 1000
    head(fr, 0.7, 10.20, "1. ESCALERA: LOSA INCLINADA DE 0.15 m")
    y = notes(fr, 0.7, 10.05, [
        f"Geometría (A-16 y E-07): tramo de {Lt:.2f} m en planta (huella 0.28, contrahuella {R:.3f}) y descanso de {Ld:.2f} m. Apoyos: viga del eje B y viga de descanso VD. Claro de cálculo entre ejes de apoyo: L = {L:.2f} m. Ancho de análisis: 1.00 m.",
        f"Peso de la losa inclinada:  0.15 × 2.4 / cos {math.degrees(th):.1f}° = {wl:.3f} t/m²",
        f"Peso de los escalones:  contrahuella / 2 × 2.4 = {ws:.3f} t/m²        Piso y repello: {wf:.2f} t/m²",
        f"Carga muerta D = {D_:.3f} t/m²        Carga viva de escalera común L = {L_:.2f} t/m²        wu = 1.4 D + 1.7 L = {wu:.3f} t/m²",
        f"Momento (simplemente apoyada, conservador):  Mu = wu · L² / 8 = {wu:.3f} × {L:.2f}² / 8 = {Mu:.2f} t·m/m",
        f"Acero:  d = 15 − 2.5 − 0.65 = {d:.2f} cm   →   As = {As:.2f} cm²/m;   As mín = {Asm:.2f} cm²/m.   Armado de E-07: #4 @ 0.15 = {Ap:.2f} cm²/m   →   uso {max(As, Asm) / Ap:.2f}  →  cumple.",
        f"Cortante:  Vu = wu · L / 2 = {Vu:.2f} t/m;   φVc = 0.85 × 0.53 √f'c × 100 × d = {pVc:.2f} t/m   →   uso {Vu / pVc:.2f}  →  cumple sin estribos.",
        f"Peralte mínimo sin calcular flechas (ACI, tabla 9.5a):  L / 20 = {L / 20 * 100:.1f} cm si es simplemente apoyada;  L / 24 = {L / 24 * 100:.1f} cm con un extremo continuo. "
        + ("La losa de 15 cm cumple solo si se arma como continua en el descanso (el acero superior de E-07 lo permite): verificar la flecha en el diseño definitivo." if L / 20 > e and L / 24 <= e else ("Cumple." if L / 20 <= e else "No cumple: aumentar el peralte a %.0f cm o calcular la flecha." % math.ceil(L / 24 * 100))),
        "Acero transversal de reparto: #3 @ 0.20 = 3.55 cm²/m ≥ 2.70 cm²/m  →  cumple.",
    ], fs=7.0, width=112)
    ax = sketch(fig, 10.6, 7.05, 5.8, 3.0, (-0.6, 4.6), (-0.6, 2.2))
    yv = 0.0; pts = [(0, 0)]
    for k in range(8): pts += [(k * H, (k + 1) * R), ((k + 1) * H, (k + 1) * R)]
    top = 9 * R; pts += [(Lt, top), (Lt + Ld, top), (Lt + Ld, top - e)]
    und = [(Lt + Ld, top - e), (Lt, top - e), (0.0, -e / math.cos(th) + 0.0)]
    ax.fill([p[0] for p in pts + und[1:]], [p[1] for p in pts + und[1:]], fc="#e6e3dc", ec="k", lw=0.7, zorder=3)
    line(ax, [(0.05, -0.08), (Lt, top - e + 0.04), (Lt + Ld - 0.05, top - e + 0.04)], c=RED, lw=1.0, z=5); line(ax, [(0.05, 0.02), (Lt - 0.1, top - 0.05), (Lt + Ld - 0.05, top - 0.04)], c=RED, lw=0.6, ls=(0, (3, 1.5)), z=5)
    rect(ax, -0.30, -0.55, 0.0, -0.05, fc="#bbb", ec="k", lw=0.6, z=4); rect(ax, Lt + Ld - 0.25, top - 0.40, Lt + Ld, top, fc="#bbb", ec="k", lw=0.6, z=2)
    txt(ax, -0.15, -0.70, "viga eje B", fs=4.4); txt(ax, Lt + Ld + 0.05, top - 0.55, "VD 0.25 × 0.40", fs=4.4, ha="left")
    dim(ax, (-0.15, 2.0), (Lt + Ld - 0.125, 2.0), 0.0, f"L = {L:.2f}", fs=4.6)
    leader(ax, (1.2, 1.2 * R / H - 0.13), (1.9, 0.05), "#4 @ 0.15 inferior (principal)", fs=4.4); leader(ax, (0.8, 0.8 * R / H + 0.03), (0.2, 1.5), "#4 @ 0.15 superior", fs=4.4)
    # ---------- cisterna
    Hw = 2.40; Hm = 2.75; t = 0.15; a_, b_ = 1.75, 1.55; fc2 = 280.0; dw = t * 100 - 5.0 - 0.65
    Mw = 1.0 * Hm ** 3 / 15; Vw = 0.4 * 1.0 * Hm ** 2; Ka, gs, q = 0.33, 1.8, 0.5
    Me = Ka * gs * Hm ** 3 / 15 + Ka * q * Hm ** 2 / 8; Ve = 0.4 * Ka * gs * Hm ** 2 + 0.625 * Ka * q * Hm
    Mu = 1.7 * max(Mw, Me); Vu = 1.7 * max(Vw, Ve); As = as_req(Mu, 100, dw, fc=fc2); Ap = AB["#4"] / 0.15; pVc = 0.85 * 0.53 * math.sqrt(fc2) * 100 * dw / 1000
    Asm = 0.0030 * 100 * t * 100 / 2
    Wc = ((a_ + 2 * t) * (b_ + 2 * t) * (0.20 + Hm + 0.15) - a_ * b_ * Hm) * 2.4; Up = (a_ + 2 * t) * (b_ + 2 * t) * (0.20 + Hm + 0.15) * 1.0
    qf = (Wc + a_ * b_ * Hw * 1.0 + (a_ + 2 * t) * (b_ + 2 * t) * 0.20 * 1.8) / ((a_ + 2 * t) * (b_ + 2 * t))
    y0 = y - 0.25
    head(fr, 0.7, y0, "2. CISTERNA DE 6.5 m³: MUROS DE 0.15 m, f'c = 280 kg/cm²")
    notes(fr, 0.7, y0 - 0.15, [
        f"Interior {a_:.2f} × {b_:.2f} m, altura interior {Hm:.2f} m, tirante útil {Hw:.2f} m (volumen útil {a_ * b_ * Hw:.1f} m³). Losa de fondo de 0.20 y tapa de 0.15. Muro analizado como franja vertical de 1.00 m, empotrada en el fondo y apoyada en la tapa.",
        f"Caso A, prueba de estanqueidad (llena hasta arriba, sin relleno):  M = γ · H³ / 15 = 1.0 × {Hm:.2f}³ / 15 = {Mw:.2f} t·m/m;   V = 0.4 · γ · H² = {Vw:.2f} t/m.",
        f"Caso B, vacía con relleno (Ka = {Ka:.2f}, γ = {gs:.1f} t/m³, sobrecarga {q:.1f} t/m²):  M = Ka · γ · H³ / 15 + Ka · q · H² / 8 = {Me:.2f} t·m/m;   V = {Ve:.2f} t/m.",
        f"Gobierna el caso {'A' if Mw >= Me else 'B'}:  Mu = 1.7 × {max(Mw, Me):.2f} = {Mu:.2f} t·m/m;   d = 15 − 5 − 0.65 = {dw:.2f} cm   →   As = {As:.2f} cm²/m por cara.",
        f"Armado de E-07: #4 @ 0.15 en doble lecho = {Ap:.2f} cm²/m por cara   →   uso {As / Ap:.2f}" + ("  →  cumple." if As <= Ap else "  →  NO cumple."),
        f"Acero mínimo para control de grietas (0.30 % repartido en dos caras): {Asm:.2f} cm²/m por cara  ≤  {Ap:.2f}  →  cumple.",
        f"Cortante:  Vu = 1.7 × {max(Vw, Ve):.2f} = {Vu:.2f} t/m;   φVc = 0.85 × 0.53 √280 × 100 × d = {pVc:.2f} t/m   →   uso {Vu / pVc:.2f}" + ("  →  cumple." if Vu <= pVc else "  →  NO cumple."),
        f"Presión bajo la losa de fondo, llena: {qf:.1f} t/m²  (menor que los 15 t/m² supuestos).",
        f"Flotación, vacía y con nivel freático en la superficie (caso extremo): peso propio {Wc:.1f} t contra empuje {Up:.1f} t  →  factor {Wc / Up:.2f}. "
        + ("Menor que 1.10: si el estudio de suelos encuentra agua freática alta, hay que lastrar la losa de fondo con aleros." if Wc / Up < 1.1 else "Mayor que 1.10: no flota."),
        "Las zapatas vecinas B3, B4 y E1 no deben cargar sobre los muros: se desplantan a −3.10 o se suma su empuje al caso B (E-01, nota 7).",
    ], fs=7.0, width=112)
    ax = sketch(fig, 10.9, y0 - 3.6, 5.4, 3.35, (-2.2, 4.4), (-3.5, 0.6))
    rect(ax, -2.2, -3.5, 4.4, 0.0, fc="#f1eadc", ec="none", z=0)
    for x0_, z0_, x1_, z1_ in ((0, -3.10, 2.05, -2.90), (0, -2.90, 0.15, 0.0), (1.90, -2.90, 2.05, 0.0), (0, -0.15, 2.05, 0.0)): rect(ax, x0_, z0_, x1_, z1_, fc="#d8d5ce", ec="k", lw=0.6, z=3)
    rect(ax, 0.15, -2.90, 1.90, -0.15, fc="white", ec="none", z=2); rect(ax, 0.15, -2.90, 1.90, -0.50, fc="#dceaf6", ec="none", z=2.5)
    ax.fill([1.90, 1.90, 1.90 - 0.9], [-0.15, -2.90, -2.90], fc=BLU, alpha=0.30, ec=BLU, lw=0.6, zorder=4); txt(ax, 1.45, -2.2, "agua\nγ·H", fs=4.4, color=BLU)
    ax.fill([0.0, 0.0, -0.75, -0.2], [-0.15, -2.90, -2.90, -0.15], fc=RED, alpha=0.22, ec=RED, lw=0.6, zorder=4); txt(ax, -0.95, -2.3, "tierra +\nsobrecarga", fs=4.4, color=RED, ha="right")
    dim(ax, (2.35, -2.90), (2.35, -0.15), 0.0, f"{Hm:.2f}", fs=4.6, ext=False); dim(ax, (0.15, -3.3), (1.90, -3.3), 0.0, f"{a_:.2f}", fs=4.6)
    txt(ax, 3.3, -1.5, "Caso A: agua adentro,\nsin relleno (prueba)\n\nCaso B: vacía,\ncon relleno afuera", fs=4.6)
    save(pdf, fig)
