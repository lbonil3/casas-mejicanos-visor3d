"""Hojas eléctricas: EL-01 a EL-07."""
import math
from collections import OrderedDict
import m, mep, plans
from dr import *
from sa import plan_axes, lum_symbol, LUM_LEG, fig_lum

W_LUM = {"F": 60, "P": 18, "H": 18, "D": 12, "C": 15, "R": 36, "A": 12, "B": 7, "E": 6, "L": 12, "Q": 30, "V": 8}
CIRC_A = OrderedDict([
    ("1", ("Iluminación sala, comedor, cocina y recibidor", 1, 15, "#12")), ("2", ("Iluminación dormitorios, baños y pasillo", 1, 15, "#12")),
    ("3", ("Tomas sala-comedor y pasillo", 1, 20, "#12")), ("4", ("Tomas dormitorios", 1, 20, "#12")),
    ("5", ("Tomas GFCI cocina (pequeños artefactos)", 1, 20, "#12")), ("6", ("Refrigerador", 1, 20, "#12")), ("7", ("Lavadora", 1, 20, "#12")),
    ("8", ("Cocina eléctrica 240 V", 2, 40, "#8")), ("9", ("Previsión A/A dormitorio 2 (240 V)", 2, 20, "#12")),
    ("10", ("Calentador instantáneo 18 kW — elemento 1 (240 V)", 2, 40, "#8")), ("11", ("Tomas GFCI baños", 1, 20, "#12")), ("12", ("Previsión A/A dormitorio principal (240 V)", 2, 20, "#12")),
    ("13", ("Tomas GFCI cocina (2.º circuito de pequeños artefactos)", 1, 20, "#12")),
    ("14", ("Calentador instantáneo 18 kW — elemento 2 (240 V)", 2, 40, "#8")),
    ("15", ("Secadora de ropa 240 V (torre en C.S.)", 2, 30, "#10")),
])
FIXED = {"6": 700, "7": 1500, "8": 8000, "9": 1300, "10": 9000, "12": 1300, "14": 9000, "15": 4000}
# Rev. L: tablero TA-C del apartamento C (planta baja): un baño, calentador instantáneo de 12 kW
CIRC_C = OrderedDict([
    ("1", ("Iluminación sala-comedor-cocina y exteriores", 1, 15, "#12")), ("2", ("Iluminación dormitorio, hall y baño", 1, 15, "#12")),
    ("3", ("Tomas sala-comedor", 1, 20, "#12")), ("4", ("Tomas dormitorio y hall", 1, 20, "#12")),
    ("5", ("Tomas GFCI cocina (pequeños artefactos)", 1, 20, "#12")), ("6", ("Refrigerador", 1, 20, "#12")), ("7", ("Lavadora (torre en el baño)", 1, 20, "#12")),
    ("8", ("Cocina eléctrica 240 V", 2, 40, "#8")), ("9", ("Previsión A/A sala (240 V)", 2, 20, "#12")),
    ("10", ("Calentador instantáneo 12 kW (240 V)", 2, 60, "#6")), ("11", ("Tomas GFCI baño", 1, 20, "#12")), ("12", ("Previsión A/A dormitorio (240 V)", 2, 20, "#12")),
    ("13", ("Toma GFCI de la barra (2.º circuito de pequeños artefactos)", 1, 20, "#12")),
    ("15", ("Secadora de ropa 240 V (torre en el baño)", 2, 30, "#10")),
])
FIXED_C = {"6": 700, "7": 1500, "8": 8000, "9": 1300, "10": 12000, "12": 1300, "15": 4000}

def areas():
    S = __import__("sa").site_numbers()
    return {"A": S["A"], "B": S["B"], "C": S["C"]}

def apt_panel(apt):
    """Cuadro de cargas de un tablero de apartamento (VA por circuito) desde mep.py."""
    rows = []
    circ, fixed, lv = (CIRC_C, FIXED_C, "PB") if apt == "C" else (CIRC_A, FIXED, "T")
    for k, (desc, poles, brk, wire) in circ.items():
        c = f"{apt}-{k}"
        va = sum(W_LUM[t] for (x, y, t, cc) in mep.LUM[lv] if cc == c)
        n_out = sum(1 for (x, y, t, cc, h) in mep.TO[lv] if cc == c and t in ("D", "G"))
        if k in ("3", "4", "5", "11", "13"): va = n_out * 180 if k in ("3", "4") else max(1500, n_out * 180)
        if k in fixed: va = fixed[k]
        if k in ("1", "2"): va = max(va, 1)
        rows.append([c, desc, poles, brk, wire, va])
    return rows

def apt_demand(area, heater=18000):
    gen = 33 * area; sa = 1500 * 3; app = 8000 + heater + 4000; ac = 2600
    tot = gen + sa + app
    dem = min(tot, 10000) + 0.40 * max(0, tot - 10000) + ac
    return dict(gen=gen, sa=sa, app=app, ac=ac, tot=tot, dem=dem, I=dem / 240, conn=tot + ac)

def tsc_rows():
    rows = []
    for c, desc in (("SC-1", "Iluminación PB (estacionamiento, vestíbulo, bodegas, basura y bombas)"), ("SC-2", "Iluminación pasillos N1/N2 y escalera"), ("SC-3", "Iluminación exterior con fotocelda")):
        va = sum(W_LUM[t] for (x, y, t, cc) in mep.LUM["PB"] if cc == c) + (2 * sum(W_LUM[t] for (x, y, t, cc) in mep.LUM["T"] if cc == c) if c == "SC-2" else 0)
        rows.append([c, desc, 1, 15, "#12", va])
    n4 = sum(1 for (x, y, t, cc, h) in mep.TO["PB"] if cc == "SC-4") + 2 * sum(1 for (x, y, t, cc, h) in mep.TO["T"] if cc == "SC-4")
    rows += [["SC-4", "Tomas de servicios comunes", 1, 20, "#12", n4 * 180], ["SC-5", "Bomba B-1 2 HP 240 V", 2, 25, "#10", 2880], ["SC-6", "Bomba B-2 2 HP 240 V", 2, 25, "#10", 2880], ["SC-9", "Iluminación y tomas de azotea (pérgolas)", 1, 20, "#12", 720],
             ["SC-7", "Intercomunicador, cerradura eléctrica, CCTV", 1, 15, "#12", 400], ["SC-8", "Reserva (motores de cortinas)", 1, 20, "#12", 0]]
    return rows

def EL01(pdf):
    fig, fr = page("EL-01", "Instalaciones eléctricas: notas, simbología y diagrama unifilar", "Sin escala")
    y = notes(fr, 0.7, 10.5, [
        "NOTAS GENERALES ELÉCTRICAS",
        "1. Normas: Reglamento de instalaciones eléctricas aplicable en El Salvador, normas de la distribuidora (AES-CAESS) y NEC (NFPA 70) como referencia.",
        "2. Sistema 120/240 V, 1 fase, 3 hilos + tierra. Centro de medición en la pared norte, junto a la esquina nororiente, con 6 medidores (5 apartamentos + servicios comunes); acceso desde la Av. Santiago por la franja norte. Ubicación sujeta a aprobación de la distribuidora.",
        "3. Conductores de cobre THHN/THWN-2 90 °C (capacidad a 75 °C); calibre mínimo #12 AWG; tierra de equipo en todos los circuitos. Tubería PVC ced. 40 empotrada y EMT expuesta en estacionamiento.",
        "4. Tableros de apartamento TA de 125 A, 24 espacios, con interruptor principal 2P-100 A (calentador instantáneo de 18 kW; de 12 kW en el apto. C); tablero de servicios comunes TSC de 100 A en el vestíbulo, junto al ducto DE.",
        "5. Tomas GFCI en cocina, baños, exteriores y estacionamiento; AFCI recomendado en dormitorios. Alturas: tomas 0.30, interruptores 1.20, tomas de cocina 1.10 sobre piso.",
        "6. Puesta a tierra: 3 varillas copperweld 5/8\" × 8' en línea a cada 2.50 m, conductor #2 desnudo, resistencia ≤ 10 Ω; unión equipotencial con tuberías metálicas y estructura de escalera.",
        "7. Demanda y caída de tensión en EL-06. La capacidad del transformador la define la distribuidora.",
    ], fs=5.6, width=118)
    # simbología
    yy = y - 0.1; fr.text(0.7, yy, "SIMBOLOGÍA", fontsize=6.6, fontweight="bold"); yy -= 0.22
    for t, d in LUM_LEG:
        a = fig_lum(fr, 0.7, yy); lum_symbol(a, 0, 0, t); fr.text(1.05, yy, d, fontsize=5.4, va="center"); yy -= 0.18
    for sym, d in (("S", "Interruptor sencillo / doble / 3 vías (S, S2, S3) h 1.20"), ("⊖", "Toma doble 120 V 15 A h 0.30"), ("G", "Toma doble GFCI 120 V 20 A"),
                   ("E", "Toma especial 240 V (cocina, calentador, bombas)"), ("AA", "Previsión aire acondicionado 240 V h 2.20"), ("TV", "Salida de TV/datos"), ("▮", "Tablero"), ("↗", "Retorno a tablero (circuito)")):
        fr.text(0.85, yy, sym, fontsize=5.8, ha="center", va="center", fontweight="bold"); fr.text(1.05, yy, d, fontsize=5.4, va="center"); yy -= 0.18
    # unifilar
    ax = fig.add_axes([0.40, 0.14, 0.58, 0.80]); ax.set_xlim(0, 20); ax.set_ylim(0, 14); ax.axis("off")
    txt(ax, 10, 13.6, "DIAGRAMA UNIFILAR", fs=8, bold=True)
    AR = areas(); D = {k: apt_demand(AR[k], 12000 if k == "C" else 18000) for k in "ABC"}
    Is = service()["I"]; brk = _brk(Is)
    rect(ax, 0.6, 11.2, 3.0, 12.6, fc="white", ec="k", lw=0.8); txt(ax, 1.8, 11.9, "Red AES-CAESS\ntransformador\n(≈ 100 kVA)", fs=5.2)
    line(ax, [(3.0, 11.9), (5.0, 11.9)], lw=1.4); txt(ax, 4.0, 12.25, f"acometida 3 × {_cond(brk)} Cu\n+ neutro, tubo 4\"", fs=4.6)
    rect(ax, 5.0, 4.2, 7.4, 12.6, fc="#f4f4f4", ec="k", lw=0.8); txt(ax, 6.2, 12.25, "CENTRO DE MEDICIÓN\n(fachada oriente)", fs=5.2, bold=True)
    txt(ax, 6.2, 11.55, f"principal 2P-{brk} A", fs=4.8)
    feeders = [("M-A1", "TA-A1 (N1)", "A"), ("M-B1", "TA-B1 (N1)", "B"), ("M-A2", "TA-A2 (N2)", "A"), ("M-B2", "TA-B2 (N2)", "B"), ("M-C", "TA-C (PB)", "C"), ("M-SC", "TSC (PB)", None)]
    for i, (mt, pn, apt) in enumerate(feeders):
        y0 = 10.75 - i * 1.15
        ax.add_patch(Circle((6.2, y0), 0.32, fc="white", ec="k", lw=0.7)); txt(ax, 6.2, y0, mt, fs=4.2)
        line(ax, [(6.52, y0), (9.0, y0)], lw=1.1); txt(ax, 7.9, y0 + 0.28, "2P-100 A" if apt else "2P-50 A", fs=4.4)
        txt(ax, 10.6, y0 + 0.28, "3 × #2 + #8 T, Ø 1½\"" if apt else "3 × #6 + #10 T, Ø 1\"", fs=4.4)
        line(ax, [(9.0, y0), (12.4, y0)], lw=1.1)
        rect(ax, 12.4, y0 - 0.4, 14.6, y0 + 0.4, fc="white", ec="k", lw=0.8); txt(ax, 13.5, y0, pn, fs=5, bold=True)
        txt(ax, 16.9, y0, (f"demanda {D[apt]['dem'] / 1000:.1f} kVA · {D[apt]['I']:.0f} A" if apt else "bombas, iluminación común"), fs=4.6)
    line(ax, [(7.4, 4.6), (8.6, 4.6), (8.6, 3.6)], lw=0.8); txt(ax, 8.6, 3.3, "barra de tierra → 3 varillas 5/8\" × 8'", fs=4.6)
    save(pdf, fig)

def el_plan(pdf, code, title, level, kind):
    fig, fr = page(code, title, "1:75")
    ax = plan_axes(fig)
    plans.plan(ax, level, "base")
    lv = "PB" if level == "PB" else "T"
    if kind == "lum":
        for (x, y, t, c) in mep.LUM[lv]:
            lum_symbol(ax, x, y, t); txt(ax, x + 0.30, y + 0.22, c.split("-")[-1] if not c.startswith("SC") else c, fs=3.4, color="#b3261e", z=10)
        for (x, y, t, c) in mep.SW[lv]:
            txt(ax, x, y, "S" + ("" if t == "1" else ("2" if t == "2" else ("3" if t == "3" else ("3v" if t == "3w" else "P")))), fs=4.0, bold=True, color="#1f5fa8", bg="white", z=11)
    else:
        for (x, y, t, c, h) in mep.TO[lv]:
            col = "#b3261e" if t in ("E", "AA", "L") else ("#1f5fa8" if t in ("T",) else "k")
            ax.add_patch(Circle((x, y), 0.11, fc="white", ec=col, lw=0.6, zorder=10))
            line(ax, [(x - 0.08, y), (x + 0.08, y)], c=col, lw=0.4, z=11)
            lab = {"D": "", "G": "G", "E": "E", "L": "L", "AA": "AA", "T": "TV", "H": "C"}[t]
            dx, dy = (0.30, 0.20) if t != "H" else (-0.34, -0.22)
            if lv == "PB" and abs(y - 6.69) < 0.01 and x > 21.7: dx, dy = (0.04, -0.27) if t != "H" else (0.04, -0.43)          # cocina del apto. C: rótulos del lado de la cocina
            txt(ax, x + dx, y + dy, (lab + " " if lab else "") + (c.split("-")[-1] if c not in ("TV",) and not c.startswith("SC") else (c if c.startswith("SC") else "")), fs=3.3, color=col, z=11)
    for (nm, x, y) in mep.PANELS[lv]:
        if nm == "TSC": continue                                          # Rev. L: el plano base ya lo dibuja y lo rotula (tablero del vestíbulo)
        rect(ax, x - 0.06, y - 0.20, x + 0.06, y + 0.20, fc="k", ec="k", lw=0.4, z=12); txt(ax, x + (0.45 if x < 13 or x > 20 else -0.45), y, nm, fs=4.0, bold=True, z=12, bg="white")
    if lv == "T":
        txt(ax, 13.55, 3.55, "alimentadores\nsuben por DE", fs=3.4, color="#555")
    plans.axes(ax, level); north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, title.upper(), "1:75")
    y = 10.45
    if kind == "lum":
        y = __import__("sa").lum_legend(fr, 13.15, y)
    notes(fr, 13.15, y - 0.08, EL_NOTES[code], fs=5.2, width=74)
    save(pdf, fig)

EL_NOTES = {
    "EL-02": ["NOTAS — ILUMINACIÓN PB", "1. SC-n junto a la luminaria = circuito del TSC. Estacionamiento, vestíbulo y bodegas con sensores de presencia (SP; en cada bodega, integrado al plafón); exterior con fotocelda.",
              "2. Luces de emergencia conectadas al circuito de iluminación (carga permanente).", "3. Canalización EMT expuesta en estacionamiento y bodegas, PVC en vestíbulo.",
              "4. Rev. L, apto. C: los números 1 y 2 son los circuitos C-1 y C-2 de su tablero TA-C (apliques de la puerta P-9 y del patio incluidos)."],
    "EL-03": ["NOTAS — ILUMINACIÓN PLANTA TÍPICA", "1. Número junto a la luminaria = circuito del tablero del apartamento (A-1, A-2 / B-1, B-2); SC-2 = servicios comunes.",
              "2. Interruptores a 1.20 m; S3v = tres vías (pasillo). Extractores de baños sin ventana conectados al interruptor del baño con temporizador.",
              "3. Igual en N1 (tableros TA-A1, TA-B1) y N2 (TA-A2, TA-B2)."],
    "EL-04": ["NOTAS — TOMAS Y FUERZA PB", "1. Tomas GFCI en estacionamiento y cuarto de bombas; bombas B-1/B-2 desde tablero de control del equipo hidroneumático (SC-5/SC-6).",
              "2. Rev. L: centro de medición en la pared norte, junto a la esquina nororiente (acceso desde la avenida por la franja norte), TSC en el vestíbulo junto al ducto DE y TA-C en el hall del apto. C.", "3. Previsión de tubería vacía para motores de cortinas (SC-8).",
              "4. Apto. C: número = circuito de TA-C. G = GFCI; E = 240 V (cocina 8, calentador de 12 kW 10, secadora 15); L = lavadora; AA = previsión de A/A a 2.20; C = campana."],
    "EL-05": ["NOTAS — TOMAS TÍPICA", "1. Número = circuito. G = GFCI; E = 240 V (cocina 8; calentador instantáneo 10 y 14, conexión directa; secadora 15 en C.S.); L = lavadora; AA = A/A a 2.20; C = campana.",
              "2. Tomas de cocina a 1.10 m, máx. 1.20 m entre tomas. TV/datos con tubo Ø 3/4\" al gabinete en DE."],
}

def service():
    """Demanda del edificio (NEC 220.84): 5 unidades al 45 % + servicios comunes."""
    AR = areas(); D = {k: apt_demand(AR[k], 12000 if k == "C" else 18000) for k in "ABC"}
    house = 1.25 * 2880 + sum(r[5] for r in tsc_rows() if r[0] not in ("SC-5", "SC-6"))   # bombas alternadas: solo una opera (NEC 220.60)
    conn = 2 * D["A"]["conn"] + 2 * D["B"]["conn"] + D["C"]["conn"]
    serv = 0.45 * conn + house
    return dict(D=D, house=house, conn=conn, serv=serv, I=serv / 240)

def EL06(pdf):
    fig, fr = page("EL-06", "Cuadros de carga, demanda y caída de tensión", "Sin escala")
    x0 = 0.7
    for i, apt in enumerate(("A", "B")):
        rows = [["Circ.", "Descripción", "Polos", "Prot. A", "Cond.", "VA"]]
        tot = 0
        for r in apt_panel(apt):
            rows.append([r[0], r[1], str(r[2]), str(r[3]), r[4], f"{r[5]:,.0f}"]); tot += r[5]
        rows.append(["", "Total conectado", "", "", "", f"{tot:,.0f}"])
        yb = table(fr, x0 + i * 5.45, 10.5, [0.5, 2.75, 0.4, 0.5, 0.45, 0.6], rows, fs=5.0, rh=0.155, align=["l", "l", "c", "c", "c", "r"], bold_rows=(len(rows) - 1,))
        fr.text(x0 + i * 5.45, 10.585, f"TABLERO TA-{apt}1 / TA-{apt}2 (apartamento {apt}) — 125 A, 120/240 V, principal 2P-100 A", fontsize=5.8, fontweight="bold")
    rows = [["Circ.", "Descripción", "Polos", "Prot. A", "Cond.", "VA"]]
    tot = 0
    for r in tsc_rows(): rows.append([r[0], r[1], str(r[2]), str(r[3]), r[4], f"{r[5]:,.0f}"]); tot += r[5]
    rows.append(["", "Total conectado", "", "", "", f"{tot:,.0f}"])
    fr.text(11.6, 10.585, "TABLERO TSC — 100 A, principal 2P-50 A", fontsize=5.8, fontweight="bold")
    ytsc = table(fr, 11.6, 10.5, [0.45, 2.6, 0.4, 0.5, 0.45, 0.55], rows, fs=5.0, rh=0.155, align=["l", "l", "c", "c", "c", "r"], bold_rows=(len(rows) - 1,))
    rows = [["Circ.", "Descripción", "Polos", "Prot. A", "Cond.", "VA"]]          # Rev. L: tablero del apto. C
    tot = 0
    for r in apt_panel("C"): rows.append([r[0], r[1], str(r[2]), str(r[3]), r[4], f"{r[5]:,.0f}"]); tot += r[5]
    rows.append(["", "Total conectado", "", "", "", f"{tot:,.0f}"])
    fr.text(11.6, ytsc - 0.22, "TABLERO TA-C (apartamento C, PB) — 125 A, principal 2P-100 A", fontsize=5.8, fontweight="bold")
    table(fr, 11.6, ytsc - 0.34, [0.45, 2.6, 0.4, 0.5, 0.45, 0.55], rows, fs=5.0, rh=0.150, align=["l", "l", "c", "c", "c", "r"], bold_rows=(len(rows) - 1,))
    SV = service(); DA, DB, DC = SV["D"]["A"], SV["D"]["B"], SV["D"]["C"]
    house, conn, serv = SV["house"], SV["conn"], SV["serv"]
    L = 21.0; Rcu4 = 0.64e-3                 # Rev. K: alimentador #2 Cu
    vd = 2 * DA["I"] * Rcu4 * L
    rows = [["Cálculo de demanda (NEC 220.82 por apartamento / 220.84 edificio)", "Apto. A", "Apto. B", "Apto. C"],
            ["Alumbrado general 33 VA/m² (área útil)", f"{DA['gen']:,.0f}", f"{DB['gen']:,.0f}", f"{DC['gen']:,.0f}"],
            ["Circuitos de pequeños artefactos y lavandería (3 × 1,500)", f"{DA['sa']:,.0f}", f"{DB['sa']:,.0f}", f"{DC['sa']:,.0f}"],
            ["Cocina 8,000 + calentador (18,000; 12,000 en C) + secadora 4,000", f"{DA['app']:,.0f}", f"{DB['app']:,.0f}", f"{DC['app']:,.0f}"],
            ["Subtotal (primeros 10 kVA al 100 %, resto al 40 %)", f"{DA['dem'] - DA['ac']:,.0f}", f"{DB['dem'] - DB['ac']:,.0f}", f"{DC['dem'] - DC['ac']:,.0f}"],
            ["Aire acondicionado (previsión 2 × 1,300 al 100 %)", f"{DA['ac']:,.0f}", f"{DB['ac']:,.0f}", f"{DC['ac']:,.0f}"],
            ["Demanda por apartamento (VA) / corriente a 240 V", f"{DA['dem']:,.0f} / {DA['I']:.0f} A", f"{DB['dem']:,.0f} / {DB['I']:.0f} A", f"{DC['dem']:,.0f} / {DC['I']:.0f} A"],
            ["Alimentador: 3 × #2 THHN + #8 T (115 A a 75 °C), interruptor 2P-100 A", "cumple" if DA["I"] <= 100 else "revisar", "cumple" if DB["I"] <= 100 else "revisar", "cumple" if DC["I"] <= 100 else "revisar"],
            [f"Caída de tensión alimentador más largo (≈ {L:.0f} m, #2 Cu)", f"{vd:.2f} V = {vd / 240 * 100:.1f} %", "≤ 3 %", ""]]
    yb = table(fr, 0.7, 5.6, [3.9, 1.15, 1.15, 1.15], rows, fs=5.2, rh=0.165)
    rows = [["Acometida del edificio (NEC 220.84, 5 unidades → 45 %)", "Valor"],
            ["Carga conectada de 5 apartamentos", f"{conn:,.0f} VA"], ["Demanda de apartamentos (45 %)", f"{0.45 * conn:,.0f} VA"],
            ["Servicios comunes (una bomba al 125 %; la otra es de reserva)", f"{house:,.0f} VA"], ["Demanda total del edificio", f"{serv:,.0f} VA ≈ {serv / 1000:.0f} kVA"],
            ["Corriente a 240 V", f"{serv / 240:.0f} A → principal 2P-{_brk(serv / 240)} A, acometida 3 × {_cond(_brk(serv / 240))} Cu"]]
    table(fr, 8.4, 5.3, [3.6, 2.4], rows, fs=5.3, rh=0.165)
    notes(fr, 8.4, 4.1, ["Los valores son de anteproyecto; el diseño final lo firma un ingeniero electricista y lo aprueba la distribuidora.",
                         "Previsiones de A/A incluidas en la demanda; si no se instalan, la demanda baja ≈ 2.6 kVA por apartamento.",
                         "Rev. L: se suma el apto. C (tablero TA-C, calentador de 12 kW); la acometida pasa de 350 A a 400 A."], fs=5.3, width=90)
    save(pdf, fig)

def _brk(I):
    for b in (200, 225, 250, 300, 350, 400, 450, 500):
        if b >= I: return b
    return 600

def _cond(b):
    return {200: "3/0", 225: "4/0", 250: "250 kcmil", 300: "350 kcmil", 350: "500 kcmil", 400: "600 kcmil"}.get(b, "2 × 350 kcmil")

def EL07(pdf):
    fig, fr = page("EL-07", "Telecomunicaciones, seguridad y puesta a tierra", "1:75")
    ax = plan_axes(fig)
    plans.plan(ax, "PB", "base")
    cams = [(11.75, 1.4, 45), (14.2, 6.45, 225), (3.9, 1.4, 45), (21.6, 1.4, 135), (11.6, 9.9, 300)]
    for (x, y, a) in cams:
        ax.add_patch(Wedge_((x, y), 1.4, a - 25, a + 25)); rect(ax, x - 0.12, y - 0.08, x + 0.12, y + 0.08, fc="#333", ec="k", lw=0.3, z=12)
    txt(ax, 13.0, 0.40, "panel de\nintercomunicador\ny cerradura P-1", fs=3.6, color="#1f5fa8")
    rect(ax, 14.09, 3.30, 14.39, 3.80, fc="#1f5fa8", ec="k", lw=0.4, z=12); txt(ax, 15.0, 3.55, "gabinete\ntelecom", fs=3.6, color="#1f5fa8")
    txt(ax, 23.5, 0.55, "timbre\nP-9", fs=3.4, color="#1f5fa8")
    GR = ((26.40, 3.50), (26.95, 6.00), (27.50, 8.40))          # en línea a lo largo del retiro oriente, a cada 2.50 m (hasta la esquina del centro de medición)
    for (x, y) in GR: ax.add_patch(Circle((x, y), 0.10, fc="#2e7d32", ec="k", lw=0.4, zorder=12))
    line(ax, list(GR), c="#2e7d32", lw=0.8, z=11); txt(ax, 28.25, 5.2, "tierra: 3 varillas\nen línea @ 2.50", fs=3.6, color="#2e7d32")
    plans.axes(ax, "PB"); north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, "TELECOMUNICACIONES Y SEGURIDAD — PB", "1:75")
    notes(fr, 13.15, 10.45, [
        "SISTEMAS ESPECIALES",
        "1. Intercomunicador: panel en P-1 con 4 botones, auricular junto a cada P-2, apertura de cerradura de P-1. El apto. C tiene timbre propio en su puerta P-9.",
        "2. CCTV: 5 cámaras IP, NVR en gabinete de telecom. (DE) con UPS 30 min. Acometida de operadores 2 × Ø 1¼\".",
        "3. Tierra: 3 varillas 5/8\" × 8' en línea a cada 2.50 m, #2 Cu desnudo con soldadura exotérmica, ≤ 10 Ω; unir a CM y escalera.",
        "4. Detectores de humo autónomos en pasillos. Pararrayos no requerido por altura (≈ 10 m).",
    ], fs=5.2, width=74)
    save(pdf, fig)

def Wedge_(c, r, a0, a1):
    from matplotlib.patches import Wedge
    return Wedge(c, r, a0, a1, fc="#1f5fa8", ec="none", alpha=0.18, zorder=11)

def EL02(pdf): el_plan(pdf, "EL-02", "Iluminación planta baja", "PB", "lum")
def EL03(pdf): el_plan(pdf, "EL-03", "Iluminación planta típica (N1 y N2)", "N1", "lum")
def EL04(pdf): el_plan(pdf, "EL-04", "Tomacorrientes y fuerza planta baja", "PB", "to")
def EL05(pdf): el_plan(pdf, "EL-05", "Tomacorrientes y fuerza planta típica (N1 y N2)", "N1", "to")
