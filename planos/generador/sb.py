"""Hojas de arquitectura: fachadas y secciones (A-10 a A-15)."""
import m, elev, mep
from dr import *

MAT = [
    "M-1  Repello + afinado + pintura elastomérica color blanco hueso (muros exteriores).",
    "M-2  Enchape de ladrillo de barro visto, junta 1 cm, sellador hidrófugo (pilastras del núcleo).",
    "M-3  Pintura gris grafito: zócalo, bandas de entrepiso y remate de pretil.",
    "M-4  Ventanas de aluminio anodizado negro, vidrio claro 6 mm (V-11 esmerilado).",
    "M-5  Cortinas metálicas enrollables galvanizadas, pintura gris grafito.",
    "M-6  Barandal de vidrio templado 10 mm h = 1.00 m con pasamanos de acero inoxidable (V-2, V-5).",
    "M-7  Puerta de acceso P-1 de aluminio y vidrio templado; puerta P-9 del apto. C metálica de seguridad; rejas de acero en las ventanas de planta baja.",
    "M-8  Bajantes BALL Ø4\" PVC dentro de pilastras repelladas 0.40 × 0.20.",
]

def ground(ax, s0, s1, z=0.0):
    import ent
    ent.earth(ax, s0, s1, z, d=0.40)

def pergola_elev(ax, along="x"):
    """Pérgolas de azotea vistas sobre el pretil (Rev. D)."""
    for (x0, y0, x1, y1) in m.PERGOLAS:
        a, b = (x0, x1) if along == "x" else (y0, y1)
        rect(ax, a - 0.10, m.Z_PERG - 0.20, b + 0.10, m.Z_PERG, fc="#d8c4a4", ec="#7a5230", lw=0.4, z=2)
        for s_ in (a, b): rect(ax, s_ - 0.06, m.Z_PRETIL, s_ + 0.06, m.Z_PERG - 0.20, fc="#d8c4a4", ec="#7a5230", lw=0.4, z=2)

def A10(pdf):
    fig, fr = page("A-10", "Fachada sur (Pje. Quinta Amalia)", "1:75")
    ax = sax(fig, 0.75, 2.05, (-1.2, 28.5), (-1.6, 11.6), 75)
    import ent
    ent.earth_profile(ax, [(x_ / 10, m.acera(x_ / 10)) for x_ in range(-10, 284)], d=0.32, zo=7.8)   # Rev. K: acera con la pendiente del Pje. Quinta Amalia
    f_ = lambda z: "±0.00" if abs(z) < 0.005 else (f"+{z:.2f}" if z > 0 else f"−{-z:.2f}")
    for x_ in (0.9, 13.0, 25.2): lvl_plan(ax, x_, m.acera(x_) - 0.32, "acera " + f_(m.acera(x_)), fs=4.0)
    ax.annotate("", xy=(4.0, -1.38), xytext=(9.0, -1.50), arrowprops=dict(arrowstyle="->", lw=0.6)); txt(ax, 14.5, -1.46, "la calle sube ≈ 5 % hacia el poniente (confirmar con levantamiento)", fs=4.2, style="italic")
    elev.facade_south(ax); pergola_elev(ax, "x")
    for x_, h_, k_ in ((9.4, 1.72, 1), (16.3, 1.64, 0), (20.4, 1.70, 1), (20.95, 1.12, 2)): ent.person(ax, x_, m.acera(x_), h=h_, kind=k_, z=7.7)   # Rev. M: escala humana
    elev.level_marks(ax, 27.45, "R", extra=[(9.05, "azotea +9.05"), (m.Z_PERG, "pérgolas +11.45"), (2.75, "+2.75"), (5.75, "+5.75")])
    elev.vdims(ax, -0.6, [0.0, 3.0, 6.0, m.Z_PRETIL])
    dim(ax, (m.xw(1.0), -1.24), (m.NE[0], -1.24), 0, fs=4.6, ext=False)
    for t, (x, z) in (("M-1", (2.3, 8.6)), ("M-2", (11.55, 7.0)), ("M-3", (5.9, 10.22)), ("M-4", (5.9, 7.5)), ("M-5", (5.9, 1.2)),
                      ("M-6", (19.85, 7.0)), ("M-7", (13.0, 1.2)), ("M-8", (7.95, 4.5))):
        leader(ax, (x, z), (x + 0.9, z + 0.55), t, fs=5.0)
    for lv, z0 in elev.LV[1:]:
        for o in m.openings(lv):
            if o["host"][0] == "S" and o["kind"] == "V": tagv(ax, (o["a"] + o["b"]) / 2, z0 + o["head"] + 0.32, o["tag"], r=0.22, fs=3.6)
    for o in m.openings("PB"):
        if o["host"][0] == "S": tagp(ax, (o["a"] + o["b"]) / 2, o["head"] + 0.30, o["tag"], r=0.2, fs=3.4)
    txt(ax, 22.55, -1.02, "3 gradas", fs=3.4, color="#444")          # Rev. L: puerta del apto. C
    dtitle(fr, 0.6, 1.62, 1, "FACHADA SUR", "1:75", "vista desde el Pje. Quinta Amalia")
    notes(fr, 0.8, 10.55, ["MATERIALES Y ACABADOS EXTERIORES"] + MAT[:4], fs=5.5, width=100)
    notes(fr, 8.9, 10.38, MAT[4:] + ["Colores definitivos según muestra aprobada por el propietario."], fs=5.5, width=100)
    save(pdf, fig)

def A11(pdf):
    fig, fr = page("A-11", "Fachadas oriente y poniente", "1:75")
    ax = sax(fig, 0.7, 2.05, (-0.6, 13.9), (-1.4, 11.6), 75)
    import ent
    zav = lambda y_: m.terrain(m.xle(y_), y_)                                                  # Rev. K: Av. Santiago sube ≈ 3 % al norte
    ent.earth_profile(ax, [(y_ / 10, zav(y_ / 10)) for y_ in range(-5, 139)], d=0.45, zo=7.8)
    for y_ in (0.6, 12.6): lvl_plan(ax, y_, zav(y_) - 0.30, f"acera −{-zav(y_):.2f}", fs=4.0)
    elev.facade_east(ax); pergola_elev(ax, "y")
    elev.level_marks(ax, 0.2, "L")
    elev.vdims(ax, 13.4, [0.0, 3.0, 6.0, m.Z_PRETIL])
    for lv, z0 in elev.LV[1:]:
        for o in m.openings(lv):
            if o["host"][0] == "E" and o["kind"] == "V": tagv(ax, (o["a"] + o["b"]) / 2, z0 + o["head"] + 0.30, o["tag"], r=0.22, fs=3.6)
    txt(ax, 11.3, 10.6, "ala A y escalera (al fondo)", fs=4.2, color="#666")
    for o in m.openings("PB"):                                           # Rev. L: ventanas del apto. C
        if o["host"][0] == "E" and o["kind"] == "V": tagv(ax, (o["a"] + o["b"]) / 2, o["head"] + 0.30, o["tag"], r=0.22, fs=3.6)
    dtitle(fr, 0.6, 1.62, 1, "FACHADA ORIENTE", "1:75", "vista desde Av. Santiago")
    ax2 = sax(fig, 8.75, 2.05, (13.9, -0.6), (-1.0, 11.6), 75)
    import ent
    ent.earth_profile(ax2, [(y_ / 10, m.terrain(m.xl(y_ / 10), y_ / 10)) for y_ in range(-5, 139)], d=1.45, zo=7.8)   # Rev. K: terreno vecino (aprox.)
    elev.facade_west(ax2)
    elev.level_marks(ax2, -0.3, "L")
    txt(ax2, 7.0, 5.0, "MURO CIEGO EN COLINDANCIA\n(sin ventanas, Art. VI.5 OPAMSS)\nrepello + pintura M-1", fs=5.2, color="#333")
    txt(ax2, 7.0, 1.2, "tapia de colindancia h = 2.50 (delante, en trazos)", fs=4.2, color="#555")
    dtitle(fr, 8.65, 1.62, 2, "FACHADA PONIENTE", "1:75", "colindancia")
    notes(fr, 0.8, 10.55, ["NOTAS: ventanas del oriente V-8 (dormitorio principal B) y V-9 (baño común B y baño del apto. C, altas); en planta baja, V-13 y V-14 del apto. C con antepecho 0.90 y reja. El centro de medición (5 + 1) queda en la pared norte, a la vuelta de la esquina nororiente (ver fachada norte). La fachada oriente da al retiro hacia Av. Santiago (no es colindancia)."], fs=5.5, width=150)
    save(pdf, fig)

def A12(pdf):
    fig, fr = page("A-12", "Fachada norte y elevación interior del patio", "1:75 / 1:125")
    ax = sax(fig, 0.45, 2.05, (27.45, 2.75), (-1.0, 11.6), 75)
    ground(ax, 2.7, 27.4)
    elev.facade_north(ax)
    elev.level_marks(ax, 26.85, "L")
    txt(ax, (m.CM_N[0] + m.CM_N[1]) / 2, elev.CM_Z[1] + 0.22, "centro de medición", fs=3.6)
    txt(ax, 5.5, 6.0, "ALA A\n(colindancia\nnorte, ciega)", fs=4.8); txt(ax, 22.4, 6.0, "ALA B\n(colindancia\nnorte, ciega)", fs=4.8)
    txt(ax, 13.0, 10.75, "patio: escalera abierta al centro (sube a la azotea)", fs=4.6, color="#333")
    dtitle(fr, 0.6, 1.62, 1, "FACHADA NORTE", "1:75", "vista desde la colindancia norte (tapia en trazos)")
    ax2 = sax(fig, 13.45, 3.2, (8.05, 17.95), (-0.5, 11.0), 125)
    ground(ax2, 8.0, 18.0, z=-0.05)
    elev.patio_south_elev(ax2)
    for lv, z0 in elev.LV[1:]:
        for o in m.openings(lv):
            if o["host"][0] == "PS" and o["kind"] == "V": tagv(ax2, (o["a"] + o["b"]) / 2, z0 + o["head"] + 0.45, o["tag"], r=0.3, fs=3.4)
    txt(ax2, 13.0, 1.3, "vano a\nescalera", fs=3.8)
    dtitle(fr, 13.4, 2.95, 2, "PATIO — CARA SUR", "1:125", "sin escalera")
    save(pdf, fig)

def sec_sheet_AA(pdf):
    fig, fr = page("A-13", "Sección A-A longitudinal", "1:75")
    ax = sax(fig, 0.6, 1.95, (-1.3, 28.5), (-2.3, 11.4), 75)
    elev.section(ax, ("y", 4.0), +1, (-1, 28.2))
    elev.level_marks(ax, 27.7, "R", extra=[(m.Z_CIELO_N1, f"cielo +{m.Z_CIELO_N1:.2f}"), (m.Z_CIELO_N2, f"cielo +{m.Z_CIELO_N2:.2f}")])
    elev.vdims(ax, -0.8, [-1.5, 0.0, 2.75, 3.0, m.Z_CIELO_N1, 6.0, m.Z_CIELO_N2, m.zr(4.0), m.Z_PRETIL])
    txt(ax, 13.0, 10.75, "pretil al fondo (ala norte) N +10.30", fs=4.4, color="#555")
    txt(ax, 6.0, -0.75, "zapatas y vigas de amarre (ver E-02/E-03)", fs=4.2, color="#555")
    dtitle(fr, 0.6, 1.62, 1, "SECCIÓN A-A", "1:75", "corte en y = 4.00, mirando al norte")
    notes(fr, 0.8, 10.6, ["NOTAS: losas de vigueta y bovedilla h = 0.25; vigas V-1 0.30 × 0.50 y V-2 0.30 × 0.55; columnas 0.40 × 0.55 (lado largo norte–sur); azotea transitable: losa h 0.25 a N +9.00, impermeabilización y piso; pretil 1.25 m; pérgolas a +11.45. Altura libre N1 y N2 2.45 (Art. VI.4 ≥ 2.40). Secciones según análisis sísmico preliminar (E-01 y E-08)."], fs=5.6, width=180)
    save(pdf, fig)

def A14(pdf):
    fig, fr = page("A-14", "Secciones B-B (escalera y pasillo) y C-C", "1:75")
    ax = sax(fig, 0.7, 1.95, (12.2, -0.7), (-2.3, 11.4), 75)
    elev.section(ax, ("x", 12.30), +1, (-0.5, 12))
    elev.stair_section(ax, 12.30)
    elev.level_marks(ax, -0.4, "L", extra=[(1.588, "descanso +1.59"), (4.588, "descanso +4.59")])
    txt(ax, 8.0, 7.3, "escalera abierta\n(huella 0.28 / contrahuella 0.176)", fs=4.4)
    dtitle(fr, 0.6, 1.62, 1, "SECCIÓN B-B", "1:75", "x = 12.30 (tramo poniente de la escalera), mirando al oriente")
    ax2 = sax(fig, 8.6, 1.95, (13.6, -0.7), (-2.3, 11.4), 75)
    elev.section(ax2, ("x", 6.0), +1, (-0.5, 13.5))
    elev.level_marks(ax2, -0.4, "L")
    dtitle(fr, 8.5, 1.62, 2, "SECCIÓN C-C", "1:75", "x = 6.00 (apartamento A), mirando al oriente")
    save(pdf, fig)

def A15(pdf):
    fig, fr = page("A-15", "Secciones D-D y E-E", "1:100")
    ax = sax(fig, 0.7, 2.25, (10.8, -0.7), (-2.3, 11.4), 100)
    elev.section(ax, ("x", 22.60), +1, (-0.5, 10.5))
    elev.level_marks(ax, -0.4, "L")
    txt(ax, 8.05, -2.4 + 0.0, "", fs=4)
    dtitle(fr, 0.6, 1.92, 1, "SECCIÓN D-D", "1:100", "x = 22.60 (apto. B arriba y apto. C en planta baja), mirando al oriente")
    ax2 = sax(fig, 5.3, 2.25, (-0.8, 28.0), (-2.3, 11.4), 100)
    elev.section(ax2, ("y", 8.30), +1, (-0.5, 28.2))
    dtitle(fr, 5.3, 1.92, 2, "SECCIÓN E-E", "1:100", "y = 8.30 (alas norte, jardín y escalera), mirando al norte")
    save(pdf, fig)
