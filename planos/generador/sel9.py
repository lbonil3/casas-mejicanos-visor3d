# -*- coding: utf-8 -*-
"""EL-09: detalles de montaje de tomacorrientes, interruptores, cajas, canalización y tablero."""
import m
from dr import *

C_MDF, C_CONC, C_REP = "#e6d3b3", "#d8d5ce", "#efece6"
RED, BLU = "#b3261e", "#1f5fa8"


def plate(ax, x, z, kind="T", w=0.075, h=0.12, tag=None, side="R"):
    """Placa a escala (0.075 × 0.12 m) centrada en (x, z). kind: T toma doble, G GFCI, S interruptor, E 240 V, D datos/TV."""
    rect(ax, x - w / 2, z - h / 2, x + w / 2, z + h / 2, fc="white", ec="k", lw=0.5, z=6)
    if kind in ("T", "G"):
        for dz in (-0.028, 0.028): ax.add_patch(Circle((x, z + dz), 0.017, fc="#e9e9e9", ec="k", lw=0.3, zorder=7))
        if kind == "G": rect(ax, x - 0.012, z - 0.006, x + 0.012, z + 0.006, fc=RED, ec="none", z=8)
    elif kind == "S":
        rect(ax, x - 0.014, z - 0.03, x + 0.014, z + 0.03, fc="#e9e9e9", ec="k", lw=0.3, z=7)
    elif kind == "E":
        ax.add_patch(Circle((x, z), 0.028, fc="#e9e9e9", ec="k", lw=0.35, zorder=7))
    elif kind == "D":
        for dz in (-0.022, 0.022): rect(ax, x - 0.012, z + dz - 0.01, x + 0.012, z + dz + 0.01, fc=BLU, ec="none", z=7)
    if tag:
        dx = 0.09 if side == "R" else -0.09
        txt(ax, x + dx, z, tag, fs=3.9, ha="left" if side == "R" else "right", z=9)


def hmark(ax, x, z, t=None, x0=None):
    """Cota de altura al centro de la caja: línea fina desde el piso y texto."""
    line(ax, [(x, 0.0), (x, z)], c="#777", lw=0.3, ls=(0, (2, 1.5)), z=4)
    txt(ax, x + 0.03, z / 2, t or f"{z:.2f}", fs=3.9, ha="left", color="#333", z=9)


def room(ax, x0, x1, h=2.45, floor="NPT"):
    rect(ax, x0, 0.0, x1, h, fc="#fbfaf7", ec="#999", lw=0.3, z=1)
    rect(ax, x0, -0.06, x1, 0.0, fc="#8a8a8a", ec="k", lw=0.3, z=2)
    rect(ax, x0, 0.0, x1, 0.08, fc="#ddd9d0", ec="#777", lw=0.25, z=2)                      # zócalo
    line(ax, [(x0, h), (x1, h)], c="k", lw=0.6, ls=(0, (6, 2)), z=5)
    txt(ax, x1 - 0.04, h + 0.07, f"cielo +{h:.2f}", fs=3.8, ha="right", color="#555")


def bedroom(ax):
    room(ax, 0.0, 3.30)
    rect(ax, 0.10, 0.0, 1.00, 2.10, fc="#f1e7d6", ec="k", lw=0.5, z=3); line(ax, [(0.10, 2.10), (1.00, 0.0)], c="#999", lw=0.25, z=3.5)   # puerta
    txt(ax, 0.55, 1.55, "puerta", fs=3.8, color="#666")
    rect(ax, 1.75, 0.0, 3.15, 0.45, fc="#efe6d8", ec="k", lw=0.4, z=3); rect(ax, 1.70, 0.0, 3.20, 0.95, fc="none", ec="k", lw=0.4, z=3)   # cama y cabecera
    txt(ax, 2.45, 0.68, "cabecera de cama", fs=3.8, color="#666")
    plate(ax, 1.20, 1.20, "S", tag="S"); hmark(ax, 1.20, 1.20)
    dim(ax, (1.00, 1.42), (1.20, 1.42), 0.0, "0.20", fs=3.6)
    plate(ax, 1.52, 0.30, "T"); hmark(ax, 1.52, 0.30)
    plate(ax, 3.24, 0.30, "T")
    txt(ax, 2.45, 0.22, "una toma a cada lado de la cama", fs=3.5, color="#666", z=9)
    rect(ax, 2.05, 2.17, 2.85, 2.40, fc="white", ec="k", lw=0.5, z=4); txt(ax, 2.45, 2.285, "A/A (previsión)", fs=3.6)
    plate(ax, 3.05, 2.20, "T"); txt(ax, 3.05, 2.06, "AA 2.20", fs=3.7, z=9)
    leader(ax, (1.20, 1.27), (0.20, 2.62), "interruptor a 1.20, lado de la cerradura", fs=4.2)
    leader(ax, (1.52, 0.36), (1.45, -0.30), "toma doble 120 V a 0.30", fs=4.2)


def kitchen(ax):
    room(ax, 0.0, 3.00)
    rect(ax, 0.0, 0.10, 2.25, 0.86, fc=C_MDF, ec="k", lw=0.5, z=3); rect(ax, 0.0, 0.0, 2.25, 0.10, fc="#555", ec="k", lw=0.3, z=3)
    rect(ax, 0.0, 0.86, 2.25, 0.90, fc="#bfb6a6", ec="k", lw=0.5, z=4)
    rect(ax, 0.0, 0.90, 2.25, 1.48, fc="#eef3f5", ec="#999", lw=0.3, z=2, hatch="++")
    rect(ax, 0.0, 1.50, 2.25, 2.20, fc=C_MDF, ec="k", lw=0.5, z=3)
    rect(ax, 0.55, 0.90, 1.15, 0.92, fc="#c7cdd3", ec="k", lw=0.4, z=5); txt(ax, 0.85, 0.80, "fregadero", fs=3.6, color="#555", z=9)
    rect(ax, 1.45, 0.10, 2.20, 0.90, fc="#f2f2f2", ec="k", lw=0.5, z=4.5); txt(ax, 1.825, 0.55, "cocina\neléctrica", fs=3.8, z=9)
    rect(ax, 1.45, 1.50, 2.20, 1.68, fc="#d9d9d9", ec="k", lw=0.5, z=5); txt(ax, 1.825, 1.59, "campana", fs=3.6, z=9)
    rect(ax, 2.28, 0.0, 2.98, 1.75, fc="#f2f2f2", ec="k", lw=0.5, z=3); txt(ax, 2.63, 1.35, "refri", fs=3.8, color="#555")
    plate(ax, 0.25, 1.10, "G"); plate(ax, 1.30, 1.10, "G"); hmark(ax, 0.38, 1.10)
    dim(ax, (0.25, 1.30), (1.30, 1.30), 0.0, "≤ 1.20", fs=3.6)
    plate(ax, 1.825, 0.20, "E"); txt(ax, 1.96, 0.20, "240 V · 0.15", fs=3.6, ha="left", z=9)
    plate(ax, 1.825, 1.90, "T", w=0.06, h=0.09); txt(ax, 1.92, 1.90, "campana 1.90", fs=3.6, ha="left", z=9)
    plate(ax, 2.63, 1.00, "T"); txt(ax, 2.63, 0.84, "1.00", fs=3.6, z=9)
    leader(ax, (0.25, 1.17), (0.10, 2.62), "tomas GFCI 20 A a 1.10 sobre la cubierta, fuera del fregadero (≥ 0.30)", fs=4.2)
    leader(ax, (1.825, 0.14), (0.75, -0.30), "toma 240 V 50 A de cocina, tras el equipo", fs=4.2)


def bath(ax):
    room(ax, 0.0, 1.95, h=2.30)
    rect(ax, 0.20, 0.10, 1.00, 0.80, fc=C_MDF, ec="k", lw=0.5, z=3); rect(ax, 0.18, 0.80, 1.02, 0.86, fc="#eee", ec="k", lw=0.5, z=4)
    rect(ax, 0.30, 1.05, 0.90, 1.80, fc="#dfe9ee", ec="k", lw=0.4, z=3); txt(ax, 0.60, 1.42, "espejo", fs=3.6, color="#555")
    rect(ax, 0.35, 1.91, 0.85, 1.99, fc="white", ec="k", lw=0.5, z=5); txt(ax, 0.98, 1.95, "aplique 1.95", fs=3.6, ha="left", z=9)
    rect(ax, 1.25, 0.0, 1.95, 2.10, fc="#eef3f5", ec="#777", lw=0.35, z=2, hatch="++"); txt(ax, 1.60, 1.65, "ducha", fs=3.8, color="#555", z=9)
    plate(ax, 1.12, 1.10, "G"); hmark(ax, 1.12, 1.10)
    dim(ax, (1.12, 0.55), (1.25, 0.55), 0.0, None, fs=3.4)
    plate(ax, 0.08, 1.20, "S", w=0.07)
    leader(ax, (1.12, 1.17), (0.75, 2.48), "GFCI a 1.10, a ≥ 0.60 de la ducha", fs=4.2)
    leader(ax, (0.08, 1.14), (0.05, -0.30), "interruptor a 1.20 junto a la puerta (luz + extractor)", fs=4.2)


def box_section(ax):
    """Sección horizontal por pared de bloque de 15: caja 4 × 2 embebida, tubo y placa (1:5)."""
    for x0 in (-0.30, 0.10): rect(ax, x0, 0.0, x0 + 0.39, 0.14, fc="white", ec="k", lw=0.5, z=2, hatch="////")
    rect(ax, 0.09, 0.0, 0.10, 0.14, fc="#bbb", ec="none", z=2.5)
    for x0, x1 in ((-0.27, -0.14), (-0.08, 0.05), (0.13, 0.26), (0.32, 0.45)): rect(ax, x0, 0.03, x1, 0.11, fc="white", ec="k", lw=0.35, z=3)   # celdas
    rect(ax, -0.30, -0.015, 0.49, 0.0, fc=C_REP, ec="#555", lw=0.3, z=3.5); rect(ax, -0.30, 0.14, 0.49, 0.155, fc=C_REP, ec="#555", lw=0.3, z=3.5)
    rect(ax, -0.066, -0.004, 0.036, 0.047, fc="#f4f4f4", ec="k", lw=0.7, z=5)                # caja 4×2 (102 × 54 × 48)
    rect(ax, -0.073, -0.022, 0.043, -0.015, fc="white", ec="k", lw=0.6, z=6)                 # placa
    rect(ax, -0.045, -0.015, 0.015, 0.025, fc="#d9d9d9", ec="k", lw=0.4, z=5.5)              # dispositivo
    ax.add_patch(Circle((-0.015, 0.07), 0.0105, fc="#cfcfcf", ec="k", lw=0.5, zorder=6))     # tubo en la celda
    leader(ax, (0.02, 0.03), (0.16, 0.26), "caja rectangular 4\" × 2\" × 1⅞\" (PVC o metálica)\nal ras del repello terminado", fs=4.2)
    leader(ax, (-0.015, 0.075), (-0.28, 0.26), "tubo PVC ced. 40 Ø ½\"\nbaja por la celda", fs=4.2)
    leader(ax, (0.04, -0.019), (0.16, -0.10), "placa; dispositivo con tornillo a la caja", fs=4.2)
    leader(ax, (-0.20, -0.008), (-0.28, -0.10), "repello 1.5 cm", fs=4.2)
    dim(ax, (-0.30, 0.0), (-0.30, 0.14), -0.04, "0.15", fs=3.8)
    txt(ax, 0.30, 0.07, "bloque de 15", fs=4.0, z=9, bg="white")


def drop_section(ax):
    """Sección vertical: bajada del tubo desde la losa a interruptor y toma (1:25)."""
    rect(ax, 0.0, 0.0, 0.15, 2.45, fc="white", ec="k", lw=0.5, z=2, hatch="////")
    rect(ax, -0.50, 2.45, 0.85, 2.50, fc=C_CONC, ec="k", lw=0.4, z=3, hatch=".."); rect(ax, -0.50, 2.50, 0.85, 2.70, fc="white", ec="k", lw=0.4, z=3)
    rect(ax, -0.50, -0.06, 0.85, 0.0, fc="#8a8a8a", ec="k", lw=0.3, z=3)
    line(ax, [(0.85, 2.475), (0.075, 2.475), (0.075, 0.30)], c=RED, lw=0.9, ls=(0, (3, 1.2)), z=6)
    for z_ in (1.20, 0.30): rect(ax, 0.10, z_ - 0.05, 0.15, z_ + 0.05, fc="#f4f4f4", ec="k", lw=0.6, z=7); rect(ax, 0.15, z_ - 0.06, 0.165, z_ + 0.06, fc="white", ec="k", lw=0.5, z=7)
    for z_, t_ in ((1.20, "interruptor 1.20"), (0.30, "toma 0.30")): txt(ax, 0.22, z_, t_, fs=4.0, ha="left", z=9)
    leader(ax, (0.50, 2.475), (0.25, 2.05), "tubo en capa de\ncompresión de la losa", fs=4.0)
    leader(ax, (0.075, 1.70), (0.25, 1.62), "bajada vertical por la\ncelda, sin ranurar\nen diagonal", fs=4.0)
    leader(ax, (0.075, 0.70), (0.25, 0.72), "máx. 2 curvas de 90°\nentre cajas", fs=4.0)
    txt(ax, -0.25, 1.20, "pared de\nbloque", fs=3.8, color="#555", rot=90)


def panel_elev(ax):
    """Tablero de apartamento TA empotrado (1:10)."""
    rect(ax, -0.45, 0.95, 0.60, 2.00, fc="#fbfaf7", ec="#999", lw=0.3, z=1)
    rect(ax, -0.18, 1.22, 0.18, 1.78, fc="#e9e9e9", ec="k", lw=0.7, z=4); rect(ax, -0.15, 1.25, 0.15, 1.75, fc="#f6f6f6", ec="k", lw=0.4, z=5)
    rect(ax, -0.07, 1.66, 0.07, 1.73, fc="#333", ec="k", lw=0.3, z=6)
    for i in range(12):
        z_ = 1.62 - i * 0.029
        for sx in (-1, 1): rect(ax, sx * 0.012 if sx > 0 else -0.10, z_ - 0.022, 0.10 if sx > 0 else -0.012, z_, fc="#555", ec="white", lw=0.25, z=6)
    for x_ in (-0.10, 0.0, 0.10): line(ax, [(x_, 1.78), (x_, 2.00)], c=RED, lw=0.8, ls=(0, (3, 1.2)), z=3)
    line(ax, [(-0.30, 1.50), (-0.18, 1.50)], c="#777", lw=0.3, z=6); txt(ax, -0.32, 1.50, "1.50\nal centro", fs=4.0, ha="right", z=9)
    txt(ax, 0.58, 1.06, "piso terminado 1.50 bajo el centro", fs=3.6, ha="right", color="#777")
    leader(ax, (0.0, 1.695), (0.24, 1.90), "principal 2P-100 A", fs=4.2)
    leader(ax, (0.08, 1.45), (0.24, 1.55), "24 espacios, barra de\nneutro y de tierra\nseparadas", fs=4.2)
    leader(ax, (0.17, 1.24), (0.24, 1.12), "gabinete empotrado,\ntapa al ras; directorio\nde circuitos en la puerta", fs=4.2)
    leader(ax, (-0.10, 1.92), (-0.43, 1.92), "tubos al cielo", fs=4.2)
    dim(ax, (-0.18, 1.20), (0.18, 1.20), -0.06, "0.36", fs=3.8)


def EL09(pdf):
    fig, fr = page("EL-09", "Detalles eléctricos: tomacorrientes, interruptores, cajas y tablero", "Indicada")
    ax = sax(fig, 0.65, 6.25, (-0.05, 3.40), (-0.42, 2.78), 30); bedroom(ax)
    dtitle(fr, 0.6, 6.02, 1, "DORMITORIO — PARED TÍPICA", "1:30", "alturas al centro de la caja sobre piso terminado", fs=6.8)
    ax = sax(fig, 5.85, 6.25, (-0.05, 3.75), (-0.42, 2.78), 30); kitchen(ax)
    dtitle(fr, 5.8, 6.02, 2, "COCINA — PARED DE CUBIERTA", "1:30", None, fs=6.8)
    ax = sax(fig, 11.55, 6.25, (-0.10, 3.20), (-0.42, 2.78), 30); bath(ax)
    dtitle(fr, 11.5, 6.02, 3, "BAÑO — PARED DE LAVAMANOS", "1:30", None, fs=6.8)
    ax = sax(fig, 0.65, 2.05, (-0.32, 0.52), (-0.13, 0.32), 5); box_section(ax)
    dtitle(fr, 0.6, 1.74, 4, "CAJA Y PLACA EN PARED DE BLOQUE (PLANTA)", "1:5", None, fs=6.8)
    ax = sax(fig, 7.55, 1.98, (-0.55, 1.35), (-0.08, 2.72), 30); drop_section(ax)
    dtitle(fr, 7.5, 1.74, 5, "BAJADA DE TUBERÍA", "1:30", None, fs=6.8)
    ax = sax(fig, 10.35, 1.98, (-0.47, 0.62), (1.03, 1.99), 10); panel_elev(ax)
    dtitle(fr, 10.3, 1.74, 6, "TABLERO DE APARTAMENTO TA", "1:10", None, fs=6.8)
    rows = [["Salida", "Altura (m)"], ["Toma de uso general, TV y datos", "0.30"], ["Interruptores", "1.20"], ["Tomas sobre cubierta de cocina y baño (GFCI)", "1.10"],
            ["Refrigeradora", "1.00"], ["Cocina eléctrica 240 V", "0.15"], ["Campana", "1.90"], ["Lavadora", "1.10"], ["Secadora 240 V", "1.40"],
            ["Calentador instantáneo (conexión directa)", "1.20"], ["Aire acondicionado", "2.20"], ["Aplique de espejo", "1.95"],
            ["Tablero TA (centro; manija más alta ≤ 2.00)", "1.50"], ["Luz de emergencia", "2.30"]]
    fr.text(14.75, 5.62, "ALTURAS DE MONTAJE", fontsize=6.4, fontweight="bold")
    yb = table(fr, 14.75, 5.52, [1.45, 0.42], rows, fs=4.5, rh=0.15, align=["l", "c"], wrap=[34, None])
    notes(fr, 14.75, yb - 0.12, [
        "1. Alturas al centro de la caja, sobre piso terminado. Posición en planta: EL-02 a EL-05.",
        "2. Cajas a plomo y al ras del repello; en la misma pared, todas a la misma altura.",
        "3. No colocar cajas espalda con espalda en paredes entre apartamentos: desfasar ≥ 0.30 m.",
        "4. Tubería: PVC ced. 40 Ø ½\" (¾\" en cocina, calentador, secadora y A/A); tierra en todos los circuitos.",
        "5. Placas y dispositivos: línea decorativa blanca, 15 A (20 A en GFCI); tapa de intemperie en exteriores.",
    ], fs=4.6, width=44)
    save(pdf, fig)
