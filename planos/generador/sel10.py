# -*- coding: utf-8 -*-
"""EL-10 a EL-14: elevaciones desarrolladas de pared por apartamento, centro de medición y alambrado de tableros."""
import math
import m, mep, sel
from dr import *
from shapely.geometry import Point, LineString

RED, BLU, GRN = "#b3261e", "#1f5fa8", "#2e7d32"
KIND = {"D": ("toma doble", "white"), "G": ("GFCI", "#fde3e0"), "E": ("240 V", "#ffe9b8"), "T": ("TV / datos", "#d8e7f7"), "AA": ("A/A", "#e3f0e0"), "L": ("lavadora", "white"), "H": ("campana", "white")}
SWN = {"1": "S", "2": "S2", "3": "S3", "3w": "S3v", "S": "SP"}
H_CEIL = 2.45


def _walls(poly):
    """Lados del cuarto, en sentido horario empezando por la esquina surponiente: [(p, q, orientación)]."""
    c = list(poly.exterior.coords)[:-1]
    if poly.exterior.is_ccw: c = c[::-1]
    i0 = min(range(len(c)), key=lambda i: (round(c[i][1], 1), c[i][0])); c = c[i0:] + c[:i0]
    cx, cy = poly.centroid.x, poly.centroid.y; out = []
    for p, q in zip(c, c[1:] + c[:1]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < 0.12: continue
        mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
        o = ("oriente" if mx > 0 else "poniente") if abs(q[1] - p[1]) > abs(q[0] - p[0]) else ("norte" if my > 0 else "sur")
        out.append((p, q, o, L))
    return out


def _devices(lv, poly):
    P = poly.buffer(0.22, join_style=2); out = []
    for (x, y, t, c, h) in mep.TO[lv]:
        if P.contains(Point(x, y)) and poly.exterior.distance(Point(x, y)) < 0.30: out.append((x, y, t, c.split("-")[-1], h, "T"))
    for (x, y, t, c) in mep.SW[lv]:
        if P.contains(Point(x, y)) and poly.exterior.distance(Point(x, y)) < 0.30: out.append((x, y, SWN.get(t, t), c.split("-")[-1], 1.20, "S"))
    return out


def strip(fig, fr, x0, y0, lv, room, scale):
    W = _walls(room["poly"]); tot = sum(w[3] for w in W)
    ax = sax(fig, x0, y0, (-0.05, tot + 0.05), (-0.62, H_CEIL + 0.30), scale)
    s0 = 0.0; segs = []
    for p, q, o, L in W:
        rect(ax, s0, 0.0, s0 + L, H_CEIL, fc="#fbfaf7", ec="k", lw=0.5, z=2); rect(ax, s0, 0.0, s0 + L, 0.08, fc="#ddd9d0", ec="none", z=2.2)
        (txt(ax, s0 + L / 2, H_CEIL + 0.14, f"muro {o} · {L:.2f}", fs=3.9, color="#444") if L >= 0.9 else None); segs.append((p, q, s0, L)); s0 += L
    seen = []
    for (x, y, t, c, h, k) in sorted(_devices(lv, room["poly"]), key=lambda d: (d[0], d[1])):
        pt = Point(x, y); p, q, a0, L = min(segs, key=lambda s: LineString([s[0], s[1]]).distance(pt))
        u = LineString([p, q]).project(pt); u = min(max(u, 0.12), L - 0.12); s = a0 + u
        near = [e for e in seen if abs(e[0] - s) < 0.42]; same = any(abs(e[0] - s) < 0.02 for e in seen); lvl_ = len([e for e in near if not abs(e[0] - s) < 0.02]) % 3; seen.append((s, h))
        QA_OFF = True
        if k == "S":
            rect(ax, s - 0.07, h - 0.10, s + 0.07, h + 0.10, fc="white", ec=BLU, lw=0.7, z=6); txt(ax, s, h + 0.21, t, fs=3.6, color=BLU, z=8)
        else:
            fcol = KIND.get(t, ("", "white"))[1]
            rect(ax, s - 0.09, h - 0.10, s + 0.09, h + 0.10, fc=fcol, ec="k", lw=0.6, z=6); txt(ax, s, h, t, fs=3.0, z=8)
            txt(ax, s, h + 0.19, f"c{c}", fs=3.0, color=RED, z=8)
            if abs(h - 0.30) > 0.01: txt(ax, s, h - 0.19, f"{h:.2f}", fs=3.0, color="#333", z=8)
        line(ax, [(a0, -0.16), (s, -0.16)], c="#888", lw=0.25, z=4); line(ax, [(s, -0.22), (s, h - 0.10)], c="#888", lw=0.25, ls=(0, (2, 1.5)), z=4)
        if not same: txt(ax, s, -0.26 - 0.10 * lvl_, f"{u:.2f}", fs=3.0, color="#333", z=8)
    title_under(fr, ax, f"{room['code']} · {room['name']}", None, dy=0.13, fs=5.6)
    return tot * K / scale


def wall_sheet(pdf, code, apt, lv, rooms, scale=80):
    fig, fr = page(code, f"Elevaciones de pared con salidas eléctricas: apartamento {apt}", f"1:{scale}")
    fr.text(0.7, 10.48, f"APARTAMENTO {apt} — PAREDES DESARROLLADAS DE CADA AMBIENTE CON TOMAS E INTERRUPTORES", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.29, "Cada franja es el contorno del ambiente «desenrollado», recorrido en sentido horario desde la esquina surponiente y visto desde adentro. El número bajo cada salida es su distancia a la esquina izquierda de ese muro. "
            "Sin número de altura = 0.30 m; interruptores (azul) a 1.20 m. c# = circuito. D toma doble · G GFCI · E 240 V · T TV/datos · AA aire acondicionado · L lavadora · H campana. Puertas y ventanas: ver plantas.", fontsize=5.2, color="#333")
    rowh = (H_CEIL + 0.92) * K / scale + 0.40; x, y = 0.75, 10.16 - (H_CEIL + 0.92) * K / scale
    bins = []                                           # empaque: primero los más largos
    for r in sorted(rooms, key=lambda r: -r["poly"].length):
        w = r["poly"].length * K / scale + 0.10
        for b_ in bins:
            if b_[0] + 0.40 + w <= 15.75: b_[0] += 0.40 + w; b_[1].append(r); break
        else: bins.append([w, [r]])
    for i, (w_, rs) in enumerate(bins):
        x = 0.75
        for r in rs: strip(fig, fr, x, y - i * rowh, lv, r, scale); x += r["poly"].length * K / scale + 0.50
    save(pdf, fig)


def EL10(pdf): wall_sheet(pdf, "EL-10", "A", "T", [r for r in m.room_polys("T") if r["code"].startswith("A-")])
def EL11(pdf): wall_sheet(pdf, "EL-11", "B", "T", [r for r in m.room_polys("T") if r["code"].startswith("B-")])
def EL12(pdf): wall_sheet(pdf, "EL-12", "C", "PB", [r for r in m.room_polys("PB") if r["code"].startswith("C-")], scale=60)


# ====================================================================================== EL-13
def EL13(pdf):
    import elev
    fig, fr = page("EL-13", "Centro de medición, acometida y puesta a tierra", "Indicada")
    z0, z1 = elev.CM_Z; g = -0.45; x0, x1 = m.CM_E; W = x1 - x0; RET = round(m.xle((x0 + x1) / 2) - m.xe((x0 + x1) / 2), 2)          # Rev. M: retiro oriente frente al gabinete
    # 1. elevación del centro de medición
    ax = sax(fig, 0.8, 6.25, (-0.9, 2.5), (g - 0.25, 2.25), 30)
    rect(ax, -0.9, g, 2.5, 2.25, fc="#fbfaf7", ec="#999", lw=0.3, z=1); rect(ax, -0.9, g - 0.25, 2.5, g, fc="#f1eadc", ec="k", lw=0.4, z=2); line(ax, [(-0.9, 0.0), (2.5, 0.0)], c="#999", lw=0.3, ls=(0, (4, 2)), z=3)
    rect(ax, 0.0, z0, W, z1, fc="#c9cdd1", ec="k", lw=0.9, z=4)
    for i in range(3):
        for j in range(2):
            cx = W * (i + 0.5) / 3; cz = z0 + (z1 - z0) * (j + 0.5) / 2
            rect(ax, cx - 0.17, cz - 0.24, cx + 0.17, cz + 0.24, fc="#e9ebed", ec="k", lw=0.5, z=5); ax.add_patch(Circle((cx, cz + 0.07), 0.085, fc="white", ec="k", lw=0.6, zorder=6))
            rect(ax, cx - 0.06, cz - 0.20, cx + 0.06, cz - 0.10, fc="#333", ec="none", z=6)
            txt(ax, cx, cz + 0.07, ("A1", "B1", "C", "A2", "B2", "SC")[j * 3 + i], fs=3.6, z=8)
    rect(ax, W + 0.10, z0 + 0.25, W + 0.55, z1 - 0.15, fc="#c9cdd1", ec="k", lw=0.8, z=4); txt(ax, W + 0.325, (z0 + z1) / 2 + 0.05, "int.\ngeneral\n400 A", fs=3.6, z=8)
    line(ax, [(W + 0.325, z1 - 0.15), (W + 0.325, 2.25)], c=RED, lw=1.4, z=3); line(ax, [(W / 2, z0), (W / 2, g - 0.25)], c=RED, lw=1.0, ls=(0, (3, 1.5)), z=3)
    dim(ax, (0.0, z1 + 0.18), (W, z1 + 0.18), 0.0, f"{W:.2f}", fs=4.6); dim(ax, (-0.35, g), (-0.35, z0), 0.0, f"{z0 - g:.2f}", fs=4.4, ext=False); dim(ax, (-0.35, z0), (-0.35, z1), 0.0, f"{z1 - z0:.2f}", fs=4.4, ext=False)
    txt(ax, -0.62, (g + z1) / 2, f"visor más alto a {z1 - g - 0.3:.2f}\nsobre el terreno", fs=3.8, rot=90, color="#444")
    leader(ax, (W + 0.325, 1.95), (1.45, 2.0), "acometida: aérea o subterránea,\nsegún la distribuidora", fs=4.4); leader(ax, (W / 2, g - 0.12), (1.3, g - 0.12), "5 alimentadores a TA + 1 a TSC,\ntubos PVC ced. 40 bajo piso", fs=4.4)
    txt(ax, 2.2, 0.06, "NPT ±0.00", fs=3.8, color="#666")
    dtitle(fr, 0.7, 5.72, 1, "CENTRO DE MEDICIÓN — ELEVACIÓN (FACHADA ORIENTE)", "1:30", "6 medidores: 5 apartamentos + servicios comunes", fs=7.0)
    # 2. sección por la franja norte
    ax = sax(fig, 6.6, 6.25, (-1.6, 1.35), (g - 0.25, 2.25), 30)
    rect(ax, -1.6, g - 0.25, 1.35, g, fc="#f1eadc", ec="k", lw=0.4, z=2)
    rect(ax, 0.0, g, 0.15, 2.25, fc="white", ec="k", lw=0.6, z=3, hatch="////"); line(ax, [(-RET, g - 0.25), (-RET, g + 0.55)], c="#333", lw=0.6, ls=(0, (10, 3, 2, 3)), z=3)
    rect(ax, -0.18, z0, 0.0, z1, fc="#c9cdd1", ec="k", lw=0.8, z=4); rect(ax, 0.15, g, 1.35, 0.0, fc="#ddd", ec="k", lw=0.4, z=2)
    dim(ax, (-RET, 2.13), (0.0, 2.13), 0.0, f"{RET:.2f}", fs=4.6); dim(ax, (-RET, 0.75), (-0.18, 0.75), 0.0, f"{RET - 0.18:.2f} libre", fs=4.0)
    txt(ax, -RET - 0.02, g + 0.68, "lindero", fs=3.6, color="#555"); txt(ax, 0.75, 1.5, "apto. C\n(baño)", fs=4.2, color="#555"); txt(ax, -RET / 2, g + 0.12, "retiro oriente", fs=3.6, color="#555")
    dtitle(fr, 6.5, 5.72, 2, "SECCIÓN POR EL RETIRO ORIENTE", "1:30", "espacio de trabajo disponible", fs=7.0)
    # 3. varilla de tierra
    ax = sax(fig, 10.3, 6.1, (-0.9, 1.5), (-2.75, 0.45), 30)
    rect(ax, -0.9, -2.75, 1.5, 0.0, fc="#f1eadc", ec="none", z=1); line(ax, [(-0.9, 0.0), (1.5, 0.0)], c="k", lw=0.6, z=3)
    rect(ax, -0.20, -0.30, 0.20, 0.03, fc="white", ec="k", lw=0.6, z=4); rect(ax, -0.24, 0.0, 0.24, 0.05, fc="#999", ec="k", lw=0.5, z=5)
    rect(ax, -0.008, -2.60, 0.008, -0.16, fc=GRN, ec=GRN, lw=0.8, z=6); line(ax, [(0.0, -0.20), (0.5, -0.45), (1.5, -0.45)], c=GRN, lw=1.0, z=6)
    ax.add_patch(Circle((0.0, -0.20), 0.035, fc="#333", ec="k", lw=0.4, zorder=7))
    leader(ax, (0.0, -0.20), (0.35, 0.25), "soldadura exotérmica", fs=4.4); leader(ax, (0.0, -1.5), (0.3, -1.5), "varilla copperweld\n5/8\" × 8' (2.44 m)", fs=4.4)
    leader(ax, (1.0, -0.45), (0.3, -0.85), "Cu #2 desnudo a 0.45\nde profundidad", fs=4.4); leader(ax, (-0.20, -0.1), (-0.85, 0.25), "registro Ø 0.40\ncon tapa", fs=4.4, ha="left")
    dtitle(fr, 10.2, 5.72, 3, "VARILLA DE PUESTA A TIERRA", "1:30", "3 unidades", fs=7.0)
    # 4. unifilar de la acometida
    ax = fig.add_axes([0.8 / PW, 1.9 / PH, 12.9 / PW, 3.4 * 12.9 / 16.5 / PH]); ax.set_xlim(0, 16.5); ax.set_ylim(0, 3.4); ax.set_aspect("equal"); ax.axis("off"); ax._chart = True
    def box_(x, y, w, h, t, fc="white"): rect(ax, x, y, x + w, y + h, fc=fc, ec="k", lw=0.7, z=4); txt(ax, x + w / 2, y + h / 2, t, fs=4.8, z=8)
    box_(0.2, 1.3, 1.6, 0.8, "Red de la\ndistribuidora\n120/240 V"); box_(2.6, 1.3, 1.5, 0.8, "Acometida\n400 A"); box_(4.9, 1.3, 1.7, 0.8, "Interruptor\ngeneral 400 A")
    box_(7.4, 1.3, 2.0, 0.8, "Barras del centro\nde medición", "#eef1f4")
    for x_ in (1.8, 4.1, 6.6): line(ax, [(x_, 1.7), (x_ + 0.8, 1.7)], c="k", lw=1.2, z=3)
    for i, (t_, d_) in enumerate((("M  A1", "TA-A1 · N1"), ("M  B1", "TA-B1 · N1"), ("M  A2", "TA-A2 · N2"), ("M  B2", "TA-B2 · N2"), ("M  C", "TA-C · PB"), ("M  SC", "TSC · vestíbulo"))):
        y_ = 3.05 - i * 0.52
        line(ax, [(9.4, 1.7), (9.9, 1.7), (9.9, y_), (10.4, y_)], c="k", lw=0.8, z=3); ax.add_patch(Circle((10.65, y_), 0.21, fc="white", ec="k", lw=0.7, zorder=5)); txt(ax, 10.65, y_, t_.split()[-1], fs=4.0, z=8)
        line(ax, [(10.86, y_), (11.5, y_)], c="k", lw=0.8, z=3); box_(11.5, y_ - 0.19, 1.2, 0.38, "2P-100 A")
        line(ax, [(12.7, y_), (13.4, y_)], c="k", lw=0.8, z=3); txt(ax, 13.5, y_, f"3 #2 Cu + 1 #6 T en Ø 1¼\"  →  {d_}", fs=4.6, ha="left")
    line(ax, [(5.75, 1.3), (5.75, 0.55)], c=GRN, lw=1.0, z=3)
    for k in range(3): line(ax, [(5.45 + 0.1 * k, 0.55 - 0.09 * k), (6.05 - 0.1 * k, 0.55 - 0.09 * k)], c=GRN, lw=1.0, z=3)
    txt(ax, 6.3, 0.45, "malla de tierra: 3 varillas, Cu #2, R ≤ 10 Ω;\nneutro unido a tierra solo en este punto", fs=4.6, ha="left", color=GRN)
    dtitle(fr, 0.7, 1.62, 4, "DIAGRAMA DE LA ACOMETIDA Y ALIMENTADORES", "sin escala", None, fs=7.0)
    notes(fr, 13.9, 10.45, [
        "NOTAS",
        "1. Ubicación sujeta a la aprobación de la distribuidora (AES-CAESS): pide medidores accesibles y legibles sin entrar al inmueble.",
        f"2. Rev. M: el gabinete va en la fachada oriente, bajo la ventana V-9. El retiro mide {RET:.2f} m en ese punto y el gabinete sobresale 0.18 m: quedan {RET - 0.18:.2f} m libres dentro del lote, más la acera de la avenida. El NEC 110.26 pide 0.90 m de fondo.",
        "3. Los medidores se leen desde la acera de la Av. Santiago, sin entrar al inmueble. El retiro oriente queda abierto frente al gabinete.",
        "4. Medidores entre 0.60 y 1.80 m sobre el terreno. Gabinete NEMA 3R, con barras de neutro y de tierra.",
        "5. Varillas en línea a lo largo del retiro oriente, separadas 2.50 m (no menos que el largo de la varilla). Medir la resistencia antes de conectar; si pasa de 10 Ω, agregar varillas o tratar el suelo.",
        "6. Unir a la malla: tubería metálica de agua, acero de la escalera y gabinete de telecomunicaciones (EL-07).",
        "7. Tipo de acometida (aérea o subterránea) y transformador: los define la distribuidora.",
    ], fs=5.4, width=50)
    save(pdf, fig)


# ====================================================================================== EL-14
def _panel_diag(ax, x0, name, circ, apt, main="2P-100 A"):
    rows = sel.apt_panel(apt)
    rect(ax, x0, 0.0, x0 + 7.4, 8.6, fc="#f7f7f5", ec="k", lw=0.9, z=1)
    txt(ax, x0 + 3.7, 8.95, name, fs=6.4, bold=True)
    rect(ax, x0 + 3.1, 7.7, x0 + 4.3, 8.3, fc="#333", ec="k", lw=0.5, z=4); txt(ax, x0 + 3.7, 8.0, main, fs=4.4, color="white", z=8)
    for bx_, c_ in ((x0 + 3.45, RED), (x0 + 3.95, "#333")): line(ax, [(bx_, 7.7), (bx_, 0.9)], c=c_, lw=2.0, z=3)
    txt(ax, x0 + 3.33, 7.55, "L1", fs=3.8, color=RED, ha="right"); txt(ax, x0 + 4.07, 7.55, "L2", fs=3.8, ha="left")
    slots = []                                   # (lado, fila, texto, polos)
    side = 0; rowi = [0, 0]
    for c, desc, poles, brk, wire, va in rows:
        s_ = 0 if rowi[0] <= rowi[1] else 1
        slots.append((s_, rowi[s_], c, desc, poles, brk, wire, va)); rowi[s_] += poles
    for s_, r_, c, desc, poles, brk, wire, va in slots:
        yt = 7.2 - r_ * 0.50; h = 0.42 * poles + 0.08 * (poles - 1)
        xa, xb = (x0 + 2.55, x0 + 3.30) if s_ == 0 else (x0 + 4.10, x0 + 4.85)
        rect(ax, xa, yt - h, xb, yt, fc="#555" if poles == 1 else "#222", ec="white", lw=0.4, z=5); txt(ax, (xa + xb) / 2, yt - h / 2, f"{brk} A", fs=3.8, color="white", z=8)
        for p_ in range(poles):
            yy = yt - 0.21 - p_ * 0.50; ph = (r_ + p_) % 2
            bus = x0 + (3.45 if ph == 0 else 3.95); line(ax, [(xb if s_ == 0 else xa, yy), (bus, yy)], c=RED if ph == 0 else "#333", lw=0.7, z=4)
        tx = xa - 0.12 if s_ == 0 else xb + 0.12
        txt(ax, tx, yt - h / 2 + 0.09, f"{c} · {wire}" + (" · 240 V" if poles == 2 else ""), fs=3.9, ha="right" if s_ == 0 else "left", bold=True, z=8)
        d_ = desc if len(desc) < 44 else desc[:42] + "…"
        txt(ax, tx, yt - h / 2 - 0.10, f"{d_} · {va:,} VA", fs=3.3, ha="right" if s_ == 0 else "left", color="#444", z=8)
    rect(ax, x0 + 0.5, 0.35, x0 + 3.3, 0.60, fc="#dfe6ee", ec="k", lw=0.5, z=4); txt(ax, x0 + 1.9, 0.475, "barra de neutro (aislada)", fs=3.8, z=8)
    rect(ax, x0 + 4.1, 0.35, x0 + 6.9, 0.60, fc="#dcebd9", ec="k", lw=0.5, z=4); txt(ax, x0 + 5.5, 0.475, "barra de tierra (unida al gabinete)", fs=3.8, z=8)
    line(ax, [(x0 + 3.7, 8.3), (x0 + 3.7, 8.6)], c="k", lw=1.6, z=3)
    tot = sum(r[5] for r in rows); txt(ax, x0 + 3.7, -0.3, f"Carga conectada: {tot:,} VA · espacios usados: {max(rowi) * 1 + min(rowi)} de 24", fs=4.4)

def EL14(pdf):
    fig, fr = page("EL-14", "Diagrama de alambrado de tableros de apartamento", "Sin escala")
    fr.text(0.7, 10.48, "TABLEROS DE APARTAMENTO — DISTRIBUCIÓN DE INTERRUPTORES, FASES Y CIRCUITOS", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.29, "Tablero de 125 A, 24 espacios, 120/240 V, 1 fase, 3 hilos + tierra. Cada espacio toma una fase alterna (L1 rojo, L2 negro); los interruptores de 2 polos toman ambas y dan 240 V. Cargas del cuadro de EL-06.", fontsize=5.4, color="#333")
    ax = fig.add_axes([0.75 / PW, 2.0 / PH, 15.6 / PW, 9.9 * 15.6 / 16.9 / PH * 0.92]); ax.set_xlim(-0.3, 16.6); ax.set_ylim(-0.6, 9.3); ax.axis("off"); ax._chart = True
    _panel_diag(ax, 0.4, "TA-A / TA-B  (APARTAMENTOS A Y B, NIVELES 1 Y 2)", sel.CIRC_A, "A")
    _panel_diag(ax, 8.6, "TA-C  (APARTAMENTO C, PLANTA BAJA)", sel.CIRC_C, "C")
    notes(fr, 0.75, 1.80, [
        "1. Alimentador de cada tablero: 3 #2 Cu THHN + 1 #6 de tierra en tubo Ø 1¼\", desde su medidor (EL-13). El neutro y la tierra van separados en el tablero (no se unen aquí).   "
        "2. El orden de los interruptores puede ajustarse en obra para equilibrar las fases; rotular el directorio en la puerta.   3. GFCI en cocina, baños y lavadora; AFCI recomendado en dormitorios.",
    ], fs=5.4, width=235)
    save(pdf, fig)
