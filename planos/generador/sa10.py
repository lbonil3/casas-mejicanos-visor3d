# -*- coding: utf-8 -*-
"""A-33 a A-35 y T-02: pisos de planta baja, isométrico explotado, velas de sombra y plano de trazo."""
import math
import m, plans, sx
from dr import *
from shapely.geometry import Polygon, LineString, box

RED, BLU = "#b3261e", "#1f5fa8"
_C30, _S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
def iso(x, y, z): return ((x - y) * _C30, (x + y) * _S30 + z)


# ====================================================================================== A-33 pisos PB
def A33(pdf):
    fig, fr = page("A-33", "Despiece de pisos de planta baja", "1:75")
    ax = sax(fig, 0.55, 2.0, (-0.6, 28.4), (-0.4, 13.6), 75)
    plans.draw_lot(ax); qty = {}
    for r in m.room_polys("PB"):
        if r["fin"] in sx.TILE and (r["code"].startswith("C-") or r["fin"] == "VES"):
            s, fc, _ = sx.TILE[r["fin"]]; sx.tile_room(ax, r["poly"], s, fc); qty.setdefault(r["fin"], []).append(r)
        elif r["fin"] == "PB-PQ": shp(ax, r["poly"], fc="#ecebe7", ec="none", z=1)
        elif r["fin"] == "SERV": shp(ax, r["poly"], fc="#e3e6e8", ec="none", z=1)
    plans.draw_walls(ax, "PB"); plans.draw_openings(ax, "PB", tags=False, ext_tags=False); plans.stair(ax, "PB")
    plans.room_labels(ax, "PB", area=True, codes=True, npt=False, fs=4.4)
    north(ax, 27.3, 0.6)
    dtitle(fr, 0.6, 1.77, 1, "DESPIECE DE PISOS — PLANTA BAJA", "1:75", "arranque al centro de cada ambiente (⊕); cortes iguales en los bordes", fs=7.4)
    rows = [["Ambiente", "Acabado", "Formato", "Área (m²)", "+8 % (m²)"]]; tot = 0.0
    for k, rs in qty.items():
        for r in rs:
            s, fc, t = sx.TILE[k]; rows.append([f"{r['code']} {r['name']}", t, f"{int(s * 100)} × {int(s * 100)}", f"{r['area']:.1f}", f"{r['area'] * 1.08:.1f}"]); tot += r["area"]
    rows.append(["Total cerámica PB", "", "", f"{tot:.1f}", f"{tot * 1.08:.1f}"])
    pq = sum(r["area"] for r in m.room_polys("PB") if r["fin"] == "PB-PQ"); sv = sum(r["area"] for r in m.room_polys("PB") if r["fin"] == "SERV")
    fr.text(11.75, 10.5, "CUADRO DE PISOS DE PLANTA BAJA", fontsize=6.6, fontweight="bold")
    yb = table(fr, 11.75, 10.4, [1.55, 1.6, 0.5, 0.55, 0.55], rows, fs=4.8, rh=0.17, wrap=[28, 30, None, None, None], align=["l", "l", "c", "r", "r"], bold_rows=(len(rows) - 1,))
    rows = [["Otros pisos", "Acabado", "Área (m²)"], ["Estacionamientos", "concreto; acabado según A-23, pendientes según A-02", f"{pq:.1f}"],
            ["Bodegas, basura, bombas y pasillo", "concreto; acabado según A-23", f"{sv:.1f}"]]
    table(fr, 6.45, 10.4, [1.65, 2.75, 0.7], rows, fs=4.8, rh=0.17, wrap=[30, 52, None], align=["l", "l", "r"])
    notes(fr, 0.7, 10.52, [
        "NOTAS",
        "1. Mismo criterio de A-26: iniciar cada ambiente en su punto de arranque (⊕), con hilos a escuadra; cortes iguales en bordes y nunca menores de media pieza a la vista.",
        "2. Apartamento C: la sala-comedor-cocina se enchapa como un solo paño; junta de dilatación bajo la puerta del hall.",
        "3. Baño C-04: pendiente de 1.5 % hacia la coladera en la zona de ducha; piezas antideslizantes.",
        "4. Vestíbulo: cerámica de tráfico alto (PEI 4), con tira antideslizante en el umbral de P-1.",
        "5. Estacionamientos: juntas de control aserradas a cada 3.00 m en ambos sentidos, coincidiendo con los ejes de columnas.",
        "6. Las áreas incluyen el espacio bajo muebles fijos; el 8 % cubre cortes y reposición.",
    ], fs=4.7, width=128, lh=1.18)
    save(pdf, fig)


# ====================================================================================== A-34 isométrico explotado
def _prism(ax, poly, z0, z1, fc, ec="k", lw=0.3, zo=3):
    zo = zo + z0 * 10
    """Prisma visto desde el surponiente: caras con normal hacia −x o −y, y la tapa."""
    c = list(poly.exterior.coords)
    if not poly.exterior.is_ccw: c = c[::-1]
    for a, b in zip(c[:-1], c[1:]):
        nx, ny = (b[1] - a[1]), -(b[0] - a[0])                      # normal exterior (ccw)
        if nx + ny < -1e-9:
            q = [iso(a[0], a[1], z0), iso(b[0], b[1], z0), iso(b[0], b[1], z1), iso(a[0], a[1], z1)]
            ax.fill([p[0] for p in q], [p[1] for p in q], fc=fc[1], ec=ec, lw=lw, zorder=zo)
    t = [iso(x, y, z1) for x, y in c]; ax.fill([p[0] for p in t], [p[1] for p in t], fc=fc[0], ec=ec, lw=lw, zorder=zo + 0.01)

def _level(ax, lv, zb, label, sub):
    fl = m.FLOOR
    _prism(ax, fl, zb - 0.25, zb, ("#f4f1ea", "#cfcac0"), zo=2)
    walls = []
    env = m.ENV + [m.ENV[0]]
    for a, b in zip(env[:-1], env[1:]): walls.append(LineString([a, b]).buffer(0.075, cap_style=2).intersection(fl.buffer(0.01)))
    px0, px1, py0 = m.PATIO_X0, m.PATIO_X1, m.PATIO_Y0
    for a, b in (((px0, py0), (px1, py0)), ((px0, py0), (px0, m.yb(px0))), ((px1, py0), (px1, m.yb(px1)))): walls.append(LineString([a, b]).buffer(0.075, cap_style=2))
    for (x0, y0, x1, y1, t) in m.IW[lv]: walls.append(LineString([(x0, y0), (x1, y1)]).buffer(t / 2, cap_style=2))
    polys = []
    for w in walls:
        for g in getattr(w, "geoms", [w]):
            if g.geom_type == "Polygon" and g.area > 0.01: polys.append(g)
    H = 1.15
    for g in sorted(polys, key=lambda g: -(g.centroid.x + g.centroid.y)): _prism(ax, g, zb, zb + H, ("#5a5a5a", "#e9e6df"), zo=4 + (60 - g.centroid.x - g.centroid.y) * 0.01)
    for r in m.room_polys(lv):
        p = r["poly"].representative_point(); q = iso(p.x, p.y, zb + 0.02)
        if r["area"] > 5: ax.text(q[0], q[1], r["name"].split(" (")[0][:22], fontsize=3.4, ha="center", va="center", color="#333", zorder=3.5 + zb * 10, rotation=0)
    q = iso(-0.5, 1.0, zb); ax.text(q[0] - 1.2, q[1] + 0.6, label, fontsize=7.0, fontweight="bold", ha="right", va="center", zorder=999); ax.text(q[0] - 1.2, q[1] - 0.45, sub, fontsize=4.8, ha="right", va="center", color="#555", zorder=999)

def A34(pdf):
    fig, fr = page("A-34", "Isométrico explotado por nivel", "Sin escala")
    fr.text(0.7, 10.48, "ISOMÉTRICO EXPLOTADO — CÓMO SE APILAN LOS NIVELES", fontsize=8, fontweight="bold")
    fr.text(0.7, 10.29, "Vista desde el surponiente, con los muros cortados a 1.15 m sobre cada piso. Los niveles están separados para que se vea el interior; la altura real de piso a piso es 3.00 m.", fontsize=5.6, color="#333")
    ax = fig.add_axes([0.6 / PW, 1.55 / PH, 11.6 / PW, 8.6 / PH]); ax.set_aspect("equal"); ax.axis("off"); ax._chart = True
    ax.set_xlim(-37.0, 31.5); ax.set_ylim(-2.5, 48.3)
    G = 9.0
    _level(ax, "PB", 0.0, "PLANTA BAJA  ±0.00", "5 estacionamientos, vestíbulo, bodegas y apartamento C")
    _level(ax, "T", G, "NIVEL 1  +3.00", "apartamentos A (poniente) y B (oriente)")
    _level(ax, "T", 2 * G, "NIVEL 2  +6.00", "apartamentos A y B, iguales al nivel 1")
    zb = 3 * G
    _prism(ax, m.FLOOR, zb - 0.25, zb, ("#efe7da", "#cfcac0"), zo=2)
    env = m.ENV + [m.ENV[0]]
    for a, b in sorted(zip(env[:-1], env[1:]), key=lambda s: -(s[0][0] + s[0][1] + s[1][0] + s[1][1])): _prism(ax, LineString([a, b]).buffer(0.075, cap_style=2), zb, zb + 1.30, ("#5a5a5a", "#e9e6df"), zo=4)
    for (x0, y0, x1, y1) in m.PERGOLAS:
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            p, q = iso(x, y, zb), iso(x, y, zb + 2.45); ax.plot([p[0], q[0]], [p[1], q[1]], color="#7a5230", lw=1.2, zorder=700)
        t = [iso(x, y, zb + 2.45) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]; ax.plot([p[0] for p in t], [p[1] for p in t], color="#7a5230", lw=1.2, zorder=700)
        n = 9
        for k in range(1, n): p, q = iso(x0 + (x1 - x0) * k / n, y0, zb + 2.45), iso(x0 + (x1 - x0) * k / n, y1, zb + 2.45); ax.plot([p[0], q[0]], [p[1], q[1]], color="#7a5230", lw=0.5, zorder=700)
    for s in m.SAILS:
        t = [iso(x, y, zb + (z - m.Z_AZ)) for x, y, z in s]; ax.fill([p[0] for p in t], [p[1] for p in t], fc="#f3e7cf", ec="#a08060", lw=0.6, alpha=0.85, zorder=710)
    for (x, y, z) in m.SAIL_POSTS:
        p, q = iso(x, y, zb), iso(x, y, zb + (z - m.Z_AZ)); ax.plot([p[0], q[0]], [p[1], q[1]], color="#555", lw=1.2, zorder=705)
    q = iso(-0.5, 1.0, zb); ax.text(q[0] - 1.2, q[1] + 0.6, "AZOTEA  +9.00", fontsize=7.0, fontweight="bold", ha="right", va="center"); ax.text(q[0] - 1.2, q[1] - 0.45, "terraza común: 2 pérgolas y 3 velas de sombra", fontsize=4.8, ha="right", va="center", color="#555")
    # escalera como hilo conductor
    S = m.ST; xs, ys = (S["x0"] + S["x1"]) / 2, (S["y0"] + S["y2"]) / 2
    p, q = iso(xs, ys, 0.0), iso(xs, ys, zb + 1.2); ax.plot([p[0], q[0]], [p[1], q[1]], color=RED, lw=1.0, ls=(0, (4, 2)), zorder=900); ax.text(q[0] + 0.4, q[1] + 0.3, "escalera común\n(patio)", fontsize=4.8, color=RED, va="bottom")
    Sn = __import__("sa").site_numbers()
    rows = [["Nivel", "Uso", "Área útil (m²)"], ["Planta baja", "apartamento C (1 dormitorio)", f"{Sn['C']:.1f}"], ["Nivel 1", "apartamento A + apartamento B", f"{Sn['A']:.1f} + {Sn['B']:.1f}"],
            ["Nivel 2", "apartamento A + apartamento B", f"{Sn['A']:.1f} + {Sn['B']:.1f}"], ["Azotea", "terraza de uso común", "—"]]
    fr.text(12.6, 10.0, "QUÉ HAY EN CADA NIVEL", fontsize=6.6, fontweight="bold")
    yb = table(fr, 12.6, 9.9, [0.95, 1.95, 1.05], rows, fs=5.4, rh=0.19, align=["l", "l", "r"])
    notes(fr, 12.6, yb - 0.2, [
        "CÓMO LEERLO",
        "1. Las columnas quedan en el mismo lugar en todos los niveles; los muros de bloque no cargan.",
        "2. El patio al norte atraviesa los tres niveles: por él suben la escalera y la luz a los pasillos.",
        "3. Los baños de los niveles 1 y 2 quedan uno sobre otro para compartir bajantes (H-10).",
        "4. En planta baja el frente es estacionamiento abierto con cortinas; el apartamento C ocupa el extremo oriente.",
        "5. Esquema para entender el edificio: no se dibujan puertas, ventanas ni muebles. Las medidas rigen en A-02 a A-07.",
    ], fs=5.4, width=62)
    save(pdf, fig)


# ====================================================================================== A-35 velas de sombra
def A35(pdf):
    fig, fr = page("A-35", "Velas de sombra de azotea: planta, alzado y anclajes", "Indicada")
    ax = sax(fig, 0.7, 6.85, (3.2, 22.5), (0.4, 7.3), 75)
    shp(ax, Polygon(m.ENV), fc="#f4f1ea", ec="#999", lw=0.4, z=1)
    for (x0, y0, x1, y1) in m.PERGOLAS: rect(ax, x0, y0, x1, y1, fc="#efe2cf", ec="#7a5230", lw=0.8, z=3); txt(ax, (x0 + x1) / 2, (y0 + y1) / 2, "pérgola", fs=4.4, color="#7a5230")
    for i, s in enumerate(m.SAILS):
        o = m.sail_outline(s); ax.fill([p[0] for p in o], [p[1] for p in o], fc="#f3e7cf", ec="#a08060", lw=0.8, alpha=0.9, zorder=4)
        cx, cy = sum(p[0] for p in s) / 4, sum(p[1] for p in s) / 4; txt(ax, cx, cy, f"VELA {i + 1}\n{m.sail_area(s):.1f} m²", fs=4.6, z=9)
        for (x, y, z) in s: line(ax, [(x, y), (x + (cx - x) * 0.07, y + (cy - y) * 0.07)], c="#444", lw=0.7, z=5); txt(ax, x + (0.35 if x > cx else -0.35), y + (0.28 if y > cy else -0.28), f"+{z:.2f}", fs=3.6, color=BLU)
    for (x, y, z) in m.SAIL_POSTS: ax.add_patch(Circle((x, y), 0.10, fc="#555", ec="k", lw=0.5, zorder=8))
    dim(ax, (m.SAIL_POSTS[0][0], 0.95), (m.SAIL_POSTS[2][0], 0.95), 0.0, f"{m.SAIL_POSTS[2][0] - m.SAIL_POSTS[0][0]:.2f}", fs=4.4); dim(ax, (22.0, m.SAIL_POSTS[0][1]), (22.0, m.SAIL_POSTS[1][1]), 0.0, f"{m.SAIL_POSTS[1][1] - m.SAIL_POSTS[0][1]:.2f}", fs=4.4, ext=False)
    north(ax, 3.9, 6.6, r=0.4)
    dtitle(fr, 0.6, 6.60, 1, "PLANTA DE VELAS Y POSTES", "1:75", "niveles de cada esquina sobre NPT ±0.00; postes sobre los ejes 4 y 5", fs=7.0)
    # alzado
    ax = sax(fig, 0.7, 4.75, (3.2, 22.5), (8.7, 12.4), 100)
    rect(ax, 3.2, 8.75, 22.5, 9.0, fc="#d8d5ce", ec="k", lw=0.5, z=2); rect(ax, 3.2, 9.0, 3.35, 10.30, fc="white", ec="k", lw=0.5, z=2)
    for (x0, y0, x1, y1) in m.PERGOLAS:
        for x in (x0, x1): rect(ax, x - 0.05, 9.0, x + 0.05, m.Z_PERG, fc="#7a5230", ec="k", lw=0.3, z=4)
        rect(ax, x0 - 0.15, m.Z_PERG - 0.12, x1 + 0.15, m.Z_PERG, fc="#7a5230", ec="k", lw=0.3, z=4)
    for (x, y, z) in m.SAIL_POSTS[::2]: rect(ax, x - 0.05, 9.0, x + 0.05, z, fc="#555", ec="k", lw=0.3, z=5)
    for s in m.SAILS:
        fr_ = sorted(s, key=lambda p: p[1])[:2]; fr_ = sorted(fr_); line(ax, [(fr_[0][0], fr_[0][2]), ((fr_[0][0] + fr_[1][0]) / 2, (fr_[0][2] + fr_[1][2]) / 2 - 0.12), (fr_[1][0], fr_[1][2])], c="#a08060", lw=1.2, z=6)
    for z, t in ((9.0, "azotea +9.00"), (m.Z_PERG, f"pérgola +{m.Z_PERG:.2f}"), (m.SAIL_POSTS[0][2], f"poste sur +{m.SAIL_POSTS[0][2]:.2f}")): line(ax, [(21.2, z), (22.3, z)], c="#777", lw=0.3, z=3); txt(ax, 22.4, z + 0.13, t, fs=3.8, ha="right")
    dim(ax, (13.0, 9.0), (13.0, m.SAIL_POSTS[1][2]), 0.0, f"{m.SAIL_POSTS[1][2] - 9.0:.2f} libre mín.", fs=4.2, ext=False)
    dtitle(fr, 0.6, 4.50, 2, "ALZADO SUR (BORDE FRONTAL DE LAS VELAS)", "1:100", "caída hacia el norte para escurrir la lluvia", fs=7.0)
    # detalle de base de poste
    ax = sax(fig, 0.9, 1.95, (-0.55, 0.85), (-0.48, 0.40), 15)
    rect(ax, -0.55, -0.25, 0.75, 0.0, fc="#d8d5ce", ec="k", lw=0.5, z=2, hatch=".."); rect(ax, -0.15, -0.62, 0.15, -0.25, fc="#d8d5ce", ec="k", lw=0.5, z=2, hatch="..")
    rect(ax, -0.15, 0.0, 0.15, 0.012, fc="#444", ec="k", lw=0.4, z=5); rect(ax, -0.057, 0.012, 0.057, 0.40, fc="#aab0b6", ec="k", lw=0.6, z=4)
    for x in (-0.11, 0.11): line(ax, [(x, 0.03), (x, -0.18)], c="k", lw=1.2, z=6); rect(ax, x - 0.018, 0.012, x + 0.018, 0.03, fc="#222", ec="k", lw=0.3, z=6)
    ax.add_patch(MPoly([(0.057, 0.012), (0.14, 0.012), (0.057, 0.16)], closed=True, fc="#888", ec="k", lw=0.4, zorder=5))
    leader(ax, (0.0, 0.33), (0.22, 0.33), "tubo de acero Ø 4\" ced. 40,\ngalvanizado y pintado", fs=4.4); leader(ax, (0.12, 0.006), (0.22, 0.17), "placa 300 × 300 × 12 mm\ncon 4 cartelas", fs=4.4)
    leader(ax, (0.11, -0.10), (0.22, -0.12), "4 anclas Ø ⅝\" con taquete químico,\nempotradas 0.18 en la viga", fs=4.4); leader(ax, (-0.3, -0.12), (-0.50, -0.40), "losa", fs=4.4); txt(ax, 0.0, -0.40, "viga del eje", fs=4.2)
    leader(ax, (-0.15, 0.006), (-0.52, 0.22), "sellar el perímetro\ncon poliuretano sobre la\nimpermeabilización", fs=4.4)
    dtitle(fr, 0.8, 1.70, 3, "BASE DE POSTE SOBRE VIGA", "1:15", None, fs=7.0)
    # detalle de esquina
    ax = sax(fig, 6.2, 1.95, (-0.45, 1.15), (-0.12, 0.75), 15)
    rect(ax, -0.057, -0.12, 0.057, 0.62, fc="#aab0b6", ec="k", lw=0.6, z=4); rect(ax, -0.07, 0.62, 0.07, 0.635, fc="#444", ec="k", lw=0.4, z=5)
    ax.add_patch(Circle((0.085, 0.52), 0.028, fc="white", ec="k", lw=0.9, zorder=6)); line(ax, [(0.11, 0.515), (0.30, 0.47)], c="k", lw=1.6, z=6); rect(ax, 0.30, 0.445, 0.42, 0.495, fc="#ccc", ec="k", lw=0.5, z=6)
    line(ax, [(0.42, 0.47), (0.52, 0.45)], c="k", lw=1.2, z=6); ax.add_patch(MPoly([(0.52, 0.47), (0.85, 0.52), (0.85, 0.20), (0.56, 0.40)], closed=True, fc="#f3e7cf", ec="#a08060", lw=0.8, zorder=5))
    ax.add_patch(Circle((0.55, 0.445), 0.02, fc="white", ec="k", lw=0.7, zorder=7))
    leader(ax, (0.085, 0.55), (0.18, 0.68), "argolla soldada al poste", fs=4.4); leader(ax, (0.36, 0.445), (0.12, 0.10), "tensor inox. de ojo y gancho ½\"\n(permite templar y desmontar)", fs=4.4)
    leader(ax, (0.55, 0.425), (-0.40, 0.25), "esquina reforzada con\nanillo inox. y cinta de 50 mm", fs=4.4); leader(ax, (0.75, 0.38), (0.62, 0.02), "malla HDPE 340 g/m²,\ncable perimetral de 4 mm en dobladillo", fs=4.4)
    dtitle(fr, 6.1, 1.70, 4, "ESQUINA DE VELA Y TENSOR", "1:15", None, fs=7.0)
    rows = [["Vela", "Área (m²)", "Se fija a"], ["1", f"{m.sail_area(m.SAILS[0]):.1f}", "pérgola poniente + 2 postes"], ["2", f"{m.sail_area(m.SAILS[1]):.1f}", "4 postes"], ["3", f"{m.sail_area(m.SAILS[2]):.1f}", "2 postes + pérgola oriente"],
            ["Total", f"{sum(m.sail_area(s) for s in m.SAILS):.1f}", "4 postes Ø 4\""]]
    fr.text(12.2, 10.45, "CUADRO DE VELAS", fontsize=6.6, fontweight="bold")
    yb = table(fr, 12.2, 10.35, [0.6, 0.9, 2.4], rows, fs=5.4, rh=0.19, align=["c", "r", "l"], bold_rows=(4,))
    notes(fr, 12.2, yb - 0.18, [
        "NOTAS",
        "1. Velas de malla HDPE permeable (dejan pasar aire y algo de lluvia): no acumulan agua, pero sí reciben viento.",
        "2. Desmontar las velas cuando haya aviso de vientos fuertes o tormenta tropical; por eso los tensores son de gancho.",
        "3. Las fuerzas de viento sobre postes, pérgolas y anclas no están calculadas: las debe revisar el ingeniero estructural antes de fabricar.",
        "4. Los postes se anclan sobre vigas (ejes 4 y 5), nunca sobre la losa de vigueta sola.",
        "5. Pérgolas: detalle en A-25 y A-27. La base del poste es una propuesta coherente con el anclaje de A-27 (detalle 5); rige la que apruebe el ingeniero.",
    ], fs=5.3, width=72)
    save(pdf, fig)


# ====================================================================================== T-02 trazo
def T02(pdf):
    fig, fr = page("T-02", "Plano de trazo y nivelación", "1:100")
    ax = sax(fig, 0.6, 2.15, (-2.2, 29.6), (-2.3, 15.0), 100)
    shp(ax, m.LOTP, fc="#f8f6f1", ec="k", lw=0.9, z=1); shp(ax, Polygon(m.ENV), fc="none", ec="#888", lw=0.5, z=2, ls=(0, (4, 2)))
    for f in m.footings(): shp(ax, f["poly"], fc="#efe9dc", ec="#b9a988", lw=0.35, z=2)
    C = m.COLUMNS
    for k, x in m.GX.items(): line(ax, [(x, -1.5), (x, 14.0)], c=BLU, lw=0.35, ls=(0, (8, 2, 1, 2)), z=3); ax.add_patch(Circle((x, -1.75), 0.26, fc="white", ec=BLU, lw=0.6, zorder=8)); txt(ax, x, -1.75, k, fs=4.6, color=BLU)
    for k, y in m.GY.items(): line(ax, [(-1.3, y), (28.3, y)], c=BLU, lw=0.35, ls=(0, (8, 2, 1, 2)), z=3); ax.add_patch(Circle((-1.55, y), 0.26, fc="white", ec=BLU, lw=0.6, zorder=8)); txt(ax, -1.55, y, k, fs=4.6, color=BLU)
    for c in C:
        rect(ax, c["x"] - 0.20, c["y"] - 0.275, c["x"] + 0.20, c["y"] + 0.275, fc="#444", ec="k", lw=0.3, z=6); txt(ax, c["x"] + 0.30, c["y"] + 0.42, c["id"], fs=3.6, ha="left", z=9)
    for i, p in enumerate(m.LOT_MAIN): ax.add_patch(Circle(p, 0.22, fc="white", ec=RED, lw=0.8, zorder=9)); txt(ax, p[0], p[1], f"V{i + 1}", fs=4.0, color=RED, bold=True, z=10)
    xs = [0.0] + sorted(m.GX.values()); xs = [0.0] + sorted(set(round(c["x"], 2) for c in C if abs(c["y"] - m.GY["A"]) < 0.01))
    for a, b in zip(xs[:-1], xs[1:]): dim(ax, (a, -0.95), (b, -0.95), 0.0, f"{b - a:.2f}", fs=3.8)
    dim(ax, (-0.75, 0.0), (-0.75, m.GY["A"]), 0.0, f"{m.GY['A']:.2f}", fs=3.8, ext=False); dim(ax, (-0.75, m.GY["A"]), (-0.75, m.GY["B"]), 0.0, f"{m.GY['B'] - m.GY['A']:.2f}", fs=3.8, ext=False)
    a1 = next(c for c in C if c["id"] == "A1"); far = max((c for c in C if c["id"].startswith("B")), key=lambda c: c["x"]); a8 = max((c for c in C if c["id"].startswith("A")), key=lambda c: c["x"]); b1 = next(c for c in C if c["id"] == "B1")
    for p, q in ((a1, far), (b1, a8)):
        line(ax, [(p["x"], p["y"]), (q["x"], q["y"])], c=RED, lw=0.5, ls=(0, (3, 2)), z=5)
        txt(ax, (p["x"] + q["x"]) / 2, (p["y"] + q["y"]) / 2 + 0.3, f"diagonal {p['id']}–{q['id']} = {math.hypot(q['x'] - p['x'], q['y'] - p['y']):.2f}", fs=4.2, color=RED, bg="white")
    txt(ax, 13.0, -2.15, "línea base: lindero sur V1–V2 (Pje. Quinta Amalia)", fs=4.8, style="italic"); north(ax, -1.4, 14.0, r=0.5)
    dtitle(fr, 0.6, 1.88, 1, "TRAZO DE EJES Y COLUMNAS", "1:100", "coordenadas locales: origen en V1, eje X sobre el lindero sur", fs=7.2)
    rows = [["Col.", "X (m)", "Y (m)", "Col.", "X (m)", "Y (m)"]]; cs = sorted(C, key=lambda c: (c["id"][0], c["x"])); h = (len(cs) + 1) // 2
    for i in range(h):
        a = cs[i]; b = cs[i + h] if i + h < len(cs) else None
        rows.append([a["id"], f"{a['x']:.2f}", f"{a['y']:.2f}"] + ([b["id"], f"{b['x']:.2f}", f"{b['y']:.2f}"] if b else ["", "", ""]))
    fr.text(13.05, 10.5, "COORDENADAS DEL CENTRO DE CADA COLUMNA", fontsize=6.4, fontweight="bold")
    yb = table(fr, 13.05, 10.4, [0.5, 0.6, 0.6, 0.5, 0.6, 0.6], rows, fs=5.0, rh=0.165, align=["c", "r", "r", "c", "r", "r"])
    rows = [["Nivel", "Cota (m)"], ["NPT planta baja (vestíbulo y apto. C)", "±0.00"], ["Cara superior de viga de amarre", "−0.20"], ["Cara superior de zapatas", "−1.10"], ["Fondo de zapatas (E-03)", "−1.50"],
            ["Fondo de cisterna (excavación)", "−3.10"], ["Nivel 1 / Nivel 2 / Azotea", "+3.00 / +6.00 / +9.00"]]
    fr.text(13.05, yb - 0.2, "NIVELES DE REFERENCIA", fontsize=6.4, fontweight="bold")
    yb = table(fr, 13.05, yb - 0.3, [2.45, 0.95], rows, fs=5.0, rh=0.165, align=["l", "r"])
    notes(fr, 13.05, yb - 0.18, [
        "PROCEDIMIENTO",
        "1. Replantear primero los 4 vértices del lote con el levantamiento topográfico y confirmar medidas y ángulos contra T-01. Si no cierran, avisar antes de trazar.",
        "2. Fijar el banco de nivel (BN) en la acera del pasaje, fuera de la excavación: NPT ±0.00 = acera + 0.10 frente al vestíbulo.",
        "3. Tender la línea base sobre el lindero sur y, desde V1, medir las X; levantar las perpendiculares con estación total o 3-4-5.",
        "4. Colocar niveletas a 1.00 m fuera de la excavación y marcar en ellas cada eje con clavo y pintura.",
        "5. Comprobar las dos diagonales del plano antes de excavar: tolerancia ± 1 cm.",
        "6. Las columnas de los ejes 1 y 8 siguen los linderos inclinados: usar sus coordenadas, no las separaciones entre ejes.",
    ], fs=5.0, width=64)
    save(pdf, fig)
