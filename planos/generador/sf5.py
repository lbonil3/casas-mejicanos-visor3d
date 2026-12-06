# -*- coding: utf-8 -*-
"""F-15 y F-16: manual de detalle — cisterna con su equipo de bombeo, y azotea (impermeabilización y drenajes)."""
import sf
from dr import *
from shapely.geometry import box
from sf4 import V, sheet, _t, INK, INK2, ACC, OLD, WOODC, STEEL, BLK, AF, AN, EL, GND, FOOT

WAT, COAT, SOIL, MEMB = "#9cc3e6", "#cfe3ef", "#c9b79c", "#55585c"
A_, B_, HM = 1.75, 1.55, 2.75
# ====================================================================================== cisterna
def _pit(v): v.base(-0.5, B_ + 0.45, A_ + 0.5, B_ + 0.55, -0.25, HM, SOIL); v.base(-0.55, -0.45, -0.45, B_ + 0.45, -0.25, HM, SOIL); v.base(-0.5, -0.45, A_ + 0.5, B_ + 0.5, -0.30, -0.25, "#e9e6df", 1.0)
def _cis(v, floor=OLD, wall=OLD, front=0.0, lid=None, coat=False):
    if floor: v.base(-0.15, -0.15, A_ + 0.15, B_ + 0.15, -0.20, 0.0, floor, 1.0)
    if wall:
        v.base(-0.15, B_, A_ + 0.15, B_ + 0.15, 0.0, HM, wall, 1.0); v.base(-0.15, -0.15, 0.0, B_, 0.0, HM, wall, 1.0)
        if coat: v.base(0.0, B_ - 0.012, A_, B_, 0.0, HM, COAT, 1.0); v.base(0.0, 0.0, 0.012, B_, 0.0, HM, COAT, 1.0); v.base(0.0, 0.0, A_, B_, 0.0, 0.012, COAT, 1.0)
        if front: v.box(0.0, -0.15, A_ + 0.15, 0.0, 0.0, HM, wall, front); v.box(A_, 0.0, A_ + 0.15, B_, 0.0, HM, wall, front)
    if lid: v.it.append((box(-0.15, -0.15, A_ + 0.15, B_ + 0.15).difference(box(0.15, 0.15, 0.75, 0.75)), HM, HM + 0.15, lid[0], lid[1]))
def _grid(v, z, col=ACC):
    for k in range(8): x = 0.1 + k * 0.22; v.line([(x, 0.0, z), (x, B_, z)], col, 0.8)
    for k in range(7): y = 0.1 + k * 0.22; v.line([(0.0, y, z), (A_, y, z)], col, 0.8)
def _dowels(v, h, col=ACC):
    for k in range(8): x = 0.1 + k * 0.22; v.line([(x, B_ + 0.07, -0.1), (x, B_ + 0.07, h)], col, 0.8); v.line([(x, -0.07, -0.1), (x, -0.07, h)], col, 0.8)
    for k in range(7): y = 0.1 + k * 0.22; v.line([(-0.07, y, -0.1), (-0.07, y, h)], col, 0.8); v.line([(A_ + 0.07, y, -0.1), (A_ + 0.07, y, h)], col, 0.8)
def _stop(v, z, col=sf.BLUE): v.line([(-0.07, -0.07, z), (A_ + 0.07, -0.07, z), (A_ + 0.07, B_ + 0.07, z), (-0.07, B_ + 0.07, z), (-0.07, -0.07, z)], col, 1.6)
def _pipes(v):
    v.line([(-0.6, 0.5, 0.45), (0.25, 0.5, 0.45), (0.25, 0.5, 0.18)], AF, 2.0).dot((0.25, 0.5, 0.15), AF, 4.5)                                   # succión con válvula de pie
    v.line([(1.3, -0.6, 3.25), (1.3, 0.3, 3.25), (1.3, 0.3, 2.55), (1.05, 0.3, 2.55)], AF, 1.5).dot((0.95, 0.3, 2.5), ACC, 4.5)                    # llenado con flotador
    v.line([(A_ + 0.6, 1.1, 2.48), (A_ - 0.05, 1.1, 2.48)], AN, 2.0)                                                                             # rebalse
    v.line([(1.45, 1.3, HM + 0.15), (1.45, 1.3, HM + 0.75), (1.6, 1.3, HM + 0.75), (1.6, 1.3, HM + 0.6)], "#555", 1.8)                             # ventilación
    v.line([(0.6, 1.2, HM), (0.6, 1.2, 0.5)], EL, 0.8)
    for z in (0.5, 1.2, 2.3): v.dot((0.6, 1.2, z), EL, 3.2)
def g1(ax): v = V(); _pit(v); v.box(-0.2, -0.2, A_ + 0.2, B_ + 0.2, -0.25, -0.20, ACC); v.label("plantilla de concreto\npobre de 5 cm", (0.9, 0.2, -0.2), (0.4, -1.0)).label("0.30 m libres\nalrededor para trabajar", (A_ + 0.35, 0.8, -0.25), (1.2, -0.3)).label("paredes con talud\no ademe", (0.8, B_ + 0.45, 1.8), (-0.9, 1.0)); v.draw(ax)
def g2(ax): v = V(); _pit(v); v.box(-0.2, -0.2, A_ + 0.2, B_ + 0.2, -0.25, -0.20, "#d9d6cf"); _grid(v, -0.12); _dowels(v, 1.2); v.label("parrilla de fondo sobre\nseparadores de 5 cm", (0.9, 0.5, -0.12), (0.4, -1.1)).label("arranques de los muros,\namarrados a la parrilla", (A_ + 0.07, 0.6, 0.9), (1.3, 0.3)); v.draw(ax)
def g3(ax): v = V(); _pit(v); _cis(v, floor=ACC, wall=None); v.it.append((box(-0.15, -0.15, A_ + 0.15, B_ + 0.15).difference(box(0, 0, A_, B_)), 0.0, 0.10, ACC, 1.0)); _dowels(v, 1.2, STEEL); _stop(v, 0.14); v.label("banda de PVC a media\naltura en la junta", (A_ + 0.07, 0.3, 0.14), (1.3, 0.5)).label("arranque de muro de 10 cm,\ncolado junto con el fondo", (0.6, -0.15, 0.05), (0.2, -1.1)); v.draw(ax)
def g4(ax):
    v = V(); _pit(v); _cis(v, wall=ACC, front=0.30)
    for p, c in (((0.0, 0.5, 0.45), AF), ((A_, 1.1, 2.48), AN)): v.dot(p, c, 5)
    v.label("pasatubo de succión,\ncon collar de anclaje", (0.0, 0.5, 0.45), (-1.3, -0.3)).label("pasatubo de rebalse", (A_, 1.1, 2.48), (1.2, 0.6)).label("muros colados de una\nsola vez, sin juntas", (0.9, B_, 1.6), (-0.6, 1.4)); v.draw(ax)
def g5(ax):
    v = V(); _pit(v); _cis(v, front=0.22, lid=(ACC, 0.75))
    for z in (0.4, 0.75, 1.1, 1.45, 1.8, 2.15, 2.5): v.line([(0.3, B_ - 0.12, z), (0.6, B_ - 0.12, z)], STEEL, 1.4)
    v.label("registro de 0.60 × 0.60\ncon brocal y tapa con candado", (0.45, 0.45, HM + 0.15), (-1.0, 1.0)).label("escalera marina", (0.45, B_ - 0.12, 1.45), (-1.5, 0.2)).label("tapa de 15 cm con pendiente\npara que no se encharque", (1.4, 0.2, HM + 0.15), (1.2, 0.7)); v.draw(ax)
def g6(ax): v = V(); _pit(v); _cis(v, front=0.15, coat=True); v.box(0.0, 0.0, A_, B_, 0.012, 2.40, WAT, 0.35); v.label("impermeabilizante cementicio\nen dos manos cruzadas", (0.012, 0.8, 2.6), (-1.3, 0.6)).label("media caña en todas\nlas esquinas", (0.0, B_, 0.3), (-1.4, -0.4)).label("llenar a 2.40 m\ny marcar el nivel", (A_, 0.4, 2.40), (1.3, 0.4)); v.draw(ax)
def g7(ax):
    v = V(); _cis(v, front=0.12, coat=True, lid=(OLD, 0.30)); v.box(0.0, 0.0, A_, B_, 0.012, 2.40, WAT, 0.25); _pipes(v)
    v.label("succión con válvula\nde pie, a 15 cm del fondo", (0.25, 0.5, 0.18), (0.3, -1.2)).label("llenado con válvula\nde flotador", (1.3, -0.6, 3.25), (1.5, 0.5)).label("rebalse con malla", (A_ + 0.6, 1.1, 2.48), (0.9, -0.5)).label("ventilación con\ncuello de ganso", (1.45, 1.3, HM + 0.75), (-0.5, 0.8)).label("electroniveles: paran la\nbomba si falta agua", (0.6, 1.2, 1.2), (-1.7, 0.5)); v.draw(ax)
def _valve(ax, x, y, s=0.16, col="white"): ax.add_patch(MPoly([(x - s, y - s), (x - s, y + s), (x + s, y - s), (x + s, y + s)], closed=True, fc=col, ec=INK, lw=0.6, zorder=6))
def _check(ax, x, y, s=0.16): ax.add_patch(MPoly([(x - s, y - s), (x - s, y + s), (x + s, y)], closed=True, fc=INK, ec=INK, lw=0.6, zorder=6)); ax.plot([x + s, x + s], [y - s, y + s], color=INK, lw=0.8, zorder=6)
def g8(ax):
    ax.set_xlim(-0.3, 9.3); ax.set_ylim(-0.5, 6.5)
    ax.add_patch(Rectangle((0.0, 0.6), 1.5, 2.6, fc="white", ec=INK, lw=0.9)); ax.add_patch(Rectangle((0.0, 0.6), 1.5, 2.1, fc=WAT, ec="none", alpha=0.6)); _t(ax, 0.75, 0.3, "cisterna")
    P = dict(color=AF, lw=2.2, solid_capstyle="round", zorder=4)
    ax.plot([0.9, 0.9, 2.4], [0.95, 3.9, 3.9], **P); ax.add_patch(Rectangle((0.76, 0.78), 0.28, 0.2, fc=AF, ec=INK, lw=0.5, zorder=6))
    for y in (4.9, 2.9):
        ax.plot([2.4, 2.4, 5.6, 5.6], [3.9, y, y, 3.9], **P); _valve(ax, 2.95, y); ax.add_patch(Circle((3.8, y), 0.36, fc=ACC, ec=INK, lw=0.7, zorder=6)); _t(ax, 3.8, y, "B", fs=5.0, color="white", fontweight="bold"); _check(ax, 4.55, y); _valve(ax, 5.15, y)
    ax.plot([5.6, 8.9], [3.9, 3.9], **P); ax.annotate("", (9.25, 3.9), (8.8, 3.9), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=AF, mutation_scale=9))
    ax.plot([6.5, 6.5], [3.9, 2.9], **P); ax.add_patch(FancyBboxPatch((6.0, 0.7), 1.0, 2.2, boxstyle="round,pad=0,rounding_size=0.45", fc="#dfe6ee", ec=INK, lw=0.9, zorder=5)); _t(ax, 6.5, 1.8, "80 gal", fs=4.6)
    ax.plot([7.6, 7.6], [3.9, 4.5], color=INK, lw=0.8); ax.add_patch(Circle((7.6, 4.78), 0.28, fc="white", ec=INK, lw=0.8, zorder=6)); ax.plot([7.6, 7.75], [4.78, 4.93], color=ACC, lw=0.9, zorder=7)
    ax.plot([8.3, 8.3], [3.9, 4.5], color=INK, lw=0.8); ax.add_patch(Rectangle((8.02, 4.5), 0.56, 0.5, fc="#333", ec="none", zorder=6))
    _t(ax, 3.8, 5.62, "2 bombas de 2 HP: una trabaja, la otra descansa"); _t(ax, 2.95, 2.35, "llave"); _t(ax, 4.55, 2.35, "check"); _t(ax, 5.15, 2.35, "llave"); _t(ax, 2.2, 0.88, "válvula de pie", fs=4.4)
    _t(ax, 6.5, 0.35, "tanque de presión"); _t(ax, 7.45, 5.4, "manómetro"); _t(ax, 8.45, 5.4, "presostato"); _t(ax, 8.2, 3.45, "al edificio, Ø 1¼\""); _t(ax, 8.2, 2.5, "arranca a 40 psi\npara a 60 psi", fs=4.6, color="#9a3d12")
    _t(ax, 3.8, 1.6, "uniones flexibles en cada bomba\ny base con hule antivibración", fs=4.4, color=INK2)

CIST = [("Excavar y plantilla", "Excavar con holgura para encofrar por fuera. Fondo parejo, compactado, con plantilla de concreto pobre.", "Excavación de 3 m: ademar o dar talud. Nadie baja solo.", "−3.10", g1),
        ("Acero de fondo y arranques", "Parrilla de fondo sobre separadores y arranques de los cuatro muros, amarrados antes de colar.", "Punto de espera: el ingeniero revisa el acero (visita V2).", "#4 @ 15", g2),
        ("Colar el fondo", "Fondo de 20 cm y los primeros 10 cm de muro en un solo colado, con la banda de PVC ya puesta.", "La banda de PVC es lo que sella la junta: no perforarla ni doblarla.", "f'c 280", g3),
        ("Colar los muros", "Molde por las dos caras y pasatubos colocados antes. Colar los cuatro muros sin parar.", "Tubo que no se dejó, no se pica después: revisar la lista antes.", "e = 0.15", g4),
        ("Tapa y registro", "Losa de tapa con registro para entrar, brocal levantado y escalera marina anclada al muro.", "Brocal 10 cm sobre el jardín: el agua de riego no debe entrar.", "0.60 × 0.60", g5),
        ("Impermeabilizar y probar", "Concreto con impermeabilizante integral; por dentro, media caña y dos manos aptas para agua potable. Llenar 72 h.", "Si el nivel baja más de 1 cm, hay fuga: reparar antes de rellenar.", "72 h", g6),
        ("Tuberías y flotador", "Succión, llenado con flotador, rebalse, ventilación y electroniveles. Rellenar por fuera en capas.", "Lavar y desinfectar con cloro antes de dar agua al edificio.", "6.5 m³", g7),
        ("Equipo de bombeo", "Dos bombas alternadas, tanque de presión, presostato, manómetro, llaves y check en cada bomba.", "Precarga del tanque 2 psi bajo el arranque. Nunca bombear en seco.", "40 / 60 psi", g8)]

# ====================================================================================== azotea
RX, RY, HP = 4.0, 3.0, 1.25
DR = (0.55, 2.55)
def _roof(v, top="#e9e6df", up=None):
    v.base(-0.15, 0.0, RX, RY + 0.15, -0.25, 0.0, top, 1.0); v.base(-0.15, RY, RX, RY + 0.15, 0.0, HP, BLK, 1.0); v.base(-0.15, 0.0, 0.0, RY, 0.0, HP, BLK, 1.0)
    if up: v.base(0.0, RY - 0.012, RX, RY, 0.0, 0.30, up, 1.0); v.base(0.0, 0.0, 0.012, RY, 0.0, 0.30, up, 1.0)
def _drain(v, col=ACC, z=0.02): v.box(DR[0] - 0.12, DR[1] - 0.12, DR[0] + 0.12, DR[1] + 0.12, 0.0, z, col); v.line([(DR[0], DR[1], 0.0), (DR[0], DR[1], -0.9)], AN, 2.4, (0, (3, 2)))
def _slope(v, col=ACC):
    for a in ((3.4, 0.5), (3.4, 2.2), (1.8, 0.4), (0.5, 0.6)): b = (a[0] + (DR[0] - a[0]) * 0.55, a[1] + (DR[1] - a[1]) * 0.55); v.line([(a[0], a[1], 0.03), (b[0], b[1], 0.03)], col, 1.1).dot((b[0], b[1], 0.03), col, 3.0)
def _cove(v, col=ACC): v.line([(0.03, 0.0, 0.03), (0.03, RY - 0.03, 0.03), (RX, RY - 0.03, 0.03)], col, 2.6)
def _strips(v, n, new=None):
    for k in range(n):
        y1 = RY - k * 0.9; y0 = max(0.0, y1 - 1.0); v.box(0.0, y0, RX, y1, 0.0 + 0.004 * k, 0.012 + 0.004 * k, ACC if k == new else MEMB)
def r1(ax): v = V(); _roof(v); _drain(v); v.box(1.6, RY, 1.85, RY + 0.15, 0.10, 0.25, ACC); v.label("tragante con brida,\nal ras de la losa", (DR[0], DR[1], 0.02), (-0.9, -1.4)).label("bajante Ø 4\" por\nla pilastra", (DR[0], DR[1], -0.6), (-1.3, -0.5)).label("rebalse en el pretil, 5 cm\nsobre el tragante (A-30)", (1.72, RY, 0.2), (0.5, 1.3)).label("losa barrida, sin\nrebabas ni polvo", (2.8, 1.0, 0.0), (0.8, -1.2)); v.draw(ax)
def r2(ax):
    v = V(); _roof(v, top=ACC); _drain(v, "#555"); _slope(v, INK)
    for y in (0.6, 1.5, 2.4): v.line([(0.1, y, 0.03), (RX - 0.1, y, 0.03)], "white", 0.8, (0, (4, 2)))
    v.label("maestras a cada 1.50 m,\ncon nivel de manguera", (2.6, 1.5, 0.03), (1.2, -1.2)).label("3 cm mínimo\nen el tragante", (DR[0], DR[1], 0.03), (-1.0, -1.4)).label("todo cae hacia\nel tragante", (2.3, 2.35, 0.03), (0.9, 1.6)); v.draw(ax)
def r3(ax): v = V(); _roof(v); _drain(v, "#555"); _cove(v); v.box(2.6, 1.0, 2.9, 1.3, 0.0, 0.25, OLD); v.line([(2.58, 0.98, 0.03), (2.92, 0.98, 0.03), (2.92, 1.32, 0.03), (2.58, 1.32, 0.03), (2.58, 0.98, 0.03)], ACC, 2.2); v.label("media caña de mortero,\nradio de 7 cm", (0.03, 1.2, 0.03), (-1.2, -0.9)).label("también en bases de\npérgola y de equipos", (2.92, 1.0, 0.03), (1.0, -1.1)).label("curar el mortero 7 días\ny dejarlo secar", (2.0, RY - 0.03, 0.03), (0.6, 1.6)); v.draw(ax)
def r4(ax): v = V(); _roof(v, top=ACC, up=ACC); _drain(v, "#555"); v.label("imprimante asfáltico\ncon rodillo, una mano", (2.4, 1.2, 0.0), (1.0, -1.3)).label("sube 0.30 m\nen el pretil", (1.8, RY - 0.012, 0.3), (0.4, 1.5)).label("secar hasta que no\nmanche (24 h)", (0.012, 1.0, 0.2), (-1.3, -0.6)); v.draw(ax)
def r5(ax):
    v = V(); _roof(v, top="#8a8d91", up="#8a8d91"); v.box(DR[0] - 0.5, DR[1] - 0.45, DR[0] + 0.5, DR[1] + 0.45, 0.0, 0.012, ACC); _drain(v, "#333", 0.03)
    v.box(0.0, 0.0, 0.3, RY, 0.012, 0.022, ACC, 0.9).box(0.3, RY - 0.3, RX, RY, 0.012, 0.022, ACC, 0.9)
    v.label("parche de 1.00 × 1.00\nmetido en el tragante", (DR[0] + 0.3, DR[1] - 0.45, 0.012), (-0.6, -1.7)).label("banda de refuerzo de 30 cm\nen todo el perímetro", (2.6, RY - 0.15, 0.022), (0.7, 1.6)).label("refuerzo doble\nen las esquinas", (0.15, 0.3, 0.022), (-1.4, -0.5)); v.draw(ax)
def r6(ax):
    v = V(); _roof(v, top="#8a8d91", up="#8a8d91"); _strips(v, 3, new=2); v.box(RX - 0.5, 0.2, RX - 0.1, 1.2, 0.02, 0.34, MEMB)
    v.line([(0.0, RY - 0.9, 0.03), (RX, RY - 0.9, 0.03)], "white", 0.9, (0, (3, 2)))
    v.label("empezar en el tragante\ny subir contra la pendiente", (1.0, RY - 0.4, 0.012), (-0.3, 1.7)).label("traslape de 10 cm,\n15 cm en las puntas", (2.8, RY - 0.9, 0.03), (1.4, 0.9)).label("soplete: fundir hasta que\nbrote asfalto en la orilla", (2.0, RY - 2.3, 0.02), (0.3, -1.4)).label("rollo de 1 × 10 m", (RX - 0.3, 0.2, 0.3), (1.0, -0.8)); v.draw(ax)
def r7(ax):
    v = V(); _roof(v, top=MEMB, up=MEMB); _drain(v, ACC, 0.05); v.line([(0.014, 0.0, 0.30), (0.014, RY - 0.014, 0.30), (RX, RY - 0.014, 0.30)], ACC, 2.0)
    v.box(-0.19, 0.0, 0.04, RY + 0.19, HP, HP + 0.03, ACC).box(-0.19, RY - 0.04, RX, RY + 0.19, HP, HP + 0.03, ACC)
    v.label("remate metido en regata\ny sellado", (2.4, RY - 0.014, 0.30), (0.9, 1.4)).label("botaguas de lámina\nsobre el pretil", (0.0, 1.2, HP + 0.03), (-1.3, 0.8)).label("rejilla tipo domo:\nno se tapa con hojas", (DR[0], DR[1], 0.05), (0.2, -1.8)); v.draw(ax)
def r8(ax):
    v = V(); _roof(v, top=MEMB, up=MEMB); v.box(0.012, 0.0, RX, RY - 0.012, 0.012, 0.06, WAT, 0.55); v.box(DR[0] - 0.14, DR[1] - 0.14, DR[0] + 0.14, DR[1] + 0.14, 0.0, 0.09, ACC)
    v.label("tragantes y rebalses\ncon tapón provisional", (DR[0], DR[1], 0.09), (-1.0, -1.5)).label("5 cm de agua en el punto\nmás alto, 48 horas", (2.6, 1.2, 0.06), (1.0, -1.3)).label("revisar el cielo del nivel 2:\nni una mancha", (1.5, 0.0, -0.25), (-0.2, -1.2)).label("quitar los tapones\nal terminar la prueba", (2.2, RY, 0.2), (0.8, 1.5)); v.draw(ax)

ROOF = [("Tragantes y rebalses", "Con el pretil terminado: tragantes fijos a su bajante, rebalses abiertos y la losa limpia y seca.", "El rebalse salva la losa si el tragante se tapa: no omitirlo.", "4 + 4", r1),
        ("Mortero de pendiente", "Maestras con nivel y mortero entre ellas, de modo que toda el agua corra sola al tragante.", "Ningún charco: probar con manguera antes de seguir.", "1.5 %", r2),
        ("Media caña", "Chaflán redondeado de mortero donde el piso se encuentra con el pretil y con cada base.", "Sin media caña la membrana se quiebra en la esquina.", "r = 7 cm", r3),
        ("Imprimante", "Una mano de imprimante asfáltico sobre el mortero seco, en el piso y 30 cm de pretil.", "Mortero húmedo o con polvo: la membrana no pega.", "24 h", r4),
        ("Refuerzos", "Antes de la membrana general: parche en cada tragante y banda en el perímetro y las esquinas.", "Las fugas aparecen en tragantes y esquinas, casi nunca en medio.", "30 cm", r5),
        ("Membrana", "Rollos soldados con soplete desde la parte baja hacia la alta, como tejas, con traslapes.", "Extintor a la mano. Nada de soplete cerca del gas o de madera.", "APP 4 mm", r6),
        ("Remates", "La membrana sube 30 cm y remata en una regata sellada. Botaguas en el pretil y rejilla en el tragante.", "Un remate suelto deja entrar el agua por detrás de la membrana.", "0.30", r7),
        ("Prueba de inundación", "Tapar tragantes y rebalses, inundar y esperar 48 horas mirando el cielo de abajo.", "Si gotea, reparar y repetir. Sin prueba no se pone el acabado.", "48 h", r8)]

FOOT2 = FOOT + " Valores de prueba y de equipo: confirmar con el ingeniero y con la ficha del fabricante."
def F15(pdf): sheet(pdf, "F-15", "Manual de detalle: cisterna y equipo de bombeo", "CÓMO SE HACE LA CISTERNA (6.5 m³, BAJO EL JARDÍN PONIENTE) Y SU EQUIPO DE BOMBEO — DETALLES EN E-07, E-24, H-01, H-02 Y H-12", CIST, FOOT2)
def F16(pdf): sheet(pdf, "F-16", "Manual de detalle: azotea, impermeabilización y drenajes", "CÓMO SE IMPERMEABILIZA LA AZOTEA Y SE SACA EL AGUA DE LLUVIA — DETALLES EN A-07, A-17, A-30 Y H-07", ROOF, FOOT2)
