# -*- coding: utf-8 -*-
"""F-11 a F-14: manual de detalle paso a paso — columna, baño (tuberías), electricidad (tubos y cables), escalera y cocina."""
import math, textwrap
import sf
from dr import *
from shapely.geometry import box

INK, INK2, ACC = sf.INK, sf.INK2, sf.ACC
OLD, WOODC, STEEL, BLK = "#fbfbf9", "#c9a26a", "#3a3a3a", "#ece8df"
AF, AC, AN, EL, GND = "#1f5fa8", "#c0392b", "#7a5a1e", "#222222", "#2e7d32"

class V:
    """Viñeta 3D: prismas con sombreado + tuberías y cables como líneas encima + rótulos."""
    def __init__(s, az=-38, el=28): s.it, s.ln, s.lb, s.pt, s.bg = [], [], [], [], []; s.az, s.el = az, el
    def base(s, x0, y0, x1, y1, z0, z1, col=OLD, a=0.55): s.bg.append((box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0, z1, col, a)); return s
    def box(s, x0, y0, x1, y1, z0, z1, col=OLD, a=1.0): s.it.append((box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0, z1, col, a)); return s
    def ring(s, x0, y0, x1, y1, t, z0, z1, col=OLD, a=1.0): g = box(x0, y0, x1, y1); s.it.append((g.difference(g.buffer(-t, join_style=2)), z0, z1, col, a)); return s
    def line(s, pts, col, lw=1.5, ls="-"): s.ln.append((pts, col, lw, ls)); return s
    def dot(s, p, col, ms=3.0): s.pt.append((p, col, ms)); return s
    def label(s, t, p, d): s.lb.append((t, p, d)); return s
    def draw(s, ax):
        xs, ys = [], []; proj = sf.view(s.az, s.el)[0]
        for grp, zo in ((s.bg, 1), (s.it, 2)):
            if grp: ext, proj = sf.render(ax, grp, az=s.az, el=s.el, lw=0.3, zo=zo); xs += [ext[0], ext[1]]; ys += [ext[2], ext[3]]
        for pts, col, lw, ls in s.ln:
            P = [proj(p)[0] for p in pts]; ax.plot([p[0] for p in P], [p[1] for p in P], color=col, lw=lw, ls=ls, zorder=6, solid_capstyle="round", solid_joinstyle="round"); xs += [p[0] for p in P]; ys += [p[1] for p in P]
        for p, col, ms in s.pt: q = proj(p)[0]; ax.plot([q[0]], [q[1]], "s", ms=ms, mfc=col, mec="white", mew=0.4, zorder=7)
        for t, p, (dx, dy) in s.lb:
            q = proj(p)[0]; ax.annotate(t, q, (q[0] + dx, q[1] + dy), fontsize=4.7, ha="center", va="center", zorder=30, color=INK, arrowprops=dict(arrowstyle="-", lw=0.4, color="#333", shrinkB=0), bbox=dict(fc="white", ec="#bdbdbd", lw=0.3, pad=1.0))
            ax.plot([q[0]], [q[1]], "o", ms=1.6, color="#333", zorder=31); xs += [q[0] + dx - 0.5, q[0] + dx + 0.5]; ys.append(q[1] + dy)
        mx, my = (max(xs) - min(xs)) * 0.06 + 0.02, (max(ys) - min(ys)) * 0.06 + 0.02
        ax.set_xlim(min(xs) - mx, max(xs) + mx); ax.set_ylim(min(ys) - my, max(ys) + my)

def cell(fig, fr, x0, y0, W, H, n, title, text, care, qty, fn):
    fr.add_patch(Rectangle((x0, y0), W, H, fc="white", ec="#bdbdbd", lw=0.5))
    fr.text(x0 + 0.12, y0 + H - 0.30, str(n), fontsize=22, fontweight="bold", va="center", ha="left", color=INK)
    tw = textwrap.wrap(title, 25)
    for j, ln in enumerate(tw): fr.text(x0 + 0.50, y0 + H - 0.22 - 0.17 * j + (0.0 if len(tw) > 1 else -0.08), ln, fontsize=7.6, fontweight="bold", va="center")
    if qty:
        fr.add_patch(FancyBboxPatch((x0 + W - 1.02, y0 + H - 0.44), 0.90, 0.28, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec=INK, lw=0.9)); fr.text(x0 + W - 0.57, y0 + H - 0.30, qty, fontsize=6.4 if len(qty) < 9 else 5.0, fontweight="bold", ha="center", va="center")
    ax = fig.add_axes([(x0 + 0.05) / PW, (y0 + 0.98) / PH, (W - 0.10) / PW, (H - 1.50) / PH]); ax.axis("off"); ax.set_aspect("equal"); ax._chart = True
    fn(ax)
    yy = y0 + 0.88
    for ln in textwrap.wrap(text, 64)[:3]: fr.text(x0 + 0.12, yy, ln, fontsize=5.8, va="center"); yy -= 0.14
    yb = y0 + 0.24
    fr.add_patch(MPoly([(x0 + 0.125, yb - 0.07), (x0 + 0.295, yb - 0.07), (x0 + 0.21, yb + 0.085)], closed=True, fc="#ffd84d", ec=INK, lw=0.8)); fr.text(x0 + 0.21, yb - 0.022, "!", fontsize=6.0, fontweight="bold", ha="center", va="center")
    cw = textwrap.wrap(care, 58)[:2]
    for j, ln in enumerate(cw): fr.text(x0 + 0.36, yb + (0.065 if len(cw) > 1 else 0.0) - 0.13 * j, ln, fontsize=5.6, va="center", fontweight="bold")

def sheet(pdf, code, title, head, steps, foot):
    fig, fr = page(code, title, "Sin escala"); W, H = 3.985, 4.30
    fr.text(0.6, 10.52, head, fontsize=8.0, fontweight="bold", va="center")
    for k, (t, tx, care, q, fn) in enumerate(steps):
        cell(fig, fr, 0.55 + (k % 4) * (W + 0.035), 10.38 - (k // 4 + 1) * (H + 0.04), W, H, k + 1, t, tx, care, q, fn)
    fr.text(0.6, 1.50, foot, fontsize=5.0, va="center", color=INK2)
    save(pdf, fig)

# ====================================================================================== columna
BARS = [(x, y) for x in (-0.14, 0.14) for y in (-0.215, -0.07, 0.07, 0.215)] + [(x, y) for y in (-0.215, 0.215) for x in (-0.047, 0.047)]
def _col_base(v): v.box(-0.75, -0.85, 0.75, 0.85, -0.25, 0.0, "#e9e6df")
def _bars(v, z0, z1, col=STEEL, d=0.0, t=0.013):
    for x, y in BARS: v.box(x + d - t, y + d - t, x + d + t, y + d + t, z0, z1, col)
def _stirrups(v, zs, col=STEEL):
    for z in zs: v.ring(-0.17, -0.245, 0.17, 0.245, 0.014, z, z + 0.016, col)
def _form(v, z1=2.5, a=1.0, front=True):
    v.box(-0.24, 0.275, 0.24, 0.30, 0.0, z1, WOODC, a); v.box(-0.225, -0.275, -0.20, 0.275, 0.0, z1, WOODC, a)
    if front: v.box(-0.24, -0.30, 0.24, -0.275, 0.0, z1, WOODC, 0.35); v.box(0.20, -0.275, 0.225, 0.275, 0.0, z1, WOODC, 0.35)
    for z in (0.25, 0.85, 1.45, 2.05): v.ring(-0.29, -0.35, 0.29, 0.35, 0.045, z, z + 0.07, ACC if a == 1.0 and front else "#8c8f93")
def c1(ax): v = V(); _col_base(v); _bars(v, 0.0, 1.9, ACC); v.label("12 arranques #7\nhasta media altura", (0.14, -0.215, 1.6), (1.1, 0.5)).label("picar y lavar\nla junta", (0.0, -0.4, 0.0), (-1.0, -0.5)); v.draw(ax)
def c2(ax): v = V(); _col_base(v); _bars(v, 0.0, 1.9); _bars(v, 0.9, 4.0, ACC, d=0.028); _stirrups(v, [0.03 + 0.03 * k for k in range(10)], ACC); v.label("traslape 1.00 m\nen la mitad de la altura", (0.17, -0.19, 1.4), (1.3, 0.3)).label("estribos apilados\nabajo", (0.17, -0.245, 0.2), (1.1, -0.5)); v.draw(ax)
def c3(ax): v = V(); _col_base(v); _bars(v, 0.0, 1.9); _bars(v, 0.9, 4.0, d=0.028); _stirrups(v, [0.05 + 0.2 * k for k in range(15)], ACC); v.label("estribo #4 a cada 10 cm\nen toda la altura", (0.17, -0.245, 2.25), (1.3, 0.4)).label("ganchos de 135°,\nalternando la esquina", (0.17, -0.245, 1.05), (1.3, -0.2)); v.draw(ax)
def c4(ax):
    v = V(); _col_base(v); _bars(v, 0.0, 1.9); _bars(v, 0.9, 4.0, d=0.028); _stirrups(v, [0.05 + 0.2 * k for k in range(15)])
    for z in (0.4, 1.4, 2.4): v.box(0.17, -0.03, 0.20, 0.03, z, z + 0.06, ACC); v.box(-0.03, -0.275, 0.03, -0.245, z, z + 0.06, ACC)
    v.line([(0.45, -0.5, 3.4), (0.45, -0.5, 0.05)], INK, 0.7).dot((0.45, -0.5, 0.05), ACC, 4).label("separadores:\nrecubrimiento de 4 cm", (0.2, 0.0, 1.43), (1.3, 0.6)).label("plomada en\ndos caras", (0.45, -0.5, 1.8), (1.2, -0.6)); v.draw(ax)
def c5(ax): v = V(); _col_base(v); _bars(v, 0.0, 1.9); _bars(v, 0.9, 4.0, d=0.028); _stirrups(v, [0.05 + 0.2 * k for k in range(15)]); _form(v); v.label("tableros aceitados,\njuntas selladas", (0.225, 0.0, 1.8), (1.3, 0.5)).label("yugos a cada 60 cm\n(más juntos abajo)", (0.29, -0.2, 0.3), (1.3, -0.3)); v.draw(ax)
def c6(ax):
    v = V(); _col_base(v); _bars(v, 2.5, 4.0, d=0.028); _form(v, a=0.999, front=False); v.box(-0.24, -0.30, 0.24, -0.275, 0.0, 2.5, WOODC); v.box(0.20, -0.275, 0.225, 0.275, 0.0, 2.5, WOODC)
    for z in (0.25, 0.85, 1.45, 2.05): v.ring(-0.29, -0.35, 0.29, 0.35, 0.045, z, z + 0.07, "#8c8f93")
    v.line([(0.23, 0.0, 2.0), (1.5, 0.0, 0.0)], ACC, 2.0).line([(0.0, -0.31, 2.0), (0.0, -1.6, 0.0)], ACC, 2.0).box(1.42, -0.1, 1.62, 0.1, 0.0, 0.08, WOODC).box(-0.1, -1.7, 0.1, -1.5, 0.0, 0.08, WOODC)
    v.label("puntales en dos\ndirecciones", (0.9, 0.0, 0.95), (1.2, 0.8)).label("revisar el plomo\ndespués de apuntalar", (0.225, -0.29, 2.5), (-1.3, 0.5)); v.draw(ax)
def c7(ax):
    v = V(); _col_base(v); v.box(-0.2, -0.275, 0.2, 0.275, 0.0, 1.5, ACC); _bars(v, 1.5, 4.0, d=0.0); _form(v, a=0.999)
    v.line([(0.0, 0.0, 1.6), (0.0, 0.0, 3.0), (0.9, -0.6, 3.3), (1.3, -0.9, 1.2)], INK, 1.6).label("vibrador: entra y sale\nvertical, sin tocar el acero", (0.9, -0.6, 3.3), (0.9, 0.5)).label("capas de 50 cm", (0.2, -0.275, 1.2), (1.3, -0.4)); v.draw(ax)
def c8(ax):
    v = V(); _col_base(v); v.box(-0.2, -0.275, 0.2, 0.275, 0.0, 2.48, OLD); _bars(v, 2.48, 3.5)
    v.box(-0.9, 0.5, -0.86, 1.1, 0.0, 1.6, WOODC).box(-0.9, 0.5, -0.3, 0.54, 0.0, 1.6, WOODC)
    v.label("llega hasta 2 cm\nbajo la viga", (0.2, -0.275, 2.48), (1.3, 0.3)).label("mojar o cubrir\n7 días", (0.2, 0.0, 1.2), (1.3, -0.4)).label("tableros limpios\npara el siguiente", (-0.6, 0.52, 1.6), (-0.9, 0.8)); v.draw(ax)

COL = [("Arranques listos", "Las 12 varillas #7 que salen del pedestal, limpias y derechas. Picar la superficie del concreto viejo y lavarla.", "Varilla doblada u oxidada en escamas: avisar, no enderezar con calor.", "12 #7", c1),
       ("Estribos y varillas", "Meter primero todos los estribos; luego amarrar las varillas nuevas a los arranques con 1.00 m de traslape.", "El traslape va en la mitad de la altura, nunca junto al nudo.", "1.00 m", c2),
       ("Subir los estribos", "Marcar la varilla a cada 10 cm y amarrar cada estribo en las cuatro esquinas con alambre.", "Ganchos de 135° hacia adentro; a 90° no sirve en zona sísmica.", "#4 @ 10", c3),
       ("Separadores y plomo", "Dados de mortero o separadores plásticos en las cuatro caras, a tres alturas. Aplomar la canasta.", "Sin separadores el acero queda pegado al molde y se oxida.", "4 cm", c4),
       ("Cerrar el molde", "Cuatro tableros limpios y aceitados, con yugos que no dejen abrir el molde. Sellar las juntas.", "Dejar una ventana abajo para limpiar antes de colar.", "0.40 × 0.55", c5),
       ("Apuntalar y aplomar", "Puntales inclinados en dos direcciones, clavados a estacas o al piso. Revisar el plomo otra vez.", "Punto de espera: el ingeniero revisa antes de colar (visita V3).", "V3", c6),
       ("Colar en capas", "Capas de 50 cm, vibrando cada una. Golpear el molde por fuera con mazo de hule.", "No agregar agua al concreto. No soltarlo desde más de 1.50 m.", "f'c 210", c7),
       ("Desencofrar y curar", "Quitar los tableros a las 24 h, sin palanquear contra el concreto. Curar de inmediato.", "Hormigueros o varilla vista: no resanar sin que lo vea el ingeniero.", "24 h", c8)]

# ====================================================================================== baño
def _bath(v, walls=True, wc=BLK, floor="#e9e6df", tile=None):
    v.base(-0.1, -0.05, 2.3, 1.7, -0.25, 0.0, floor, 1.0)
    if walls:
        v.base(-0.1, 1.6, 2.3, 1.7, 0.0, 2.3, wc); v.base(-0.1, -0.05, 0.0, 1.6, 0.0, 2.3, wc)
        if tile: v.box(0.0, 1.585, 1.42, 1.6, 0.0, 1.2, tile); v.box(1.42, 1.585, 2.3, 1.6, 0.0, 2.1, tile); v.box(0.0, 0.0, 0.015, 1.6, 0.0, 1.2, tile); v.box(0.0, 0.0, 2.3, 1.585, 0.0, 0.012, "#dbe6ec")
def _drains(v, c=AN, ls="-"):
    v.line([(0.15, 1.45, 2.6), (0.15, 1.45, -0.9)], c, 2.6, ls).line([(1.15, 1.25, 0.05), (1.15, 1.25, -0.38), (0.15, 1.45, -0.44)], c, 2.2, ls)
    v.line([(0.45, 1.55, 0.50), (0.45, 1.55, -0.36), (0.15, 1.45, -0.40)], c, 1.4, ls).line([(1.85, 0.8, 0.0), (1.85, 0.8, -0.33), (1.15, 1.25, -0.38)], c, 1.6, ls)
def _water(v, ls="-"):
    v.line([(2.3, 1.55, 2.2), (0.3, 1.55, 2.2)], AF, 1.5, ls).line([(2.3, 1.50, 2.08), (0.25, 1.50, 2.08)], AC, 1.5, ls)
    for x, z in ((0.55, 0.55), (0.90, 0.20), (1.95, 1.10)): v.line([(x, 1.55, 2.2), (x, 1.55, z)], AF, 1.5, ls).dot((x, 1.55, z), AF)
    for x, z in ((0.35, 0.55), (1.75, 1.10)): v.line([(x, 1.50, 2.08), (x, 1.50, z)], AC, 1.5, ls).dot((x, 1.50, z), AC)
def _elec(v, c=EL):
    v.line([(1.1, 0.8, 2.3), (1.1, 1.55, 2.3), (0.75, 1.55, 2.3), (0.75, 1.55, 1.10)], c, 1.1).line([(0.75, 1.55, 1.95), (0.45, 1.55, 1.95)], c, 1.1).line([(1.1, 0.8, 2.3), (0.05, 0.8, 2.3), (0.05, 0.3, 2.3), (0.05, 0.3, 1.20)], c, 1.1)
    for p in ((1.1, 0.8, 2.3), (0.75, 1.55, 1.10), (0.45, 1.55, 1.95), (0.05, 0.3, 1.20)): v.dot(p, c, 3.6)
def b1(ax): v = V(); _bath(v, walls=False); _drains(v); v.label("inodoro Ø 4\"", (1.15, 1.25, 0.05), (0.2, 1.0)).label("coladera de ducha Ø 2\"", (1.85, 0.8, 0.0), (0.9, 0.7)).label("lavamanos Ø 1½\"", (0.45, 1.55, 0.5), (-1.0, 0.7)).label("bajante Ø 4\" con\nventilación a la azotea", (0.15, 1.45, 2.0), (-1.1, 0.2)).label("ramales con 2 %\nhacia el bajante", (0.6, 1.36, -0.41), (0.3, -0.9)); v.draw(ax)
def b2(ax):
    v = V(); _bath(v); _drains(v, "#b9a98a", (0, (3, 2)))
    for p, t, d in (((0.45, 1.6, 0.55), "0.55", (-0.3, 0.6)), ((0.90, 1.6, 0.20), "0.20", (0.1, 0.9)), ((1.85, 1.6, 1.10), "1.10", (0.5, 0.6)), ((1.85, 1.6, 2.00), "2.00", (0.8, 0.3))): v.dot(p, ACC, 4).label(t, p, d)
    v.label("nivel de piso terminado\nmarcado en los 4 muros", (0.0, 0.8, 1.0), (-1.1, -0.5)); v.draw(ax)
def b3(ax): v = V(); _bath(v); _water(v); v.label("agua fría (azul)\nPVC Ø ½\"", (1.4, 1.55, 2.2), (0.6, 0.7)).label("agua caliente (roja)\nCPVC Ø ½\"", (1.2, 1.50, 2.08), (-0.9, 0.9)).label("ducha 1.10", (1.95, 1.55, 1.10), (0.9, 0.0)).label("inodoro 0.20", (0.90, 1.55, 0.20), (0.4, -0.9)).label("lavamanos 0.55:\ncaliente a la izquierda", (0.35, 1.50, 0.55), (-1.1, -0.2)); v.draw(ax)
def b4(ax):
    v = V(); _bath(v); _water(v)
    for p in ((0.55, 1.55, 0.55), (0.90, 1.55, 0.20), (1.95, 1.55, 1.10), (0.35, 1.50, 0.55), (1.75, 1.50, 1.10)): v.dot(p, ACC, 4.5)
    v.box(2.05, 1.35, 2.2, 1.5, 1.55, 1.7, ACC).label("bomba de prueba\ny manómetro", (2.12, 1.42, 1.7), (0.8, 0.7)).label("todas las salidas\ncon tapón", (0.90, 1.55, 0.20), (0.3, -0.9)).label("revisar cada unión:\nni una gota", (0.3, 1.55, 2.2), (-1.0, 0.5)); v.draw(ax)
def b5(ax): v = V(); _bath(v); _water(v, (0, (2, 2))); _elec(v); v.label("caja octogonal\nen el cielo", (1.1, 0.8, 2.3), (0.9, 0.8)).label("toma GFCI 1.10", (0.75, 1.55, 1.10), (0.9, -0.2)).label("aplique 1.95", (0.45, 1.55, 1.95), (-0.8, 0.7)).label("interruptor 1.20,\njunto a la puerta", (0.05, 0.3, 1.20), (-1.1, -0.4)); v.draw(ax)
def b6(ax):
    v = V(); _bath(v, wc=OLD, floor="#e9e6df")
    for a, b_ in (((0.3, 0.3, 0.02), (1.6, 0.75, 0.02)), ((2.1, 1.4, 0.02), (1.95, 0.9, 0.02)), ((1.0, 1.4, 0.02), (1.7, 0.9, 0.02))): v.line([a, b_], ACC, 1.2)
    v.dot((1.85, 0.8, 0.02), ACC, 5); 
    for p in ((0.55, 1.6, 0.55), (0.35, 1.6, 0.55), (0.90, 1.6, 0.20), (1.95, 1.6, 1.10), (1.75, 1.6, 1.10)): v.dot(p, "#555", 3)
    v.label("piso con 1.5 %\nhacia la coladera", (1.2, 0.6, 0.02), (0.2, -1.0)).label("salidas 2 cm fuera\ndel repello", (1.95, 1.6, 1.10), (0.8, 0.5)).label("repello a plomo\ny a escuadra", (0.0, 0.8, 1.5), (-1.1, 0.2)); v.draw(ax)
def b7(ax): v = V(); _bath(v, wc=OLD, tile="#dfe9ee"); v.box(-0.1, -0.05, 2.3, 1.7, 2.3, 2.32, ACC, 0.30); v.label("azulejo hasta 1.20\n(2.10 en la ducha)", (1.9, 1.585, 1.8), (0.8, 0.8)).label("piso antideslizante\n30 × 30", (1.0, 0.5, 0.012), (0.3, -1.0)).label("cielo falso resistente\na la humedad", (0.4, 0.3, 2.32), (-1.0, 0.6)); v.draw(ax)
def b8(ax):
    v = V(); _bath(v, wc=OLD, tile="#dfe9ee")
    v.box(0.2, 1.15, 0.72, 1.585, 0.10, 0.80, "#e6d3b3").box(0.18, 1.12, 0.74, 1.585, 0.80, 0.86, ACC).box(0.25, 1.57, 0.67, 1.585, 1.05, 1.80, "#cfe3ef")
    v.box(0.97, 1.40, 1.33, 1.585, 0.38, 0.78, ACC).box(0.99, 0.92, 1.31, 1.42, 0.0, 0.40, ACC)
    v.box(1.42, 0.0, 1.44, 1.585, 0.0, 1.9, "#cfe3ef", 0.35).line([(1.85, 1.585, 1.17), (1.85, 1.585, 2.0), (1.85, 1.42, 2.0)], "#555", 1.6).dot((1.85, 1.585, 1.10), ACC, 4.5)
    v.label("lavamanos con mueble\ny espejo", (0.46, 1.12, 0.86), (-1.0, -0.2)).label("inodoro: sello de cera\ny dos anclas", (1.15, 0.92, 0.2), (0.2, -1.0)).label("mezcladora y regadera", (1.85, 1.585, 1.6), (0.9, 0.6)); v.draw(ax)

BATH = [("Drenajes bajo la losa", "Antes de colar la losa: bajante, ramales con pendiente y las tres salidas del baño, tapadas.", "Probar llenando con agua (3 m de columna, 15 min) antes de colar.", "2 %", b1),
        ("Muros y alturas", "Con los muros arriba, marcar el nivel de piso terminado y la altura de cada salida.", "Todas las alturas se miden desde el piso terminado, no desde la losa.", "H-11", b2),
        ("Agua fría y caliente", "Tubería por el cielo y bajadas verticales por la pared. Una llave de paso para todo el baño.", "Bajadas rectas: nunca ranurar el bloque en diagonal.", "Ø ½\"", b3),
        ("Prueba de presión", "Tapar las salidas, llenar, sacar el aire y subir a 150 psi. Esperar 2 horas.", "Si la aguja baja, hay fuga: reparar y repetir. Sin prueba no se repella.", "150 psi", b4),
        ("Tubos y cajas eléctricas", "Tubo desde la caja del cielo hasta cada caja de pared. Todavía sin cables.", "Toma con GFCI y a más de 0.60 m de la ducha.", "4 cajas", b5),
        ("Repello y pendiente", "Repellar con las salidas tapadas. Mortero de piso con caída hacia la coladera.", "Echar un balde de agua: tiene que irse sola a la coladera.", "1.5 %", b6),
        ("Azulejo, piso y cielo", "Azulejo de abajo hacia arriba, piso desde el centro, cielo falso al final.", "Cerrar el cielo solo después de la visita V7 del ingeniero.", "V7", b7),
        ("Artefactos", "Inodoro, lavamanos con mueble, mezcladora, regadera, espejo y accesorios. Sellar con silicón.", "Abrir la llave y revisar cada conexión con papel seco.", "listo", b8)]

# ====================================================================================== electricidad
def e1(ax):
    v = V(); v.box(0, 0, 2.6, 2.0, -0.04, 0.0, WOODC)
    for y in (0.3, 1.0, 1.7): v.box(0, y - 0.06, 2.6, y + 0.06, 0.0, 0.06, "#9c9c9c")
    v.box(1.2, 0.58, 1.34, 0.72, 0.0, 0.10, ACC).line([(1.27, 0.65, 0.09), (2.6, 0.65, 0.09)], EL, 1.4).line([(1.27, 0.65, 0.09), (1.27, 2.0, 0.09)], EL, 1.4).line([(1.27, 0.65, 0.09), (0.0, 0.65, 0.09)], EL, 1.4)
    v.label("caja octogonal clavada\nal molde, rellena de papel", (1.27, 0.65, 0.1), (0.6, 0.9)).label("tubo Ø ½\" amarrado,\nsin aplastar", (2.2, 0.65, 0.09), (0.7, -0.6)).label("viguetas", (0.5, 1.7, 0.06), (-0.9, 0.5)); v.draw(ax)
def _wall(v, w=2.6, h=2.5): v.base(0, 0.0, w, 0.15, 0.0, h, BLK); v.base(-0.1, -0.9, w + 0.1, 0.15, -0.15, 0.0, "#e9e6df", 1.0)
def e2(ax):
    v = V(); _wall(v)
    for x, z in ((0.5, 1.20), (1.7, 0.30)): v.line([(x, -0.01, 2.5), (x, -0.01, z)], EL, 1.4).box(x - 0.055, -0.03, x + 0.055, 0.0, z - 0.05, z + 0.05, ACC)
    v.line([(0.5, -0.01, 2.5), (1.7, -0.01, 2.5)], EL, 1.4, (0, (3, 2))).label("interruptor 1.20", (0.5, -0.03, 1.2), (-0.9, 0.2)).label("toma 0.30", (1.7, -0.03, 0.3), (0.8, -0.3)).label("baja vertical por la\ncelda del bloque", (1.7, -0.01, 1.6), (0.9, 0.4)).label("caja al ras del\nrepello terminado", (0.5, -0.03, 1.15), (-0.9, -0.6)); v.draw(ax)
def e3(ax):
    v = V(); _wall(v); v.box(1.12, -0.02, 1.48, 0.0, 1.25, 1.75, ACC)
    for x in (1.2, 1.3, 1.4): v.line([(x, -0.01, 1.75), (x, -0.01, 2.5)], EL, 1.3)
    v.line([(1.3, -0.01, 1.25), (1.3, -0.01, 0.0), (1.3, -0.6, -0.05)], EL, 2.2).label("gabinete empotrado,\ncentro a 1.50", (1.48, -0.02, 1.5), (0.9, 0.2)).label("tubos de circuitos\nal cielo", (1.3, -0.01, 2.2), (-0.9, 0.5)).label("alimentador Ø 1½\"\ndesde el medidor", (1.3, -0.3, -0.03), (0.9, -0.5)); v.draw(ax)
def e4(ax):
    v = V(); _wall(v); v.line([(1.3, -0.01, 2.5), (1.3, -0.01, 1.2)], EL, 2.2).box(1.24, -0.03, 1.36, 0.0, 1.14, 1.26, "#d9d9d9")
    for dx, c in ((-0.03, "#111111"), (0.0, "#f2f2f2"), (0.03, GND)): v.line([(1.3 + dx, -0.03, 1.2), (1.3 + dx * 5, -0.35, 1.05 + abs(dx) * 2), (1.3 + dx * 9, -0.55, 0.85)], c, 1.8)
    v.line([(1.3, -0.01, 2.5), (1.3, -0.5, 2.9), (0.6, -0.8, 2.6)], "#8c8f93", 1.0, (0, (2, 1.5)))
    v.label("fase: negro o rojo", (1.15, -0.35, 1.11), (-1.0, 0.3)).label("neutro: blanco", (1.3, -0.35, 1.05), (0.1, -0.8)).label("tierra: verde", (1.45, -0.35, 1.11), (1.0, 0.1)).label("guía de acero para\njalar los cables", (0.9, -0.65, 2.75), (-0.9, 0.5)); v.draw(ax)
def _wire(ax, pts, c, lw=2.6):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#444", lw=lw + 0.9, solid_capstyle="round", zorder=4); ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, solid_capstyle="round", zorder=5)
def _t(ax, x, y, t, **k): ax.text(x, y, t, fontsize=k.pop("fs", 4.8), ha=k.pop("ha", "center"), va="center", zorder=9, **k)
def e5(ax):
    ax.add_patch(FancyBboxPatch((1, 1), 6, 4, boxstyle="round,pad=0,rounding_size=0.3", fc="#eeeeee", ec=INK, lw=1.0)); ax.set_xlim(-0.5, 8.5); ax.set_ylim(-0.6, 6.4)
    for k, (c, y) in enumerate((("#111111", 4.2), ("#f7f7f7", 3.0), (GND, 1.8))):
        _wire(ax, [(-0.4, y), (2.6, y), (3.6, y - 0.15)], c); _wire(ax, [(8.4, y), (5.4, y), (4.4, y - 0.15)], c); _wire(ax, [(4.0, 6.3), (4.0, y + 0.5), (4.0, y - 0.1)], c, 2.0)
        ax.add_patch(MPoly([(3.45, y - 0.55), (4.55, y - 0.55), (4.0, y + 0.25)], closed=True, fc=ACC, ec=INK, lw=0.6, zorder=6))
    _t(ax, 1.75, 4.72, "caja", color=INK2); _t(ax, 6.6, 4.55, "fase"); _t(ax, 6.6, 3.35, "neutro"); _t(ax, 6.6, 2.15, "tierra"); _t(ax, 4.0, 0.45, "conector de rosca del tamaño del cable")
    ax.annotate("", (2.6, 0.0), (1.0, 0.0), arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=INK, mutation_scale=6)); _t(ax, 1.8, -0.35, "colas de 15 cm")
def e6(ax):
    ax.set_xlim(-1.5, 9.5); ax.set_ylim(-0.6, 6.4)
    ax.add_patch(FancyBboxPatch((2.8, 0.6), 2.4, 5.0, boxstyle="round,pad=0,rounding_size=0.25", fc="#f4f1e8", ec=INK, lw=1.0))
    for y in (4.4, 3.4): ax.add_patch(Circle((5.2, y), 0.22, fc="#d4a52a", ec=INK, lw=0.6, zorder=6)); ax.add_patch(Circle((2.8, y), 0.22, fc="#c9cdd1", ec=INK, lw=0.6, zorder=6))
    ax.add_patch(Circle((4.0, 1.0), 0.24, fc=GND, ec=INK, lw=0.6, zorder=6))
    _wire(ax, [(9.3, 5.6), (7.0, 4.4), (5.3, 4.4)], "#111111"); _wire(ax, [(-1.3, 5.6), (1.0, 4.4), (2.7, 4.4)], "#f7f7f7"); _wire(ax, [(4.0, -0.5), (4.0, 0.9)], GND)
    _t(ax, 7.4, 3.6, "FASE (negro)\nal tornillo dorado"); _t(ax, 0.6, 3.6, "NEUTRO (blanco)\nal tornillo plateado"); _t(ax, 6.2, 0.6, "TIERRA (verde)\nal tornillo verde"); _t(ax, 4.0, 5.9, "toma vista por detrás", color=INK2)
    _t(ax, 0.6, 1.6, "GFCI: la línea que\nllega va en LINE;\nlo que sigue, en LOAD", fs=4.4, color="#9a3d12")
def e7(ax):
    ax.set_xlim(-0.5, 8.5); ax.set_ylim(-0.4, 6.6)
    ax.add_patch(Rectangle((1.5, 0.2), 5.0, 6.0, fc="#f1f1f1", ec=INK, lw=1.0)); ax.add_patch(Rectangle((3.5, 5.2), 1.0, 0.7, fc="#333", ec="none")); _t(ax, 4.0, 5.55, "100 A", color="white", fs=4.4)
    ax.plot([3.8, 3.8], [5.2, 1.6], color=ACC, lw=2.6); ax.plot([4.2, 4.2], [5.2, 1.6], color="#111", lw=2.6)
    for k in range(6):
        y = 4.7 - k * 0.55
        ax.add_patch(Rectangle((2.7, y - 0.2), 0.95, 0.4, fc="#555", ec="white", lw=0.4)); ax.add_patch(Rectangle((4.35, y - 0.2), 0.95, 0.4, fc="#555", ec="white", lw=0.4))
        _wire(ax, [(2.7, y), (2.0, y), (2.0, 6.4)], "#111111" if k % 2 else "#b3261e", 1.0); _wire(ax, [(5.3, y), (6.0, y), (6.0, 6.4)], "#b3261e" if k % 2 else "#111111", 1.0)
    ax.add_patch(Rectangle((1.8, 0.5), 1.9, 0.35, fc="#dfe6ee", ec=INK, lw=0.5)); ax.add_patch(Rectangle((4.3, 0.5), 1.9, 0.35, fc="#dcebd9", ec=INK, lw=0.5)); _t(ax, 2.75, 0.67, "neutros", fs=4.2); _t(ax, 5.25, 0.67, "tierras", fs=4.2)
    _wire(ax, [(2.3, 0.85), (2.3, 1.2), (1.75, 1.2), (1.75, 6.4)], "#f7f7f7", 1.0); _wire(ax, [(5.7, 0.85), (5.7, 1.2), (6.25, 1.2), (6.25, 6.4)], GND, 1.0)
    _t(ax, 7.4, 3.4, "cables peinados\ny amarrados", fs=4.4); _t(ax, 0.55, 3.4, "cada interruptor\ncon su rótulo", fs=4.4); _t(ax, 4.0, -0.15, "neutro y tierra en barras separadas", fs=4.4)
def e8(ax):
    ax.set_xlim(0, 9); ax.set_ylim(0, 6.6)
    rows = [("1", "Continuidad", "cada circuito, con el tablero apagado"), ("2", "Aislamiento", "megóhmetro entre fase, neutro y tierra: ≥ 1 MΩ"), ("3", "Polaridad", "probador en cada toma: fase, neutro y tierra en su lugar"),
            ("4", "GFCI", "botón de prueba: debe dispararse y cortar"), ("5", "Tierra", "resistencia de la malla ≤ 10 Ω (EL-13)"), ("6", "Carga", "encender todo y medir amperios por fase")]
    for k, (n, a, b_) in enumerate(rows):
        y = 5.9 - k * 1.0; ax.add_patch(Rectangle((0.3, y - 0.26), 0.52, 0.52, fc="white", ec=ACC, lw=1.1)); ax.plot([0.42, 0.52, 0.72], [y, y - 0.12, y + 0.14], color=ACC, lw=1.1)
        ax.text(1.1, y + 0.14, a, fontsize=6.0, fontweight="bold", va="center"); ax.text(1.1, y - 0.2, b_, fontsize=4.8, va="center", color=INK2)

ELEC = [("Tubo en la losa", "Antes de colar: cajas octogonales fijadas al molde y tubo amarrado sobre las viguetas, bajo la malla.", "Tapar las bocas de los tubos: si entra concreto, se pierde el tubo.", "Ø ½\"", e1),
        ("Bajadas y cajas", "Del cielo a cada caja, vertical, por la celda del bloque. Tubo de ¾\" para cocina, calentador, secadora y aire.", "Máximo dos curvas de 90° entre caja y caja, o el cable no pasa.", "4 × 2", e2),
        ("Tablero", "Gabinete empotrado con el centro a 1.50 m. Tubos de circuitos hacia arriba, alimentador desde abajo.", "Nada de tubería de agua encima ni al lado del tablero.", "24 esp.", e3),
        ("Pasar los cables", "Con todo repellado y los tubos limpios. Un color por función, sin empalmes dentro del tubo.", "#12 general, #10 secadora, #8 cocina y calentador (#6 en el apto. C), #2 alimentador.", "THHN", e4),
        ("Empalmes", "Solo dentro de las cajas, con conector. Dejar 15 cm de cable libre en cada caja.", "Nunca un empalme con solo cinta, ni dentro de un tubo.", "15 cm", e5),
        ("Conectar tomas", "Pelar 2 cm, gancho en sentido del reloj bajo el tornillo y apretar firme.", "Fase y neutro cambiados: la toma funciona, pero es peligrosa.", "20 A", e6),
        ("Armar el tablero", "Un circuito por interruptor, fases alternadas, cables peinados y directorio en la puerta.", "Neutro y tierra separados en el tablero; se unen solo en el medidor.", "EL-14", e7),
        ("Probar antes de energizar", "Seis pruebas, en este orden. Anotar los resultados en la bitácora.", "Si una prueba falla, no se energiza ese circuito.", "6 pruebas", e8)]

# ====================================================================================== escalera y cocina
R_, H_ = 0.1765, 0.28
def _swall(v): v.base(0.0, 1.25, 8 * H_ + 0.3, 1.40, 0.0, 9 * R_ + 0.9, BLK); v.base(-0.4, -0.2, 8 * H_ + 1.3, 1.40, -0.2, 0.0, "#e9e6df", 1.0)
def _steps(v, col, n=8):
    for k in range(n): v.box(k * H_, 0.0, (k + 1) * H_, 1.25, max(0.0, (k - 0.7) * R_), (k + 1) * R_, col)
def s1(ax):
    v = V(); _swall(v); pts = [(0, 1.24, 0)]
    for k in range(8): pts += [(k * H_, 1.24, (k + 1) * R_), ((k + 1) * H_, 1.24, (k + 1) * R_)]
    v.line(pts, ACC, 1.6).label("huella 0.28", (4.5 * H_, 1.24, 5 * R_), (0.2, 1.0)).label("contrahuella 0.1765\n(17 iguales por piso)", (2 * H_, 1.24, 2.5 * R_), (-1.0, 0.8)).label("muro central", (2.3, 1.25, 2.0), (0.9, 0.4)); v.draw(ax)
def s2(ax):
    v = V(); _swall(v)
    for k in range(8): v.box(k * H_, 0.0, (k + 1) * H_, 1.25, max(0.0, (k - 0.9) * R_), max(0.02, (k - 0.7) * R_), ACC)
    for x in (0.7, 1.4, 2.1):
        for y in (0.2, 1.05): v.box(x - 0.04, y - 0.04, x + 0.04, y + 0.04, 0.0, max(0.05, (x / H_ - 0.9) * R_), WOODC)
    v.label("fondo inclinado\nsobre puntales", (1.4, 0.0, 0.55), (0.3, -1.0)).label("puntales con\narrastre y cuñas", (2.1, 0.2, 0.3), (1.0, -0.4)); v.draw(ax)
def s3(ax):
    v = V(); _swall(v)
    for k in range(8): v.box(k * H_, 0.0, (k + 1) * H_, 1.25, max(0.0, (k - 0.9) * R_), max(0.02, (k - 0.7) * R_), WOODC)
    for y in (0.1, 0.35, 0.6, 0.85, 1.1): v.line([(0.0, y, 0.05), (8 * H_, y, 7.4 * R_)], STEEL, 1.1)
    for k in range(0, 9, 2): x = k * H_; v.line([(x, 0.05, max(0.05, (k - 0.6) * R_)), (x, 1.2, max(0.05, (k - 0.6) * R_))], STEEL, 0.8)
    for k in range(8): v.box((k + 1) * H_ - 0.02, 0.0, (k + 1) * H_, 1.25, (k + 0.2) * R_, (k + 1) * R_, ACC)
    v.label("#4 a cada 15 cm,\nacero principal", (1.2, 0.1, 0.7), (0.3, -1.1)).label("#3 a cada 20 cm,\natravesado", (1.68, 0.6, 0.9), (1.2, -0.3)).label("tabicas: una por\ncontrahuella", (5 * H_, 0.0, 4.6 * R_), (1.1, 0.6)); v.draw(ax)
def s4(ax):
    v = V(); _swall(v); _steps(v, ACC); v.box(8 * H_, 0.0, 8 * H_ + 1.25, 1.25, 8 * R_ - 0.15, 8 * R_ + R_, OLD)
    v.line([(0.3, -0.1, 0.1), (2.0, -0.1, 1.2)], sf.BLUE, 1.2).label("colar de abajo\nhacia arriba", (1.2, -0.1, 0.7), (0.3, -1.0)).label("descanso", (8 * H_ + 0.6, 0.6, 9 * R_), (0.9, 0.6)).label("nariz protegida\ny curado 7 días", (3 * H_, 0.0, 3 * R_), (-1.1, 0.7)); v.draw(ax)
def _kit(v, tile=False):
    v.base(-0.1, -0.1, 3.2, 1.3, -0.2, 0.0, "#e9e6df", 1.0); v.base(-0.1, 1.2, 3.2, 1.3, 0.0, 2.45, OLD); v.base(-0.1, -0.1, 0.0, 1.2, 0.0, 2.45, OLD)
    if tile: v.box(0.0, 1.185, 2.3, 1.2, 0.90, 1.48, "#dfe9ee")
def k1(ax):
    v = V(); _kit(v)
    for p, c, t, d in (((0.75, 1.19, 0.55), AC, None, None), ((0.95, 1.19, 0.55), AF, "agua 0.55", (-0.6, -1.0)), ((0.85, 1.19, 0.45), AN, "desagüe 0.45", (1.0, -1.1)), ((0.3, 1.19, 1.10), EL, "tomas GFCI 1.10", (-0.9, 0.6)), ((1.4, 1.19, 1.10), EL, None, None),
                       ((1.85, 1.19, 0.15), ACC, "240 V de cocina 0.15", (1.0, -0.6)), ((1.85, 1.19, 1.90), EL, "campana 1.90", (0.3, 0.8)), ((2.7, 1.19, 1.00), EL, "refrigeradora 1.00", (1.0, 0.3))):
        v.dot(p, c, 4.2)
        if t: v.label(t, p, d)
    v.draw(ax)
def k2(ax): v = V(); _kit(v, tile=True); v.label("salpicadero de azulejo\nde 0.90 a 1.48", (1.2, 1.185, 1.2), (0.3, 1.0)).label("repello a plomo:\nel mueble no perdona", (0.0, 0.5, 1.6), (-1.1, 0.2)); v.draw(ax)
def k3(ax):
    v = V(); _kit(v, tile=True); v.box(0.0, 0.6, 1.45, 1.185, 0.10, 0.86, "#e6d3b3").box(0.0, 0.62, 1.45, 1.185, 0.0, 0.10, "#666").box(0.0, 0.58, 2.25, 1.185, 0.86, 0.90, ACC).box(0.0, 0.85, 1.45, 1.185, 1.50, 2.20, "#e6d3b3")
    v.label("cubierta a 0.90,\nnivelada", (1.0, 0.58, 0.9), (0.2, -1.0)).label("muebles altos con\ntaquete a cada 40 cm", (0.7, 0.85, 1.9), (-1.1, 0.6)).label("hueco de 0.75\npara la cocina", (1.85, 0.7, 0.5), (1.0, -0.5)); v.draw(ax)
def k4(ax):
    v = V(); _kit(v, tile=True); v.box(0.0, 0.6, 1.45, 1.185, 0.10, 0.86, "#e6d3b3").box(0.0, 0.62, 1.45, 1.185, 0.0, 0.10, "#666").box(0.0, 0.58, 2.25, 1.185, 0.86, 0.90, "#bfb6a6").box(0.0, 0.85, 1.45, 1.185, 1.50, 2.20, "#e6d3b3")
    v.box(0.5, 0.68, 1.2, 1.12, 0.895, 0.91, ACC).box(1.48, 0.6, 2.22, 1.185, 0.0, 0.90, ACC).box(1.48, 0.75, 2.22, 1.185, 1.50, 1.68, ACC).box(2.4, 0.5, 3.1, 1.185, 0.0, 1.75, ACC)
    v.label("fregadero sellado\ncon silicón", (0.85, 0.68, 0.91), (-0.6, -1.0)).label("cocina eléctrica", (1.85, 0.6, 0.6), (0.4, -1.1)).label("campana", (1.85, 0.75, 1.6), (0.2, 0.9)).label("refrigeradora", (2.75, 0.5, 1.2), (1.0, 0.2)); v.draw(ax)

STKI = [("Escalera: trazar", "Dibujar todos los escalones en el muro central antes de armar nada. Todos iguales.", "Un escalón distinto a los demás hace tropezar: medir dos veces.", "0.28 / 0.1765", s1),
        ("Escalera: fondo", "Tablero inclinado sobre puntales, siguiendo el trazo menos los 15 cm de losa.", "Puntales arriostrados: la escalera fresca empuja hacia abajo.", "e = 0.15", s2),
        ("Escalera: acero", "Varillas principales #4 abajo, las #3 atravesadas, bastones en los apoyos según E-07, y una tabica por contrahuella.", "Dejar las varillas ancladas en la viga de abajo y en el descanso.", "#4 @ 15", s3),
        ("Escalera: colar", "Concreto firme, de abajo hacia arriba, vibrando poco. Quitar tabicas al día siguiente.", "Junta de 2 cm contra la losa del edificio, con neopreno (E-07).", "6 tramos", s4),
        ("Cocina: salidas", "Antes de repellar, todas las salidas de agua, desagüe y electricidad a su altura.", "Verificar contra el mueble real antes de cerrar la pared.", "8 salidas", k1),
        ("Cocina: pared lista", "Repello a plomo, salpicadero de azulejo y pintura de fondo antes de los muebles.", "Pared torcida o desplomada: el mueble no cierra.", "0.58", k2),
        ("Cocina: muebles", "Bajos nivelados y atornillados entre sí, cubierta encima, altos colgados con taquetes.", "Medidas finales tomadas en obra, con el repello terminado.", "0.90", k3),
        ("Cocina: equipos", "Fregadero con sifón, grifo, cocina eléctrica, campana y refrigeradora.", "Probar desagüe, cada hornilla y el interruptor de 240 V.", "listo", k4)]

FOOT = "Lo naranja es lo nuevo de cada paso. Esquemas para ordenar el trabajo; medidas, diámetros y calibres rigen en los planos citados. Tuberías: azul agua fría, rojo agua caliente, café desagüe, negro tubo eléctrico."
def F11(pdf): sheet(pdf, "F-11", "Manual de detalle: columna, pieza por pieza", "CÓMO SE ARMA UNA COLUMNA C-1 (0.40 × 0.55, 12 #7) — DETALLES EN E-06 Y E-11", COL, FOOT)
def F12(pdf): sheet(pdf, "F-12", "Manual de detalle: un baño, de la tubería al espejo", "CÓMO SE HACE UN BAÑO — TUBERÍAS, PRUEBAS Y ACABADOS — DETALLES EN A-18, H-10 Y H-11", BATH, FOOT)
def F13(pdf): sheet(pdf, "F-13", "Manual de detalle: electricidad, del tubo al tablero", "CÓMO SE HACE LA INSTALACIÓN ELÉCTRICA — TUBOS, CABLES Y PRUEBAS — DETALLES EN EL-09 A EL-14", ELEC, FOOT)
def F14(pdf): sheet(pdf, "F-14", "Manual de detalle: escalera y cocina", "ESCALERA (A-16 Y E-07) Y COCINA (A-20, EL-09 Y H-11)", STKI, FOOT)
