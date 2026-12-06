# -*- coding: utf-8 -*-
"""H-10 a H-12: isométrico de drenaje sanitario, alturas de salidas por artefacto y memoria hidráulica detallada."""
import math
import m, mep, sh
from dr import *

AFC, ACC, ANC, VC, RED = "#1f5fa8", "#c0392b", "#6b4f1d", "#7a7a7a", "#b3261e"
_C30, _S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def iso(x, y, z): return ((x - y) * _C30, (x + y) * _S30 + z)
def plen(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p[:-1], p[1:]))


def sketch(fig, x, y, w, h, xlim, ylim, equal=True):
    ax = fig.add_axes([x / PW, y / PH, w / PW, h / PH]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off"); ax._chart = True
    if equal: ax.set_aspect("equal")
    return ax


# ====================================================================================== H-10
def H10(pdf):
    fig, fr = page("H-10", "Isométrico de aguas negras y ventilación", "Sin escala")
    fr.text(0.7, 10.48, "ISOMÉTRICO DEL DRENAJE SANITARIO — RAMALES POR NIVEL, BAJANTES, VENTILACIÓN Y COLECTOR", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.29, "Vista desde el surponiente. Esquemático: trazos tomados de las plantas H-05 y H-06; las longitudes rigen en planta. Niveles de fondo de caja referidos al NPT ±0.00.", fontsize=5.6, color="#333")
    ax = sketch(fig, 0.75, 1.75, 11.9, 8.35, (-13.5, 26.5), (-5.5, 30.5))
    def pl(pts, z, c=ANC, lw=1.1, ls="-", zo=5):
        q = [iso(x, y, z) for x, y in pts]; ax.plot([p[0] for p in q], [p[1] for p in q], color=c, lw=lw, ls=ls, zorder=zo, solid_capstyle="round")
    env = m.ENV + [m.ENV[0]]
    for z in (0.0, 3.0, 6.0, 9.0): pl(env, z, c="#c9c9c9", lw=0.5, zo=1)
    for (x, y) in m.ENV:
        p, q = iso(x, y, 0.0), iso(x, y, 9.0); ax.plot([p[0], q[0]], [p[1], q[1]], color="#dcdcdc", lw=0.4, zorder=1)
    # ramales de N1 y N2 (bajo la losa de cada nivel)
    for z0 in (3.0, 6.0):
        for r in mep.AN_T: pl(r, z0 - 0.30)
        for r in mep.AN_T:
            x, y = r[0]; p, q = iso(x, y, z0 - 0.30), iso(x, y, z0 + 0.05); ax.plot([p[0], q[0]], [p[1], q[1]], color=ANC, lw=0.8, zorder=5); ax.plot([q[0]], [q[1]], "o", ms=2.2, mfc="white", mec=ANC, mew=0.6, zorder=6)
    # bajantes y ventilación
    for nm, (x, y) in mep.BAN.items():
        xb, yb = mep.BAN_PB[nm]; zb = -0.55
        p, q = iso(x, y, 0.30), iso(x, y, 6.0 - 0.30); ax.plot([p[0], q[0]], [p[1], q[1]], color=ANC, lw=2.0, zorder=6)
        if (xb, yb) != (x, y): pl([(x, y), (xb, yb)], 0.30, lw=1.6)
        p, q = iso(xb, yb, 0.30), iso(xb, yb, zb); ax.plot([p[0], q[0]], [p[1], q[1]], color=ANC, lw=2.0, zorder=6)
        p, q = iso(x, y, 6.0 - 0.30), iso(x, y, 10.3); ax.plot([p[0], q[0]], [p[1], q[1]], color=VC, lw=1.0, ls=(0, (3, 1.5)), zorder=6)
        ax.text(q[0], q[1] + 0.35, f"{nm}\nVTR", fontsize=4.2, ha="center", va="bottom", color="#333")
    # colector de planta baja y cajas
    for r in mep.AN_PB: pl(r, -0.55, lw=1.5)
    for nm, (x, y) in mep.CR.items():
        z = mep.CR_INV[nm]; c = [iso(x + dx, y + dy, -0.55) for dx, dy in ((-0.35, -0.35), (0.35, -0.35), (0.35, 0.35), (-0.35, 0.35))]
        ax.fill([p[0] for p in c], [p[1] for p in c], fc="white", ec="k", lw=0.7, zorder=7); p = iso(x, y, -0.55)
        ax.text(p[0] + 0.2, p[1] - 0.75, f"{nm}\nfondo {z:+.2f}", fontsize=4.2, ha="center", va="top", zorder=8)
    for z, t in ((0.0, "PB ±0.00"), (3.0, "N1 +3.00"), (6.0, "N2 +6.00"), (9.0, "azotea +9.00")):
        p = iso(m.OCH_B[0] + 0.6, m.OCH_B[1], z); ax.text(p[0] + 0.3, p[1], t, fontsize=4.6, va="center", color="#666")
    p = iso(24.80, -0.60, -0.55); ax.annotate("a la red de ANDA\n(Pje. Quinta Amalia)", p, (p[0] + 3.2, p[1] - 2.2), fontsize=4.8, ha="left", arrowprops=dict(arrowstyle="-|>", lw=0.7, color=ANC, mutation_scale=6))
    # leyenda y cuadros
    lx, ly = 12.85, 10.0
    fr.text(lx, ly, "SIMBOLOGÍA", fontsize=6.4, fontweight="bold")
    for i, (c, lw, ls, t) in enumerate(((ANC, 2.0, "-", "bajante de aguas negras BAN"), (ANC, 1.1, "-", "ramal bajo losa, pendiente 2 %"), (VC, 1.0, (0, (3, 1.5)), "ventilación VTR Ø 2\" hasta 0.30 sobre la azotea"), (ANC, 1.5, "-", "colector enterrado de planta baja"))):
        fr.plot([lx, lx + 0.5], [ly - 0.22 - i * 0.2] * 2, color=c, lw=lw, ls=ls); fr.text(lx + 0.6, ly - 0.22 - i * 0.2, t, fontsize=5.4, va="center")
    UD = sh.UH_AN; bath = UD["Inodoro"] + UD["Lavamanos"] + UD["Ducha"]
    rows = [["Bajante", "Recibe (por nivel)", "UD total", "Ø", "Capacidad"],
            ["BAN-1", "2 baños del apto. A", str(bath * 2 * 2), "4\"", "240 UD"], ["BAN-2", "cocina del apto. A", str(UD["Fregadero"] * 2), "3\"", "48 UD"],
            ["BAN-3", "cocina del apto. B", str(UD["Fregadero"] * 2), "3\"", "48 UD"], ["BAN-4", "2 baños del apto. B", str(bath * 2 * 2), "4\"", "240 UD"],
            ["BAN-5", "lavadora del apto. A", str(UD["Lavadora"] * 2), "3\"", "48 UD"], ["BAN-6", "lavadora del apto. B", str(UD["Lavadora"] * 2), "3\"", "48 UD"]]
    fr.text(lx, ly - 1.25, "CARGA DE CADA BAJANTE (N1 + N2)", fontsize=6.4, fontweight="bold")
    y1 = table(fr, lx, ly - 1.35, [0.6, 1.45, 0.55, 0.35, 0.7], rows, fs=5.4, rh=0.18, align=["l", "l", "r", "c", "r"])
    ks = list(mep.CR); rows = [["Tramo", "Largo (m)", "Desnivel (m)", "Pendiente"]]
    for a, b in zip(ks[:-1], ks[1:]):
        L = math.hypot(mep.CR[b][0] - mep.CR[a][0], mep.CR[b][1] - mep.CR[a][1]); dz = mep.CR_INV[a] - mep.CR_INV[b]
        rows.append([f"{a} → {b}", f"{L:.2f}", f"{dz:.2f}", f"{dz / L * 100:.1f} %"])
    fr.text(lx, y1 - 0.25, "PENDIENTE DEL COLECTOR ENTRE CAJAS", fontsize=6.4, fontweight="bold")
    y2 = table(fr, lx, y1 - 0.35, [1.2, 0.75, 0.85, 0.85], rows, fs=5.4, rh=0.18, align=["l", "r", "r", "r"])
    smin = min(float(r[3].split()[0]) for r in rows[1:])
    notes(fr, lx, y2 - 0.15, [
        "NOTAS",
        "1. Diámetros de bajantes y colector según H-01 y H-05; los de este cuadro son los supuestos para verificar la capacidad (confirmar contra H-05).",
        f"2. Pendiente mínima del colector entre cajas: {smin:.1f} % (se recomienda ≥ 1.0 % para Ø 4\"" + (": cumple)." if smin >= 1.0 else ": revisar los fondos de caja)."),
        "3. Ramales bajo losa colgados con abrazaderas a cada 1.20 m; registro roscado al pie de cada bajante.",
        "4. El apartamento C descarga directo al colector de planta baja, sin bajante.",
        "5. Prueba de estanqueidad: llenar hasta 3 m de columna de agua durante 15 min, antes de cerrar cielos.",
    ], fs=5.3, width=60)
    save(pdf, fig)


# ====================================================================================== H-11
def _wall(ax, x0, x1, h=2.30, tile=True):
    rect(ax, x0, 0.0, x1, h, fc="#fbfaf7", ec="#999", lw=0.3, z=1)
    if tile: rect(ax, x0, 0.0, x1, 1.80, fc="#eef3f5", ec="none", z=1.2, hatch="++")
    rect(ax, x0, -0.06, x1, 0.0, fc="#8a8a8a", ec="k", lw=0.3, z=2)

def _out(ax, x, z, c, t=None, side="R", r=0.035):
    ax.add_patch(Circle((x, z), r, fc=c, ec="k", lw=0.4, zorder=8))
    if t: txt(ax, x + (0.07 if side == "R" else -0.07), z, t, fs=3.9, ha="left" if side == "R" else "right", z=9, color=c)

def _hd(ax, x, z):
    line(ax, [(x, 0.0), (x, z)], c="#888", lw=0.3, ls=(0, (2, 1.5)), z=4); txt(ax, x + 0.03, z * 0.45, f"{z:.2f}", fs=3.9, ha="left", color="#333", z=9)

def H11(pdf):
    fig, fr = page("H-11", "Alturas de salidas hidráulicas y sanitarias por artefacto", "1:30")
    S = 30
    # lavamanos
    ax = sax(fig, 0.9, 6.3, (-0.75, 0.75), (-0.25, 2.35), S); _wall(ax, -0.75, 0.75)
    rect(ax, -0.30, 0.74, 0.30, 0.86, fc="white", ec="k", lw=0.7, z=5); rect(ax, -0.26, 0.10, 0.26, 0.74, fc="#e6d3b3", ec="k", lw=0.5, z=3, alpha=0.5)
    _out(ax, -0.10, 0.55, ACC, "AC", "L"); _out(ax, 0.10, 0.55, AFC, "AF"); _out(ax, 0.0, 0.50, ANC, None, r=0.05); txt(ax, 0.0, 0.40, "desagüe Ø 1½\" a 0.50", fs=3.9, z=9)
    _hd(ax, 0.42, 0.55); dim(ax, (-0.10, 1.0), (0.10, 1.0), 0.0, "0.20", fs=3.8); txt(ax, 0.0, 2.05, "aplique 1.95 (EL-09)", fs=3.8, color="#666")
    dtitle(fr, 0.7, 6.02, 1, "LAVAMANOS", "1:30", "borde a 0.86", fs=6.8)
    # inodoro
    ax = sax(fig, 4.2, 6.3, (-0.75, 0.75), (-0.25, 2.35), S); _wall(ax, -0.75, 0.75)
    rect(ax, -0.19, 0.38, 0.19, 0.78, fc="white", ec="k", lw=0.7, z=5); rect(ax, -0.17, 0.0, 0.17, 0.40, fc="white", ec="k", lw=0.7, z=4)
    _out(ax, -0.25, 0.20, AFC, "AF Ø ½\"", "L"); ax.add_patch(Circle((0.0, 0.0), 0.055, fc=ANC, ec="k", lw=0.4, zorder=8)); txt(ax, 0.0, -0.15, "descarga Ø 4\": eje a 0.305 de la pared terminada", fs=3.9, z=9)
    _hd(ax, -0.45, 0.20); dim(ax, (-0.25, 0.95), (0.0, 0.95), 0.0, "0.25", fs=3.8); dim(ax, (-0.75, 1.25), (0.0, 1.25), 0.0, "≥ 0.38 a pared lateral", fs=3.8)
    dtitle(fr, 4.1, 6.02, 2, "INODORO DE TANQUE", "1:30", None, fs=6.8)
    # ducha
    ax = sax(fig, 7.5, 6.3, (-0.75, 0.75), (-0.25, 2.35), S); _wall(ax, -0.75, 0.75, tile=False); rect(ax, -0.75, 0.0, 0.75, 2.10, fc="#eef3f5", ec="none", z=1.2, hatch="++")
    ax.add_patch(Circle((0.0, 1.10), 0.07, fc="#ddd", ec="k", lw=0.6, zorder=7)); _out(ax, -0.10, 1.10, ACC, "AC", "L"); _out(ax, 0.10, 1.10, AFC, "AF")
    line(ax, [(0.0, 1.17), (0.0, 2.00), (0.12, 2.00)], c="#555", lw=1.0, z=6); rect(ax, 0.10, 1.93, 0.24, 2.00, fc="#ddd", ec="k", lw=0.5, z=7)
    _hd(ax, 0.45, 1.10); txt(ax, 0.30, 2.08, "regadera 2.00", fs=3.9, ha="left"); rect(ax, -0.08, -0.03, 0.08, 0.0, fc="#555", ec="k", lw=0.4, z=7); txt(ax, 0.0, -0.15, "coladera Ø 2\" con sello; piso con 1.5 % hacia ella", fs=3.9)
    txt(ax, 0.0, 2.20, "azulejo hasta 2.10 en la ducha", fs=3.8, color="#666")
    dtitle(fr, 7.4, 6.02, 3, "DUCHA", "1:30", "mezcladora monomando", fs=6.8)
    # fregadero
    ax = sax(fig, 10.8, 6.3, (-0.95, 0.95), (-0.25, 2.35), S); _wall(ax, -0.95, 0.95, tile=False); rect(ax, -0.95, 0.90, 0.95, 1.48, fc="#eef3f5", ec="none", z=1.2, hatch="++")
    rect(ax, -0.90, 0.10, 0.90, 0.86, fc="#e6d3b3", ec="k", lw=0.5, z=3, alpha=0.5); rect(ax, -0.92, 0.86, 0.92, 0.90, fc="#bfb6a6", ec="k", lw=0.5, z=4); rect(ax, -0.40, 0.90, 0.40, 0.93, fc="#c7cdd3", ec="k", lw=0.4, z=5)
    _out(ax, -0.10, 0.55, ACC, "AC", "L"); _out(ax, 0.10, 0.55, AFC, "AF"); _out(ax, 0.0, 0.45, ANC, None, r=0.05); txt(ax, 0.0, 0.34, "desagüe Ø 2\" a 0.45", fs=3.9, z=9)
    _hd(ax, 0.55, 0.55); txt(ax, 0.0, 1.20, "tomas GFCI 1.10 (EL-09)", fs=3.8, color="#666")
    dtitle(fr, 10.7, 6.02, 4, "FREGADERO", "1:30", "cubierta a 0.90", fs=6.8)
    # lavadora + calentador
    ax = sax(fig, 0.9, 2.0, (-0.9, 0.9), (-0.25, 2.35), S); _wall(ax, -0.9, 0.9, tile=False)
    rect(ax, -0.30, 0.0, 0.30, 0.85, fc="#f2f2f2", ec="k", lw=0.6, z=3); rect(ax, -0.30, 0.87, 0.30, 1.72, fc="#f2f2f2", ec="k", lw=0.6, z=3); txt(ax, 0.0, 0.42, "lavadora", fs=4.0); txt(ax, 0.0, 1.30, "secadora", fs=4.0)
    rect(ax, 0.40, 0.80, 0.66, 1.00, fc="white", ec="k", lw=0.6, z=5); _out(ax, 0.47, 0.93, AFC, None); _out(ax, 0.59, 0.86, ANC, None, r=0.04)
    txt(ax, 0.53, 1.07, "caja de lavadora 0.90", fs=3.9); txt(ax, 0.53, 0.72, "AF Ø ½\" + desagüe Ø 2\"", fs=3.7); _hd(ax, 0.74, 0.90)
    dtitle(fr, 0.8, 1.74, 5, "LAVADORA (TORRE EN C.S.)", "1:30", "toma eléctrica 1.10 y secadora 1.40 (EL-09)", fs=6.8)
    ax = sax(fig, 4.4, 2.0, (-0.9, 0.9), (-0.25, 2.35), S); _wall(ax, -0.9, 0.9, tile=False)
    rect(ax, -0.17, 1.30, 0.17, 1.70, fc="white", ec="k", lw=0.7, z=5); txt(ax, 0.0, 1.50, "calentador\ninstantáneo", fs=3.8, z=9)
    _out(ax, 0.08, 1.24, AFC, "entrada AF", "R"); _out(ax, -0.08, 1.24, ACC, "salida AC", "L"); _hd(ax, 0.55, 1.50)
    line(ax, [(0.08, 1.24), (0.08, 0.95)], c=AFC, lw=1.0, z=6); line(ax, [(-0.08, 1.24), (-0.08, 0.95)], c=ACC, lw=1.0, z=6)
    txt(ax, 0.0, 0.80, "llave de paso y unión universal\nen cada conexión", fs=3.9); txt(ax, 0.0, 1.90, "conexión eléctrica directa 240 V (EL-05)", fs=3.8, color="#666")
    dtitle(fr, 4.3, 1.74, 6, "CALENTADOR INSTANTÁNEO", "1:30", "centro a 1.50", fs=6.8)
    rows = [["Artefacto", "Agua fría", "Agua caliente", "Altura (m)", "Desagüe", "Altura / posición"],
            ["Lavamanos", "Ø ½\"", "Ø ½\"", "0.55", "Ø 1½\"", "0.50 en pared"], ["Inodoro de tanque", "Ø ½\"", "—", "0.20", "Ø 4\"", "piso, eje a 0.305 de pared"],
            ["Ducha", "Ø ½\"", "Ø ½\"", "1.10 (regadera 2.00)", "Ø 2\"", "coladera de piso"], ["Fregadero", "Ø ½\"", "Ø ½\"", "0.55", "Ø 2\"", "0.45 en pared"],
            ["Lavadora", "Ø ½\"", "—", "0.90", "Ø 2\"", "0.90 en caja"], ["Calentador instantáneo", "Ø ½\"", "salida ½\"", "1.50", "—", "—"]]
    fr.text(8.9, 5.35, "CUADRO DE SALIDAS", fontsize=6.6, fontweight="bold")
    yb = table(fr, 8.9, 5.25, [1.55, 0.75, 0.95, 1.4, 0.7, 1.9], rows, fs=5.4, rh=0.19, align=["l", "c", "c", "c", "c", "l"])
    notes(fr, 8.9, yb - 0.15, [
        "1. Alturas al eje de la salida, sobre piso terminado; coinciden con el cuadro de H-09. Agua caliente a la izquierda y fría a la derecha, separadas 0.20 m.",
        "2. Las alturas de desagüe y la distancia del inodoro son las usuales: confirmar con la ficha del artefacto comprado antes de fundir o repellar.",
        "3. Dejar las salidas con tapón, 2 cm fuera del repello terminado, y probar a presión antes de enchapar.",
        "4. Azul: agua fría (PVC). Rojo: agua caliente (CPVC). Café: desagüe (PVC sanitario).",
    ], fs=5.4, width=118)
    save(pdf, fig)


# ====================================================================================== H-12
ID = {"1¼\"": 0.0389, "1\"": 0.0284, "¾\"": 0.0227, "½\"": 0.0182}
def hunter(uh): return 0.12 * uh ** 0.68
def hw(L, q_ls, d, C=150): return 10.67 * L * (q_ls / 1000) ** 1.852 / (C ** 1.852 * d ** 4.87)

def H12(pdf):
    c = sh.calc()
    fig, fr = page("H-12", "Memoria de cálculo hidráulica: presiones, drenaje y aguas lluvias", "Sin escala")
    fr.text(0.7, 10.48, "MEMORIA DE CÁLCULO HIDRÁULICA (PRELIMINAR) — RUTA CRÍTICA, DRENAJE Y AGUAS LLUVIAS", fontsize=8, fontweight="bold")
    y = notes(fr, 0.7, 10.28, [
        "Complementa el resumen de H-01. Caudales por el método de Hunter (aproximación q = 0.12 · UH^0.68, en L/s). Pérdidas por fricción con Hazen-Williams (C = 150, PVC) y 25 % adicional por accesorios. "
        "Ruta crítica: de la bomba a la ducha más lejana del nivel 2 (baño del apartamento B, extremo oriente).",
    ], fs=6.2, width=185)
    # ruta crítica
    L1 = plen(mep.AF["PB"][3]); Lapt = plen(mep.AF["T"][3]); Lb = plen([(24.47, 6.25), (24.47, 7.20), (26.33, 7.20)])
    ua = c["uh_apt"]; bath = sh.UH_AP["Inodoro (tanque)"] + sh.UH_AP["Lavamanos"] + sh.UH_AP["Ducha"]
    segs = [("Bombas → pie del montante (PB)", L1, c["uh"], "1¼\""), ("Montante DH: PB → N2", 6.0 + 2.7, 2 * ua, "1¼\""), ("Submedidor → fondo del apto. B", Lapt, ua, "¾\""),
            ("Ramal al baño común", Lb, bath, "½\""), ("Bajada a la ducha", 1.3, sh.UH_AP["Ducha"], "½\"")]
    head_ = ["Tramo", "L (m)", "UH", "q (L/s)", "Ø", "D int. (mm)", "v (m/s)", "hf (m)"]; rows = [head_]; tot = 0.0; vmax = 0.0
    for n, L, uh, d in segs:
        q = hunter(uh); v = q / 1000 / (math.pi * ID[d] ** 2 / 4); h = hw(L, q, ID[d]); tot += h; vmax = max(vmax, v)
        rows.append([n, f"{L:.1f}", str(uh), f"{q:.2f}", d, f"{ID[d] * 1000:.1f}", f"{v:.2f}", f"{h:.2f}"])
    rows.append(["Total por fricción", "", "", "", "", "", "", f"{tot:.2f}"])
    fr.text(0.7, y - 0.12, "1. RUTA CRÍTICA DE AGUA FRÍA", fontsize=7.0, fontweight="bold")
    y1 = table(fr, 0.7, y - 0.22, [2.6, 0.7, 0.6, 0.8, 0.55, 0.95, 0.8, 0.8], rows, fs=5.8, rh=0.19, align=["l"] + ["r"] * 3 + ["c"] + ["r"] * 3, bold_rows=(len(rows) - 1,))
    p_on, z_sh, acc, med = 40 * 0.703, 6.0 + 2.0, 0.25 * tot, 3.0
    res = p_on - z_sh - tot - acc - med
    y1 = notes(fr, 0.7, y1 - 0.14, [
        f"Presión al arrancar la bomba: 40 psi = {p_on:.1f} m.   Altura de la regadera del nivel 2: {z_sh:.1f} m.   Fricción: {tot:.2f} m.   Accesorios (25 %): {acc:.2f} m.   Submedidor y válvulas: {med:.1f} m (supuesto).",
        f"Presión residual en la regadera más lejana = {p_on:.1f} − {z_sh:.1f} − {tot:.2f} − {acc:.2f} − {med:.1f} = {res:.1f} m ({res * 1.42:.0f} psi).   Mínimo recomendado para ducha: 10 m (14 psi)" + ("  →  cumple." if res >= 10 else "  →  NO cumple: subir el presostato a 50/70 psi o aumentar diámetros."),
        f"Velocidad máxima: {vmax:.2f} m/s" + (" (≤ 2.5 m/s: sin ruido ni golpe de ariete)." if vmax <= 2.5 else " (> 2.5 m/s: aumentar el diámetro de ese tramo para evitar ruido)."),
        f"Con el presostato en 60 psi (apagado) la presión estática en planta baja llega a {60 * 0.703:.0f} m: dentro del límite de 50 m; no se necesita válvula reductora.",
    ], fs=6.0, width=165)
    # bomba y cisterna
    fr.text(0.7, y1 - 0.18, "2. BOMBA, TANQUE Y CISTERNA", fontsize=7.0, fontweight="bold")
    y2 = notes(fr, 0.7, y1 - 0.32, [
        f"Caudal de diseño (todo el edificio, {c['uh']} UH): q = {c['q']:.2f} L/s = {c['q'] * 15.85:.0f} gpm.   Carga dinámica total (H-01): {c['tdh']:.0f} m.   Potencia hidráulica / 50 % = {c['p_kw']:.2f} kW  →  bomba de 2 HP (hay 2, alternadas).",
        f"Consumo diario: {sh.POB} personas × 200 L = {c['vol_d'] / 1000:.1f} m³.   Cisterna útil: {c['cist']:.2f} m³  →  {c['cist'] * 1000 / c['vol_d']:.1f} días de reserva.",
        f"Tanque precargado de 80 gal (303 L): con 40/60 psi entrega cerca del 27 % de su volumen, unos {0.27 * 303:.0f} L por ciclo; a caudal medio ({c['vol_d'] / 86400:.3f} L/s) son pocos arranques por hora.",
        f"Llenado de la cisterna con la acometida de ¾\" a 0.3 L/s: {c['cist'] * 1000 / 0.3 / 3600:.1f} h. Si ANDA da servicio por horas, la reserva de {c['cist'] * 1000 / c['vol_d']:.1f} días es la que cubre los cortes.",
    ], fs=6.0, width=165)
    # drenaje y lluvia
    UD = sh.UH_AN; tb = (UD["Inodoro"] + UD["Lavamanos"] + UD["Ducha"])
    D4 = 0.100; A4 = math.pi * D4 ** 2 / 4
    def qfull(s): return 1 / 0.009 * A4 * (D4 / 4) ** (2 / 3) * math.sqrt(s) * 1000
    ks = list(mep.CR); sl = []
    for a, b in zip(ks[:-1], ks[1:]): sl.append((mep.CR_INV[a] - mep.CR_INV[b]) / math.hypot(mep.CR[b][0] - mep.CR[a][0], mep.CR[b][1] - mep.CR[a][1]))
    smin = min(sl); n_b = len(mep.BALL); a_b = c["roof"] / n_b; q_b = c["qll"] / n_b
    fr.text(0.7, y2 - 0.18, "3. DRENAJE SANITARIO Y AGUAS LLUVIAS", fontsize=7.0, fontweight="bold")
    notes(fr, 0.7, y2 - 0.32, [
        f"Unidades de descarga: {c['dfu_apt']} UD por apartamento A o B, {c['dfu_c']} UD el apartamento C  →  {c['dfu']} UD en total al colector.   Colector Ø 4\": admite 180 UD al 1 % y 216 UD al 2 %  →  uso {c['dfu'] / 180:.2f}.",
        f"Pendiente del colector entre cajas (de los fondos de H-05): mínima {smin * 100:.1f} %, máxima {max(sl) * 100:.1f} %.   Capacidad a tubo lleno de Ø 4\" con la mínima (Manning, n = 0.009): {qfull(smin):.1f} L/s.",
        f"Bajante más cargado (baños, 2 niveles): {tb * 2 * 2} UD en Ø 4\" (admite 240 UD)  →  uso {tb * 4 / 240:.2f}.",
        f"Aguas lluvias: azotea de {c['roof']:.0f} m², intensidad 150 mm/h, C = 0.95  →  Q = {c['qll']:.1f} L/s.   Con {n_b} bajantes: {a_b:.0f} m² y {q_b:.1f} L/s cada uno.   Un bajante Ø 4\" admite unos 290 m² a esa intensidad  →  uso {a_b / 290:.2f}.",
        "Los rebalses (gárgolas) del pretil sur evitan que la azotea se inunde si se tapa un bajante: revisar y limpiar las coladeras antes de cada invierno.",
    ], fs=6.0, width=165)
    # gráfica de presiones
    ax = fig.add_axes([12.2 / PW, (y - 3.4) / PH, 4.0 / PW, 2.9 / PH]); ax._chart = True
    xs = [0.0]; hs = [p_on]; lab = ["bomba"]; acc_ = 0.0
    for (n, L, uh, d), dz in zip(segs, (0.0, 8.7, 0.0, 0.0, -0.7)):
        acc_ += L; hprev = hs[-1]; hs.append(hprev - hw(L, hunter(uh), ID[d]) * 1.25 - (med if "Submedidor" in n else 0.0)); xs.append(acc_)
    zl = [0.0, 0.0, 8.7, 8.7, 8.7, 8.0]
    ax.plot(xs, hs, color=AFC, lw=1.3, marker="o", ms=3, label="línea piezométrica"); ax.plot(xs, zl, color="#555", lw=1.0, ls=(0, (4, 2)), label="altura de la tubería")
    ax.fill_between(xs, zl, hs, color=AFC, alpha=0.10); ax.set_xlabel("distancia desde la bomba (m)", fontsize=5.6); ax.set_ylabel("m de columna de agua", fontsize=5.6); ax.tick_params(labelsize=5); ax.legend(fontsize=5, frameon=False, loc="upper right"); ax.set_ylim(0, 32)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.annotate(f"residual {hs[-1] - zl[-1]:.1f} m", (xs[-1], (hs[-1] + zl[-1]) / 2), (xs[-1] - 14, 14), fontsize=5.2, color=AFC, arrowprops=dict(arrowstyle="-", lw=0.4, color=AFC))
    fr.text(12.2, y - 0.38, "Presión disponible a lo largo de la ruta crítica", fontsize=6.0, fontweight="bold")
    save(pdf, fig)
