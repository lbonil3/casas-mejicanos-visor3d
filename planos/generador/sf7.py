# -*- coding: utf-8 -*-
"""F-19 a F-22: manual de detalle — piezas pequeñas: acero y concreto, uniones de tubería, acabados, puerta y cielo falso."""
import math
import sf
from dr import *
from shapely.geometry import box
from sf4 import V, sheet, _t, INK, INK2, ACC, OLD, WOODC, STEEL, BLK, AF, AC, AN, EL, GND, FOOT

CONC, PVC, TILE, GYP = "#e9e6df", "#f4f1e8", "#dfe9ee", "#f3f1ea"
RED = "#b3261e"
def fr2(ax, w=10.0, h=7.2): ax.set_xlim(0, w); ax.set_ylim(0, h)
def bar(ax, pts, col=STEEL, lw=3.2, z=5): ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=z)
def arc(ax, c, r, a0, a1, col=STEEL, lw=3.2, z=5):
    P = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / 24)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / 24))) for k in range(25)]; bar(ax, P, col, lw, z); return P[-1]
def dim(ax, a, b, t, off=0.0, fs=4.8, side=1):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=INK, mutation_scale=6, shrinkA=0, shrinkB=0), zorder=8)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; hz = abs(b[0] - a[0]) >= abs(b[1] - a[1]); _t(ax, mx + (0 if hz else side * (0.28 + off)), my + (side * (0.28 + off) if hz else 0), t, fs=fs, rotation=0 if hz else 90)
def ok(ax, x, y, good=True, s=0.28):
    ax.add_patch(Circle((x, y), s, fc="#2e7d32" if good else RED, ec="none", zorder=9))
    if good: ax.plot([x - s * 0.5, x - s * 0.1, x + s * 0.5], [y, y - s * 0.4, y + s * 0.45], color="white", lw=1.3, zorder=10)
    else: ax.plot([x - s * 0.45, x + s * 0.45], [y - s * 0.45, y + s * 0.45], color="white", lw=1.3, zorder=10); ax.plot([x - s * 0.45, x + s * 0.45], [y + s * 0.45, y - s * 0.45], color="white", lw=1.3, zorder=10)
def rc(ax, x, y, w, h, fc="white", ec=INK, lw=0.7, z=3, a=1.0, r=0.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z, alpha=a) if r else Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, alpha=a))
def mini(ax, x, y, rows, cw=(2.3, 1.3), rh=0.42, fs=4.6):
    for i, (a, b) in enumerate(rows):
        yy = y - i * rh; rc(ax, x, yy - rh, cw[0] + cw[1], rh, fc="#2a2e33" if i == 0 else "white", ec="#bdbdbd", lw=0.4)
        _t(ax, x + 0.12, yy - rh / 2, a, ha="left", fs=fs, color="white" if i == 0 else INK, fontweight="bold" if i == 0 else "normal"); _t(ax, x + cw[0] + cw[1] / 2, yy - rh / 2, b, fs=fs, color="white" if i == 0 else INK, fontweight="bold")

# ====================================================================================== F-19 acero y concreto
def a1(ax):
    fr2(ax)
    bar(ax, [(0.6, 5.6), (2.6, 5.6)]); p = arc(ax, (2.6, 5.0), 0.6, 90, 0); bar(ax, [p, (3.2, 3.6)], ACC); _t(ax, 1.9, 6.25, "90°: anclaje de varillas", fontweight="bold"); dim(ax, (3.75, 5.0), (3.75, 3.6), "12 diámetros", side=1)
    bar(ax, [(5.4, 5.6), (7.4, 5.6)]); p = arc(ax, (7.4, 5.0), 0.6, 90, -45); bar(ax, [p, (p[0] - 0.75, p[1] - 0.75)], ACC); _t(ax, 7.0, 6.25, "135°: estribos", fontweight="bold"); _t(ax, 8.55, 3.75, "6 diámetros,\nmínimo 7.5 cm")
    bar(ax, [(0.6, 2.2), (2.6, 2.2)]); p = arc(ax, (2.6, 1.6), 0.6, 90, -90); bar(ax, [p, (1.8, 1.0)], ACC); _t(ax, 1.9, 2.85, "180°: ganchos de amarre", fontweight="bold"); _t(ax, 1.5, 0.45, "4 diámetros, mínimo 6.5 cm")
    rc(ax, 5.0, 0.5, 4.5, 1.9, fc="#f7f5f0", ec="#bdbdbd"); _t(ax, 7.25, 1.9, "Doblar en frío, de una sola vez,", fs=4.6); _t(ax, 7.25, 1.45, "sobre un perno de 6 diámetros", fs=4.6); _t(ax, 7.25, 1.0, "(4 en estribos #3 y #4)", fs=4.6)
def a2(ax):
    fr2(ax)
    for x0, cor in ((0.9, 0), (5.6, 1)):
        bar(ax, [(x0, 1.6), (x0 + 3.2, 1.6), (x0 + 3.2, 6.0), (x0, 6.0), (x0, 1.6)], STEEL, 2.4); bar(ax, [(x0 + 1.07, 1.75), (x0 + 2.13, 1.75), (x0 + 2.13, 5.85), (x0 + 1.07, 5.85), (x0 + 1.07, 1.75)], "#777", 1.8)
        for i in range(4):
            for j in range(4):
                if i in (0, 3) or j in (0, 3): ax.add_patch(Circle((x0 + 0.3 + i * 0.867, 1.9 + j * 1.267), 0.17, fc=INK, ec="none", zorder=6))
        cx, cy, sx, sy = ((x0 + 3.2, 6.0, -1, -1) if cor == 0 else (x0, 1.6, 1, 1)); bar(ax, [(cx, cy), (cx + sx * 0.75, cy + sy * 0.75)], ACC, 2.6, 7); bar(ax, [(cx + sx * 0.12, cy - sy * 0.12), (cx + sx * 0.87, cy + sy * 0.63)], ACC, 2.6, 7)
    _t(ax, 2.5, 6.65, "estribo 1", fontweight="bold"); _t(ax, 7.2, 6.65, "estribo 2 (el siguiente)", fontweight="bold"); _t(ax, 5.0, 0.95, "el gancho cambia de esquina en cada estribo"); _t(ax, 5.0, 0.4, "gris: estribo interior, da las 4 ramas de la columna C-1", fs=4.4, color=INK2)
def a3(ax):
    fr2(ax)
    for x0, good in ((2.4, True), (7.4, False)):
        bar(ax, [(x0 - 1.7, 3.8), (x0 + 1.7, 3.8)], STEEL, 5.0); bar(ax, [(x0, 2.0), (x0, 5.6)], "#666", 5.0, 4)
        if good: bar(ax, [(x0 - 0.35, 3.45), (x0 + 0.35, 4.15)], ACC, 1.3, 7); bar(ax, [(x0 - 0.35, 4.15), (x0 + 0.35, 3.45)], ACC, 1.3, 7); bar(ax, [(x0 + 0.35, 4.15), (x0 + 0.75, 4.6), (x0 + 0.6, 4.75)], ACC, 1.3, 7)
        ok(ax, x0 + 1.5, 5.6, good)
    _t(ax, 2.4, 6.4, "amarre en cruz, apretado", fontweight="bold"); _t(ax, 7.4, 6.4, "cruce suelto", fontweight="bold"); _t(ax, 2.4, 1.45, "alambre recocido #16, doble"); _t(ax, 7.4, 1.45, "la canasta se deforma al colar")
    _t(ax, 5.0, 0.6, "Amarrar todos los cruces del perímetro; adentro, uno sí y uno no.")
def a4(ax):
    fr2(ax)
    rc(ax, 0.6, 1.2, 4.2, 0.35, fc=WOODC); rc(ax, 0.6, 1.55, 4.2, 3.6, fc=CONC, ec="#999"); bar(ax, [(0.9, 2.55), (4.5, 2.55)], STEEL, 4.0)
    for x in (1.6, 3.8): rc(ax, x - 0.25, 1.55, 0.5, 0.82, fc=ACC, z=6)
    dim(ax, (5.15, 1.55), (5.15, 2.4), "recubrimiento", side=1); _t(ax, 2.7, 5.55, "dado de mortero o separador plástico", fontweight="bold"); _t(ax, 2.7, 0.75, "molde o plantilla"); _t(ax, 2.7, 0.3, "Uno por cada metro, amarrado a la varilla.", fs=4.4, color=INK2)
    mini(ax, 6.0, 6.2, [("Elemento", "cm"), ("Zapatas", "7.5"), ("Cisterna", "5"), ("Columnas y vigas", "4"), ("Losas", "2.5")], cw=(2.5, 1.0))
    _t(ax, 7.75, 3.55, "Nunca piedras, madera\nni pedazos de bloque.", fs=4.6, color="#9a3d12")
def a5(ax):
    fr2(ax)
    bar(ax, [(0.4, 5.6), (4.6, 5.6)], STEEL, 4.5); bar(ax, [(1.6, 5.25), (5.6, 5.25)], ACC, 4.5)
    for x in (1.9, 3.1, 4.3): bar(ax, [(x, 5.05), (x, 5.8)], INK, 1.0, 7)
    dim(ax, (1.6, 4.6), (4.6, 4.6), "largo de traslape", side=-1); _t(ax, 3.0, 6.4, "dos varillas juntas, amarradas en tres puntos", fontweight="bold")
    mini(ax, 6.3, 6.6, [("Varilla", "m"), ("#3", "0.40"), ("#4", "0.55"), ("#5", "0.70"), ("#6", "0.85"), ("#7", "1.00")], cw=(1.6, 1.4), rh=0.40)
    rc(ax, 0.5, 0.5, 5.0, 2.9, fc="#f7f5f0", ec="#bdbdbd"); _t(ax, 3.0, 2.85, "Columnas: solo en la mitad central,", fs=4.6); _t(ax, 3.0, 2.4, "con estribos a cada 10 cm.", fs=4.6); _t(ax, 3.0, 1.75, "Vigas: lejos de las columnas;", fs=4.6); _t(ax, 3.0, 1.3, "nunca dentro del nudo.", fs=4.6); _t(ax, 3.0, 0.8, "No traslapar todas en el mismo sitio.", fs=4.6)
def a6(ax):
    v = V(el=22)
    for x, y in [(x, y) for x in (-0.14, 0.14) for y in (-0.215, -0.07, 0.07, 0.215)] + [(0.0, -0.215), (0.0, 0.215)]: v.line([(x, y, -1.0), (x, y, 1.3)], STEEL, 1.2)
    for z in [-0.9 + 0.1 * k for k in range(22)]: v.line([(-0.17, -0.245, z), (0.17, -0.245, z), (0.17, 0.245, z), (-0.17, 0.245, z), (-0.17, -0.245, z)], ACC if -0.05 <= z <= 0.5 else "#8c8f93", 0.9 if -0.05 <= z <= 0.5 else 0.6)
    for y in (-0.10, 0.10):
        v.line([(1.8, y, 0.42), (-0.12, y, 0.42), (-0.12, y, 0.05)], INK, 1.5); v.line([(1.8, y, 0.03), (-0.10, y, 0.03), (-0.10, y, 0.38)], INK, 1.5)
    for x in [0.30 + 0.12 * k for k in range(12)]: v.line([(x, -0.13, 0.0), (x, 0.13, 0.0), (x, 0.13, 0.45), (x, -0.13, 0.45), (x, -0.13, 0.0)], "#8c8f93", 0.6)
    v.label("los estribos de la columna\nsiguen dentro del nudo", (0.17, -0.245, 0.25), (-1.2, 0.9)).label("varillas de la viga con\ngancho de 90° dentro del nudo", (-0.12, -0.10, 0.2), (-1.3, -0.5)).label("primer estribo de viga\na 5 cm de la columna", (0.30, -0.13, 0.0), (0.9, -0.9)).label("viga V-1", (1.4, -0.13, 0.45), (0.5, 0.7)); v.draw(ax)
def a7(ax):
    fr2(ax)
    ax.add_patch(MPoly([(1.0, 1.0), (3.4, 1.0), (2.8, 5.2), (1.6, 5.2)], closed=True, fc="#d9d9d9", ec=INK, lw=0.9, zorder=3)); _t(ax, 2.2, 5.65, "cono: 30 cm de alto", fontweight="bold")
    for y in (2.4, 3.8): ax.plot([1.2 + (y - 1.0) * 0.143, 3.2 - (y - 1.0) * 0.143], [y, y], color=INK, lw=0.5, ls=(0, (3, 2)), zorder=4)
    _t(ax, 2.2, 0.55, "3 capas, 25 golpes de varilla cada una", fs=4.6)
    ax.add_patch(MPoly([(5.6, 1.0), (9.0, 1.0), (8.5, 2.6), (7.9, 3.05), (6.7, 3.05), (6.1, 2.6)], closed=True, fc=ACC, ec=INK, lw=0.9, zorder=3)); ax.plot([5.2, 9.4], [5.2, 5.2], color=INK, lw=0.6, ls=(0, (4, 2))); bar(ax, [(5.2, 1.0), (9.4, 1.0)], INK, 0.8)
    dim(ax, (7.3, 5.2), (7.3, 3.05), "revenimiento: 10 a 15 cm", side=1, fs=4.6); _t(ax, 7.3, 5.65, "levantar el cono derecho, en 5 segundos", fs=4.6); _t(ax, 7.3, 0.55, "fuera de rango: se rechaza el camión", fs=4.6, color="#9a3d12")
def a8(ax):
    fr2(ax)
    for k, (t, c) in enumerate((("7 días", "#d9d9d9"), ("28 días", ACC), ("28 días", ACC), ("reserva", "#d9d9d9"))):
        x = 0.8 + k * 1.25; rc(ax, x, 3.4, 0.85, 1.7, fc=c); ax.add_patch(matplotlib.patches.Ellipse((x + 0.425, 5.1), 0.85, 0.26, fc=c, ec=INK, lw=0.7, zorder=4)); _t(ax, x + 0.425, 2.95, t, fs=4.4)
    _t(ax, 2.9, 6.1, "4 cilindros por colado (y por cada 40 m³)", fontweight="bold"); _t(ax, 2.9, 2.3, "Rotular: fecha, elemento y camión.\nNo moverlos en 24 h; luego, en agua.", fs=4.6)
    rc(ax, 6.0, 0.6, 3.6, 5.9, fc="#f7f5f0", ec="#bdbdbd"); _t(ax, 7.8, 6.05, "CURADO", fontweight="bold", fs=5.2)
    for j, ln in enumerate(("Empieza cuando el concreto", "pierde el brillo.", "", "7 días seguidos:", "agua, manta mojada", "o membrana de curado.", "", "Columnas: al quitar el molde,", "plástico o membrana.")): _t(ax, 7.8, 5.45 - j * 0.5, ln, fs=4.6)
    _t(ax, 2.9, 1.0, "Sin cilindros no hay cómo saber\nsi el concreto cumple.", fs=4.6, color="#9a3d12")

STCO = [("Ganchos y dobleces", "Cada varilla termina en un gancho con su largo mínimo. Se dobla en frío, con dobladora o grifa.", "Nunca calentar la varilla para doblarla ni enderezarla.", "E-11", a1),
        ("Estribos cerrados", "Estribo con dos ganchos de 135° que abrazan una varilla de esquina y entran al núcleo.", "Gancho a 90° en un estribo se abre con el sismo: se rechaza.", "135°", a2),
        ("Amarres", "Alambre recocido en cada cruce que deba quedar fijo. Las puntas, dobladas hacia adentro.", "Punta de alambre contra el molde: mancha de óxido en la cara.", "#16", a3),
        ("Separadores", "El acero nunca toca el molde ni el suelo: va sobre dados que dan el recubrimiento.", "Recubrimiento escaso: la varilla se oxida y revienta el concreto.", "E-01", a4),
        ("Traslapes", "Donde una varilla no alcanza, se monta sobre la siguiente el largo de la tabla, bien amarrada.", "Traslape corto o en el nudo: la varilla no trabaja.", "E-11", a5),
        ("Nudo de viga y columna", "Es el punto más cargado del marco: los estribos de la columna no se interrumpen.", "No quitar estribos del nudo para meter las varillas de la viga.", "#4 @ 10", a6),
        ("Revenimiento", "Con cada camión, antes de descargar. Mide si el concreto trae el agua correcta.", "Nunca agregar agua en obra para que fluya.", "10 a 15 cm", a7),
        ("Cilindros y curado", "Los cilindros prueban la resistencia; el curado es lo que la hace llegar.", "Concreto sin curar pierde hasta un tercio de su resistencia.", "7 días", a8)]

# ====================================================================================== F-20 uniones de tubería
def pipe(ax, x0, x1, y, d=0.7, fc=PVC, z=4): rc(ax, x0, y - d / 2, x1 - x0, d, fc=fc, ec=INK, lw=0.8, z=z)
def t1(ax):
    fr2(ax); pipe(ax, 0.5, 4.2, 5.2); ax.plot([4.2, 4.2], [4.5, 5.9], color=ACC, lw=2.0, zorder=6); ok(ax, 2.4, 6.3, True); _t(ax, 2.4, 4.3, "corte a escuadra")
    ax.add_patch(MPoly([(5.6, 4.85), (9.0, 4.85), (9.5, 5.55), (5.6, 5.55)], closed=True, fc=PVC, ec=INK, lw=0.8)); ok(ax, 7.4, 6.3, False); _t(ax, 7.4, 4.3, "corte torcido: no asienta")
    pipe(ax, 0.5, 4.2, 2.2); ax.add_patch(MPoly([(4.2, 1.85), (4.2, 2.55), (4.45, 2.4), (4.45, 2.0)], closed=True, fc=ACC, ec=INK, lw=0.6, zorder=6)); _t(ax, 2.4, 1.3, "quitar la rebaba y hacer\nun chaflán con lima"); _t(ax, 7.4, 2.2, "Presentar en seco:\nel tubo debe entrar hasta\n2/3 del accesorio.", fs=4.6)
def t2(ax):
    fr2(ax)
    for k, (t, c) in enumerate((("1. limpiador", "#b79ad6"), ("2. cemento", "#f0c75e"))):
        y = 5.4 - k * 1.9; pipe(ax, 0.5, 3.2, y); rc(ax, 2.2, y - 0.35, 1.0, 0.7, fc=c, z=5); rc(ax, 3.9, y - 0.5, 1.3, 1.0, fc=PVC); rc(ax, 3.9, y - 0.5, 0.9, 1.0, fc=c, z=5, a=0.8); _t(ax, 7.3, y, t + " en el tubo\ny dentro del accesorio", fs=4.6)
    pipe(ax, 0.5, 3.6, 1.5); rc(ax, 3.0, 1.0, 1.3, 1.0, fc=PVC, z=5); arc(ax, (2.2, 1.5), 0.6, 60, 300, ACC, 1.4, 7); _t(ax, 7.3, 1.5, "3. meter a fondo con ¼ de vuelta\ny sostener 30 segundos", fs=4.6)
    _t(ax, 5.0, 0.3, "Cordón parejo de cemento en la unión: señal de que quedó bien.", fs=4.4, color=INK2); _t(ax, 5.0, 6.75, "CPVC (agua caliente): su propio cemento, nunca el de PVC", fs=4.6, color="#9a3d12")
def t3(ax):
    fr2(ax); pipe(ax, 0.5, 3.0, 4.6, 0.8, "#c9cdd1")
    for k in range(7): ax.plot([3.0 + k * 0.22, 3.1 + k * 0.22], [4.2, 5.0], color=INK, lw=0.7, zorder=6)
    rc(ax, 3.0, 4.2, 1.5, 0.8, fc="white", z=5, a=0.75); arc(ax, (3.75, 4.6), 0.75, 110, 430, ACC, 1.4, 7); _t(ax, 2.6, 6.2, "cinta de teflón: 4 a 6 vueltas", fontweight="bold"); _t(ax, 2.6, 3.3, "en el sentido de la rosca,\nsin tapar el primer hilo", fs=4.6)
    rc(ax, 6.0, 4.1, 1.2, 1.0, fc="#d4a52a"); pipe(ax, 7.2, 9.5, 4.6, 0.8, "#c9cdd1"); _t(ax, 7.6, 6.2, "apretar a mano y luego\n1 a 2 vueltas con llave", fs=4.6); _t(ax, 7.6, 3.3, "más fuerza raja el\naccesorio de plástico", fs=4.6, color="#9a3d12")
    rc(ax, 0.6, 0.5, 8.8, 1.7, fc="#f7f5f0", ec="#bdbdbd"); _t(ax, 5.0, 1.65, "Unión roscada: llaves de paso, mangueras de artefactos, calentador y bombas.", fs=4.5); _t(ax, 5.0, 1.05, "Todas quedan a la vista o con registro: nunca enterradas en la pared.", fs=4.5)
def t4(ax):
    fr2(ax); rc(ax, 0.4, 6.2, 9.2, 0.5, fc=CONC, ec="#999"); pipe(ax, 0.4, 9.6, 4.6, 0.5, PVC)
    for x in (1.6, 5.0, 8.4): ax.plot([x, x], [6.2, 4.9], color=INK, lw=1.0); arc(ax, (x, 4.6), 0.34, 0, 360, ACC, 1.6, 6)
    dim(ax, (1.6, 3.7), (5.0, 3.7), "1.20 m", side=-1); dim(ax, (5.0, 3.7), (8.4, 3.7), "1.20 m", side=-1); _t(ax, 5.0, 5.55, "abrazadera colgada de la losa, sin apretar el tubo", fs=4.6)
    rc(ax, 0.6, 0.4, 8.8, 2.3, fc="#f7f5f0", ec="#bdbdbd")
    for j, ln in enumerate(("Tubo vertical: una abrazadera por piso, bajo cada unión.", "Agua caliente: dejar que el tubo se mueva; se alarga al calentarse.", "Tubo a la vista en el estacionamiento: a +2.38, pegado a las vigas.")): _t(ax, 5.0, 2.2 - j * 0.6, ln, fs=4.5)
def t5(ax):
    fr2(ax)
    for x0, good in ((0.5, True), (5.3, False)):
        pipe(ax, x0, x0 + 4.2, 2.6, 0.7, "#e6d3b3")
        if good: ax.add_patch(MPoly([(x0 + 0.6, 5.6), (x0 + 1.2, 5.9), (x0 + 3.1, 2.95), (x0 + 2.3, 2.95)], closed=True, fc="#e6d3b3", ec=INK, lw=0.8, zorder=5))
        else: rc(ax, x0 + 1.75, 2.95, 0.7, 2.9, fc="#e6d3b3", z=5)
        ok(ax, x0 + 3.6, 5.6, good); ax.annotate("", (x0 + 4.0, 1.75), (x0 + 0.4, 1.75), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=AN, mutation_scale=8))
    _t(ax, 2.6, 6.6, "yee de 45°: entra a favor del flujo", fontweight="bold", fs=4.6); _t(ax, 7.4, 6.6, "tee recta: choca y se tapa", fontweight="bold", fs=4.6); _t(ax, 5.0, 1.1, "Pendiente del 2 % (2 cm por metro) en todo ramal horizontal."); _t(ax, 5.0, 0.5, "Cambios de dirección con dos codos de 45°, no con uno de 90°.", fs=4.5)
def t6(ax):
    fr2(ax); rc(ax, 0.5, 5.6, 3.0, 0.9, fc="white", r=0.2); _t(ax, 2.0, 6.05, "lavamanos", fs=4.4)
    P = [(2.0, 5.6), (2.0, 3.6)]; bar(ax, P, "#e6d3b3", 7, 4); arc(ax, (2.6, 3.6), 0.6, 180, 360, "#e6d3b3", 7, 4); bar(ax, [(3.2, 3.6), (3.2, 4.3), (6.5, 4.15)], "#e6d3b3", 7, 4); arc(ax, (2.6, 3.6), 0.6, 180, 360, AF, 3.5, 6); bar(ax, [(2.0, 3.6), (2.0, 3.95)], AF, 3.5, 6); bar(ax, [(3.2, 3.6), (3.2, 3.95)], AF, 3.5, 6)
    bar(ax, [(6.5, 6.9), (6.5, 0.6)], "#e6d3b3", 9, 4); bar(ax, [(5.0, 4.2), (5.0, 6.3), (6.5, 6.6)], "#c9cdd1", 4, 5)
    _t(ax, 1.9, 2.4, "sello de agua de 5 cm:\nno deja pasar el olor", fs=4.6); _t(ax, 8.35, 1.6, "bajante"); _t(ax, 8.35, 6.4, "ventilación Ø 2\",\nsale 0.30 m sobre\nla azotea", fs=4.5); _t(ax, 4.1, 0.9, "Sin ventilación el sifón\nse vacía al descargar el inodoro.", fs=4.6, color="#9a3d12")
def t7(ax):
    fr2(ax); bar(ax, [(2.2, 6.9), (2.2, 2.0)], "#e6d3b3", 10, 4); arc(ax, (3.2, 2.0), 1.0, 180, 270, "#e6d3b3", 10, 4); bar(ax, [(3.2, 1.0), (9.5, 0.75)], "#e6d3b3", 10, 4)
    ax.add_patch(MPoly([(2.5, 3.6), (3.6, 4.4), (3.9, 4.05), (2.6, 3.0)], closed=True, fc="#e6d3b3", ec=INK, lw=0.7, zorder=5)); rc(ax, 3.55, 4.05, 0.5, 0.5, fc=ACC, z=6)
    _t(ax, 6.3, 4.6, "registro roscado al pie\nde cada bajante", fontweight="bold", fs=4.6); _t(ax, 6.3, 3.3, "a 0.30 m del piso, accesible,\nnunca detrás de un mueble fijo", fs=4.6); _t(ax, 6.8, 1.9, "pie del bajante con dos codos de 45°\ny apoyo de concreto", fs=4.5); _t(ax, 0.95, 5.2, "bajante\nØ 4\"", fs=4.5)
def t8(ax):
    fr2(ax); rc(ax, 0.4, 0.5, 9.2, 4.4, fc="#eee6d6", ec="none", z=1); rc(ax, 3.0, 0.9, 4.0, 4.0, fc=CONC, ec=INK, z=2); rc(ax, 3.4, 1.5, 3.2, 3.4, fc="white", ec=INK, z=3)
    ax.add_patch(MPoly([(3.4, 1.5), (6.6, 1.5), (6.6, 2.0), (5.6, 1.75), (4.4, 1.85), (3.4, 2.25)], closed=True, fc=ACC, ec=INK, lw=0.6, zorder=4)); rc(ax, 2.8, 4.9, 4.4, 0.3, fc="#8c8f93", z=5)
    pipe(ax, 0.4, 3.4, 2.5, 0.55, "#e6d3b3", 4); pipe(ax, 6.6, 9.6, 2.15, 0.55, "#e6d3b3", 4)
    _t(ax, 5.0, 5.7, "tapa de concreto con agarradera, a nivel de piso", fs=4.6); _t(ax, 5.0, 3.6, "caja de registro", fontweight="bold"); _t(ax, 5.0, 3.05, "media caña de mortero\nque guía el agua", fs=4.4); _t(ax, 1.7, 3.3, "entra", fs=4.6); _t(ax, 8.2, 3.0, "sale 3 cm\nmás abajo", fs=4.5)
    _t(ax, 5.0, 6.5, "Una caja en cada cambio de dirección y cada 15 m como máximo.", fs=4.5)

PIPE = [("Cortar y preparar", "Corte a escuadra con segueta o cortatubo. Quitar la rebaba por dentro y por fuera.", "La rebaba adentro atrapa pelo y grasa: ahí empieza el atasco.", "PVC", t1),
        ("Pegar PVC", "Limpiador, cemento en las dos piezas, meter girando y sostener. Limpiar el exceso con trapo.", "No mover en 15 minutos ni dar presión antes de 24 horas.", "30 s", t2),
        ("Uniones roscadas", "Cinta de teflón en la rosca macho y apriete medido. Donde haya rosca, habrá registro.", "Rosca metálica dentro de plástico: apretar con cuidado.", "teflón", t3),
        ("Soportes", "El tubo colgado no se pandea ni carga sobre las uniones: abrazaderas a distancia fija.", "Nunca colgar un tubo de otro tubo ni del cielo falso.", "@ 1.20 m", t4),
        ("Drenaje: accesorios", "En horizontal, las conexiones entran en diagonal y a favor del agua, con pendiente constante.", "Contrapendiente: el agua se queda y el tubo se llena de lodo.", "2 %", t5),
        ("Sifón y ventilación", "Cada artefacto lleva su sifón, y cada bajante su tubo de ventilación hasta la azotea.", "No quitar el sifón ni tapar la ventilación «porque estorba».", "Ø 2\"", t6),
        ("Registros", "Tapones roscados para poder destapar: al pie de cada bajante y al final de cada ramal largo.", "Registro tapado con azulejo o mueble no sirve de nada.", "H-10", t7),
        ("Cajas de registro", "En planta baja, el colector pasa por cajas con fondo en media caña y tapa removible.", "Probar con agua antes de rellenar: 3 m de columna, 15 minutos.", "H-07", t8)]

# ====================================================================================== F-21 acabados
def _room(v, wall=BLK, floor=CONC):
    v.base(-0.1, -0.1, 3.4, 2.6, -0.15, 0.0, floor, 1.0); v.base(-0.1, 2.5, 3.4, 2.6, 0.0, 2.5, wall, 1.0); v.base(-0.1, -0.1, 0.0, 2.5, 0.0, 2.5, wall, 1.0)
def f1(ax):
    v = V(); _room(v)
    for x in (0.4, 1.9, 3.3): v.box(x - 0.04, 2.48, x + 0.04, 2.5, 0.0, 2.5, ACC)
    v.line([(0.4, 2.47, 2.3), (3.3, 2.47, 2.3)], INK, 0.5).line([(0.4, 2.47, 0.3), (3.3, 2.47, 0.3)], INK, 0.5)
    v.label("maestras a plomo\na cada 1.50 m", (1.9, 2.48, 1.6), (1.0, 1.2)).label("hilos arriba y abajo:\ndan el plano de la pared", (2.6, 2.47, 0.3), (1.3, -0.6)).label("bloque mojado y con\nazotado de agarre", (0.0, 1.2, 1.4), (-1.3, 0.3)); v.draw(ax)
def f2(ax):
    v = V(); _room(v); v.box(0.0, 2.485, 1.9, 2.5, 0.0, 2.5, ACC); v.box(0.4, 2.3, 0.5, 2.48, 0.6, 2.2, WOODC)
    v.label("mortero 1:4 de 1.5 cm,\ncortado con regla", (1.2, 2.485, 1.2), (1.0, 1.3)).label("regla apoyada en\ndos maestras", (0.45, 2.3, 1.4), (-1.3, 0.7)).label("afinar al día siguiente;\ncurar con agua 3 días", (1.0, 2.485, 0.4), (1.6, -0.7)); v.draw(ax)
def _tiles(v, n, new=None, s=0.45):
    c0 = (1.65, 1.25)
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = c0[0] + i * s, c0[1] + j * s
            if 0 <= x and x + s <= 3.4 and 0 <= y and y + s <= 2.5: v.box(x + 0.01, y + 0.01, x + s - 0.01, y + s - 0.01, 0.0, 0.012, ACC if (new and max(abs(i + 0.5), abs(j + 0.5)) > n - 1) else TILE)
def f3(ax):
    v = V(); _room(v, OLD); v.line([(1.65, 0.0, 0.01), (1.65, 2.5, 0.01)], ACC, 1.3).line([(0.0, 1.25, 0.01), (3.4, 1.25, 0.01)], ACC, 1.3); _tiles(v, 1)
    v.label("dos hilos a escuadra\npor el centro", (2.6, 1.25, 0.01), (1.2, -0.9)).label("presentar en seco: que no\nqueden tiras de menos de ½ pieza", (1.65, 1.25, 0.012), (-1.6, -1.0)).label("nivel de piso terminado\nmarcado en la pared", (0.0, 1.8, 0.1), (-1.2, 0.8)); v.draw(ax)
def f4(ax):
    v = V(); _room(v, OLD); _tiles(v, 3, new=True)
    v.label("pegamento con llana dentada\nen el piso y en la pieza", (2.8, 0.3, 0.012), (1.0, -1.0)).label("crucetas: juntas de 3 mm,\nparejas", (1.65, 1.25, 0.012), (-1.7, -1.1)).label("del centro hacia\nlas orillas", (1.0, 2.1, 0.012), (-1.3, 0.9)).label("golpear con mazo de hule\ny revisar con nivel", (2.4, 1.6, 0.012), (1.5, 0.6)); v.draw(ax)
def f5(ax):
    v = V(); _room(v, OLD); _tiles(v, 5); v.box(0.0, 2.485, 3.4, 2.5, 0.0, 0.08, ACC); v.box(0.0, 0.0, 0.015, 2.5, 0.0, 0.08, ACC)
    v.label("zócalo de 8 cm", (2.0, 2.485, 0.08), (0.9, 1.0)).label("boquilla a las 24 h,\nlimpiar antes de que seque", (1.9, 1.0, 0.012), (1.3, -1.0)).label("5 mm libres contra la pared:\nlos tapa el zócalo", (0.015, 0.8, 0.0), (-1.4, -0.5)); v.draw(ax)
def f6(ax):
    v = V(); _room(v, OLD); v.box(0.0, 2.485, 1.6, 2.5, 0.0, 1.20, TILE); v.box(1.6, 2.485, 3.4, 2.5, 0.0, 2.10, ACC); v.box(0.0, 0.0, 0.015, 2.5, 0.0, 1.20, TILE)
    v.line([(0.0, 2.47, 0.62), (3.4, 2.47, 0.62)], INK, 0.6)
    v.label("ducha: azulejo\nhasta 2.10", (2.5, 2.485, 1.8), (1.0, 1.0)).label("resto del baño:\nhasta 1.20", (0.8, 2.485, 1.0), (-1.2, 1.3)).label("empezar sobre una regla a nivel,\nla hilada de abajo va al final", (2.6, 2.47, 0.62), (1.5, -1.0)); v.draw(ax)
def f7(ax):
    fr2(ax)
    for k, (t, c, s) in enumerate((("1. Resanar y lijar", "#e8e4da", "grietas y poros con masilla"), ("2. Sellador", "#f3f1ea", "una mano; empareja la absorción"), ("3. Primera mano", "#f0e6cf", "cortes con brocha, paños con rodillo"), ("4. Segunda mano", "#ead9b0", "cruzada, a las 4 horas o más"))):
        y = 6.0 - k * 1.25; rc(ax, 0.6, y - 0.45, 2.2, 0.9, fc=c); _t(ax, 3.1, y + 0.18, t, ha="left", fontweight="bold", fs=5.0); _t(ax, 3.1, y - 0.22, s, ha="left", fs=4.5, color=INK2)
    mini(ax, 0.6, 1.55, [("Dónde", "Pintura"), ("Interiores", "látex"), ("Baños", "anti-hongos")], cw=(1.9, 2.1), rh=0.42)
    _t(ax, 7.6, 1.2, "Fachadas: elastomérica.\nCocinas y pasillos: lavable.", fs=4.5); _t(ax, 7.9, 4.2, "Repello nuevo:\nesperar 28 días\nantes de pintar.", fs=4.6, color="#9a3d12")
def f8(ax):
    fr2(ax); _t(ax, 5.0, 6.75, "ORDEN DE LOS ACABADOS EN CADA APARTAMENTO", fontweight="bold", fs=5.2)
    L = ["Instalaciones probadas (V7)", "Repello y afinado", "Cielo falso", "Azulejo de baños y cocina", "Piso cerámico y zócalo", "Primera mano de pintura", "Puertas, ventanas y muebles", "Artefactos, tomas y lámparas", "Última mano y limpieza"]
    for k, t in enumerate(L):
        x = 0.5 + (k // 5) * 4.8; y = 5.8 - (k % 5) * 1.05; ax.add_patch(Circle((x + 0.35, y), 0.32, fc=ACC if k in (0, 8) else INK, ec="none", zorder=5)); _t(ax, x + 0.35, y, str(k + 1), color="white", fontweight="bold", fs=5.0); _t(ax, x + 0.9, y, t, ha="left", fs=4.8)
    _t(ax, 7.6, 1.2, "De arriba hacia abajo\ny de lo sucio a lo limpio.", fs=4.6, color=INK2)

FIN = [("Repello: maestras", "Fajas verticales de mortero, a plomo, que marcan el grueso del repello en toda la pared.", "Pared seca chupa el agua del mortero y el repello se despega.", "@ 1.50 m", f1),
       ("Repello: capa y afinado", "Llenar entre maestras, cortar con regla y afinar con llana de esponja o de madera.", "Capa de más de 2 cm: en dos pasadas, o se cuelga y se raja.", "1.5 cm", f2),
       ("Piso: trazo", "Dos hilos a escuadra por el centro del cuarto. Se presenta en seco antes de pegar.", "Empezar desde una pared torcida tuerce todo el piso.", "45 × 45", f3),
       ("Piso: pegar", "Pegamento peinado, pieza asentada con mazo, crucetas en cada esquina y nivel cada tres piezas.", "Pieza que suena hueca se levanta ese día, no después.", "3 mm", f4),
       ("Piso: boquilla y zócalo", "Rellenar las juntas, limpiar con esponja húmeda y pegar el zócalo al final.", "No pisar en 24 horas; cubrir con cartón hasta la entrega.", "8 cm", f5),
       ("Azulejo de pared", "Sobre repello a plomo, desde una regla a nivel. Cortes en las esquinas menos visibles.", "En la ducha, impermeabilizar la pared antes del azulejo.", "30 × 60", f6),
       ("Pintura", "Superficie seca, resanada y sellada. Dos manos, la última cuando ya no entra nadie a trabajar.", "Pintar sobre humedad: se ampolla en semanas.", "2 manos", f7),
       ("Orden de los acabados", "Cada oficio entra cuando el anterior terminó. Así nadie rompe ni mancha lo ya hecho.", "Nada se cierra sin la visita V7: cielos, azulejo ni muebles.", "9 pasos", f8)]

# ====================================================================================== F-22 puerta y cielo falso
DW, DH = 0.90, 2.10
def _dwall(v, col=OLD): v.base(-0.9, -0.9, 2.0, 0.15, -0.12, 0.0, CONC, 1.0); v.box(-0.9, 0.0, 0.0, 0.15, 0.0, 2.5, col); v.box(DW, 0.0, 2.0, 0.15, 0.0, 2.5, col); v.box(0.0, 0.0, DW, 0.15, DH, 2.5, col)
def _jamb(v, col=ACC, t=0.04): v.box(0.0, 0.0, t, 0.15, 0.0, DH, col).box(DW - t, 0.0, DW, 0.15, 0.0, DH, col).box(0.0, 0.0, DW, 0.15, DH - t, DH, col)
def d1(ax):
    v = V(); _dwall(v); v.box(-0.2, 0.0, DW + 0.2, 0.15, DH, DH + 0.2, ACC)
    v.line([(0.0, -0.01, 1.0), (DW, -0.01, 1.0)], sf.BLUE, 1.2).line([(0.45, -0.01, 0.0), (0.45, -0.01, DH)], sf.BLUE, 1.2)
    v.label("dintel sobre el vano", (0.5, 0.0, DH + 0.1), (1.0, 0.8)).label("vano libre: hoja + 2 cm\na cada lado para el marco", (DW, -0.01, 1.0), (1.4, 0.0)).label("alto medido desde el\npiso terminado", (0.45, -0.01, 0.5), (-1.5, -0.3)); v.draw(ax)
def d2(ax):
    v = V(); _dwall(v); _jamb(v)
    for z in (0.3, 1.05, 1.8):
        for x in (0.02, DW - 0.02): v.dot((x, -0.01, z), INK, 3.4)
    v.line([(-0.3, -0.5, DH), (-0.3, -0.5, 0.05)], INK, 0.7).dot((-0.3, -0.5, 0.05), ACC, 4)
    v.label("3 anclajes por lado,\ncon cuñas detrás", (DW - 0.02, -0.01, 1.8), (1.4, 0.5)).label("plomada en las dos caras\ny escuadra arriba", (-0.3, -0.5, 1.2), (-1.3, 0.2)).label("marco al ras del\nrepello terminado", (0.02, 0.0, 0.3), (-1.4, -0.6)); v.draw(ax)
def d3(ax):
    v = V(); _dwall(v); _jamb(v, "#a8834a"); v.box(0.045, -0.80, 0.085, 0.0, 0.02, DH - 0.045, ACC)
    for z in (0.25, 1.05, 1.85): v.dot((0.045, -0.02, z), INK, 4.2)
    v.label("3 bisagras de 3½\":\na 25 cm de cada extremo\ny una al centro", (0.045, -0.02, 1.85), (-1.5, 0.5)).label("holgura de 3 mm a los\nlados y arriba", (0.065, -0.4, DH - 0.045), (1.5, 0.9)).label("abajo: 1 cm (2 cm en baños,\npara que entre aire)", (0.065, -0.5, 0.02), (1.3, -0.9)); v.draw(ax)
def d4(ax):
    v = V(); _dwall(v); _jamb(v, "#a8834a"); v.box(0.045, -0.80, 0.085, 0.0, 0.02, DH - 0.045, "#e6d3b3"); v.box(0.03, -0.78, 0.10, -0.66, 0.95, 1.07, ACC); v.box(1.2, -0.7, 1.28, -0.62, 0.0, 0.06, ACC)
    v.label("chapa a 1.00 m\ndel piso", (0.065, -0.72, 1.0), (1.3, 0.8)).label("tope de piso: la manija\nno golpea la pared", (1.24, -0.66, 0.06), (1.2, -0.6)).label("sellar los 6 cantos de la hoja\nantes de colgarla", (0.065, -0.4, 1.7), (-1.6, 0.6)); v.draw(ax)
CX, CY, CZ = 3.2, 2.4, 0.0
def _ceil(v):
    v.base(-0.1, CY, CX, CY + 0.1, -0.5, 0.45, OLD, 1.0); v.base(-0.1, -0.05, 0.0, CY, -0.5, 0.45, OLD, 1.0); v.base(-0.1, -0.05, CX, CY + 0.1, 0.45, 0.55, CONC, 0.5)
def _angle(v, col=ACC): v.line([(0.01, 0.0, CZ), (0.01, CY - 0.01, CZ), (CX, CY - 0.01, CZ)], col, 2.0)
def _hang(v, col=ACC):
    for x in (0.6, 1.8, 3.0):
        for y in (0.4, 1.6): v.line([(x, y, 0.45), (x, y, CZ + 0.04)], col, 0.9)
def _grid(v, c1=ACC, c2=ACC):
    for y in (0.4, 1.6): v.line([(0.0, y, CZ + 0.04), (CX, y, CZ + 0.04)], c1, 1.8)
    for k in range(8): x = 0.2 + k * 0.4; v.line([(x, 0.0, CZ + 0.01), (x, CY, CZ + 0.01)], c2, 1.0)
def k1(ax): v = V(el=14); _ceil(v); _angle(v); v.line([(0.01, 0.0, CZ - 0.25), (0.01, CY - 0.01, CZ - 0.25), (CX, CY - 0.01, CZ - 0.25)], sf.BLUE, 0.7, (0, (4, 2))); v.label("ángulo perimetral atornillado\na cada 40 cm", (1.8, CY - 0.01, CZ), (1.0, 0.9)).label("nivel trazado con manguera\nen todas las paredes", (0.01, 1.0, CZ - 0.25), (-1.3, -0.6)).label("losa", (2.4, 0.5, 0.55), (0.9, 0.7)); v.draw(ax)
def k2(ax): v = V(el=14); _ceil(v); _angle(v, "#8c8f93"); _hang(v); _grid(v); v.label("colgantes de alambre\ngalvanizado a cada 1.20 m", (3.0, 0.4, 0.25), (1.2, 0.5)).label("canal de carga", (1.2, 0.4, CZ + 0.04), (-0.4, -1.0)).label("perfiles a cada 40 cm,\ndonde se atornilla la lámina", (2.6, 1.2, CZ + 0.01), (1.5, -0.8)); v.draw(ax)
def k3(ax):
    v = V(el=14); _ceil(v); _angle(v, "#8c8f93"); _hang(v, "#8c8f93"); _grid(v, "#8c8f93", "#8c8f93"); v.box(0.0, 0.0, 2.4, 1.2, CZ - 0.013, CZ, ACC).box(0.0, 1.2, 1.2, CY, CZ - 0.013, CZ, ACC, 0.9)
    v.label("tablayeso de ½\"; en baños\ny cocinas, resistente a humedad", (1.2, 0.0, CZ - 0.013), (0.3, -1.1)).label("tornillos a cada 30 cm,\ncabeza al ras", (2.0, 0.8, CZ - 0.013), (1.6, -0.5)).label("juntas alternadas,\ncomo ladrillo", (1.2, 1.2, CZ), (-1.6, 0.7)); v.draw(ax)
def k4(ax):
    v = V(el=14); _ceil(v); v.box(0.0, 0.0, CX, CY, CZ - 0.013, CZ, GYP); v.box(2.2, 0.3, 2.8, 0.9, CZ - 0.02, CZ - 0.013, ACC)
    for y in (1.2,): v.line([(0.0, y, CZ - 0.02), (CX, y, CZ - 0.02)], ACC, 1.6)
    for p in ((0.8, 0.6), (0.8, 1.8)): v.box(p[0] - 0.09, p[1] - 0.09, p[0] + 0.09, p[1] + 0.09, CZ - 0.025, CZ - 0.013, INK)
    v.label("cinta y tres manos de pasta\nen cada junta", (1.4, 1.2, CZ - 0.02), (-1.2, -1.0)).label("registro de 0.60 × 0.60\nbajo llaves y cajas", (2.5, 0.3, CZ - 0.02), (1.0, -1.0)).label("cada lámpara cuelga de la losa,\nno de la lámina", (0.8, 1.8, CZ - 0.02), (-1.5, 0.8)); v.draw(ax)

DOCE = [("Puerta: el vano", "Vano a plomo, con dintel, medido con el repello y el piso terminados.", "Hojas 2 cm menores que el vano de obra gris (A-21).", "0.90 × 2.10", d1),
        ("Puerta: el marco", "Marco presentado con cuñas, aplomado en las dos caras y anclado a la pared.", "Marco fuera de plomo: la puerta se abre o se cierra sola.", "3 por lado", d2),
        ("Puerta: colgar la hoja", "Tres bisagras, holguras parejas y la hoja que cierra sin rozar ni forzar.", "Puerta de baño: de MDF hidrófugo o PVC, nunca MDF común.", "3 mm", d3),
        ("Puerta: chapa y tope", "Chapa a la altura de la mano, contrachapa alineada y tope en el piso.", "Entrada del apartamento: cerradura de seguridad y mirilla (A-29).", "1.00 m", d4),
        ("Cielo: nivel y perímetro", "Marcar el nivel en todas las paredes y fijar el ángulo perimetral sobre esa línea.", "Solo después de la visita V7: instalaciones probadas y vistas.", "+2.30 / +2.45", k1),
        ("Cielo: suspensión", "Colgantes fijados a la losa, canales de carga y perfiles formando la retícula.", "Anclar a la vigueta o al concreto, nunca a la bovedilla.", "@ 1.20 m", k2),
        ("Cielo: láminas", "Láminas atornilladas a los perfiles, con las juntas alternadas y separadas 1 cm de la pared.", "Lámina común en baño o cocina se pandea con el vapor.", "½\"", k3),
        ("Cielo: juntas y registros", "Cinta y pasta en las juntas, lijado, y una tapa de registro donde haya algo que revisar.", "Sin registro, cada fuga obliga a romper el cielo.", "0.60 × 0.60", k4)]

FOOT3 = "Lo naranja es lo nuevo o lo importante de cada paso. Esquemas para ordenar el trabajo; medidas y materiales rigen en los planos citados. Los valores de práctica usual (vueltas, tiempos, holguras) se confirman con el ingeniero y con la ficha del fabricante."
def F19(pdf): sheet(pdf, "F-19", "Manual de detalle: acero y concreto, las piezas pequeñas", "ACERO Y CONCRETO: GANCHOS, AMARRES, SEPARADORES, TRASLAPES Y PRUEBAS — DETALLES EN E-01, E-11 Y F-06", STCO, FOOT3)
def F20(pdf): sheet(pdf, "F-20", "Manual de detalle: uniones de tubería", "TUBERÍA: CORTES, PEGAS, ROSCAS, SOPORTES, SIFONES Y REGISTROS — DETALLES EN H-01 A H-12", PIPE, FOOT3)
def F21(pdf): sheet(pdf, "F-21", "Manual de detalle: repello, piso, azulejo y pintura", "ACABADOS: REPELLO, PISO CERÁMICO, AZULEJO Y PINTURA — DETALLES EN A-23", FIN, FOOT3)
def F22(pdf): sheet(pdf, "F-22", "Manual de detalle: puerta y cielo falso", "CÓMO SE COLOCA UNA PUERTA (A-21 Y A-29) Y UN CIELO FALSO DE TABLAYESO (A-23)", DOCE, FOOT3)
