"""Hojas de arquitectura: escalera, corte por fachada, baños, cocinas (A-16 a A-20)."""
import math
import m, mep, plans, elev
from dr import *
from shapely.geometry import box, Polygon, LineString

CON = dict(fc="#d9d9d9", ec="k", lw=0.5, hatch="..")
BLK = dict(fc="#efefef", ec="k", lw=0.5, hatch="////")

def crect(ax, x0, y0, x1, y1, kind="c", z=4, lw=0.5):
    d = {"c": CON, "b": BLK}[kind].copy(); d["lw"] = lw
    rect(ax, x0, y0, x1, y1, z=z, **d)

def zoom_plan(fig, x0, y0, level, xl, yl, scale, mode="arq", labels=True):
    ax = sax(fig, x0, y0, xl, yl, scale)
    plans.draw_walls(ax, level); plans.draw_openings(ax, level, tags=True, ext_tags=True); plans.stair(ax, level); plans.canopy(ax)
    plans.draw_furniture(ax, level)
    if labels: plans.room_labels(ax, level, area=True, npt=False, fs=6.0)
    return ax

# ------------------------------------------------------------------ A-16 escalera
def A16(pdf):
    fig, fr = page("A-16", "Escalera común: plantas, sección y detalles", "1:50 / 1:75 / 1:10 / 1:20")
    S = m.ST
    xl, yl = (10.95, 15.05), (6.0, 10.75)
    for i, (lv, t) in enumerate((("PB", "PLANTA PB"), ("N1", "PLANTA N1"), ("N2", "PLANTA N2"))):
        x0 = 0.75 + i * 3.55
        ax = sax(fig, x0, 6.35, xl, yl, 50)
        plans.draw_walls(ax, lv); plans.draw_openings(ax, lv, tags=False); plans.stair(ax, lv); plans.canopy(ax)
        if lv == "PB": plans.patio_pb(ax)
        # numeración de contrahuellas
        base = {"PB": 0, "N1": 0, "N2": 9}[lv]
        for k in range(9):
            if lv != "N2": txt(ax, S["x0"] + 0.12, S["y0"] + k * 0.28 + 0.14, str(k + 1 + (0 if lv == "PB" else 0)), fs=4.0, color="#333")
        for k in range(8): txt(ax, S["x1"] - 0.12, S["y1"] - k * 0.28 - 0.14, str(10 + k), fs=4.0, color="#333") if lv != "PB" else None
        dim(ax, (S["x0"], S["y0"]), (S["xm0"], S["y0"]), -0.30, fs=4.4); dim(ax, (S["xm1"], S["y0"]), (S["x1"], S["y0"]), -0.30, fs=4.4)
        dim(ax, (S["x1"], S["y0"]), (S["x1"], S["y1"]), -0.35, fs=4.4); dim(ax, (S["x1"], S["y1"]), (S["x1"], S["y2"]), -0.35, fs=4.4)
        dtitle(fr, x0, 6.1, i + 1, t, "1:50", {"PB": "NPT ±0.00", "N1": "NPT +3.00", "N2": "NPT +6.00"}[lv])
    # sección longitudinal (por tramo poniente)
    ax = sax(fig, 11.85, 3.3, (11.2, 4.2), (-1.0, 10.6), 75)
    elev.section(ax, ("x", 12.30), +1, (4.2, 11.2), labels=False)
    elev.stair_section(ax, 12.30)
    elev.level_marks(ax, 4.5, "L", extra=[(1.588, "+1.59"), (4.588, "+4.59")])
    dtitle(fr, 12.25, 3.05, 4, "SECCIÓN LONGITUDINAL", "1:75", "tramo poniente (B-B)")
    # detalle huella / contrahuella 1:10
    ax = sax(fig, 0.75, 1.75, (-0.15, 0.75), (-0.30, 0.48), 10)
    for k in range(2):
        x = k * 0.28; z = k * 0.1765
        crect(ax, x, z, x + 0.28, z + 0.1765)
        rect(ax, x - 0.02, z + 0.1765 - 0.01, x + 0.28, z + 0.1765 + 0.015, fc="#bdbdbd", ec="k", lw=0.4, z=5)   # piso cerámico antideslizante
        rect(ax, x - 0.02, z + 0.1765 - 0.008, x + 0.03, z + 0.1765 + 0.015, fc="#333", ec="k", lw=0.3, z=6)    # nariz
    ax.add_patch(MPoly([(0, 0), (0.56, 0.353), (0.56, 0.20), (0.0, -0.15)], fc="#d9d9d9", ec="k", lw=0.5, hatch="..", zorder=3))
    dim(ax, (0.28, 0.353 + 0.02), (0.56, 0.353 + 0.02), 0.06, "0.28", fs=5); dim(ax, (0.60, 0.1765), (0.60, 0.353), 0.0, "0.1765", fs=5, ext=False)
    leader(ax, (0.29, 0.36), (0.02, 0.44), "nariz con cinta antideslizante", fs=4.8)
    leader(ax, (0.20, 0.08), (0.38, -0.20), "losa inclinada e = 0.15 (E-07)", fs=4.8)
    dtitle(fr, 0.6, 1.62, 5, "HUELLA Y CONTRAHUELLA", "1:10")
    # baranda 1:20
    ax = sax(fig, 4.4, 1.75, (-0.1, 1.45), (-0.10, 1.10), 20)
    rect(ax, -0.1, -0.08, 1.45, 0.0, **CON)
    for x in (0.0, 1.20): rect(ax, x, 0.0, x + 0.05, 1.0, fc="#555", ec="k", lw=0.4, z=5)
    rect(ax, -0.05, 0.97, 1.30, 1.02, fc="#555", ec="k", lw=0.4, z=5)
    rect(ax, 0.0, 0.08, 1.25, 0.11, fc="#777", ec="k", lw=0.3, z=5)
    x = 0.10
    while x < 1.2: line(ax, [(x, 0.11), (x, 0.97)], lw=0.6, c="#555", z=5); x += 0.10
    line(ax, [(1.25, 0.90), (1.42, 0.90)], lw=1.2, c="#333", z=6)
    dim(ax, (1.35, 0.0), (1.35, 1.0), 0.0, "1.00", fs=5, ext=False); dim(ax, (0.05, 0.40), (0.15, 0.40), -0.06, "≤ 0.10", fs=4.6)
    leader(ax, (0.6, 1.0), (0.75, 1.08), "pasamanos tubo Ø 2\" acero pintado", fs=4.6)
    leader(ax, (0.4, 0.6), (0.55, 0.75), "barrotes 1/2\" @ 0.10 máx.", fs=4.6)
    dtitle(fr, 4.3, 1.62, 6, "BARANDA TÍPICA", "1:20")
    rows = [["Dato", "Valor", "Requisito"],
            ["Contrahuellas por nivel", "17 × 0.1765 m", "≤ 0.18 m (Art. VI.16)"], ["Huella", "0.28 m", "≥ 0.27 m (Art. VI.16)"],
            ["2 CH + H", "0.633 m", "0.61–0.65 m (confort)"], ["Ancho útil de tramos", "1.25 m (baranda anclada al canto)", "≥ 1.20 m (Art. VI.17)"],
            ["Descanso", "1.25 × 2.65 m", "≥ ancho del tramo"], ["Altura libre mínima", "2.80 m", "≥ 2.10 m"],
            ["Baranda / pasamanos", "h 1.00 / 0.90 m", "barrotes ≤ 0.10 m"],
            ["Escalera abierta", "100 % fuera del edificio; abierta al norte, celosías ≥ 50 % libre a los costados; llega a la azotea", "Art. VI.18 (exime de escalera de escape)"]]
    table(fr, 7.45, 3.35, [1.05, 1.6, 1.6], rows, fs=5.0, rh=0.16, wrap=[None, 27, 27])
    save(pdf, fig)

# ------------------------------------------------------------------ A-17 corte por fachada
def A17(pdf):
    fig, fr = page("A-17", "Corte por fachada sur y detalles constructivos", "1:50 / 1:20")
    ax = sax(fig, 0.9, 1.36, (-1.3, 3.0), (-1.3, 10.5), 50)
    # terreno y acera
    rect(ax, -0.7, -1.3, 3.0, 0.0, fc="none", ec="none", hatch="////", z=0)
    line(ax, [(-0.7, -0.10), (0.0, -0.10), (1.0, 0.0), (3.0, 0.0)], lw=0.9, z=6)
    # zapata / solera bajo cortina
    crect(ax, 1.0, -1.25, 1.30, -0.30); crect(ax, 0.95, -0.40, 1.35, 0.0)
    crect(ax, 1.0, -0.10, 3.0, 0.0)
    # columna/viga A (eje A, cara exterior y = 1.00)
    for z0 in (3.0, 6.0): crect(ax, 1.0, z0 - m.V1[1], 1.0 + m.V1[0], z0); crect(ax, 1.25, z0 - 0.25, 3.0, z0)
    # cortina PB
    ax.add_patch(Circle((1.18, 2.36), 0.17, fc="white", ec="k", lw=0.5, zorder=6)); line(ax, [(1.08, 0.0), (1.08, 2.36)], lw=0.8, c="#555", z=6)
    txt(ax, 1.9, 1.2, "R-2", fs=6)
    # muros N1 y N2 con ventana V-2
    for z0 in (3.0, 6.0):
        crect(ax, 1.0, z0, 1.15, z0 + 0.60, "b")
        rect(ax, 1.03, z0 + 0.60, 1.12, z0 + 2.20, fc="#dbe7ef", ec="k", lw=0.5, z=5)
        rect(ax, 1.15, z0 + 0.05, 1.17, z0 + 1.00, fc="#bfe0ef", ec="k", lw=0.3, z=5)          # barandal vidrio
        rect(ax, 0.96, z0 + 0.55, 1.18, z0 + 0.60, fc="#bbb", ec="k", lw=0.3, z=6)              # alféizar
        crect(ax, 1.0, z0 + 2.20, 1.15, z0 + 2.55, "c")                                         # solera de cerramiento
        crect(ax, 1.0, z0 + 2.55, 1.15, z0 + 2.75 if z0 == 3.0 else z0 + 2.75, "b")
        line(ax, [(1.15, (m.Z_CIELO_N1 if z0 == 3.0 else m.Z_CIELO_N2)), (3.0, (m.Z_CIELO_N1 if z0 == 3.0 else m.Z_CIELO_N2))], lw=0.6, ls=(0, (6, 2)), z=6)
    # coronamiento, canal y pretil
    crect(ax, 1.0, 8.75, 1.15, 9.05)
    crect(ax, 1.0, 9.05, 1.15, 10.20, "b"); crect(ax, 1.0, 10.20, 1.15, 10.30)
    line(ax, [(0.95, 10.32), (1.20, 10.32), (1.20, 10.22)], lw=1.0, c="#333", z=7)
    crect(ax, 1.15, 8.75, 3.0, 9.00, "c")                                                            # losa de azotea
    rect(ax, 1.15, 9.00, 3.0, 9.05, fc="#d9c7a7", ec="k", lw=0.4, z=7)                               # pendiente + impermeabilización + piso
    line(ax, [(1.15, 9.35), (1.15, 9.05)], lw=1.2, c="#1f5f8b", z=8)                                  # subida de membrana
    # pilastra con bajante (vista)
    rect(ax, 0.80, -0.05, 1.0, 10.35, fc="none", ec="#777", lw=0.4, ls=(0, (4, 2)), z=3)
    txt(ax, 0.55, 5.0, "pilastra con BALL Ø4\" (vista)", fs=4.4, rot=90, color="#555")
    elev.level_marks(ax, -0.15, "L", extra=[(m.Z_CIELO_N1, f"cielo +{m.Z_CIELO_N1:.2f}"), (m.Z_CIELO_N2, f"cielo +{m.Z_CIELO_N2:.2f}"), (9.05, "azotea +9.05")])
    for z, t in ((0.3, "losa de piso e = 0.10 + base compactada"), (2.65, "losa vigueta y bovedilla h 0.25"), (3.3, "antepecho de bloque 0.15"),
                 (4.0, "barandal de vidrio templado 10 mm"), (5.38, "solera de cerramiento 0.15 × 0.35"), (8.9, "losa de azotea h 0.25 + impermeabilización y piso"),
                 (9.75, "pretil de bloque + solera de remate"), (-1.15, "zapata / solera de fundación (E-03)")):
        leader(ax, (1.1, z), (1.55, z + 0.22), t, fs=4.6)
    dtitle(fr, 4.45, 1.62, 1, "CORTE POR FACHADA SUR", "1:50", "x ≈ 6.00 (V-2 y R-2)")
    # detalle 2: pretil, canal y lámina 1:20
    ax = sax(fig, 4.9, 6.2, (0.55, 2.35), (8.45, 10.55), 20)
    crect(ax, 1.0, 8.75, 1.15, 9.05); crect(ax, 1.0, 9.05, 1.15, 10.20, "b"); crect(ax, 1.0, 10.20, 1.15, 10.30)
    crect(ax, 1.15, 8.75, 1.40, 9.05)
    line(ax, [(0.93, 10.34), (1.22, 10.34), (1.22, 10.20)], lw=1.2, c="#333", z=7); line(ax, [(0.93, 10.34), (0.93, 10.26)], lw=1.2, c="#333", z=7)
    crect(ax, 1.40, 8.75, 2.35, 9.00, "c")
    rect(ax, 1.15, 9.00, 2.35, 9.05, fc="#d9c7a7", ec="k", lw=0.4, z=7)
    line(ax, [(1.17, 9.35), (1.17, 9.07), (2.35, 9.07)], lw=1.4, c="#1f5f8b", z=8)                   # membrana con media caña
    rect(ax, 0.70, 9.10, 1.165, 9.15, fc="white", ec="#1f5fa8", lw=0.7, z=9)                                # rebalse
    for p, q, t in (((1.10, 10.34), (1.45, 10.48), "botaguas lámina galv. cal. 26"), ((1.18, 9.30), (1.45, 10.12), "membrana APP 4 mm, subida 0.30 con media caña"),
                    ((1.90, 9.04), (2.05, 9.55), "acabado transitable + mortero de pendiente 1.5 %"), ((1.80, 8.85), (1.55, 8.55), "losa de azotea h 0.25"),
                    ((0.80, 9.125), (0.58, 8.55), "rebalse Ø 2\" PVC, 5 cm\nsobre el tragante (A-30)")):
        leader(ax, p, q, t, fs=4.8)
    dtitle(fr, 4.8, 5.95, 2, "PRETIL Y AZOTEA", "1:20")
    # detalle 3: entrepiso y ventana 1:20
    ax = sax(fig, 8.85, 6.2, (0.55, 2.35), (2.3, 4.4), 20)
    crect(ax, 1.0, 2.55, 1.25, 3.0); crect(ax, 1.25, 2.75, 2.35, 3.0)
    for k in range(3): ax.add_patch(MPoly([(1.40 + k * 0.6, 2.75), (1.52 + k * 0.6, 2.75), (1.52 + k * 0.6, 2.95), (1.40 + k * 0.6, 2.95)], fc="#888", ec="k", lw=0.3, zorder=6))
    crect(ax, 1.0, 3.0, 1.15, 3.60, "b")
    rect(ax, 1.03, 3.60, 1.12, 4.40, fc="#dbe7ef", ec="k", lw=0.5, z=5); rect(ax, 0.96, 3.55, 1.18, 3.60, fc="#bbb", ec="k", lw=0.3, z=6)
    rect(ax, 1.15, 3.05, 1.17, 4.0, fc="#bfe0ef", ec="k", lw=0.3, z=5)
    rect(ax, 1.15, 3.0, 2.35, 3.02, fc="#bdbdbd", ec="k", lw=0.3, z=6)
    line(ax, [(1.15, 2.50), (2.35, 2.50)], lw=0.6, ls=(0, (6, 2)), z=6)
    for z, t in ((2.85, "losa vigueta y bovedilla 0.20 + 0.05"), (2.68, "viga V-1 0.30 × 0.50"), (3.30, "antepecho de bloque"),
                 (3.58, "alféizar de concreto pend. 5 %"), (3.9, "barandal vidrio templado"), (2.50, "cielo falso nivel inferior")):
        leader(ax, (1.2, z), (1.65, z + 0.15), t, fs=4.8)
    dtitle(fr, 8.75, 5.95, 3, "ENTREPISO Y VENTANA V-2", "1:20")
    # detalle 4: base y cortina 1:20
    ax = sax(fig, 12.75, 6.2, (0.0, 1.9), (-0.55, 1.5), 20)
    rect(ax, 0.0, -0.55, 1.9, -0.10, fc="none", ec="none", hatch="////", z=0)
    crect(ax, 0.95, -0.40, 1.35, 0.0); crect(ax, 1.0, -0.10, 1.9, 0.0)
    line(ax, [(0.0, -0.10), (1.0, 0.0)], lw=0.9, z=6)
    rect(ax, 1.05, 0.0, 1.11, 1.5, fc="#bbb", ec="k", lw=0.3, z=6)
    rect(ax, 1.15, -0.02, 1.25, 0.0, fc="#555", ec="k", lw=0.3, z=6)
    for p, q, t in (((1.08, 0.6), (1.35, 0.8), "cortina enrollable (lámina galv.)"), ((1.5, -0.05), (1.35, 0.30), "losa de piso e = 0.10, pend. 1 %"),
                    ((1.15, -0.3), (1.35, -0.45), "solera de fundación SF-1"), ((0.5, -0.05), (0.05, 0.45), "rampa franja frontal ≤ 10 %")):
        leader(ax, p, q, t, fs=4.8)
    dtitle(fr, 12.65, 5.95, 4, "BASE DE FACHADA Y CORTINA", "1:20")
    notes(fr, 4.85, 5.3, [
        "ESPECIFICACIONES",
        "1. Muros exteriores de bloque de concreto 15 × 20 × 40 cm, refuerzo vertical Ø 3/8\" @ 0.60 y horizontal en escalerilla cada 3 hiladas; celdas con refuerzo llenas con grout (E-06).",
        "2. Repello 1:4 e = 1.5 cm, afinado y pintura elastomérica (M-1). Ladrillo visto en pilastras del núcleo (M-2).",
        "3. Ventanas de aluminio anodizado en vano de 0.15; sellado perimetral con silicón neutro; alféizar de concreto con gotero y pendiente 5 % al exterior.",
        "4. Barandal de vidrio templado 10 mm anclado a losa con perfil U de aluminio, h = 1.00 m sobre piso terminado (antepecho de 0.60 m).",
        "5. Azotea: losa h 0.25, mortero de pendiente 1.5 % a tragantes, membrana asfáltica APP 4 mm con acabado transitable (etapa 1) y piso cerámico antideslizante exterior en etapa 2.",
        "6. Pretil de 1.25 m sobre el piso con columnetas 0.15 × 0.15 @ 2.0 m máx. y solera de remate 0.15 × 0.15 (4 #3) con botaguas (E-12); la membrana sube 0.30 con media caña bajo el repello.",
        "7. Prueba de inundación de la azotea 48 h antes de colocar piso y cielos.",
    ], fs=5.4, width=150)
    save(pdf, fig)

# ------------------------------------------------------------------ elevaciones interiores (baños y cocinas)
def wall_elev(ax, s0, s1, z0=0.0, z1=2.50, tile=2.10, title=None):
    rect(ax, s0, z0, s1, z1, fc="white", ec="k", lw=0.6, z=1)
    if tile:
        rect(ax, s0, z0, s1, z0 + tile, fc="#eef3f6", ec="k", lw=0.3, z=1)
        k = 0.30
        while k < tile: line(ax, [(s0, z0 + k), (s1, z0 + k)], lw=0.12, c="#9ab", z=1.5); k += 0.30
        k = s0 + 0.60
        while k < s1: line(ax, [(k, z0), (k, z0 + tile)], lw=0.12, c="#9ab", z=1.5); k += 0.60
    line(ax, [(s0, z0), (s1, z0)], lw=0.9, z=3)

def wc_elev(ax, s, z0=0.0):
    rect(ax, s - 0.20, z0 + 0.42, s + 0.20, z0 + 0.80, fc="white", ec="k", lw=0.5, z=4)
    ax.add_patch(MPoly([(s - 0.18, z0), (s + 0.18, z0), (s + 0.20, z0 + 0.40), (s - 0.20, z0 + 0.40)], fc="white", ec="k", lw=0.5, zorder=4))
def lav_elev(ax, s, z0=0.0, w=0.55):
    rect(ax, s - w / 2, z0 + 0.80, s + w / 2, z0 + 0.86, fc="white", ec="k", lw=0.5, z=4)
    ax.add_patch(MPoly([(s - 0.18, z0 + 0.80), (s + 0.18, z0 + 0.80), (s + 0.08, z0 + 0.62), (s - 0.08, z0 + 0.62)], fc="white", ec="k", lw=0.5, zorder=4))
    rect(ax, s - 0.03, z0 + 0.30, s + 0.03, z0 + 0.62, fc="white", ec="k", lw=0.4, z=4)
    rect(ax, s - 0.30, z0 + 1.10, s + 0.30, z0 + 1.80, fc="#f2f7fa", ec="k", lw=0.5, z=4)
    txt(ax, s, z0 + 1.45, "espejo", fs=4)
def shower_elev(ax, s0, s1, z0=0.0):
    rect(ax, s0, z0, s1, z0 + 0.05, fc="#ccc", ec="k", lw=0.3, z=4)
    sc = (s0 + s1) / 2; line(ax, [(sc, z0 + 1.20), (sc, z0 + 2.00)], lw=0.8, z=4)
    ax.add_patch(MPoly([(sc - 0.10, z0 + 2.0), (sc + 0.10, z0 + 2.0), (sc + 0.06, z0 + 1.95), (sc - 0.06, z0 + 1.95)], fc="#999", ec="k", lw=0.4, zorder=4))
    rect(ax, sc - 0.05, z0 + 1.05, sc + 0.05, z0 + 1.15, fc="#999", ec="k", lw=0.3, z=4)
    line(ax, [(s1, z0), (s1, z0 + 2.0)], lw=0.4, c="#6a8fa8", ls=(0, (3, 2)), z=4)

def bath_sheet(pdf, code, title, items):
    fig, fr = page(code, title, "1:25 / 1:50")
    for k, it in enumerate(items):
        x0 = 0.75 + k * 8.05
        py0 = it.get("y0", 5.35)                                   # Rev. L: origen vertical por planta (el baño principal A es más largo)
        ax = sax(fig, x0, py0, it["xl"], it["yl"], 25)
        lv_ = it.get("lv", "N1")
        plans.draw_walls(ax, lv_); plans.draw_openings(ax, lv_, tags=True); plans.draw_furniture(ax, lv_)
        plans.room_labels(ax, lv_, area=True, npt=False, fs=6.5)
        for a, b, y, off in it["dims_x"]: dim(ax, (a, y), (b, y), off, fs=5.2)
        for a, b, x, off in it["dims_y"]: dim(ax, (x, a), (x, b), off, fs=5.2)
        for (x, y, t) in it.get("tags", []): leader(ax, (x, y), (x + 0.25, y + 0.25), t, fs=5.0)
        dtitle(fr, x0, py0 - 0.25, k * 3 + 1, it["title"], "1:25")
        for j, el in enumerate(it["elevs"]):
            ex0 = x0 + j * 2.7
            ax2 = sax(fig, ex0, 1.85, (el["s0"] - 0.15, el["s1"] + 0.15), (-0.15, 2.65), 50)
            wall_elev(ax2, el["s0"], el["s1"], tile=el.get("tile", 2.10))
            for f in el["fx"]:
                if f[0] == "wc": wc_elev(ax2, f[1])
                elif f[0] == "lav": lav_elev(ax2, f[1])
                elif f[0] == "duc": shower_elev(ax2, f[1], f[2])
                elif f[0] == "door": rect(ax2, f[1], 0.0, f[2], 2.10, fc="#e9e2d6", ec="k", lw=0.5, z=4)
                elif f[0] == "win": rect(ax2, f[1], f[3], f[2], f[4], fc="#dbe7ef", ec="k", lw=0.5, z=4)
            dim(ax2, (el["s1"] + 0.08, 0.0), (el["s1"] + 0.08, el.get("tile", 2.10)), 0.0, f"{el.get('tile', 2.10):.2f}", fs=4.4, ext=False)
            dtitle(fr, ex0, 1.62, k * 3 + 2 + j, el["t"], "1:50", None, fs=6.4)
    notes(fr, 6.0 if len(items) == 1 else 13.75, 10.55, [
        "ESPECIFICACIONES DE BAÑOS",
        "1. Piso: porcelanato antideslizante 30 × 30 (R11) sobre mortero; pendiente 1.5 % hacia coladera en ducha.",
        "2. Paredes: azulejo cerámico 30 × 60 hasta 2.10 m en ducha y 1.20 m en resto; impermeabilizante cementicio en ducha (piso y muros a 2.10 m).",
        "3. Inodoro de bajo consumo 4.8 L; lavamanos de pedestal o sobre mueble; ducha con mezcladora monomando; accesorios de acero inoxidable.",
        "4. Cielo de tablayeso RH; extractor 80 m³/h a ducto en baños sin ventana (A-05, A-06, B-06).",
        "5. Puerta P-4 0.70 × 2.10 con rejilla inferior de 2 cm para aire de reposición.",
    ], fs=5.2, width=60)
    save(pdf, fig)

XB_ = round(m.X_BA - 0.06, 2)          # cara interior del tabique de los baños del apto. A
def A18(pdf):
    bath_sheet(pdf, "A-18", "Baños apartamento A: plantas y elevaciones", [
        # Rev. L: baños 0.60 m más anchos (tabique en x = 4.55)
        dict(title="BAÑO 2 (A-05)", xl=(1.4, 5.0), yl=(6.4, 9.3), dims_x=[(m.wx(7.02), XB_, 7.02, 0.0)], dims_y=[(6.81, 8.89, 4.78, 0.0)],
             elevs=[dict(t="A-05 · muro norte", s0=m.wx(8.89), s1=XB_, fx=[("wc", 2.61), ("duc", 3.44, XB_)]),
                    dict(t="A-05 · muro oriente", s0=6.81, s1=8.89, fx=[("lav", 7.45), ("duc", 7.94, 8.89)])]),
        dict(title="BAÑO PRINCIPAL (A-06)", y0=4.62, xl=(1.9, 4.95), yl=(8.85, 12.65), dims_x=[(m.wx(10.98), XB_, 10.98, 0.0)], dims_y=[(9.01, round(m.nface(4.2), 2), 4.85, 0.0)],
             elevs=[dict(t="A-06 · muro sur", s0=m.wx(9.01), s1=XB_, fx=[("wc", 2.85), ("lav", 3.95)]),
                    dict(t="A-06 · muro oriente (ducha al fondo)", s0=9.01, s1=round(m.nface(XB_), 2), fx=[("door", 9.60, 10.30), ("duc", 11.30, round(m.nface(XB_), 2))])])])

def A19(pdf):
    bath_sheet(pdf, "A-19", "Baños apartamento B: plantas y elevaciones", [
        # Rev. L: baño privado reacomodado (ducha de 0.90 en la esquina de mayor fondo, inodoro contra el muro norte)
        dict(title="BAÑO PRIVADO (B-06)", xl=(21.6, 24.3), yl=(6.4, 9.5), dims_x=[(22.06, 23.84, 7.6, 0.0), (22.06, 22.96, 8.3, 0.0)], dims_y=[(6.81, round(m.nface(23.6), 2), 23.6, 0.0)],
             elevs=[dict(t="B-06 · muro norte", s0=22.06, s1=23.84, fx=[("duc", 22.06, 22.96), ("wc", 23.42)]),
                    dict(t="B-06 · muro sur", s0=22.06, s1=23.84, fx=[("lav", 22.45)])]),
        dict(title="BAÑO COMÚN (B-07)", xl=(23.5, 27.2), yl=(6.4, 9.2), dims_x=[(23.96, round(m.xe_in(7.75), 2), 7.75, 0.0)], dims_y=[(6.81, round(m.nface(24.4), 2), 24.4, 0.0)],
             elevs=[dict(t="B-07 · muro oriente", s0=6.81, s1=round(m.nface(m.xe_in(8.15)), 2), fx=[("lav", 7.20), ("win", 7.00, 7.85, 1.60, 2.20)]),
                    dict(t="B-07 · muro norte", s0=23.96, s1=round(m.xe_in(8.2), 2), fx=[("duc", 23.96, 24.90), ("wc", 25.25)])])])

def A20(pdf):
    fig, fr = page("A-20", "Cocinas: planta y elevaciones", "1:25")
    ax = sax(fig, 0.75, 2.0, (8.85, 11.85), (2.6, 6.95), 25)
    plans.draw_walls(ax, "N1"); plans.draw_openings(ax, "N1", tags=True); plans.draw_furniture(ax, "N1")
    for (x, y, t, c, h) in mep.TO["T"]:
        if 9.0 < x < 11.6 and 2.6 < y < 6.9:
            ax.add_patch(Circle((x, y), 0.06, fc="white", ec="#b3261e", lw=0.6, zorder=9)); txt(ax, x - 0.14, y + (-0.10 if t != "H" else 0.12), t if t != "H" else "C", fs=4.2, color="#b3261e")
    dim(ax, (9.20, 6.60), (11.49, 6.60), 0.30, fs=5.2); dim(ax, (11.49, 3.80), (11.49, 6.60), -0.55, fs=5.2); dim(ax, (10.91, 3.0), (11.49, 3.0), -0.25, fs=4.8)
    leader(ax, (11.2, 4.7), (9.6, 4.9), "cocina eléctrica 240 V + campana recirculante", fs=5.0)
    leader(ax, (10.2, 6.3), (9.75, 5.55), "fregadero doble acero inox.", fs=5.0)
    dtitle(fr, 0.6, 1.75, 1, "COCINA APARTAMENTO A (B simétrica)", "1:25")
    # elevación muro del núcleo (x = 11.49) mirando al oriente
    ax2 = sax(fig, 5.65, 4.6, (3.55, 6.75), (-0.1, 2.7), 25)
    wall_elev(ax2, 3.55, 6.60, tile=None)
    rect(ax2, 3.80, 0.0, 6.60, 0.90, fc="#efefef", ec="k", lw=0.5, z=3); rect(ax2, 3.78, 0.88, 6.60, 0.92, fc="#555", ec="k", lw=0.4, z=4)
    for k in range(4): rect(ax2, 3.85 + k * 0.69, 0.10, 4.48 + k * 0.69, 0.82, fc="none", ec="k", lw=0.3, z=4)
    rect(ax2, 3.80, 0.92, 6.60, 1.50, fc="#e4eef2", ec="k", lw=0.3, z=3)
    rect(ax2, 3.80, 1.50, 6.40, 2.20, fc="#f2f2f2", ec="k", lw=0.5, z=3)
    for k in range(4): line(ax2, [(3.80 + k * 0.65, 1.50), (3.80 + k * 0.65, 2.20)], lw=0.3, z=4)
    rect(ax2, 4.40, 0.92, 5.00, 0.97, fc="#333", ec="k", lw=0.3, z=5); rect(ax2, 4.40, 1.50, 5.00, 1.55, fc="#777", ec="k", lw=0.3, z=5)
    rect(ax2, 3.00 + 0.55, 0.0, 3.70 + 0.05, 1.80, fc="white", ec="k", lw=0.5, z=3); txt(ax2, 3.65, 0.9, "REF", fs=5, rot=90)
    dim(ax2, (6.65, 0.0), (6.65, 0.90), 0, "0.90", fs=4.8, ext=False); dim(ax2, (6.65, 0.92), (6.65, 1.50), 0, "0.58", fs=4.8, ext=False)
    dim(ax2, (6.65, 1.50), (6.65, 2.20), 0, "0.70", fs=4.8, ext=False)
    dtitle(fr, 5.55, 4.35, 2, "ELEVACIÓN MURO DEL NÚCLEO", "1:25")
    # elevación muro del patio (y = 6.60) mirando al norte
    ax3 = sax(fig, 10.85, 4.6, (9.05, 11.65), (-0.1, 2.7), 25)
    wall_elev(ax3, 9.10, 11.49, tile=None)
    rect(ax3, 9.20, 0.0, 11.49, 0.90, fc="#efefef", ec="k", lw=0.5, z=3); rect(ax3, 9.18, 0.88, 11.49, 0.92, fc="#555", ec="k", lw=0.4, z=4)
    rect(ax3, 9.20, 0.92, 11.49, 1.10, fc="#e4eef2", ec="k", lw=0.3, z=3)
    rect(ax3, 9.20, 1.10, 11.20, 2.20, fc="#eef1f3", ec="k", lw=0.5, z=3); txt(ax3, 10.2, 1.65, "V-11 (esmerilado)", fs=5)
    rect(ax3, 9.80, 0.88, 10.60, 0.92, fc="#aaa", ec="k", lw=0.3, z=5)
    for k in range(4): rect(ax3, 9.25 + k * 0.56, 0.10, 9.76 + k * 0.56, 0.82, fc="none", ec="k", lw=0.3, z=4)          # puertas del mueble bajo
    dtitle(fr, 10.75, 4.35, 3, "ELEVACIÓN MURO DEL PATIO", "1:25")
    notes(fr, 5.65, 3.75, [
        "ESPECIFICACIONES DE COCINA",
        "1. Mueble bajo de MDF hidrófugo con cubierta postformada (granito o cuarzo opcional), h = 0.90, fondo 0.58; mueble alto h 0.70 a 1.50 m del piso.",
        "2. Salpicadero de azulejo 0.58 m entre muebles. Piso de cerámica 45 × 45 igual a sala-comedor.",
        "3. Tomas GFCI a 1.10 m sobre cubierta (máx. 1.20 m entre tomas) y toma 240 V para cocina a 0.15 m detrás del artefacto. La lavadora va en el clóset de servicio (A-03).",
        "4. Agua fría y caliente al fregadero; desagüe del fregadero a BAN-2 (BAN-3 en B). La cocina del apto. C se detalla en A-32.",
        "5. Campana recirculante con filtro de carbón (no se requiere ducto). Prohibido el uso de cilindros de gas en los apartamentos.",
    ], fs=5.3, width=110)
    save(pdf, fig)


# ------------------------------------------------------------------ A-32 apartamento C (Rev. L)
def A32(pdf):
    fig, fr = page("A-32", "Apartamento C (planta baja): planta, baño y cocina", "1:50 / 1:25")
    rp = {r["code"]: r for r in m.room_polys("PB")}
    tot = sum(r["area"] for r in rp.values() if r["apt"] == "C")
    # 1. planta del apartamento 1:50
    ax = sax(fig, 0.7, 2.0, (16.30, 27.35), (-0.25, 10.2), 50)
    plans.draw_lot(ax, fade=True); plans.patio_pb(ax); plans.pb_front(ax)
    plans.draw_walls(ax, "PB"); plans.draw_openings(ax, "PB", tags=True); plans.draw_furniture(ax, "PB")
    plans.room_labels(ax, "PB", area=True, npt=False, fs=5.6)
    dim(ax, (21.78, 1.75), (round(m.xe_in(1.75), 2), 1.75), 0, fs=4.4, ext=False); dim(ax, (22.95, 1.15), (22.95, 6.69), 0, fs=4.4, ext=False)
    dim(ax, (18.05, 9.02), (21.64, 9.02), 0, fs=4.4, ext=False); dim(ax, (20.6, 6.81), (20.6, round(m.nface(20.6), 2)), 0, fs=4.4, ext=False)
    for (x, y, t) in ((23.4, 5.55, "NPT ±0.00"), (17.0, 8.45, "patio −0.05"), (24.9, 0.55, "retiro −0.45")): lvl_plan(ax, x, y, t, fs=3.8)
    leader(ax, (16.45, 8.35), (16.45, 5.9), "patio privado con seto\n(entrada por el andador)", fs=4.4); leader(ax, (17.0, 9.32), (16.5, 10.05), "pasos de piedra", fs=4.4)
    leader(ax, (25.32, 6.91), (26.75, 9.2), "BAN-6 (desvío bajo losa)", fs=4.2); leader(ax, (23.24, 6.94), (22.6, 9.75), "BAN-4", fs=4.2)
    dtitle(fr, 0.7, 1.72, 1, f"APARTAMENTO C — {tot:.1f} m² ÚTILES", "1:50", "1 dormitorio, 1 baño con lavandería, sala-comedor-cocina")
    # 2. baño 1:25
    ax2 = sax(fig, 9.55, 6.55, (22.85, 27.05), (6.55, 9.05), 25)
    plans.draw_walls(ax2, "PB"); plans.draw_openings(ax2, "PB", tags=True); plans.draw_furniture(ax2, "PB")
    plans.room_labels(ax2, "PB", area=True, npt=False, fs=6.5)
    dim(ax2, (23.11, 7.55), (round(m.xe_in(7.55), 2), 7.55), 0.0, fs=5.0); dim(ax2, (24.0, 6.81), (24.0, round(m.nface(24.0), 2)), 0.0, fs=5.0)
    dim(ax2, (25.50, 6.95), (round(m.xe_in(6.95), 2), 6.95), 0.0, fs=4.6)
    dtitle(fr, 9.55, 6.33, 2, "BAÑO Y LAVANDERÍA (C-04)", "1:25")
    # 3–5. elevaciones 1:50
    e1 = sax(fig, 9.55, 4.40, (23.11 - 0.15, 26.47 + 0.15), (-0.10, 2.42), 50)
    wall_elev(e1, 23.11, 26.47, z1=2.30); lav_elev(e1, 24.35); rect(e1, 23.47, 1.35, 23.77, 1.75, fc="white", ec="k", lw=0.5, z=4); txt(e1, 23.62, 1.92, "CI", fs=4)
    shower_elev(e1, 25.50, 26.47); rect(e1, 23.12, 0.0, 23.36, 2.30, fc="#dcdcdc", ec="k", lw=0.4, z=4, hatch="xxxx"); rect(e1, 25.22, 0.0, 25.42, 2.30, fc="#dcdcdc", ec="k", lw=0.4, z=4, hatch="xxxx")
    dtitle(fr, 9.55, 4.18, 3, "C-04 · muro sur", "1:50", None, fs=6.4)
    xn = round(m.xe_in(8.3), 2)
    e2 = sax(fig, 12.85, 4.40, (23.11 - 0.15, xn + 0.15), (-0.10, 2.42), 50)
    wall_elev(e2, 23.11, xn, z1=2.30); rect(e2, 23.11, 0.0, 23.69, 0.85, fc="white", ec="k", lw=0.5, z=4); rect(e2, 23.11, 0.87, 23.69, 1.72, fc="white", ec="k", lw=0.5, z=4)
    for zc in (0.42, 1.30): e2.add_patch(Circle((23.40, zc), 0.19, fill=False, ec="k", lw=0.4, zorder=5))
    txt(e2, 23.40, 1.95, "torre L/S", fs=4); wc_elev(e2, 24.90); shower_elev(e2, 25.50, xn)
    rect(e2, xn - 0.02, 1.60, xn, 2.20, fc="#dbe7ef", ec="k", lw=0.5, z=4)
    dtitle(fr, 12.85, 4.18, 4, "C-04 · muro norte", "1:50", None, fs=6.4)
    e3 = sax(fig, 9.55, 1.86, (21.78 - 0.15, 26.2 + 0.15), (-0.10, 2.52), 50)
    wall_elev(e3, 21.78, 26.2, z1=2.45, tile=None)
    rect(e3, 22.00, 0.0, 22.80, 2.10, fc="#e9e2d6", ec="k", lw=0.5, z=4); txt(e3, 22.40, 1.05, "P-3\nhall", fs=4)
    rect(e3, 23.05, 0.0, 23.75, 1.80, fc="white", ec="k", lw=0.5, z=3); txt(e3, 23.40, 0.9, "REF", fs=4.6, rot=90)
    rect(e3, 23.75, 0.0, 25.95, 0.90, fc="#efefef", ec="k", lw=0.5, z=3); rect(e3, 23.73, 0.88, 25.95, 0.92, fc="#555", ec="k", lw=0.4, z=4)
    for k in range(4): rect(e3, 23.80 + k * 0.54, 0.10, 24.29 + k * 0.54, 0.82, fc="none", ec="k", lw=0.3, z=4)
    rect(e3, 23.75, 0.92, 25.95, 1.50, fc="#e4eef2", ec="k", lw=0.3, z=3); rect(e3, 23.75, 1.50, 25.95, 2.20, fc="#f2f2f2", ec="k", lw=0.5, z=3)
    for k in range(1, 4): line(e3, [(23.75 + k * 0.55, 1.50), (23.75 + k * 0.55, 2.20)], lw=0.3, z=4)
    rect(e3, 25.15, 0.92, 25.75, 0.97, fc="#333", ec="k", lw=0.3, z=5); rect(e3, 25.15, 1.50, 25.75, 1.55, fc="#777", ec="k", lw=0.3, z=5); rect(e3, 24.05, 0.88, 24.85, 0.92, fc="#aaa", ec="k", lw=0.3, z=5)
    rect(e3, 23.75, 2.20, 25.95, 2.45, fc="#fafafa", ec="k", lw=0.4, z=3); txt(e3, 24.85, 2.33, "sofito (desvío de BAN-6)", fs=3.8)
    dtitle(fr, 9.55, 1.64, 5, "C-01 · cocina (muro norte)", "1:50", None, fs=6.4)
    notes(fr, 13.55, 3.72, [
        "APARTAMENTO C (REV. L)",
        f"1. {tot:.1f} m² útiles a NPT ±0.00, con 2.45 m libres bajo vigas. Entrada por el pasaje (P-9, 3 gradas) y salida sin gradas al patio (P-10), que comunica con el vestíbulo.",
        "2. Muros de bloque de 15 cm con repello en ambas caras hacia el estacionamiento. Ventanas con antepecho 0.90 y reja; V-9 alta en el baño.",
        "3. Baño: ducha de 1.10 × 1.50 con mampara, torre lavadora-secadora, calentador instantáneo (CI) y cielo de tablayeso RH a +2.30 que oculta las tuberías de los baños del apto. B.",
        "4. Cocina de 2.90 m con refrigeradora, fregadero, cocina eléctrica 240 V y campana recirculante; barra de 1.40 m con 3 bancos. Clóset de blancos y abrigos en la sala.",
        "5. Instalaciones en H-02, H-05, EL-02 y EL-04. Acabados según A-23 (códigos SOC, DOR y BAN).",
    ], fs=4.9, width=58)
    save(pdf, fig)
