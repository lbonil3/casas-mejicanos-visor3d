# -*- coding: utf-8 -*-
"""F-07 a F-10: manual de construcción paso a paso (dibujos de línea, un paso por viñeta)."""
import math, textwrap
import m, sf, sf2
from dr import *
from shapely.geometry import box, LineString, Polygon, Point
from shapely.ops import unary_union

INK, INK2, ACC = sf.INK, sf.INK2, sf.ACC
OLD, GROUND, FENCE, WOODC, STEEL = "#fbfbf9", "#efede6", "#c9cdd1", "#c9a26a", "#3a3a3a"
LV = {1: (0.0, 3.0, "PB"), 2: (3.0, 6.0, "N1"), 3: (6.0, 9.0, "N2")}

class Scene:
    def __init__(self): self.it = []; self.pits = False; self.fence = True
    def add(self, g, z0, z1, new=False, col=OLD, a=1.0): self.it.append((g, z0, z1, ACC if new else col, a))
    def site(self, new=False):
        self.add(LineString([(0.0, 0.0), (26.11, 0.0), (28.08, 8.72)]).buffer(0.06, cap_style=2), 0.0, 2.2, new, FENCE); self.add(box(15.15, 7.85, 16.95, 10.65), 0.0, 2.5, new, "#aab4be")
    def niveletas(self, new=False):
        for xg in m.GX.values():
            for y in (0.45, m.yn(xg) - 0.45): self.add(box(xg - 0.07, y - 0.07, xg + 0.07, y + 0.07), 0.0, 0.6, new, WOODC)
    def footings(self, new=False):
        for f in m.footings(): self.add(f["poly"], -1.50, -1.50 + f["h"], new)
    def pedestals(self, new=False):
        for c in m.COLUMNS: self.add(box(c["x"] - 0.275, c["y"] - 0.35, c["x"] + 0.275, c["y"] + 0.35), -1.05, -0.2, new)
    def bars(self, z0, z1, new=False):
        for c in m.COLUMNS:
            for dx in (-0.14, 0.14):
                for dy in (-0.20, 0.20): self.add(box(c["x"] + dx - 0.03, c["y"] + dy - 0.03, c["x"] + dx + 0.03, c["y"] + dy + 0.03), z0, z1, new, STEEL)
    def cistern(self, new=False):
        c = box(8.50, 7.55, 11.15, 10.00); self.add(c.difference(c.buffer(-0.15, join_style=2)), -2.6, 0.0, new)
    def va(self, new=False):
        for g, h in sf.beam_geoms(): self.add(g, -0.60, -0.20, new)
    def floor(self, new=False): self.add(m.FLOOR, -0.10, 0.0, new)
    def cols(self, L, new=False):
        z0, z1, _ = LV[L]
        for c in m.COLUMNS: self.add(m.col_poly(c), z0 if z0 > 0 else -0.2, z1 - 0.5, new)
    def beams(self, L, new=False):
        z1 = LV[L][1]
        for g, h in sf.beam_geoms(): self.add(g, z1 - h, z1, new)
    def props(self, L, step=1.6, new=False):
        z0, z1, _ = LV[L]; g = m.FLOOR.buffer(-0.55); x0, y0, x1, y1 = g.bounds; x = x0 + step / 2
        while x < x1:
            y = y0 + step / 2
            while y < y1:
                if g.contains(Point(x, y)): self.add(box(x - 0.045, y - 0.045, x + 0.045, y + 0.045), z0, z1 - 0.26, new, WOODC)
                y += step
            x += step
    def joists(self, L, new=False):
        z1 = LV[L][1]; YB = m.GY["B"]; fl = m.FLOOR.buffer(-0.2)
        for band, vert in ((fl.intersection(box(-2, 0, 40, YB)), False), (fl.intersection(box(-2, YB, 40, 20)), True)):
            x0, y0, x1, y1 = band.bounds; v = (x0 if vert else y0) + 0.5
            while v < (x1 if vert else y1):
                s = (box(v - 0.06, y0, v + 0.06, y1) if vert else box(x0, v - 0.06, x1, v + 0.06)).intersection(band)
                if not s.is_empty: self.add(s, z1 - 0.25, z1 - 0.19, new, "#9c9c9c")
                v += 1.40
    def blocks(self, L, new=False): self.add(m.FLOOR.buffer(-0.15), LV[L][1] - 0.25, LV[L][1] - 0.05, new, "#f1eadc")
    def topping(self, L, new=False): self.add(m.FLOOR if L < 3 else sf.roof_poly(), LV[L][1] - 0.25, LV[L][1], new)
    def stairs(self, upto, new=False):
        for g, z0, z1 in sf.stair_items(upto): self.add(g, z0, z1, new)
    def walls(self, L, new=False, col=OLD):
        z0, z1, lv = LV[L]; self.add(m.ext_walls(lv).buffer(0), z0, z0 + 2.75, new, col); self.add(m.int_walls(lv, with_doors=False).buffer(0), z0, z0 + 2.75, new, col)
    def parapet(self, new=False, col=OLD): self.add(m.EXTRING.buffer(0), 9.0, m.Z_PRETIL, new, col)
    def membrane(self, new=False): self.add(m.INT.difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20)).buffer(0), 9.0, 9.06, new, "#6a6f75")
    def roofkit(self, new=False):
        for (x0, y0, x1, y1) in m.PERGOLAS:
            for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): self.add(box(px - 0.06, py - 0.06, px + 0.06, py + 0.06), 9.06, m.Z_PERG - 0.2, new, WOODC)
            for k in range(9): yy = y0 + (y1 - y0) * k / 8; self.add(box(x0 - 0.1, yy - 0.025, x1 + 0.1, yy + 0.025), m.Z_PERG - 0.2, m.Z_PERG, new, WOODC)
        for s in m.SAILS: z = sum(p[2] for p in s) / 4; self.add(Polygon(m.sail_outline(s)).buffer(0), z, z + 0.04, new, "#efe2c4")
        for (x, y, z) in m.SAIL_POSTS: self.add(box(x - 0.06, y - 0.06, x + 0.06, y + 0.06), 9.06, z, new, "#777777")
    def garden(self, new=False): self.add(m.PATIO.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0)), 0.0, 0.04, new, "#9cc184")
    # estados acumulados
    def frame(self, upto, stairs=True):
        self.floor()
        for L in range(1, upto + 1): self.cols(L); self.beams(L); self.topping(L)
        if stairs and upto >= 1: self.stairs(upto + 2)
    def shell(self, col=OLD):
        for L in (1, 2, 3): self.walls(L, col=col)
        self.parapet(col=col)

def draw(ax, S):
    proj, _ = sf.view(); lot = m.LOTP
    below = [i for i in S.it if i[2] <= 1e-6 and i[1] < -0.15]; above = [i for i in S.it if not (i[2] <= 1e-6 and i[1] < -0.15)]
    if S.pits:
        inner = lot.buffer(-0.05); pits = unary_union([f["poly"].buffer(0.30, join_style=2) for f in m.footings()] + [sf2.CIST_PIT]).intersection(inner); cp = sf2.CIST_PIT.intersection(inner)
        sf.render(ax, [(lot.difference(cp), -3.0, -1.50, "#e3dfd4", 1.0), (cp, -3.0, -2.75, "#e3dfd4", 1.0)], zo=1.0, lw=0.3)
        ground = lot.difference(pits); sf.render(ax, below + [(ground, -1.50, 0.0, GROUND, 1.0, "nocap")], zo=1.3, lw=0.3); sf2._cap(ax, ground, 0.0, GROUND, proj, 1.6)
    else: sf.render(ax, [(lot, -0.45, 0.0, GROUND, 1.0)], zo=1.0, lw=0.3)
    sf.render(ax, above, zo=2, lw=0.3)
    return proj

def _steps():
    Q = sf2.qty(); nf = len(m.footings()); A = m.FLOOR.area
    def s1(S): S.site(True)
    def s2(S): S.site(); S.niveletas(True)
    def s3(S): S.site(); S.pits = True
    def s4(S): S.site(); S.pits = True; S.footings(True)
    def s5(S): S.site(); S.pits = True; S.footings(); S.pedestals(True); S.bars(-0.2, 1.0, True)
    def s6(S): S.site(); S.pits = True; S.footings(); S.pedestals(); S.bars(-0.2, 1.0); S.cistern(True)
    def s7(S): S.site(); S.pits = True; S.footings(); S.pedestals(); S.bars(-0.2, 1.0); S.cistern(); S.va(True)
    def s8(S): S.site(); S.floor(True); S.bars(0.0, 1.0)
    def s9(S): S.site(); S.floor(); S.bars(0.0, 4.0, True)
    def s10(S): S.site(); S.floor(); S.cols(1, True); S.bars(2.5, 4.0)
    def s11(S): S.site(); S.floor(); S.cols(1); S.bars(2.5, 4.0); S.props(1, new=True); S.beams(1, True); S.joists(1, True)
    def s12(S): S.site(); S.floor(); S.cols(1); S.props(1); S.beams(1); S.blocks(1, True); S.bars(3.0, 4.0)
    def s13(S): S.site(); S.floor(); S.cols(1); S.props(1); S.beams(1); S.topping(1, True); S.bars(3.0, 4.0)
    def s14(S): S.site(); S.frame(1, stairs=False); S.props(1, 3.2); S.cols(2, True); S.props(2, new=True); S.beams(2, True); S.topping(2, True); S.bars(6.0, 7.0, True)
    def s15(S): S.site(); S.frame(2, stairs=False); S.props(2, 3.2); S.cols(3, True); S.props(3, new=True); S.beams(3, True); S.topping(3, True)
    def s16(S): S.site(); S.frame(3, stairs=False); S.stairs(5, True)
    def s17(S): S.site(); S.frame(3); [S.walls(L, True) for L in (1, 2, 3)]
    def s18(S): S.site(); S.frame(3); S.shell(); S.it.pop(); S.parapet(True)
    def s19(S): S.site(); S.frame(3); S.shell()
    def s20(S): S.site(); S.frame(3); [S.walls(L, True) for L in (1, 2, 3)]; S.parapet(True)
    def s21(S): S.site(); S.frame(3); S.shell(); S.membrane(True)
    def s22(S): S.site(); S.frame(3); S.shell(); S.membrane()
    def s24(S): S.site(); S.frame(3); S.shell(); S.membrane(); S.roofkit(True)
    def s25(S): S.frame(3); S.shell(); S.membrane(); S.roofkit(); S.garden(True)
    def s26(S): S.frame(3); S.shell(); S.membrane(); S.roofkit(); S.garden()
    # (título, texto, semanas, cantidad, cuidado, visita, escena)
    return [
        ("Cerrar el lote", "Tapial de lámina de 2.20 m con portón, caseta-bodega, sanitario, agua y luz provisionales.", (1, 1), "35 m", "Acta de vecindad con fotos antes de tocar nada.", None, s1),
        ("Trazar los ejes", "Niveletas fuera de la excavación, hilos en cada eje y nivel ±0.00 marcado. Revisar las dos diagonales.", (1, 2), "11 ejes", "Si las medidas del lote no cierran con T-01, parar.", "V1", s2),
        ("Excavar", "Zapatas a −1.50 (−2.05 al oriente; B3, B4 y E1 a −3.10, junto a la cisterna). Cisterna a −3.10. Guardar la tierra buena.", (2, 4), f"{Q['1.2']:.0f} m³", "Nada a menos de 0.60 m del borde. Ademar la cisterna.", None, s3),
        ("Armar y colar las zapatas", "Plantilla de 5 cm, parrilla sobre separadores de 7.5 cm, arranques de columna amarrados, y colar.", (4, 5), f"{nf}×", "No se cuela sin la visita del ingeniero.", "V2", s4),
        ("Pedestales y arranques", "Pedestal de 0.55 × 0.70 sobre cada zapata. Las 12 varillas #7 quedan salidas.", (5, 6), "24×", "Ganchos de 90° apoyados en la parrilla (E-11).", None, s5),
        ("Cisterna", "Fondo, muros y tapa de concreto f'c 280 con impermeabilizante. Llenar y esperar 72 h.", (5, 6), "6.5 m³", "Si baja el nivel, reparar antes de rellenar.", None, s6),
        ("Vigas de amarre", "Unen todos los pedestales a −0.20. En los linderos, viga de equilibrio VE-1.", (6, 7), "VA-1", "Dejar los pases de tuberías antes de colar.", None, s7),
        ("Rellenar y hacer el firme", "Relleno en capas de 15 cm, compactadas una por una al 95 % Proctor, hasta el nivel de piso.", (6, 7), "capas de 15 cm", "Solo material aprobado; nada de escombro.", None, s8),
        ("Armar las columnas", "12 #7 con estribos #4 a cada 10 cm y ganchos de 135°. Traslapes en la mitad de la altura.", (7, 8), "24×", "Separadores en las cuatro caras antes de encofrar.", "V3", s9),
        ("Encofrar y colar las columnas", "A plomo en dos direcciones. Colar hasta 2 cm bajo la viga y vibrar.", (8, 8), f"{Q['2.2'] / 3:.1f} m³", "Desencofrar a las 24 h y curar de inmediato.", None, s10),
        ("Puntales, vigas y viguetas", "Fondos de viga, acero de vigas y viguetas apoyadas 5 cm. Una línea de puntales a medio claro.", (9, 10), "viguetas a 0.70", "Puntales sobre piso firme, con cuñas apretadas.", None, s11),
        ("Bovedillas, malla y tuberías", "Bovedillas entre viguetas, malla 6×6 arriba, tuberías y camisas en su lugar. Mojar todo.", (10, 11), f"{A:.0f} m²", "Baranda en todo el borde antes de subir gente.", "V4", s12),
        ("Colar vigas y losa", "Una sola jornada con bomba: primero las vigas, luego la capa de 5 cm. De lo lejano hacia la bomba.", (11, 11), "35 m³", "Curar 7 días. Nada encima antes de 7 días.", None, s13),
        ("Repetir en el nivel 1", "Columnas, puntales, vigas, viguetas y losa N+6.00, igual que los pasos 9 a 13.", (12, 17), "pasos 9–13", "Dejar puntales en planta baja mientras se cuela arriba.", "V5", s14),
        ("Repetir en el nivel 2", "Columnas y losa de azotea N+9.00. Dejar anclas de pérgolas y postes, y pases de bajantes.", (17, 22), "pasos 9–13", "Arranques de las columnetas del pretil.", "V6", s15),
        ("Escalera", "Seis tramos y tres descansos, uno por nivel, detrás de cada losa. Junta de 2 cm en la llegada.", (10, 24), "6 tramos", "Barandal provisional desde el primer día.", None, s16),
        ("Pegar el bloque", "Nivel por nivel, al quitar los puntales. Bloque de 15 afuera y de 10 adentro.", (13, 27), f"{Q['3.1'] + Q['3.2']:,.0f} m²", "Junta de 2 cm contra columnas y vigas (E-12).", None, s17),
        ("Pretil de azotea", "Bloque con columnetas a cada 2.00 m y solera de remate. Rebalses hacia el pasaje.", (23, 27), "h 1.30", "Sin pretil terminado no hay impermeabilización.", None, s18),
        ("Tuberías y ductos", "Agua, drenajes y electricidad en muros y cielos, antes de repellar. Montantes por los ductos DH y DE.", (16, 33), "150 psi · 2 h", "Probar a presión antes de tapar. Sin prueba no se cierra.", "V7", s19),
        ("Repellar", "Interior y fachadas. Las fachadas, desde el andamio con malla.", (22, 32), f"{Q['3.3'] + Q['3.4']:,.0f} m²", "Mojar el bloque; curar el repello 3 días.", None, s20),
        ("Impermeabilizar la azotea", "Mortero de pendiente, media caña y membrana. Tapar tragantes e inundar 48 h.", (24, 27), f"{Q['4.1']:.0f} m²", "Si gotea abajo, reparar y repetir la prueba.", None, s21),
        ("Cielos, pisos y azulejo", "Cielo falso después de las pruebas. Cerámica desde el centro de cada ambiente.", (28, 36), f"{Q['5.1'] + Q['5.2']:,.0f} m²", "Proteger el piso terminado con cartón.", None, s22),
        ("Puertas, ventanas, muebles y pintura", "Ventanas medidas en obra. Muebles sobre piso terminado. La última mano de pintura, al final.", (30, 39), "5 aptos.", "Guardar el material fino bajo llave.", None, s22),
        ("Pérgolas y velas de sombra", "Postes sobre las vigas, pérgolas y tres velas con tensores.", (35, 39), "3 velas", "Revisar anclajes con el ingeniero antes de fabricar.", None, s24),
        ("Quitar el tapial", "Desmontar andamio, tapial y caseta. Reponer la acera y sembrar el jardín.", (38, 39), "acera + jardín", "Dejar la calle como estaba, o mejor.", None, s25),
        ("Probar, limpiar y entregar", "Bombas, calentadores, tableros y llaves. Lista de pendientes y planos como construido.", (39, 40), "✓", "No se recibe con pendientes sin fecha.", "V8", s26),
    ]

DET = {4: "F-17", 5: "F-17", 6: "F-15", 9: "F-11", 10: "F-11", 11: "F-18", 12: "F-18", 13: "F-18", 16: "F-14", 17: "F-17", 19: "F-12, F-13 y F-20", 20: "F-21", 21: "F-16", 22: "F-21 y F-22", 23: "F-14, F-18 y F-22", 26: "F-13 y F-15"}
def _icon(fr, kind, x, y):
    if kind == "clock":
        fr.add_patch(Circle((x, y), 0.075, fc="white", ec=INK, lw=0.8)); fr.plot([x, x], [y, y + 0.05], color=INK, lw=0.8); fr.plot([x, x + 0.035], [y, y], color=INK, lw=0.8)
    elif kind == "crew":
        for dx in (-0.045, 0.045): fr.add_patch(Circle((x + dx, y + 0.045), 0.026, fc=INK, ec="none")); fr.add_patch(FancyBboxPatch((x + dx - 0.03, y - 0.075), 0.06, 0.085, boxstyle="round,pad=0,rounding_size=0.02", fc=INK, ec="none"))
    elif kind == "warn":
        fr.add_patch(MPoly([(x - 0.085, y - 0.07), (x + 0.085, y - 0.07), (x, y + 0.085)], closed=True, fc="#ffd84d", ec=INK, lw=0.8)); fr.text(x, y - 0.022, "!", fontsize=6.0, fontweight="bold", ha="center", va="center")
    elif kind == "check":
        fr.add_patch(Rectangle((x - 0.07, y - 0.07), 0.14, 0.14, fc="white", ec=ACC, lw=1.1)); fr.plot([x - 0.04, x - 0.01, x + 0.05], [y, y - 0.035, y + 0.045], color=ACC, lw=1.1)

def _cell(fig, fr, x0, y0, W, H, n, st, E, wc):
    title, text, (w0, w1), q, care, visit, fn = st
    if n in DET: fr.text(x0 + W - 0.57, y0 + H - 0.58, "detalle en " + DET[n], fontsize=5.2, ha="center", va="center", color="#9a3d12", fontweight="bold")
    fr.add_patch(Rectangle((x0, y0), W, H, fc="white", ec="#bdbdbd", lw=0.5))
    fr.text(x0 + 0.12, y0 + H - 0.30, str(n), fontsize=22, fontweight="bold", va="center", ha="left", color=INK)
    tw = textwrap.wrap(title, 26)
    for j, ln in enumerate(tw): fr.text(x0 + (0.50 if n < 10 else 0.72), y0 + H - 0.22 - 0.17 * j + (0.0 if len(tw) > 1 else -0.08), ln, fontsize=7.6, fontweight="bold", va="center")
    fr.add_patch(FancyBboxPatch((x0 + W - 1.02, y0 + H - 0.44), 0.90, 0.28, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec=INK, lw=0.9)); fr.text(x0 + W - 0.57, y0 + H - 0.30, q, fontsize=6.4 if len(q) < 9 else 5.0, fontweight="bold", ha="center", va="center")
    ax = fig.add_axes([(x0 + 0.03) / PW, (y0 + 1.20) / PH, (W - 0.06) / PW, (H - 1.70) / PH]); ax.axis("off"); ax.set_aspect("equal"); ax._chart = True
    S = Scene(); fn(S); proj = draw(ax, S)
    if n == 2:
        for xg in m.GX.values():
            a, b = proj((xg, 0.45, 0.6))[0], proj((xg, m.yn(xg) - 0.45, 0.6))[0]; ax.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=3)
        for yg in m.GY.values():
            a, b = proj((0.6, yg, 0.3))[0], proj((26.3, yg, 0.3))[0]; ax.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=3)
    if n == 19:
        for xd in (11.76, 14.24):
            P = [proj((xd, 2.9, z))[0] for z in (0.0, 9.0)]; ax.plot([P[0][0], P[1][0]], [P[0][1], P[1][1]], color=ACC, lw=2.2, zorder=40, solid_capstyle="round")
            for z in (2.75, 5.75, 8.75):
                P = [proj(p)[0] for p in ((3.5, 5.2, z), (xd, 5.2, z), (xd, 2.9, z), (xd, 5.2, z), (22.5, 5.2, z))]; ax.plot([p[0] for p in P], [p[1] for p in P], color=ACC, lw=1.0, zorder=40)
    top = E["y1"] + 0.6
    if n <= 10: top = max(proj((x, y, 4.6))[0][1] for x, y in m.LOT) + 0.3                # pasos a nivel de suelo: encuadre más cerrado
    ax.set_xlim(E["x0"] - 0.6, E["x1"] + 0.6); ax.set_ylim(E["y0"] - 0.3, top)
    yy = y0 + 1.10
    for ln in textwrap.wrap(text, 64)[:3]: fr.text(x0 + 0.12, yy, ln, fontsize=5.9, va="center"); yy -= 0.14
    yb = y0 + 0.50
    _icon(fr, "warn", x0 + 0.21, yb); 
    for j, ln in enumerate(textwrap.wrap(care, 58)[:2]): fr.text(x0 + 0.36, yb + (0.065 if len(care) > 58 else 0.0) - 0.13 * j, ln, fontsize=5.6, va="center", fontweight="bold")
    yc = y0 + 0.18
    _icon(fr, "clock", x0 + 0.21, yc); fr.text(x0 + 0.36, yc, f"semana {w0}" if w0 == w1 else f"semanas {w0} a {w1}", fontsize=5.5, va="center")
    _icon(fr, "crew", x0 + 1.52, yc); fr.text(x0 + 1.68, yc, f"{max(wc[w0:w1 + 1])} en obra", fontsize=5.5, va="center")
    if visit: _icon(fr, "check", x0 + 2.52, yc); fr.text(x0 + 2.66, yc, f"visita {visit} del ingeniero", fontsize=5.5, va="center", color="#9a3d12", fontweight="bold")

def _part(fig, fr, x, y, items, label, count):
    ax = fig.add_axes([x / PW, (y + 0.42) / PH, 1.15 / PW, 0.95 / PH]); ax.axis("off"); ax.set_aspect("equal"); ax._chart = True
    sf.render(ax, items, zo=2, lw=0.4); ax.autoscale_view(); ax.margins(0.08)
    fr.text(x + 0.575, y + 0.28, count, fontsize=8.0, fontweight="bold", ha="center", va="center"); fr.text(x + 0.575, y + 0.10, label, fontsize=5.0, ha="center", va="center", color=INK2)

def _intro(fig, fr, x0, y0, W, H):
    Q = sf2.qty(); A = m.FLOOR.area; nb = len(list(m.beam_lines()))
    fr.add_patch(Rectangle((x0, y0), W, H, fc="#f7f5f0", ec="#bdbdbd", lw=0.5))
    fr.text(x0 + 0.20, y0 + H - 0.30, "ANTES DE EMPEZAR", fontsize=11, fontweight="bold", va="center")
    fr.text(x0 + 0.20, y0 + H - 0.55, "Edificio de 5 apartamentos, de la primera estaca a la entrega, en 26 pasos. Cada viñeta es un paso; lo naranja es lo que se hace en ese paso.", fontsize=5.6, va="center", color=INK2)
    fr.text(x0 + 0.20, y0 + H - 0.86, "PIEZAS PRINCIPALES (CANTIDADES APROXIMADAS)", fontsize=6.0, fontweight="bold", va="center")
    parts = [([(box(0, 0, 2, 2), 0, 0.45, OLD, 1), (box(0.72, 0.65, 1.28, 1.35), 0.45, 1.3, OLD, 1)], "zapatas con pedestal", f"{len(m.footings())}×"),
             ([(box(0, 0, 0.4, 0.55), 0, 3.0, OLD, 1)], "tramos de columna C-1", "72×"), ([(box(0, 0, 4.0, 0.3), 0, 0.5, OLD, 1)], "vigas, en 3 niveles", f"{3 * nb}×"),
             ([(box(0, 0, 4.0, 0.12), 0, 0.2, "#bdbdbd", 1)], "viguetas, en 3 losas", f"{3 * A / 0.70:,.0f} m"), ([(box(0, 0, 0.58, 0.2), 0, 0.2, "#f1eadc", 1)], "bovedillas", f"{3 * A * 7.1 / 100:.0f} cientos"),
             ([(box(0, 0, 0.4, 0.15), 0, 0.2, OLD, 1)], "bloques de 15 y de 10", f"{(Q['3.1'] + Q['3.2']) * 12.5 / 1000:.1f} mil")]
    for i, (it, lb, ct) in enumerate(parts): _part(fig, fr, x0 + 0.20 + i * 1.27, y0 + H - 2.32, it, lb, ct)
    yy = y0 + H - 2.50
    for t1, t2 in (("CONCRETO", "unos 273 m³ en 11 colados, 45 camiones (F-06)"), ("ACERO", "cortado y doblado según la planilla E-14 y E-15"), ("PLAZO", "40 semanas; 12 de las 19 actividades son críticas (F-04)"),
                   ("EQUIPO MAYOR", "retroexcavadora, compactadora, bomba de concreto, vibradores,"), ("", "puntales, andamio con malla y malacate")):
        fr.text(x0 + 0.20, yy, t1, fontsize=5.6, fontweight="bold", va="center"); fr.text(x0 + 1.35, yy, t2, fontsize=5.6, va="center"); yy -= 0.17
    yy -= 0.02; fr.text(x0 + 0.20, yy, "CÓMO LEER CADA PASO", fontsize=6.0, fontweight="bold", va="center"); yy -= 0.21
    for k, t in (("warn", "Cuidado que no se puede saltar."), ("clock", "Semanas del cronograma F-04."), ("crew", "Personal estimado en obra esas semanas."), ("check", "Punto de espera: no se sigue sin la visita y la firma del ingeniero.")):
        _icon(fr, k, x0 + 0.30, yy); fr.text(x0 + 0.50, yy, t, fontsize=5.4, va="center"); yy -= 0.19
    fr.add_patch(FancyBboxPatch((x0 + 4.75, y0 + 0.18), W - 4.95, 1.30, boxstyle="round,pad=0,rounding_size=0.06", fc="white", ec=INK, lw=0.9))
    fr.text(x0 + 4.90, y0 + 1.28, "SI ALGO NO COINCIDE", fontsize=6.2, fontweight="bold", va="center")
    for j, ln in enumerate(["Medidas, niveles, acero o suelo distintos a los planos:", "parar, tomar fotos y llamar al ingeniero.", "Nunca resolverlo en obra «a ojo».", "Los detalles mandan: este manual solo ordena los pasos."]): fr.text(x0 + 4.90, y0 + 1.06 - 0.18 * j, ln, fontsize=5.5, va="center")

def _sheet(pdf, code, idx, part, intro=False):
    ST = _steps(); fig, fr = page(code, f"Manual de construcción paso a paso ({part} de 4)", "Sin escala")
    E = sf2._extent(); wc = sf2.weekly_crew(); W, H = 3.985, 4.40; k = 0
    if intro: _intro(fig, fr, 0.55, 10.62 - (H + 0.04), 2 * W + 0.035, H); k = 2
    for n in idx:
        col, row = k % 4, k // 4
        _cell(fig, fr, 0.55 + col * (W + 0.035), 10.62 - (row + 1) * (H + 0.04), W, H, n, ST[n - 1], E, wc); k += 1
    if k < 8:
        x0 = 0.55 + (k % 4) * (W + 0.035); y0 = 10.62 - 2 * (H + 0.04); Wb = (8 - k) * (W + 0.035) - 0.035
        fr.add_patch(Rectangle((x0, y0), Wb, H, fc="#f7f5f0", ec="#bdbdbd", lw=0.5)); fr.text(x0 + 0.25, y0 + H - 0.35, "DESPUÉS DE ENTREGAR", fontsize=11, fontweight="bold", va="center")
        for j, ln in enumerate(["Guardar los planos como construido, las garantías y los manuales de bombas y calentadores.", "Cada año, antes de las lluvias: limpiar tragantes y revisar la membrana de la azotea.",
                                "Cada 6 meses: probar las dos bombas y limpiar la cisterna.", "Desmontar las velas de sombra cuando haya aviso de vientos fuertes.", "No abrir huecos en vigas, columnas ni losas sin consultar al ingeniero."]):
            fr.text(x0 + 0.25, y0 + H - 0.75 - 0.24 * j, "•  " + ln, fontsize=6.0, va="center")
        yt = y0 + H - 2.15
        fr.text(x0 + 0.25, yt, "VISITAS DEL INGENIERO: PUNTOS DE ESPERA", fontsize=6.6, fontweight="bold", va="center")
        VIS = {"V1": "trazo, niveles y linderos contra T-01", "V2": "fondo de excavación, parrillas y arranques; acero de la cisterna", "V3": "columnas de planta baja: estribos, ganchos, traslapes y plomo",
               "V4": "losa N+3.00: vigas, viguetas, malla, bastones y tuberías", "V5": "columnas y losa N+6.00; puntales que se quedan abajo", "V6": "columnas y losa de azotea; anclas y arranques del pretil",
               "V7": "instalaciones probadas antes de cerrar muros y cielos", "V8": "pruebas finales, pendientes y planos como construido"}
        rows = [["Visita", "Antes de", "Qué revisa"]] + [[stp[5], f"paso {i + 1}: {stp[0].lower()}", VIS[stp[5]]] for i, stp in enumerate(ST) if stp[5]]
        table(fr, x0 + 0.25, yt - 0.12, [0.45, 2.15, 3.55], rows, fs=4.9, rh=0.17, align=["c", "l", "l"])
        xr = x0 + 6.75
        fr.text(xr, y0 + H - 0.35, "PRUEBAS QUE SE ANOTAN EN LA BITÁCORA", fontsize=6.6, fontweight="bold", va="center")
        rows = [["Prueba", "Criterio", "Hoja"], ["Relleno compactado", "95 % Proctor, capas de 15 cm", "E-02"], ["Concreto de cada colado", "4 cilindros: 7 y 28 días", "F-06"], ["Cisterna llena", "72 h sin bajar el nivel", "F-15"],
                ["Drenajes", "3 m de columna, 15 min", "H-10"], ["Agua fría y caliente", "150 psi durante 2 h", "F-12"], ["Azotea inundada", "48 h sin manchas abajo", "F-16"],
                ["Aislamiento eléctrico", "≥ 1 MΩ por circuito", "F-13"], ["Puesta a tierra", "≤ 10 Ω", "EL-13"], ["Equipo de bombeo", "arranca a 40 y para a 60 psi", "F-15"]]
        yb2 = table(fr, xr, y0 + H - 0.47, [1.45, 1.75, 0.50], rows, fs=4.9, rh=0.17, align=["l", "l", "c"])
        fr.text(xr + 4.05, y0 + H - 0.35, "DÓNDE ESTÁ EL DETALLE, PIEZA POR PIEZA", fontsize=6.6, fontweight="bold", va="center")
        rows = [["Hoja", "Tema", "Pasos"], ["F-11", "Columna", "9 y 10"], ["F-12", "Baño: tuberías y acabados", "19 y 22"], ["F-13", "Electricidad: tubos, cables y pruebas", "19 y 26"], ["F-14", "Escalera y cocina", "16 y 23"],
                ["F-15", "Cisterna y equipo de bombeo", "6 y 26"], ["F-16", "Azotea: impermeabilización y drenajes", "18 y 21"], ["F-17", "Zapata y pared de bloque", "4, 5 y 17"], ["F-18", "Losa de vigueta y bovedilla; ventana", "11 a 13 y 23"], ["F-19", "Acero y concreto: piezas pequeñas", "4 a 16"], ["F-20", "Uniones de tubería", "19"], ["F-21", "Repello, piso, azulejo y pintura", "20, 22 y 23"], ["F-22", "Puerta y cielo falso", "22 y 23"]]
        table(fr, xr + 4.05, y0 + H - 0.47, [0.45, 2.35, 0.75], rows, fs=4.9, rh=0.17, align=["c", "l", "c"])
        fr.text(xr, yb2 - 0.22, "Sin la prueba anotada y firmada no se pasa al paso siguiente. Los criterios son los de los planos citados; si el ingeniero fija otro, manda el suyo.", fontsize=5.0, va="center", color=INK2)
    fr.text(0.6, 1.50, "Lo naranja es lo nuevo de cada paso. Esquemas para ordenar el trabajo: las medidas, el acero y los detalles rigen en los planos que se citan en F-02 y F-03. Los pasos 14 a 23 se traslapan en el tiempo (F-04). Los pasos 22, 23 y 26 son trabajo interior: no se ven desde fuera.", fontsize=5.0, va="center", color=INK2)
    save(pdf, fig)

def F07(pdf): _sheet(pdf, "F-07", [1, 2, 3, 4, 5, 6], 1, intro=True)
def F08(pdf): _sheet(pdf, "F-08", [7, 8, 9, 10, 11, 12, 13, 14], 2)
def F09(pdf): _sheet(pdf, "F-09", [15, 16, 17, 18, 19, 20, 21, 22], 3)
def F10(pdf): _sheet(pdf, "F-10", [23, 24, 25, 26], 4)
