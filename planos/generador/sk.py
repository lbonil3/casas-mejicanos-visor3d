"""Rev. J: detalles ampliados — A-29 ventanas, puertas y herrajes · A-30 impermeabilización de azotea ·
A-31 carpintería de cocina, clósets y baño · EL-08 cuadro de luminarias y niveles de iluminación."""
import math
import m, mep, plans, elev
from dr import *
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union

C_CONC, C_BLK, C_REP, C_ALU, C_GLS, C_WOOD, C_MDF = "#d8d5ce", "white", "#efece6", "#9aa3ab", "#cfe3ef", "#c9a173", "#e6d3b3"
MEMB, SEAL = "#1c1c1c", "#3d3d3d"

def conc(ax, x0, y0, x1, y1, z=3, fc=C_CONC):
    rect(ax, x0, y0, x1, y1, fc=fc, ec="k", lw=0.5, z=z, hatch="..")
def block(ax, x0, y0, x1, y1, z=3):
    rect(ax, x0, y0, x1, y1, fc=C_BLK, ec="k", lw=0.5, z=z, hatch="////")
def rep(ax, x0, y0, x1, y1, z=3.5):
    rect(ax, x0, y0, x1, y1, fc=C_REP, ec="#555", lw=0.3, z=z)
def alu(ax, pts, z=6):
    ax.add_patch(MPoly(pts, closed=True, fc=C_ALU, ec="k", lw=0.4, zorder=z))
def seal(ax, x, y, r=0.006, z=8):
    ax.add_patch(Circle((x, y), r, fc=SEAL, ec="none", zorder=z))
def bar(ax, x, y, d=0.0095, z=7):
    ax.add_patch(Circle((x, y), d / 2, fc="k", ec="none", zorder=z))
def lbl(ax, p, q, t, fs=4.6, c="k"):
    leader(ax, p, q, t, fs=fs, c=c)

# ================================================================== A-30 impermeabilización
def roof_plan(ax):
    roof = m.INT.difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20))
    shp(ax, unary_union([m.EXTRING]).intersection(Polygon(m.ENV).difference(box(m.PATIO_X0, m.PATIO_Y0, m.PATIO_X1, 20))), fc="#555", ec="none", z=3)
    shp(ax, roof, fc="#f4f2ee", ec="k", lw=0.4, z=2)
    for (x0, y0, x1, y1) in m.PERGOLAS:
        rect(ax, x0, y0, x1, y1, fc="none", ec="#8b5e3c", lw=0.5, ls=(0, (4, 2)), z=4)
        for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): rect(ax, px - 0.15, py - 0.15, px + 0.15, py + 0.15, fc="#c9a173", ec="k", lw=0.4, z=5)
    shp(ax, m.stair_poly(), fc="white", ec="#777", lw=0.4, z=3)
    txt(ax, 13.0, 8.4, "llegada de\nla escalera", fs=4.2, color="#555", z=6)
    drains = [(x, 1.32) for x in (3.95, 7.95, 18.05, 21.70)]
    for (x, y) in drains:
        ax.add_patch(Circle((x, y), 0.16, fc="white", ec="k", lw=0.7, zorder=6)); ax.add_patch(Circle((x, y), 0.07, fc="k", ec="none", zorder=7))
    for x in (2.0, 9.95, 16.10, 23.0):
        rect(ax, x - 0.12, 0.95, x + 0.12, 1.20, fc="white", ec="#1f5fa8", lw=0.6, z=6)
    for k, (x, y) in mep.BAN.items():
        ax.add_patch(Circle((x, y), 0.10, fc="white", ec="#7a4a1e", lw=0.7, zorder=6))
    # flechas de pendiente: hacia el sur, a cada tragante
    for x in (2.6, 5.9, 9.6, 16.4, 19.9, 23.6):
        y0 = min(m.yb(x) - 0.6, 11.2) if not (m.PATIO_X0 < x < m.PATIO_X1) else 6.3
        if x > 24.5: y0 = 7.0
        arrow(ax, (x, y0), (x, 2.0), lw=0.7, c="#1f5fa8", hw=0.22)
        txt(ax, x + 0.28, (y0 + 2.0) / 2, "1.5 %", fs=4.2, rot=90, color="#1f5fa8", z=8)
    for (x, y) in drains: txt(ax, x, y - 0.42, "T", fs=4.4, bold=True, z=8)
    txt(ax, 13.0, 3.6, "azotea transitable\nmembrana APP 4 mm\nN +9.05 en tragantes", fs=4.6, z=8, bg="white")

def parapet_detail(ax):
    """Encuentro losa–pretil (1:10). Origen: cara interior del pretil, z = cara superior de la losa estructural."""
    conc(ax, -0.15, -0.25, 0.85, -0.05)                                      # losa (bovedilla + capa)
    for x in (0.20, 0.62): rect(ax, x - 0.06, -0.25, x + 0.06, -0.05, fc="#bdb8ae", ec="k", lw=0.4, z=3.2)
    conc(ax, -0.15, -0.05, 0.85, 0.0)
    conc(ax, -0.15, -0.55, 0.15, -0.05)                                      # viga de borde
    block(ax, -0.15, 0.0, 0.0, 1.10)                                           # pretil de bloque 0.15
    conc(ax, -0.15, 1.10, 0.0, 1.25)                                           # solera de remate 0.15 × 0.15
    for x, y in ((-0.11, 1.14), (-0.04, 1.14), (-0.11, 1.21), (-0.04, 1.21)): bar(ax, x, y)
    rep(ax, -0.165, 0.0, -0.15, 1.25); rep(ax, 0.0, 0.32, 0.015, 1.25)
    ax.add_patch(MPoly([(-0.19, 1.25), (0.04, 1.25), (0.04, 1.27), (-0.21, 1.27), (-0.21, 1.20), (-0.19, 1.20)], closed=True, fc="#b8bec5", ec="k", lw=0.35, zorder=6))
    ax.add_patch(MPoly([(0.0, 0.0), (0.85, 0.0), (0.85, 0.025), (0.08, 0.025), (0.0, 0.10)], closed=True, fc="#ece7dc", ec="#555", lw=0.3, zorder=4))   # mortero de pendiente
    ax.add_patch(MPoly([(0.0, 0.025), (0.07, 0.025), (0.0, 0.095)], closed=True, fc="#ddd6c8", ec="#555", lw=0.3, zorder=4.2))     # media caña
    line(ax, [(0.85, 0.03), (0.09, 0.03), (0.005, 0.11), (0.005, 0.30)], c=MEMB, lw=1.6, z=7)   # membrana
    line(ax, [(0.005, 0.30), (0.03, 0.30)], c=MEMB, lw=1.6, z=7)
    seal(ax, 0.02, 0.31, r=0.008)
    rect(ax, 0.0, 0.03, 0.85, 0.05, fc="#9aa", ec="none", z=6.5, alpha=0.35)
    lbl(ax, (0.55, 0.03), (0.32, -0.42), "membrana APP 4 mm con acabado mineral")
    lbl(ax, (0.45, 0.015), (0.32, -0.33), "mortero de pendiente 1.5 % (mín. 2.5 cm)")
    lbl(ax, (0.03, 0.05), (0.32, 0.52), "media caña de mortero, r = 7 cm")
    lbl(ax, (0.02, 0.31), (0.32, 0.70), "subida 0.30 con remate en regata sellada")
    lbl(ax, (0.007, 0.90), (0.32, 0.92), "repello sobre la membrana con malla")
    lbl(ax, (-0.07, 1.18), (0.32, 1.12), "solera de remate 0.15 × 0.15, 4 #3")
    lbl(ax, (-0.20, 1.26), (0.32, 1.32), "botaguas lámina galv. cal. 26 con gotero")
    lbl(ax, (-0.08, 0.6), (-0.60, 0.80), "pretil de bloque 15 cm", fs=4.6)
    lbl(ax, (0.0, -0.30), (-0.60, -0.20), "viga de borde", fs=4.6)
    dim(ax, (0.30, 0.0), (0.30, 1.25), 0.25, "1.25", fs=4.2)

def drain_detail(ax):
    """Tragante con bajante BALL en pilastra (1:10)."""
    conc(ax, -0.55, -0.25, 0.55, 0.0)
    for x in (-0.38, 0.38): rect(ax, x - 0.06, -0.25, x + 0.06, -0.05, fc="#bdb8ae", ec="k", lw=0.4, z=3.2)
    rect(ax, -0.06, -0.25, 0.06, 0.0, fc="white", ec="none", z=3.4)
    ax.add_patch(MPoly([(-0.55, 0.0), (-0.55, 0.045), (-0.08, 0.025), (0.08, 0.025), (0.55, 0.045), (0.55, 0.0)], closed=True, fc="#ece7dc", ec="#555", lw=0.3, zorder=4))
    rect(ax, -0.055, -0.90, 0.055, 0.025, fc="white", ec="#1f5fa8", lw=0.8, z=5)          # tubo Ø 4"
    line(ax, [(-0.16, 0.03), (0.16, 0.03)], c="#1f5fa8", lw=2.0, z=5.5)                      # ala del tragante
    line(ax, [(-0.55, 0.05), (-0.16, 0.035), (0.16, 0.035), (0.55, 0.05)], c=MEMB, lw=1.6, z=7)
    line(ax, [(-0.50, 0.062), (0.50, 0.062)], c=MEMB, lw=1.0, z=7, ls=(0, (6, 2)))
    ax.add_patch(MPoly([(-0.09, 0.04), (0.09, 0.04), (0.06, 0.16), (-0.06, 0.16)], closed=True, fc="none", ec="k", lw=0.5, zorder=8, hatch="||||"))
    block(ax, -0.20, -0.90, -0.09, -0.25); block(ax, 0.09, -0.90, 0.20, -0.25)
    lbl(ax, (0.0, 0.14), (0.25, 0.36), "domo de rejilla removible")
    lbl(ax, (0.12, 0.03), (0.25, 0.27), "tragante PVC Ø 4\" con ala, embebido en la membrana")
    lbl(ax, (0.40, 0.062), (0.25, 0.18), "refuerzo de membrana 1.00 × 1.00")
    lbl(ax, (0.0, -0.55), (0.25, -0.55), "bajante BALL Ø 4\" PVC dentro de la pilastra")
    lbl(ax, (-0.40, 0.035), (-0.70, 0.30), "depresión de 2 cm alrededor del tragante", fs=4.4)

def overflow_detail(ax):
    """Rebalse en el pretil (1:10)."""
    conc(ax, -0.15, -0.25, 0.60, 0.0)
    block(ax, -0.15, 0.0, 0.0, 0.70)
    ax.add_patch(MPoly([(0.0, 0.0), (0.60, 0.0), (0.60, 0.025), (0.08, 0.025), (0.0, 0.10)], closed=True, fc="#ece7dc", ec="#555", lw=0.3, zorder=4))
    line(ax, [(0.60, 0.03), (0.09, 0.03), (0.005, 0.11), (0.005, 0.30)], c=MEMB, lw=1.6, z=7)
    rect(ax, -0.25, 0.085, 0.02, 0.135, fc="white", ec="#1f5fa8", lw=0.8, z=6)               # tubo Ø 2"
    line(ax, [(0.02, 0.07), (0.02, 0.15)], c=MEMB, lw=1.4, z=7.5)
    lbl(ax, (-0.20, 0.11), (-0.45, 0.42), "rebalse Ø 2\" PVC, a 5 cm sobre el tragante", fs=4.4)
    lbl(ax, (0.02, 0.15), (0.25, 0.40), "collar de membrana sellado")
    lbl(ax, (-0.25, 0.085), (-0.45, -0.10), "gárgola de 0.10 con gotero", fs=4.4)

def vtr_detail(ax):
    """Paso de ventilación VTR por la losa (1:10)."""
    conc(ax, -0.45, -0.25, 0.45, 0.0)
    rect(ax, -0.03, -0.25, 0.03, 0.0, fc="white", ec="none", z=3.5)
    ax.add_patch(MPoly([(-0.45, 0.0), (0.45, 0.0), (0.45, 0.035), (-0.45, 0.035)], closed=True, fc="#ece7dc", ec="#555", lw=0.3, zorder=4))
    rect(ax, -0.03, -0.45, 0.03, 0.75, fc="white", ec="#7a4a1e", lw=0.8, z=5)
    line(ax, [(-0.45, 0.04), (-0.035, 0.04), (-0.035, 0.22)], c=MEMB, lw=1.6, z=7); line(ax, [(0.45, 0.04), (0.035, 0.04), (0.035, 0.22)], c=MEMB, lw=1.6, z=7)
    for x in (-0.04, 0.04): rect(ax, x - 0.006, 0.18, x + 0.006, 0.23, fc="#888", ec="k", lw=0.3, z=8)
    lbl(ax, (0.0, 0.70), (0.15, 0.72), "VTR Ø 2\" a 2.10 m sobre el piso")
    lbl(ax, (0.035, 0.15), (0.15, 0.40), "collar preformado de membrana, h 0.20")
    lbl(ax, (0.045, 0.21), (0.15, 0.55), "abrazadera inoxidable + sellador")

def dado_detail(ax):
    """Dado de anclaje de pérgola (1:10)."""
    conc(ax, -0.45, -0.25, 0.45, 0.0)
    ax.add_patch(MPoly([(-0.45, 0.0), (0.45, 0.0), (0.45, 0.035), (-0.45, 0.035)], closed=True, fc="#ece7dc", ec="#555", lw=0.3, zorder=4))
    conc(ax, -0.15, 0.035, 0.15, 0.20)
    for x in (-0.09, 0.09): line(ax, [(x, -0.18), (x, 0.17)], c="k", lw=0.8, z=6)
    line(ax, [(-0.45, 0.04), (-0.155, 0.04), (-0.155, 0.19), (0.155, 0.19), (0.155, 0.04), (0.45, 0.04)], c=MEMB, lw=1.6, z=7)
    rect(ax, -0.13, 0.195, 0.13, 0.21, fc="#9aa3ab", ec="k", lw=0.4, z=8)
    for x in (-0.09, 0.09): line(ax, [(x, 0.15), (x, 0.26)], c="#555", lw=1.0, z=8)
    rect(ax, -0.06, 0.21, 0.06, 0.62, fc="#c9a173", ec="k", lw=0.4, z=7)
    lbl(ax, (0.0, 0.50), (0.20, 0.55), "poste de pérgola 0.12 × 0.12")
    lbl(ax, (0.10, 0.205), (0.20, 0.38), "placa 0.26 × 0.26 × 3/8\" con 4 pernos")
    lbl(ax, (0.155, 0.12), (0.20, 0.25), "membrana sube y cubre el dado")
    lbl(ax, (0.09, -0.10), (0.20, -0.14), "dado 0.30 × 0.30 × 0.15 colado con la losa")

def A30(pdf):
    fig, fr = page("A-30", "Detalles de impermeabilización de azotea", "1:150 / 1:20")
    ax = sax(fig, 0.55, 6.75, (-0.6, 27.8), (0.2, 13.2), 150)
    roof_plan(ax); north(ax, 27.0, 11.8, r=0.55)
    dtitle(fr, 0.6, 6.52, 1, "PLANTA DE PENDIENTES DE AZOTEA", "1:150", "4 tragantes (T) al sur, rebalses en el pretil, VTR y dados de pérgola", fs=7.0)
    ax2 = sax(fig, 8.55, 6.45, (-0.70, 1.20), (-0.60, 1.40), 20)
    parapet_detail(ax2)
    dtitle(fr, 8.45, 6.22, 2, "ENCUENTRO LOSA–PRETIL", "1:20", None, fs=7.0)
    ax3 = sax(fig, 0.65, 2.15, (-0.80, 0.95), (-0.95, 0.45), 20)
    drain_detail(ax3)
    dtitle(fr, 0.6, 1.92, 3, "TRAGANTE Y BAJANTE BALL", "1:20", None, fs=7.0)
    ax4 = sax(fig, 4.45, 2.15, (-0.55, 0.85), (-0.30, 0.75), 20)
    overflow_detail(ax4)
    dtitle(fr, 4.4, 1.92, 4, "REBALSE EN PRETIL", "1:20", None, fs=7.0)
    ax5 = sax(fig, 7.55, 2.15, (-0.50, 0.95), (-0.50, 0.80), 20)
    vtr_detail(ax5)
    dtitle(fr, 7.5, 1.92, 5, "PASO DE VENTILACIÓN VTR", "1:20", None, fs=7.0)
    ax6 = sax(fig, 10.75, 2.15, (-0.50, 0.95), (-0.30, 0.70), 20)
    dado_detail(ax6)
    dtitle(fr, 10.7, 1.92, 6, "DADO DE ANCLAJE DE PÉRGOLA", "1:20", None, fs=7.0)
    notes(fr, 12.55, 10.45, [
        "SECUENCIA Y CONTROL (especificaciones, sección 9)",
        "1. Losa curada y seca; dados, tragantes, VTR y rebalses colocados antes de la membrana.",
        "2. Mortero de pendiente 1:4 al 1.5 % hacia los tragantes; media caña en todo encuentro vertical.",
        "3. Imprimante asfáltico; membrana APP 4 mm soldada, traslapes de 10 cm laterales y 15 cm en cabeceras, a favor de la pendiente.",
        "4. Refuerzo de 1.00 × 1.00 bajo cada tragante; collares en VTR y rebalses; subida de 0.30 en pretiles con remate en regata sellada.",
        "5. Prueba de inundación: tragantes tapados, 5 cm de agua en el punto más alto durante 48 h; se revisa el cielo de N2.",
        "6. Etapa 2: fieltro separador, mortero de protección de 3 cm con juntas selladas cada 3 m y cerámica antideslizante exterior.",
        "7. Mantenimiento: limpiar tragantes y domos antes de mayo; revisar traslapes y sellos una vez al año.",
        "8. Garantía escrita de al menos 5 años del aplicador, con respaldo del fabricante.",
    ], fs=5.3, width=70)
    save(pdf, fig)

# ================================================================== A-29 ventanas, puertas y herrajes
def win_head(ax):
    """Dintel de ventana (sección vertical, 1:5). x = espesor del muro (exterior a la izquierda), y = altura."""
    conc(ax, 0.0, 0.0, 0.15, 0.20)                                         # solera de dintel 0.15 × 0.20
    for x, y in ((0.035, 0.035), (0.115, 0.035), (0.035, 0.165), (0.115, 0.165)): bar(ax, x, y)
    block(ax, 0.0, 0.20, 0.15, 0.40)
    rep(ax, -0.015, -0.015, 0.0, 0.40); rep(ax, 0.15, -0.015, 0.165, 0.40)
    rep(ax, -0.015, -0.015, 0.165, 0.0)
    line(ax, [(0.004, -0.015), (0.004, -0.008)], c="k", lw=0.5, z=8)           # gotero
    alu(ax, [(0.045, -0.002), (0.115, -0.002), (0.115, -0.045), (0.105, -0.045), (0.105, -0.012), (0.055, -0.012), (0.055, -0.045), (0.045, -0.045)])
    rect(ax, 0.060, -0.20, 0.068, -0.045, fc=C_GLS, ec="k", lw=0.3, z=5); rect(ax, 0.092, -0.20, 0.100, -0.045, fc=C_GLS, ec="k", lw=0.3, z=5)
    seal(ax, 0.045, -0.006); seal(ax, 0.115, -0.006)
    lbl(ax, (0.075, 0.10), (0.22, 0.12), "solera de dintel 0.15 × 0.20, 4 #3")
    lbl(ax, (0.08, -0.025), (0.22, -0.02), "riel superior de aluminio anodizado negro")
    lbl(ax, (0.045, -0.006), (0.22, -0.08), "silicón neutro sobre respaldo")
    lbl(ax, (0.004, -0.012), (-0.20, -0.06), "gotero", fs=4.4)
    lbl(ax, (0.064, -0.15), (0.22, -0.16), "vidrio claro 6 mm")

def win_sill(ax):
    """Alféizar (sección vertical, 1:5): concreto con pendiente 5 % y gotero."""
    block(ax, 0.0, -0.40, 0.15, -0.10)
    ax.add_patch(MPoly([(-0.035, -0.10), (0.15, -0.10), (0.15, -0.035), (0.03, -0.035), (-0.035, -0.045)], closed=True, fc=C_CONC, ec="k", lw=0.5, hatch="..", zorder=3))
    line(ax, [(-0.015, -0.10), (-0.015, -0.090)], c="k", lw=0.6, z=8)
    rep(ax, -0.015, -0.40, 0.0, -0.10); rep(ax, 0.15, -0.40, 0.165, -0.035)
    alu(ax, [(0.045, -0.035), (0.115, -0.035), (0.115, 0.010), (0.105, 0.010), (0.105, -0.025), (0.085, -0.025), (0.085, 0.010), (0.075, 0.010), (0.075, -0.025), (0.055, -0.025), (0.055, 0.010), (0.045, 0.010)])
    rect(ax, 0.060, 0.010, 0.068, 0.17, fc=C_GLS, ec="k", lw=0.3, z=5); rect(ax, 0.092, 0.010, 0.100, 0.17, fc=C_GLS, ec="k", lw=0.3, z=5)
    seal(ax, 0.045, -0.031); seal(ax, 0.115, -0.031)
    ax.add_patch(Circle((0.050, -0.018), 0.004, fc="white", ec="k", lw=0.3, zorder=8))
    lbl(ax, (0.0, -0.045), (-0.20, -0.17), "alféizar de concreto, pendiente 5 %", fs=4.4)
    lbl(ax, (-0.015, -0.095), (-0.20, -0.25), "gotero 1 × 1 cm", fs=4.4)
    lbl(ax, (0.05, -0.018), (0.22, -0.07), "riel inferior con drenes Ø 6 mm @0.30")
    lbl(ax, (0.115, -0.031), (0.22, -0.14), "sello perimetral de silicón neutro")
    lbl(ax, (0.075, -0.30), (0.22, -0.30), "antepecho de bloque 15 cm")

def win_jamb(ax):
    """Jamba (planta, 1:5)."""
    block(ax, -0.40, 0.0, -0.02, 0.15)
    conc(ax, -0.20, 0.0, -0.02, 0.15, fc="#c8c4bb"); bar(ax, -0.11, 0.075)
    rep(ax, -0.40, -0.015, -0.02, 0.0); rep(ax, -0.40, 0.15, -0.02, 0.165)
    rect(ax, -0.02, 0.0, 0.0, 0.15, fc="#f2e6b8", ec="#888", lw=0.3, z=4)
    alu(ax, [(0.0, 0.045), (0.035, 0.045), (0.035, 0.115), (0.0, 0.115)])
    rect(ax, 0.035, 0.060, 0.20, 0.068, fc=C_GLS, ec="k", lw=0.3, z=5); rect(ax, 0.035, 0.092, 0.20, 0.100, fc=C_GLS, ec="k", lw=0.3, z=5)
    seal(ax, -0.008, 0.045); seal(ax, -0.008, 0.115)
    line(ax, [(-0.03, 0.08), (0.02, 0.08)], c="#555", lw=0.5, z=7)
    lbl(ax, (-0.11, 0.075), (-0.30, 0.30), "celda extrema con grout y 1 #3", fs=4.4)
    lbl(ax, (-0.01, 0.13), (0.05, 0.30), "respaldo de espuma + silicón", fs=4.4)
    lbl(ax, (0.015, 0.06), (0.10, -0.10), "marco de aluminio, tornillos @0.40", fs=4.4)

def rail_detail(ax):
    """Barandal de vidrio sobre antepecho (sección, 1:10)."""
    conc(ax, -0.05, -0.25, 0.60, 0.0)
    block(ax, 0.0, 0.0, 0.15, 0.50); conc(ax, 0.0, 0.50, 0.15, 0.60)
    rep(ax, -0.015, 0.0, 0.0, 0.60); rep(ax, 0.15, 0.0, 0.165, 0.60)
    rect(ax, 0.0, -0.0, 0.60, 0.04, fc="#eee8dd", ec="#555", lw=0.3, z=3.6)
    alu(ax, [(0.035, 0.60), (0.115, 0.60), (0.115, 0.68), (0.100, 0.68), (0.100, 0.615), (0.050, 0.615), (0.050, 0.68), (0.035, 0.68)])
    rect(ax, 0.070, 0.615, 0.080, 1.00, fc=C_GLS, ec="k", lw=0.4, z=5)
    ax.add_patch(Circle((0.075, 1.02), 0.025, fc="#c7cdd3", ec="k", lw=0.5, zorder=6))
    for x in (0.042, 0.108): line(ax, [(x, 0.52), (x, 0.60)], c="k", lw=0.6, z=6)
    dim(ax, (0.40, 0.04), (0.40, 1.045), 0.0, "1.00 s/ piso terminado", fs=4.2, ext=False)
    dim(ax, (-0.12, 0.04), (-0.12, 0.60), 0.0, "0.60", fs=4.2, ext=False)
    lbl(ax, (0.075, 1.02), (0.20, 1.12), "pasamanos de acero inoxidable Ø 2\"")
    lbl(ax, (0.075, 0.85), (0.20, 0.88), "vidrio templado 10 mm")
    lbl(ax, (0.10, 0.65), (0.20, 0.72), "perfil U de aluminio con calzas y sello")
    lbl(ax, (0.108, 0.56), (0.20, 0.50), "pernos de expansión @0.40 en solera")

def door_jamb_metal(ax):
    """Marco metálico de P-2 (planta, 1:5)."""
    block(ax, -0.40, 0.0, -0.04, 0.15)
    rep(ax, -0.40, -0.015, -0.04, 0.0); rep(ax, -0.40, 0.15, -0.04, 0.165)
    ax.add_patch(MPoly([(-0.05, -0.015), (0.01, -0.015), (0.01, 0.04), (0.0, 0.04), (0.0, -0.005), (-0.04, -0.005), (-0.04, 0.155), (0.0, 0.155), (0.0, 0.11), (0.01, 0.11), (0.01, 0.165), (-0.05, 0.165)],
                       closed=True, fc="#7d8790", ec="k", lw=0.4, zorder=6))
    rect(ax, -0.04, -0.005, 0.0, 0.155, fc="#c8c4bb", ec="none", z=5, hatch="..")
    rect(ax, 0.012, 0.045, 0.06, 0.105, fc="#5f6a73", ec="k", lw=0.4, z=6)
    line(ax, [(-0.10, 0.075), (-0.04, 0.075)], c="k", lw=0.8, z=7)
    lbl(ax, (-0.02, 0.0), (-0.30, -0.10), "marco de lámina cal. 18 relleno de mortero", fs=4.4)
    lbl(ax, (-0.07, 0.075), (-0.30, 0.28), "grapas de anclaje @0.60", fs=4.4)
    lbl(ax, (0.04, 0.09), (0.08, 0.26), "hoja tambor 45 mm con aislante", fs=4.4)

def door_jamb_wood(ax):
    """Marco de madera de P-3 / P-4 (planta, 1:5)."""
    block(ax, -0.40, 0.0, -0.035, 0.12)
    rep(ax, -0.40, -0.015, -0.035, 0.0); rep(ax, -0.40, 0.12, -0.035, 0.135)
    rect(ax, -0.035, -0.015, 0.0, 0.135, fc=C_WOOD, ec="k", lw=0.4, z=5)
    rect(ax, -0.06, -0.03, 0.01, -0.015, fc=C_WOOD, ec="k", lw=0.3, z=5); rect(ax, -0.06, 0.135, 0.01, 0.15, fc=C_WOOD, ec="k", lw=0.3, z=5)
    rect(ax, 0.002, 0.04, 0.05, 0.075, fc=C_MDF, ec="k", lw=0.4, z=6)
    rect(ax, -0.004, 0.032, 0.0, 0.040, fc="k", ec="none", z=7)
    lbl(ax, (-0.02, 0.10), (-0.30, 0.28), "marco de cedro 3.5 × 13.5 cm", fs=4.4)
    lbl(ax, (-0.03, -0.02), (-0.30, -0.12), "tapajuntas 7 × 1.5 cm a ambos lados", fs=4.4)
    lbl(ax, (0.03, 0.06), (0.08, 0.24), "hoja tambor MDF 35 mm", fs=4.4)

def threshold_detail(ax):
    """Umbral de baño (sección, 1:5): impermeabilización que sale 0.10 bajo la puerta."""
    conc(ax, -0.30, -0.10, 0.30, -0.05)
    rect(ax, -0.30, -0.05, 0.0, -0.01, fc="#eee8dd", ec="#555", lw=0.3, z=3.6); rect(ax, 0.0, -0.05, 0.30, -0.02, fc="#eee8dd", ec="#555", lw=0.3, z=3.6)
    rect(ax, -0.30, -0.01, -0.02, 0.0, fc="#ddd3bf", ec="k", lw=0.3, z=4)
    rect(ax, 0.02, -0.02, 0.30, -0.01, fc="#cfe0e8", ec="k", lw=0.3, z=4)
    ax.add_patch(MPoly([(-0.02, -0.01), (0.02, -0.02), (0.02, 0.005), (-0.02, 0.005)], closed=True, fc=C_ALU, ec="k", lw=0.4, zorder=5))
    line(ax, [(-0.10, -0.05), (0.30, -0.05), (0.30, -0.02)], c="#1f5fa8", lw=1.2, z=6)
    lbl(ax, (-0.15, -0.005), (-0.28, 0.08), "cerámica 45 × 45 del pasillo", fs=4.4)
    lbl(ax, (0.15, -0.015), (0.05, 0.10), "porcelanato 30 × 30 R11, 1 cm más bajo", fs=4.4)
    lbl(ax, (0.0, 0.004), (-0.10, 0.16), "umbral de aluminio", fs=4.4)
    lbl(ax, (-0.05, -0.05), (-0.28, -0.16), "impermeabilizante sale 0.10 bajo la puerta", fs=4.4, c="#1f5fa8")

HARDWARE = [["Puerta", "Bisagras", "Cerradura / chapa", "Cierre y tope", "Otros"],
            ["P-1 acceso", "Pivotes de piso para aluminio", "Cerradura eléctrica + barra antipánico", "Cierrapuertas aéreo; tope de piso", "Intercomunicador, número de edificio"],
            ["P-2 apartamento", "3 de rodamiento 4 × 4\" inox.", "Cerrojo de seguridad, llave fuera y mariposa dentro", "Cierrapuertas aéreo; tope de piso", "Mirilla 200°, número del apartamento"],
            ["P-3 dormitorio", "3 de 3½ × 3½\" inox.", "Pomo con llave", "Tope de pared", "—"],
            ["P-4 baño", "3 de 3½ × 3½\" inox.", "Pomo de baño con seguro y liberación exterior", "Tope de pared", "Rejilla inferior 2 cm"],
            ["P-5, P-7, P-8 y P-11 servicios", "3 de soldar por hoja", "Cerradura de sobreponer o porta-candado", "Cierrapuertas en P-8", "Celosía en P-5, P-7 y P-11"],
            ["P-9 apto. C (al pasaje)", "3 de seguridad con pasador fijo", "Cerradura multipunto, llave fuera y mariposa dentro", "Tope de piso; botaguas y sello inferior", "Mirilla 200°, número y timbre"],
            ["P-10 apto. C (al jardín)", "3 de aluminio reforzadas", "Cerradura de embutir con llave + pasador", "Tope de piso", "Reja abatible con candado; película esmerilada"],
            ["Ventanas corredizas", "—", "Cierre de seguridad tipo media luna", "Topes de hoja", "Felpas y rodos con rodamiento"],
            ["Ventanas proyectables", "Brazos de fricción inox.", "Manija con seguro", "—", "Malla antiinsectos en V-9"]]

def A29(pdf):
    fig, fr = page("A-29", "Detalles de ventanas, puertas y cuadro de herrajes", "1:10 / 1:20")
    specs = [((0.70, 7.55), (-0.25, 0.70), (-0.25, 0.45), 10, win_head, "DINTEL DE VENTANA", "1:10"),
             ((0.70, 4.35), (-0.25, 0.70), (-0.45, 0.22), 10, win_sill, "ALFÉIZAR", "1:10"),
             ((5.05, 8.30), (-0.45, 0.40), (-0.15, 0.35), 10, win_jamb, "JAMBA DE VENTANA (PLANTA)", "1:10"),
             ((5.05, 5.05), (-0.40, 0.45), (-0.15, 0.32), 10, door_jamb_metal, "MARCO METÁLICO P-2 (PLANTA)", "1:10"),
             ((9.05, 8.30), (-0.40, 0.45), (-0.15, 0.32), 10, door_jamb_wood, "MARCO DE MADERA P-3 / P-4 (PLANTA)", "1:10"),
             ((13.75, 7.25), (-0.30, 0.85), (-0.30, 1.20), 20, rail_detail, "BARANDAL DE VIDRIO V-2 / V-5 / V-10", "1:20"),
             ((9.05, 5.20), (-0.32, 0.65), (-0.20, 0.20), 10, threshold_detail, "UMBRAL DE BAÑO", "1:10")]
    for k, ((x0, y0), xl, yl, sc, fn, t, scl) in enumerate(specs):
        ax = sax(fig, x0, y0, xl, yl, sc); fn(ax)
        dtitle(fr, x0 - 0.1, y0 - 0.23, k + 1, t, scl, None, fs=6.8)
    fr.text(0.70, 3.62, "CUADRO DE HERRAJES (acero inoxidable salvo indicación)", fontsize=6.4, fontweight="bold")
    table(fr, 0.70, 3.52, [1.25, 1.95, 2.95, 2.35, 2.6], HARDWARE, fs=4.9, rh=0.155, wrap=[None, 44, 66, 52, 58])
    notes(fr, 12.45, 3.52, [
        "NOTAS",
        "1. Medidas de vano en obra gris; cada ventana y puerta se fabrica con medidas tomadas en obra.",
        "2. Aluminio 6063-T5 anodizado negro; vidrio claro 6 mm (V-9 y V-11 esmerilado); barandales con templado de 10 mm.",
        "3. Prueba con manguera de 15 min en cada ventana antes de pintar; se corrige toda filtración.",
        "4. Cuadros de puertas y ventanas en A-21 y A-22; herrería en A-27.",
    ], fs=5.2, width=74)
    save(pdf, fig)

# ================================================================== A-31 carpintería
def kitchen_north(ax):
    """Cocina A, muro norte (elevación 1:25): gabinetes bajo cubierta, fregadero y esquina; x = coordenada del plano."""
    rect(ax, 9.10, 0.0, 11.49, 2.45, fc="none", ec="#999", lw=0.3, z=1)
    rect(ax, 9.20, 0.10, 11.49, 0.86, fc=C_MDF, ec="k", lw=0.5, z=3)
    rect(ax, 9.20, 0.0, 11.49, 0.10, fc="#555", ec="k", lw=0.3, z=3)
    rect(ax, 9.18, 0.86, 11.49, 0.90, fc="#bfb6a6", ec="k", lw=0.5, z=4)
    for x0, x1 in ((9.20, 9.80), (9.80, 10.20), (10.20, 10.60), (10.60, 11.05), (11.05, 11.49)):   # Rev. K: gabinete donde iba la lavadora
        rect(ax, x0 + 0.005, 0.12, x1 - 0.005, 0.84, fc="none", ec="k", lw=0.35, z=4)
        line(ax, [((x0 + x1) / 2 - 0.05, 0.76), ((x0 + x1) / 2 + 0.05, 0.76)], c="k", lw=0.8, z=5)
    rect(ax, 9.85, 0.90, 10.55, 0.92, fc="#c7cdd3", ec="k", lw=0.4, z=5)
    line(ax, [(10.20, 0.92), (10.20, 1.18), (10.28, 1.18)], c="k", lw=0.8, z=5)
    rect(ax, 9.20, 0.90, 11.49, 1.48, fc="#eef3f5", ec="#999", lw=0.3, z=2, hatch="++")
    rect(ax, 10.75, 1.50, 11.49, 2.20, fc=C_MDF, ec="k", lw=0.5, z=3)
    for x0, x1 in ((10.75, 11.12), (11.12, 11.49)): rect(ax, x0 + 0.005, 1.52, x1 - 0.005, 2.18, fc="none", ec="k", lw=0.35, z=4)
    line(ax, [(9.10, 2.45), (11.49, 2.45)], c="k", lw=0.6, ls=(0, (6, 2)), z=5)
    for z, t in ((0.90, "0.90"), (1.50, "1.50"), (2.20, "2.20"), (2.45, "cielo +2.45")):
        line(ax, [(11.55, z), (11.62, z)], c="k", lw=0.4, z=5); txt(ax, 11.64, z, t, fs=4.0, ha="left", z=6)
    lbl(ax, (10.0, 1.2), (9.25, 1.9), "salpicadero de azulejo 0.58", fs=4.4)
    lbl(ax, (10.2, 0.91), (9.25, 2.15), "fregadero doble inox. + monomando", fs=4.4)
    lbl(ax, (10.4, 0.88), (9.25, -0.25), "cubierta postformada 0.60 con salpicadero de 0.10", fs=4.4)

def kitchen_east(ax):
    """Cocina A, muro oriente (elevación 1:25): refrigeradora, cocina eléctrica con campana; x = y del plano."""
    rect(ax, 3.00, 0.0, 6.60, 2.45, fc="none", ec="#999", lw=0.3, z=1)
    rect(ax, 3.00, 0.0, 3.70, 1.80, fc="white", ec="k", lw=0.5, z=3); txt(ax, 3.35, 0.95, "REFRI.", fs=4.0, color="#555", z=5)
    rect(ax, 3.80, 0.10, 6.60, 0.86, fc=C_MDF, ec="k", lw=0.5, z=3); rect(ax, 3.80, 0.0, 6.60, 0.10, fc="#555", ec="k", lw=0.3, z=3)
    rect(ax, 3.78, 0.86, 6.60, 0.90, fc="#bfb6a6", ec="k", lw=0.5, z=4)
    rect(ax, 4.40, 0.0, 5.00, 0.90, fc="white", ec="k", lw=0.5, z=3.5); txt(ax, 4.70, 0.45, "COCINA\nELÉCTRICA", fs=3.8, color="#555", z=5)
    for x0, x1 in ((3.80, 4.40), (5.00, 5.45), (5.45, 5.90), (5.90, 6.60)):
        rect(ax, x0 + 0.005, 0.12, x1 - 0.005, 0.84, fc="none", ec="k", lw=0.35, z=4)
    for k in range(3): rect(ax, 3.805, 0.14 + k * 0.235, 4.395, 0.36 + k * 0.235, fc="none", ec="k", lw=0.3, z=4.5)
    rect(ax, 3.80, 0.90, 6.40, 1.48, fc="#eef3f5", ec="#999", lw=0.3, z=2, hatch="++")
    rect(ax, 3.80, 1.50, 6.40, 2.20, fc=C_MDF, ec="k", lw=0.5, z=3)
    for x0, x1 in ((3.80, 4.35), (5.05, 5.50), (5.50, 5.95), (5.95, 6.40)): rect(ax, x0 + 0.005, 1.52, x1 - 0.005, 2.18, fc="none", ec="k", lw=0.35, z=4)
    ax.add_patch(MPoly([(4.35, 1.65), (5.05, 1.65), (4.98, 1.95), (4.42, 1.95)], closed=True, fc="#c7cdd3", ec="k", lw=0.5, zorder=4))
    line(ax, [(3.00, 2.45), (6.60, 2.45)], c="k", lw=0.6, ls=(0, (6, 2)), z=5)
    lbl(ax, (4.70, 1.80), (4.0, 2.33), "campana recirculante con filtro de carbón", fs=4.4)
    line(ax, [(5.05, 1.49), (6.40, 1.49)], c="#f2a600", lw=1.6, z=6)
    lbl(ax, (6.0, 1.49), (5.15, 1.30), "cinta LED 8 W bajo el mueble alto (luz de tarea)", fs=4.4)
    lbl(ax, (4.10, 0.50), (3.85, -0.28), "gaveteros de 3 cajones, correderas de extensión total", fs=4.4)

def counter_section(ax):
    """Sección del mueble bajo y del mueble alto (1:10)."""
    rect(ax, 0.58, 0.0, 0.62, 2.45, fc=C_REP, ec="#555", lw=0.3, z=2)
    rect(ax, 0.0, 0.10, 0.58, 0.86, fc="none", ec="k", lw=0.6, z=3)
    rect(ax, 0.03, 0.0, 0.58, 0.10, fc="#555", ec="k", lw=0.3, z=3)
    rect(ax, 0.018, 0.10, 0.58, 0.118, fc=C_MDF, ec="k", lw=0.3, z=4); rect(ax, 0.0, 0.10, 0.018, 0.86, fc=C_MDF, ec="k", lw=0.3, z=4)
    rect(ax, 0.20, 0.45, 0.58, 0.468, fc=C_MDF, ec="k", lw=0.3, z=4)
    ax.add_patch(MPoly([(-0.025, 0.86), (0.58, 0.86), (0.58, 0.96), (0.56, 0.96), (0.56, 0.89), (0.0, 0.89), (-0.025, 0.87)], closed=True, fc="#bfb6a6", ec="k", lw=0.5, zorder=5))
    rect(ax, 0.23, 1.50, 0.58, 2.20, fc="none", ec="k", lw=0.6, z=3)
    rect(ax, 0.23, 1.50, 0.245, 2.20, fc=C_MDF, ec="k", lw=0.3, z=4); rect(ax, 0.245, 1.84, 0.58, 1.855, fc=C_MDF, ec="k", lw=0.3, z=4)
    line(ax, [(0.56, 2.10), (0.64, 2.10)], c="k", lw=1.0, z=6)
    dim(ax, (-0.10, 0.0), (-0.10, 0.90), 0, "0.90", fs=4.2, ext=False); dim(ax, (-0.10, 1.50), (-0.10, 2.20), 0, "0.70", fs=4.2, ext=False)
    dim(ax, (0.0, 2.32), (0.58, 2.32), 0, "0.58", fs=4.2, ext=False)
    lbl(ax, (0.30, 0.93), (0.70, 1.05), "cubierta postformada con salpicadero", fs=4.4)
    lbl(ax, (0.30, 0.46), (0.70, 0.55), "repisa regulable MDF RH 18 mm", fs=4.4)
    lbl(ax, (0.30, 0.05), (0.70, 0.12), "zócalo PVC h 0.10 sobre patas", fs=4.4)
    lbl(ax, (0.60, 2.10), (0.70, 2.30), "fijación a muro: taquete y tornillo @0.40", fs=4.4)

def closet_elev(ax):
    """Clóset de dormitorio (elevación interior sin puertas, 1:25): 1.44 de ancho."""
    rect(ax, 0.0, 0.0, 1.44, 2.20, fc="#faf6ee", ec="k", lw=0.6, z=2)
    rect(ax, 0.72, 0.0, 0.738, 2.20, fc=C_MDF, ec="k", lw=0.3, z=3)
    rect(ax, 0.0, 1.90, 1.44, 1.918, fc=C_MDF, ec="k", lw=0.3, z=3)
    line(ax, [(0.02, 1.70), (0.70, 1.70)], c="#777", lw=1.4, z=4)
    for k in range(3): rect(ax, 0.75, 0.05 + k * 0.22, 1.42, 0.25 + k * 0.22, fc="none", ec="k", lw=0.4, z=4)
    for z in (0.95, 1.35): rect(ax, 0.738, z, 1.44, z + 0.018, fc=C_MDF, ec="k", lw=0.3, z=3)
    rect(ax, 0.02, 0.10, 0.70, 0.118, fc=C_MDF, ec="k", lw=0.3, z=3)
    dim(ax, (0.0, -0.18), (1.44, -0.18), 0, "1.44", fs=4.2, ext=False); dim(ax, (-0.12, 0.0), (-0.12, 1.70), 0, "1.70", fs=4.2, ext=False)
    lbl(ax, (0.35, 1.70), (1.55, 1.70), "tubo colgador cromado h 1.70", fs=4.4)
    lbl(ax, (1.08, 0.40), (1.55, 0.45), "cajonera de 3 gavetas", fs=4.4)
    lbl(ax, (1.08, 1.91), (1.55, 1.95), "maletero", fs=4.4)
    lbl(ax, (0.36, 0.11), (1.55, 0.10), "zapatera", fs=4.4)

def vanity_elev(ax):
    """Mueble de lavamanos (elevación 1:25)."""
    rect(ax, 0.0, 0.0, 0.80, 2.30, fc="none", ec="#999", lw=0.3, z=1)
    rect(ax, 0.0, 0.10, 0.80, 0.82, fc=C_MDF, ec="k", lw=0.5, z=3); rect(ax, 0.03, 0.0, 0.77, 0.10, fc="#555", ec="k", lw=0.3, z=3)
    ax.add_patch(MPoly([(-0.01, 0.82), (0.81, 0.82), (0.81, 0.85), (-0.01, 0.85)], closed=True, fc="#e9e5dc", ec="k", lw=0.5, zorder=4))
    ax.add_patch(Ellipse((0.40, 0.835), 0.42, 0.02, fc="white", ec="k", lw=0.4, zorder=5))
    for x0, x1 in ((0.0, 0.40), (0.40, 0.80)): rect(ax, x0 + 0.005, 0.12, x1 - 0.005, 0.80, fc="none", ec="k", lw=0.35, z=4)
    rect(ax, 0.10, 1.05, 0.70, 1.85, fc="#e8f0f4", ec="k", lw=0.5, z=3)
    rect(ax, 0.15, 1.92, 0.65, 1.98, fc="#ffe9a8", ec="k", lw=0.4, z=3)
    lbl(ax, (0.40, 1.95), (0.88, 2.10), "aplique LED sobre espejo", fs=4.4)
    lbl(ax, (0.40, 1.45), (0.88, 1.45), "espejo 0.60 × 0.80", fs=4.4)
    lbl(ax, (0.40, 0.84), (0.88, 0.95), "cubierta de mármol sintético con lavamanos integrado", fs=4.4)
    lbl(ax, (0.60, 0.45), (0.88, 0.45), "MDF RH o PVC espumado", fs=4.4)
    dim(ax, (-0.12, 0.0), (-0.12, 0.85), 0, "0.85", fs=4.2, ext=False); dim(ax, (0.0, -0.18), (0.80, -0.18), 0, "0.80", fs=4.2, ext=False)

def A31(pdf):
    fig, fr = page("A-31", "Carpintería: cocina, clósets y mueble de baño", "1:25")
    ax = sax(fig, 0.65, 6.25, (9.00, 12.10), (-0.30, 2.50), 25); kitchen_north(ax)
    dtitle(fr, 0.6, 6.02, 1, "COCINA A — MURO NORTE (B simétrica)", "1:25", "gabinetes bajos; la lavadora va en el C.S.", fs=6.8)
    ax = sax(fig, 5.80, 6.25, (2.90, 6.70), (-0.30, 2.50), 25); kitchen_east(ax)
    dtitle(fr, 5.75, 6.02, 2, "COCINA A — MURO ORIENTE", "1:25", None, fs=6.8)
    ax = sax(fig, 12.05, 6.25, (-0.20, 1.55), (-0.10, 2.50), 25); counter_section(ax)
    dtitle(fr, 12.0, 6.02, 3, "SECCIÓN DE MUEBLES DE COCINA", "1:25", None, fs=6.8)
    ax = sax(fig, 0.65, 1.80, (-0.25, 2.25), (-0.22, 2.30), 25); closet_elev(ax)
    dtitle(fr, 0.6, 1.57, 4, "CLÓSET DE DORMITORIO 2 A (INTERIOR)", "1:25", "puertas abatibles de MDF 15 mm", fs=6.8)
    ax = sax(fig, 4.85, 1.80, (-0.25, 2.10), (-0.25, 2.30), 25); vanity_elev(ax)
    dtitle(fr, 4.8, 1.57, 5, "MUEBLE DE LAVAMANOS", "1:25", None, fs=6.8)
    rows = [["Elemento", "Material", "Herrajes y acabados"],
            ["Muebles de cocina", "MDF RH 18 mm (bajos) y 15 mm (altos), laminado melamínico", "Bisagras de cazoleta 35 mm con cierre suave; correderas telescópicas 35 kg"],
            ["Cubierta", "Postformado 28 mm con salpicadero de 0.10 (granito o cuarzo opcional)", "Cantos sellados con silicón junto al fregadero"],
            ["Clósets", "MDF 15 mm melamínico; maletero y repisas 18 mm", "Tubo cromado Ø 1\", soportes metálicos; tiradores inox."],
            ["Mueble de baño", "MDF RH o PVC espumado; cubierta de mármol sintético", "Bisagras inox. con cierre suave; zócalo PVC"],
            ["Clóset de servicio C.S.", "Torre lavadora-secadora 60 cm (secadora de condensación, sin ducto) y calentador instantáneo de muro", "Puertas plegables de MDF pintado con rejilla de ventilación"],
            ["Puertas de madera", "Marco de cedro o pino tratado; hoja tambor MDF", "Laca de poliuretano; luz inferior 1 cm (2 cm en baños)"]]
    fr.text(8.95, 5.55, "MATERIALES Y HERRAJES", fontsize=6.4, fontweight="bold")
    yb = table(fr, 8.95, 5.45, [1.45, 3.0, 3.15], rows, fs=4.9, rh=0.16, wrap=[None, 60, 64])
    notes(fr, 8.95, yb - 0.15, [
        "1. Medidas finales tomadas en obra con el repello terminado y los equipos definidos (refrigeradora, cocina y torre lavadora-secadora).",
        "2. Cantos de PVC de 2 mm en cantos vistos y 0.5 mm en ocultos; muebles altos fijados con taquete y tornillo cada 0.40 m.",
        "3. Tomas y salidas según A-20, EL-05 y H-03; el fabricante verifica su posición antes de cortar las piezas.",
    ], fs=5.2, width=132)
    save(pdf, fig)

# ================================================================== EL-08 luminarias y niveles
LUMSPEC = {  # tipo: (descripción, W, lm, K, IP, montaje)
    "F": ("Ventilador de techo 52\" con luz LED", 60, 1500, "3000 K", "IP20", "caja octogonal reforzada para ventilador, h 2.40"),
    "Q": ("Plafón LED", 30, 3000, "3000 K", "IP20", "sobre losa vista, caja octogonal embebida"),
    "P": ("Plafón LED", 18, 1600, "4000 K", "IP20", "sobre losa o cielo"),
    "D": ("Downlight LED", 12, 1000, "3000 / 4000 K", "IP20", "empotrado en cielo o de sobreponer en losa"),
    "C": ("Colgante LED", 15, 1200, "3000 K", "IP20", "suspendido a 0.75 m sobre la mesa"),
    "H": ("Plafón LED", 18, 1500, "4000 K", "IP44", "en cielo de tablayeso de baño"),
    "V": ("Aplique LED sobre espejo", 8, 700, "4000 K", "IP44", "muro, h 1.95"),
    "R": ("Regleta LED 2 × 18 W", 36, 3600, "4000 K", "IP65", "bajo losa, h 2.40"),
    "L": ("Luminaria de escalera LED", 12, 1000, "3000 K", "IP65", "en columna, h 2.20"),
    "A": ("Aplique exterior LED", 12, 900, "3000 K", "IP65", "muro exterior, h 2.40"),
    "B": ("Bolardo LED", 7, 450, "3000 K", "IP65", "piso de jardín, h 0.60"),
    "E": ("Luz de emergencia LED 2 × 3 W", 6, 200, "6500 K", "IP20", "muro, h 2.30; batería 90 min"),
}
TARGET = {"DOR": 100, "SOC": 100, "COC": 150, "BAN": 150, "VES": 75, "PB-PQ": 75, "SERV": 150, "PAS": 75, "BOD": 75}

def counts():
    cT = {}; cP = {}
    for (x, y, t, c) in mep.LUM["T"]: cT[t] = cT.get(t, 0) + 1
    for (x, y, t, c) in mep.LUM["PB"]: cP[t] = cP.get(t, 0) + 1
    tot = {t: 2 * cT.get(t, 0) + cP.get(t, 0) for t in LUMSPEC}
    tot["A"] += 4                                                # azotea: 4 apliques en el núcleo (A-07), circuito SC-3
    return tot

def lux_rows():
    rows = []
    for lv, key in (("N1", "T"), ("PB", "PB")):
        for r in m.room_polys(lv):
            lums = [t for (x, y, t, c) in mep.LUM[key] if r["poly"].buffer(0.05).contains(Point(x, y)) and t != "E"]
            phi = sum(LUMSPEC[t][2] for t in lums)
            E = phi * 0.42 / r["area"]
            fin = r["fin"]
            if r["code"] in ("A-04", "B-04", "H"): fin = "PAS"
            if lv == "PB" and (r["name"].startswith("Bodega") or r["code"] == "PB-12"): fin = "BOD"          # Rev. L: bodegas y su pasillo
            tgt = TARGET.get(fin, 100)
            if r["code"] == "PB-04": tgt = 100
            rows.append((lv, r["code"], r["name"], r["area"], "".join(sorted(lums)) or "—", phi, E, tgt))
    return rows

def mount_details(fr, fig):
    """Montaje de luminarias: plafón sobre losa vista y downlight en cielo de tablayeso (1:10)."""
    ax = sax(fig, 8.20, 1.95, (-0.30, 0.55), (-0.40, 0.30), 10)
    elev_slab = lambda: (rect(ax, -0.30, 0.0, 0.55, 0.20, fc="white", ec="k", lw=0.4, z=3), rect(ax, -0.30, 0.20, 0.55, 0.25, fc="#d8d5ce", ec="k", lw=0.4, z=3, hatch=".."))
    elev_slab()
    rect(ax, -0.30, -0.015, 0.55, 0.0, fc="#efece6", ec="#555", lw=0.3, z=3.5)
    rect(ax, -0.05, -0.0, 0.05, 0.08, fc="white", ec="k", lw=0.5, z=4)                       # caja octogonal en bovedilla
    line(ax, [(0.05, 0.05), (0.55, 0.05)], c="#7a7a7a", lw=0.6, ls=(0, (2, 1.2)), z=4)
    ax.add_patch(MPoly([(-0.16, -0.015), (0.16, -0.015), (0.14, -0.06), (-0.14, -0.06)], closed=True, fc="#f4f4f4", ec="k", lw=0.5, zorder=5))
    leader(ax, (0.0, 0.04), (0.18, 0.12), "caja octogonal 4\" en bovedilla", fs=4.4)
    leader(ax, (0.10, -0.04), (0.18, -0.15), "plafón Q / P sobre losa repellada", fs=4.4)
    leader(ax, (0.40, 0.05), (0.18, -0.27), "conduit Ø 1/2\" en capa de compresión", fs=4.4)
    title_under(fr, ax, "MONTAJE EN LOSA VISTA", "1:10", dy=0.20, fs=6.0)
    ax2 = sax(fig, 12.20, 1.95, (-0.30, 0.55), (-0.30, 0.45), 10)
    rect(ax2, -0.30, 0.25, 0.55, 0.45, fc="white", ec="k", lw=0.4, z=3)
    rect(ax2, -0.30, 0.0, 0.55, 0.0125, fc="#d9d9d9", ec="k", lw=0.5, z=4)
    for x in (-0.20, 0.35): line(ax2, [(x, 0.0125), (x, 0.25)], c="#777", lw=0.4, z=3)
    rect(ax2, -0.08, -0.005, 0.08, 0.07, fc="#f4f4f4", ec="k", lw=0.5, z=5)
    line(ax2, [(0.08, 0.05), (0.30, 0.10), (0.30, 0.25)], c="#7a7a7a", lw=0.6, ls=(0, (2, 1.2)), z=4)
    leader(ax2, (0.0, 0.03), (0.15, -0.12), "downlight D / H empotrado, corte Ø 0.15", fs=4.4)
    leader(ax2, (0.30, 0.15), (0.15, 0.33), "conector flexible desde caja en losa", fs=4.4)
    leader(ax2, (-0.10, 0.006), (-0.28, -0.20), "cielo tablayeso 1/2\"", fs=4.4)
    title_under(fr, ax2, "MONTAJE EN CIELO FALSO", "1:10", dy=0.20, fs=6.0)

def EL08(pdf):
    import sa
    fig, fr = page("EL-08", "Cuadro de luminarias, controles y niveles de iluminación", "Sin escala / 1:10")
    tot = counts()
    rows = [["Tipo", "", "Descripción", "W", "lm", "Color", "IP", "Montaje", "Cant."]]
    order = ["Q", "P", "D", "C", "H", "V", "R", "L", "A", "B", "E"]
    for t in order:
        d, w, lm, k, ip, mo = LUMSPEC[t]
        rows.append([t, "", d, str(w), f"{lm:,}", k, ip, mo, str(tot[t])])
    rows.append(["", "", "Total", f"{sum(LUMSPEC[t][1] * tot[t] for t in order):,} W", "", "", "", "", str(sum(tot.values()))])
    fr.text(0.70, 10.48, "CUADRO DE LUMINARIAS (EDIFICIO COMPLETO)", fontsize=6.8, fontweight="bold")
    widths = [0.38, 0.40, 1.45, 0.45, 0.55, 0.75, 0.40, 2.05, 0.45]
    y0 = 10.38
    yb = table(fr, 0.70, y0, widths, rows, fs=5.1, rh=0.18, align=["c", "c", "l", "c", "c", "c", "c", "l", "c"], bold_rows=(len(rows) - 1,))
    for i, t in enumerate(order):
        yy = y0 - 0.18 * (i + 1.5)
        a = sa.fig_lum(fr, 0.70 + 0.38 + 0.20, yy)
        sa.lum_symbol(a, 0.0, 0.0, t, s=(0.55 if t == "R" else 1.0))
        for t_ in a.texts: t_._table = -1                       # símbolo dentro de su celda
    # niveles de iluminación
    LR = lux_rows()
    rows2 = [["Nivel", "Ambiente", "m²", "Luminarias", "lm", "E est. (lx)", "Objetivo (lx)", "Resultado"]]
    for lv, code, name, area, lums, phi, E, tgt in LR:
        st = "cumple" if E >= 0.9 * tgt else "bajo"
        rows2.append(["N1 y N2" if lv == "N1" else "PB", f"{code} {name}", f"{area:.1f}", lums, f"{phi:,}", f"{E:.0f}", f"{tgt}", st])
    fr.text(7.95, 10.48, "NIVELES DE ILUMINACIÓN ESTIMADOS (MÉTODO DE LÚMENES)", fontsize=6.8, fontweight="bold")
    table(fr, 7.95, 10.38, [0.55, 2.55, 0.45, 0.95, 0.6, 0.75, 0.8, 0.75], rows2, fs=4.8, rh=0.157, align=["c", "l", "c", "c", "c", "c", "c", "c"])
    # notas y controles
    notes(fr, 0.70, yb - 0.25, [
        "CONTROLES",
        "1. Apartamentos: interruptores sencillos y de tres vías en pasillos (EL-02/EL-03); circuitos A-1/A-2, B-1/B-2 y C-1/C-2.",
        "2. Vestíbulo, pasillos comunes y estacionamiento: sensores de presencia con temporizador de 3 min (SC-1, SC-2).",
        "3. Exteriores, escalera y azotea: fotocelda con interruptor horario (SC-3); bolardos apagados de 23:00 a 5:00.",
        "4. Luces de emergencia conectadas al circuito de iluminación del área (carga permanente), 90 min de autonomía.",
        "",
        "CÁLCULO",
        "E = Σ lúmenes × CU × FM / área, con CU = 0.52 y FM = 0.80 (0.42 en total): estimado de anteproyecto, sin reflexiones particulares.",
        "Resultado “cumple” si E ≥ 90 % del objetivo. Objetivos de referencia: dormitorios y salas 100 lx; cocinas y baños 150 lx;",
        "vestíbulo 100 lx; pasillos 75 lx; estacionamiento y bodegas 75 lx; cuartos de basura y bombas 150 lx; rutas de salida ≥ 1 lx con emergencia.",
        "En cocinas se suma la cinta LED bajo el mueble alto (luz de tarea sobre la cubierta, A-31).",
        "",
        "Rev. J: dormitorios con plafón Q de 30 W (dos en el dormitorio principal de A y de B), aplique V en cada baño,",
        "regletas en el estacionamiento y el cuarto de bombas, y cuarto downlight en el vestíbulo. Rev. L: luminarias del apto. C (circuitos C-1 y C-2). Cargas en EL-06.",
    ], fs=5.2, width=120)
    mount_details(fr, fig)
    save(pdf, fig)
