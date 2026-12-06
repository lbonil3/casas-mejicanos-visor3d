# -*- coding: utf-8 -*-
"""F-17 y F-18: manual de detalle — zapata y pared de bloque; losa de vigueta y bovedilla y ventana."""
import sf
from dr import *
from shapely.geometry import box
from sf4 import V, sheet, INK, INK2, ACC, OLD, WOODC, STEEL, BLK, FOOT, BARS

SOIL, CONC, BOV, GLASS = "#c9b79c", "#e9e6df", "#f1eadc", "#9cc3e6"
# ====================================================================================== zapata
ZB = 2.0
def _zpit(v): v.base(-1.4, 1.3, 1.4, 1.4, -0.05, 1.5, SOIL); v.base(-1.4, -1.3, -1.3, 1.3, -0.05, 1.5, SOIL); v.base(-1.3, -1.3, 1.4, 1.3, -0.10, -0.05, "#d8cbb3", 1.0)
def _mesh(v, z, col=ACC):
    for k in range(10): t = -0.9 + k * 0.2; v.line([(t, -0.92, z), (t, 0.92, z)], col, 0.9); v.line([(-0.92, t, z + 0.02), (0.92, t, z + 0.02)], col, 0.9)
def _starts(v, z1, col=ACC, hooks=True):
    for x, y in BARS:
        P = [(x, y, z1), (x, y, 0.10)] + ([(x + (0.25 if x > 0 else -0.25), y, 0.10)] if hooks else []); v.line(P, col, 1.1)
def _ties(v, zs, col=ACC):
    for z in zs: v.line([(-0.17, -0.245, z), (0.17, -0.245, z), (0.17, 0.245, z), (-0.17, 0.245, z), (-0.17, -0.245, z)], col, 0.9)
def z1(ax): v = V(); _zpit(v); v.box(-1.1, -1.1, 1.1, 1.1, -0.05, 0.0, ACC); v.label("plantilla de concreto\npobre de 5 cm", (0.3, -0.6, 0.0), (0.5, -1.0)).label("últimos 20 cm\nexcavados a mano", (-1.3, 0.3, 0.6), (-1.1, 0.5)).label("fondo firme y seco:\nsi hay relleno o lodo, avisar", (0.6, 1.3, 1.0), (1.0, 0.9)); v.draw(ax)
def z2(ax): v = V(); _zpit(v); v.box(-1.1, -1.1, 1.1, 1.1, -0.05, 0.0, CONC); _mesh(v, 0.08); _starts(v, 2.3); _ties(v, (0.2, 0.4, 0.6)); v.label("parrilla en ambos sentidos\nsobre dados de 7.5 cm", (0.5, -0.92, 0.08), (0.7, -0.9)).label("ganchos de 90° apoyados\nen la parrilla", (0.39, -0.07, 0.10), (1.5, 0.3)).label("estribos que sujetan\nlos arranques", (0.17, 0.0, 0.6), (1.3, 0.9)); v.draw(ax)
def z3(ax): v = V(); _zpit(v); v.box(-1.0, -1.0, 1.0, 1.0, 0.0, 0.45, ACC); _starts(v, 2.3, STEEL, False); _ties(v, (0.6,), STEEL); v.label("colar de una vez,\nvibrando", (0.4, -1.0, 0.3), (0.8, -0.9)).label("cara superior a nivel,\nrayada bajo el pedestal", (0.0, -0.4, 0.45), (-1.6, 0.2)).label("arranques amarrados:\nno se mueven al colar", (0.14, 0.0, 1.8), (1.4, 0.5)); v.draw(ax)
def z4(ax):
    v = V(); _zpit(v); v.box(-1.0, -1.0, 1.0, 1.0, 0.0, 0.45, CONC); v.box(-0.275, -0.35, 0.275, 0.35, 0.45, 1.30, ACC); _starts(v, 2.6, STEEL, False)
    v.box(0.275, -0.15, 1.4, 0.15, 0.90, 1.30, OLD, 0.9).box(-0.15, -1.3, 0.15, -0.35, 0.90, 1.30, OLD, 0.9)
    v.label("pedestal 0.55 × 0.70\nhasta −0.20", (0.275, -0.2, 1.0), (1.4, -0.9)).label("vigas de amarre VA-1\nentre pedestales", (0.9, -0.15, 1.3), (1.2, 0.9)).label("12 #7 salidas para\nla columna (F-11)", (-0.14, 0.0, 2.4), (-1.3, 0.4)); v.draw(ax)
# ====================================================================================== pared de bloque
WL, WH = 3.2, 2.45
def _wbase(v, beam=True):
    v.base(-0.6, -0.9, WL + 0.2, 0.35, -0.2, 0.0, CONC, 1.0); v.base(-0.4, -0.2, 0.0, 0.35, 0.0, 2.95, OLD, 1.0)
    if beam: v.base(-0.4, -0.075, WL + 0.2, 0.225, WH + 0.02, 2.95, OLD, 0.9)
def _courses(v, n, x0=0.02, x1=WL, top_new=True, gap=None):
    for k in range(n):
        col = ACC if (top_new and k == n - 1) else (BLK if k % 2 else "#e0dbd0")
        if gap and gap[2] <= k < gap[3]: v.box(x0, 0.0, gap[0], 0.15, k * 0.2, (k + 1) * 0.2, col); v.box(gap[1], 0.0, x1, 0.15, k * 0.2, (k + 1) * 0.2, col)
        else: v.box(x0, 0.0, x1, 0.15, k * 0.2, (k + 1) * 0.2, col)
def _vbars(v, h, col=ACC):
    for k in range(6): x = 0.2 + k * 0.6; v.line([(x, 0.075, 0.0), (x, 0.075, h)], col, 1.1)
def w1(ax): v = V(); _wbase(v, False); _vbars(v, 1.0); v.line([(0.02, -0.02, 0.01), (WL, -0.02, 0.01)], sf.BLUE, 0.9, (0, (4, 2))); v.label("arranques #3 a cada 60 cm,\nen el centro de la celda", (2.0, 0.075, 0.8), (1.0, 0.9)).label("trazo del muro\nsobre el piso", (1.4, -0.02, 0.01), (0.3, -1.0)).label("columna: aquí va\nla junta de 2 cm", (0.0, 0.0, 1.6), (-1.2, 0.3)); v.draw(ax)
def w2(ax):
    v = V(); _wbase(v, False); _courses(v, 4); _vbars(v, 1.3, STEEL); v.line([(0.02, -0.01, 0.6), (WL, -0.01, 0.6)], sf.BLUE, 1.3)
    v.line([(0.02, -0.03, 0.82), (WL, -0.03, 0.82)], INK, 0.5).label("hilo y plomada\nen cada hilada", (2.4, -0.03, 0.82), (1.0, 0.8)).label("escalerilla cada\n3 hiladas", (1.0, -0.01, 0.6), (0.2, -1.2)).label("junta de mortero de 1 cm,\nllena, sin rebabas adentro", (2.9, 0.0, 0.3), (1.4, -0.4)); v.draw(ax)
def w3(ax):
    v = V(); _wbase(v, False); _courses(v, 9, top_new=False, gap=(1.2, 2.4, 5, 9)); v.box(0.8, 0.0, 2.8, 0.15, 1.8, 2.0, ACC)
    for k in range(6): v.dot((0.2 + k * 0.6, 0.075, 2.0 if 0.8 < 0.2 + k * 0.6 < 2.8 else 1.8), ACC, 3.6)
    v.label("celdas con varilla: grout\nen tramos de 1.20 m, varillado", (0.2, 0.075, 1.8), (-1.0, 1.0)).label("dintel: solera sobre el vano,\napoyada 40 cm a cada lado", (1.8, 0.0, 1.9), (1.3, 1.0)).label("vano de ventana", (1.8, 0.0, 1.4), (1.5, -0.6)); v.draw(ax)
def w4(ax):
    v = V(); _wbase(v, True); _courses(v, 12, top_new=False, gap=(1.2, 2.4, 5, 9)); v.box(0.02, 0.0, WL, 0.15, 2.25, 2.43, CONC)
    v.line([(0.02, -0.01, 2.44), (WL, -0.01, 2.44)], ACC, 2.4).line([(0.01, -0.01, 0.0), (0.01, -0.01, 2.44)], ACC, 2.4)
    for x in (0.8, 1.6, 2.4): v.dot((x, -0.01, 2.44), INK, 3.2)
    v.label("junta de 2 cm bajo la viga\ny contra la columna", (2.0, -0.01, 2.44), (1.2, 1.0)).label("respaldo de espuma\ny sello elástico", (0.01, -0.01, 1.2), (-1.3, -0.3)).label("solera de remate y anclas\nque sujetan sin apretar", (0.8, -0.01, 2.44), (-0.7, 1.4)); v.draw(ax)

ZW = [("Zapata: fondo y plantilla", "Excavar a la cota, los últimos 20 cm a mano, y colar una plantilla que deje el fondo limpio y parejo.", "El ingeniero ve el suelo del fondo antes de la plantilla (visita V2).", "−1.50", z1),
      ("Zapata: parrilla y arranques", "Parrilla sobre dados, arranques de la columna con gancho y sus estribos, todo amarrado y a plomo.", "Los arranques se ubican con los hilos de los ejes, no a ojo.", "7.5 cm", z2),
      ("Zapata: colar", "Concreto de una sola vez, vibrado, con la cara superior a nivel. Curar desde el mismo día.", "Excavación con agua: achicar primero. No se cuela sobre lodo.", "f'c 210", z3),
      ("Pedestal y vigas de amarre", "Pedestal con el molde a plomo, luego las vigas de amarre entre pedestales, y rellenar en capas.", "Relleno en capas de 15 cm compactadas; nada de escombro.", "0.55 × 0.70", z4),
      ("Bloque: trazo y arranques", "Marcar el muro en el piso. Las varillas verticales salen de la solera o se anclan con epóxico.", "Varilla fuera de la celda no sirve: revisar con un bloque de muestra.", "#3 @ 60", w1),
      ("Bloque: pegar hiladas", "Primera hilada a nivel sobre mortero; las demás a hilo, con traslape de medio bloque.", "No más de 1.20 m de altura por día: el mortero fresco no aguanta.", "1 cm", w2),
      ("Bloque: grout y dinteles", "Llenar con grout las celdas que llevan varilla. Solera sobre cada puerta y ventana.", "Limpiar la celda antes del grout: mortero caído deja huecos.", "f'c 140", w3),
      ("Bloque: junta sísmica", "El muro no toca la columna ni la viga: 2 cm libres, con respaldo y sello elástico.", "Rellenar esa junta con mortero cambia cómo trabaja el edificio (E-12).", "2 cm", w4)]

# ====================================================================================== losa de vigueta y bovedilla
SX, SY = 3.6, 3.4
def _beams(v, col=OLD, form=True):
    for y0 in (0.0, SY - 0.3): v.base(-0.2, y0, SX + 0.2, y0 + 0.3, -0.30, 0.20, col, 1.0)
    if form:
        for y0 in (0.0, SY - 0.3): v.base(-0.2, y0 - 0.03, SX + 0.2, y0 + 0.33, -0.33, -0.30, WOODC, 1.0)
def _joists(v, col="#bdbdbd"):
    for k in range(6): x = 0.05 + k * 0.70; v.box(x - 0.06, 0.25, x + 0.06, SY - 0.25, 0.0, 0.11, col)
def _props(v, col=WOODC):
    v.box(-0.1, SY / 2 - 0.05, SX + 0.1, SY / 2 + 0.05, -0.10, 0.0, col)
    for x in (0.2, 1.3, 2.4, 3.5): v.box(x - 0.04, SY / 2 - 0.04, x + 0.04, SY / 2 + 0.04, -1.6, -0.10, "#a8834a")
    for yc in (0.15, SY - 0.15):
        for x in (0.2, 1.8, 3.4): v.box(x - 0.04, yc - 0.04, x + 0.04, yc + 0.04, -1.6, -0.33, "#a8834a")
def _bov(v, col=BOV, n=5):
    for k in range(n):
        x = 0.05 + k * 0.70
        for j in range(7): y = 0.32 + j * 0.40; v.box(x + 0.07, y, x + 0.63, y + 0.38, 0.03, 0.20, col)
def _mesh2(v, z=0.23, col=ACC):
    for k in range(13): x = k * 0.3; v.line([(x, 0.05, z), (x, SY - 0.05, z)], col, 0.5)
    for k in range(12): y = 0.05 + k * 0.3; v.line([(0.0, y, z), (SX, y, z)], col, 0.5)
def l1(ax): v = V(el=24); _beams(v); _props(v); _joists(v, ACC); v.label("viguetas a cada 70 cm,\napoyadas 5 cm en la viga", (2.15, 0.25, 0.11), (0.9, -1.2)).label("línea de puntales\na medio claro", (2.4, SY / 2 - 0.04, -0.9), (1.5, -0.5)).label("fondo de viga con\nsus propios puntales", (0.2, -0.05, -0.33), (-1.3, -0.6)).label("acero de vigas armado\nantes de las viguetas", (1.0, SY - 0.15, 0.2), (-0.4, 1.3)); v.draw(ax)
def l2(ax): v = V(el=24); _beams(v); _props(v); _joists(v); _bov(v, ACC); v.label("bovedillas a tope,\nsin huecos", (1.8, 1.4, 0.2), (1.6, 0.6)).label("no pisar la bovedilla:\ncaminar sobre tablones", (0.4, 2.2, 0.2), (-1.4, 0.8)).label("las rotas se cambian,\nno se rellenan", (3.2, 0.5, 0.2), (1.1, -0.9)); v.draw(ax)
def l3(ax):
    v = V(el=24); _beams(v); _props(v); _joists(v); _bov(v); _mesh2(v)
    for k in range(9): x = 0.1 + k * 0.4; v.line([(x, -0.1, 0.25), (x, 0.9, 0.25)], STEEL, 1.3); v.line([(x, SY + 0.1, 0.25), (x, SY - 0.9, 0.25)], STEEL, 1.3)
    v.line([(0.4, 2.0, 0.21), (2.5, 2.0, 0.21), (2.5, 1.0, 0.21)], INK, 1.6).box(2.44, 0.94, 2.56, 1.06, 0.20, 0.27, INK)
    v.label("malla 6 × 6 sobre\ncalzas de 2.5 cm", (3.0, 1.6, 0.23), (1.3, 0.5)).label("bastones #3 a cada 40 cm\nsobre las vigas", (2.1, 0.5, 0.25), (1.0, -1.3)).label("tubos y cajas eléctricas\n(F-13), bajo la malla", (1.2, 2.0, 0.21), (-1.6, 0.7)).label("camisas para\ntuberías que cruzan", (2.5, 1.0, 0.27), (-1.9, -0.9)); v.draw(ax)
def l4(ax):
    v = V(el=24); _beams(v); _props(v); _joists(v); _bov(v); v.box(-0.2, 1.5, SX + 0.2, SY, 0.20, 0.25, ACC); _mesh2(v)
    v.line([(-0.2, 1.5, 0.26), (SX + 0.2, 1.5, 0.26)], INK, 0.8).label("capa de 5 cm sobre\nla bovedilla", (1.8, 2.5, 0.25), (-0.6, 1.4)).label("primero las vigas,\nluego la capa", (3.4, SY - 0.15, 0.25), (1.2, 0.8)).label("regla y llana:\nsin charcos", (1.0, 1.5, 0.26), (-1.6, -0.3)).label("los puntales se quedan\n7 días (vigas: 14)", (1.3, SY / 2 - 0.04, -1.2), (0.6, -0.9)); v.draw(ax)
# ====================================================================================== ventana
VW, VH = 3.0, 2.45
OX0, OX1, OZ0, OZ1 = 0.8, 2.2, 0.90, 2.10
def _vwall(v, col=OLD, sill=None, lintel=None):
    v.base(-0.2, -0.9, VW + 0.2, 0.15, -0.15, 0.0, CONC, 1.0)
    v.box(0.0, 0.0, VW, 0.15, 0.0, OZ0 - (0.08 if sill else 0.0), col); v.box(0.0, 0.0, OX0, 0.15, OZ0, OZ1, col); v.box(OX1, 0.0, VW, 0.15, OZ0, OZ1, col); v.box(0.0, 0.0, VW, 0.15, OZ1 + (0.2 if lintel else 0.0), VH, col)
    if sill: v.box(OX0 - 0.05, -0.04, OX1 + 0.05, 0.15, OZ0 - 0.08, OZ0, sill)
    if lintel: v.box(OX0 - 0.4, 0.0, OX1 + 0.4, 0.15, OZ1, OZ1 + 0.2, lintel)
def _frame(v, col=ACC, t=0.05):
    v.box(OX0, 0.04, OX1, 0.11, OZ0, OZ0 + t, col).box(OX0, 0.04, OX1, 0.11, OZ1 - t, OZ1, col).box(OX0, 0.04, OX0 + t, 0.11, OZ0, OZ1, col).box(OX1 - t, 0.04, OX1, 0.11, OZ0, OZ1, col).box((OX0 + OX1) / 2 - t / 2, 0.04, (OX0 + OX1) / 2 + t / 2, 0.11, OZ0, OZ1, col)
def v1(ax): v = V(); _vwall(v, sill=ACC, lintel=ACC); v.label("dintel apoyado 40 cm\na cada lado", (1.5, 0.0, OZ1 + 0.1), (0.9, 1.0)).label("repisa con caída\nhacia afuera y gotero", (1.5, -0.04, OZ0), (0.3, -1.2)).label("vano repellado,\na plomo y a escuadra", (OX0, 0.0, 1.5), (-1.4, 0.4)); v.draw(ax)
def v2(ax):
    v = V(); _vwall(v, sill=CONC, lintel=CONC)
    for z in (1.0, 1.5, 2.0): v.line([(OX0, -0.01, z), (OX1, -0.01, z)], ACC, 1.1)
    for x in (0.95, 1.5, 2.05): v.line([(x, -0.01, OZ0), (x, -0.01, OZ1)], sf.BLUE, 1.1)
    v.line([(OX0, -0.01, OZ0), (OX1, -0.01, OZ1)], INK, 0.6, (0, (3, 2))).line([(OX0, -0.01, OZ1), (OX1, -0.01, OZ0)], INK, 0.6, (0, (3, 2)))
    v.label("ancho en tres alturas:\nse usa el menor", (OX1, -0.01, 1.5), (1.4, 0.3)).label("alto en tres puntos", (1.5, -0.01, OZ0 + 0.3), (0.4, -1.3)).label("las dos diagonales\ndeben ser iguales", (1.15, -0.01, 1.8), (-1.5, 0.9)); v.draw(ax)
def v3(ax):
    v = V(); _vwall(v, sill=CONC, lintel=CONC); _frame(v)
    for p in ((OX0, 0.03, 1.1), (OX0, 0.03, 1.9), (OX1, 0.03, 1.1), (OX1, 0.03, 1.9), (1.15, 0.03, OZ1), (1.85, 0.03, OZ1)): v.dot(p, INK, 3.4)
    v.label("marco calzado, a nivel\ny a plomo", (1.5, 0.04, OZ0), (0.3, -1.2)).label("tornillos con taco a cada\n40 cm, sin deformar el marco", (OX1, 0.03, 1.9), (1.5, 0.6)).label("holgura de 5 mm\nen todo el contorno", (OX0, 0.04, 1.5), (-1.4, 0.3)); v.draw(ax)
def v4(ax):
    v = V(); _vwall(v, sill=CONC, lintel=CONC); _frame(v, "#8c8f93"); v.box(OX0 + 0.05, 0.07, OX1 - 0.05, 0.08, OZ0 + 0.05, OZ1 - 0.05, GLASS, 0.45)
    v.line([(OX0, 0.03, OZ0), (OX1, 0.03, OZ0), (OX1, 0.03, OZ1), (OX0, 0.03, OZ1), (OX0, 0.03, OZ0)], ACC, 2.2)
    v.line([(2.9, -0.8, 1.2), (2.3, -0.5, 1.7), (1.9, -0.05, 1.9)], sf.BLUE, 1.4, (0, (2, 1.5)))
    v.label("sello de silicón por fuera,\ncontinuo en los 4 lados", (OX0, 0.03, 1.6), (-1.5, 0.5)).label("desagües del riel\nlibres", (1.2, 0.04, OZ0), (0.2, -1.3)).label("prueba con manguera:\n5 minutos, sin entrar agua", (2.6, -0.65, 1.45), (1.2, -0.8)); v.draw(ax)

LV = [("Losa: puntales y viguetas", "Con las vigas armadas en su molde, colocar las viguetas a su separación y apuntalarlas a medio claro.", "Vigueta rajada o golpeada no se usa. Levantarla de canto, por los extremos.", "@ 0.70", l1),
      ("Losa: bovedillas", "Bovedillas entre viguetas, bien asentadas. Tablones para caminar y baranda en todo el borde.", "Nadie sube sin baranda de borde ni camina sobre la bovedilla.", "h = 0.20", l2),
      ("Losa: malla, bastones y tubos", "Tubos eléctricos y camisas, bastones sobre las vigas y la malla encima, traslapada un cuadro.", "Punto de espera: el ingeniero revisa antes de colar (visita V4).", "6×6–6/6", l3),
      ("Losa: colar y curar", "Mojar todo, colar vigas y capa en una jornada, reglear y curar 7 días con agua o membrana.", "No cargar bloque ni puntales del piso de arriba antes de 7 días.", "5 cm", l4),
      ("Ventana: preparar el vano", "Dintel, repisa con pendiente y repello terminado en las cuatro caras, antes de medir.", "Repisa plana o hacia adentro: el agua entra a la pared.", "h 0.90", v1),
      ("Ventana: medir en obra", "Cada vano se mide con el repello terminado. La ventana se fabrica 1 cm menor que el vano.", "No fabricar con las medidas del plano: cada vano sale distinto.", "−1 cm", v2),
      ("Ventana: fijar el marco", "Presentar el marco sobre calzas, nivelar, aplomar y atornillar al bloque relleno o a la solera.", "Marco torcido: la hoja no corre y no sella.", "5 mm", v3),
      ("Ventana: sellar y probar", "Vidrios y hojas, sello perimetral por fuera y prueba con manguera antes de pintar.", "Si entra agua, se corrige el sello; no se tapa con pintura.", "5 min", v4)]

def F17(pdf): sheet(pdf, "F-17", "Manual de detalle: zapata y pared de bloque", "CÓMO SE HACE UNA ZAPATA (E-02, E-03 Y E-11) Y UNA PARED DE BLOQUE REFORZADO (E-12)", ZW, FOOT)
def F18(pdf): sheet(pdf, "F-18", "Manual de detalle: losa de vigueta y bovedilla, y ventana", "CÓMO SE HACE LA LOSA DE VIGUETA Y BOVEDILLA (E-05 Y F-06) Y CÓMO SE COLOCA UNA VENTANA (A-22 Y A-29)", LV, FOOT)
