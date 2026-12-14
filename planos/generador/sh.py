"""Hojas hidráulicas: H-01 a H-08 (agua potable, aguas negras, aguas lluvias)."""
import math
import m, mep, plans, elev
from dr import *
from shapely.geometry import box, LineString, Polygon
from sc import crect
from sa import plan_axes, roof_plan

AFC, ACC, ANC, ALC, VC = "#1f5fa8", "#c0392b", "#6b4f1d", "#138a8a", "#7a7a7a"

def pipe(ax, pts, c, lw=1.0, ls="-", z=10):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, ls=ls, zorder=z, solid_capstyle="round")

# ------------------------------------------------------------------ cálculos
UH_AP = {"Inodoro (tanque)": 3, "Lavamanos": 1, "Ducha": 2, "Fregadero": 2, "Lavadora": 3}
UH_AN = {"Inodoro": 4, "Lavamanos": 1, "Ducha": 2, "Fregadero": 2, "Lavadora": 3}
N_FX = {"Inodoro (tanque)": 2, "Lavamanos": 2, "Ducha": 2, "Fregadero": 1, "Lavadora": 1}

N_AP, POB = 5, 4 * 4 + 2          # Rev. L: 4 apartamentos de 2 dormitorios (4 personas) + apto. C de 1 dormitorio (2 personas)
def calc():
    uh_apt = sum(UH_AP[k] * N_FX[k] for k in UH_AP)
    dfu_apt = UH_AN["Inodoro"] * 2 + UH_AN["Lavamanos"] * 2 + UH_AN["Ducha"] * 2 + UH_AN["Fregadero"] + UH_AN["Lavadora"]
    uh_c = sum(UH_AP.values()); dfu_c = sum(UH_AN.values())          # apto. C: un artefacto de cada tipo
    uh = uh_apt * 4 + uh_c
    q = 0.12 * uh ** 0.68                                           # aproximación de la curva de Hunter (tanque), L/s
    vol_d = 200 * POB
    cist = 1.75 * 1.55 * 2.40
    hstat = 3.10 + 6.0 + 2.0
    tdh = hstat + 6.0 + 14.0
    p_kw = 1000 * 9.81 * (q / 1000) * tdh / 0.50 / 1000
    roof = m.INT.area
    qll = 0.95 * 150 * roof / 3.6e6 * 1000
    return dict(uh_apt=uh_apt, uh_c=uh_c, uh=uh, q=q, dfu_apt=dfu_apt, dfu_c=dfu_c, dfu=dfu_apt * 4 + dfu_c, vol_d=vol_d, cist=cist, hstat=hstat, tdh=tdh, p_kw=p_kw, roof=roof, qll=qll)

def H01(pdf):
    c = calc()
    fig, fr = page("H-01", "Instalaciones hidráulicas: notas, especificaciones y cálculos", "Sin escala")
    y = notes(fr, 0.7, 10.5, [
        "NOTAS GENERALES HIDROSANITARIAS",
        "1. Normas de referencia: Normas técnicas de ANDA para abastecimiento de agua potable y alcantarillado sanitario; Reglamento de OPAMSS; criterios del IPC/NSPC como complemento.",
        "2. Agua potable: acometida ANDA Ø 3/4\" a medidor general en franja frontal; llenado de cisterna con válvula de flotador; bypass con válvula de retención para suministro directo durante mantenimiento.",
        "3. Sistema hidroneumático: 2 bombas centrífugas 2 HP 240 V en operación alternada + tanque precargado 80 gal, presostato 40/60 psi (≥ 14 m de presión residual en N2 al arrancar; verificar curva de la bomba ≈ 45 m a caudal mínimo), tablero de control con alternador y protección por bajo nivel (electronivel en cisterna).",
        "4. Tubería de agua fría PVC SDR-13.5 (315 psi) para Ø ≤ 1\" y SDR-17 para Ø ≥ 1¼\"; agua caliente CPVC. Submedidores por apartamento en ducto DH de cada nivel (el del apto. C, en planta baja). Llave de paso general por apartamento y por baño.",
        "5. Aguas negras: PVC sanitario ASTM D-3034 / D-2665; bajantes BAN Ø 4\" (Ø 3\" en cocinas); colectores Ø 4\" con pendiente 1.5 % mínimo; cajas de registro 0.60 × 0.60 con tapadera hermética (de tráfico en estacionamientos).",
        "6. Ventilación sanitaria: cada bajante se prolonga como VTR Ø 2\" a 2.10 m sobre la azotea transitable; sifones en todos los artefactos; coladeras de piso con trampa.",
        "7. Aguas lluvias: canal interior y 4 bajantes BALL Ø 4\" en pilastras con descarga a cordón-cuneta; patio con tragantes y tubería Ø 4\" bajo el vestíbulo hacia la calle. Sistema separado del sanitario.",
        "8. Prueba hidrostática de agua potable a 150 psi durante 2 h; prueba de estanqueidad de drenajes llenando hasta 3 m de columna durante 15 min. Desinfección con cloro (50 mg/L, 24 h) antes de habitar.",
        "9. Ubicación y profundidad de la red pública de ANDA (agua y alcantarillado) se suponen sobre el Pje. Quinta Amalia: verificar con factibilidad de ANDA.",
    ], fs=5.6, width=125)
    rows = [["Cálculo", "Valor", "Criterio"],
            ["Población de diseño", f"{POB} personas", "4 apartamentos × 4 personas + apto. C × 2"],
            ["Dotación", "200 L/persona/día", "supuesto conservador (verificar con ANDA)"],
            ["Consumo diario", f"{c['vol_d'] / 1000:.1f} m³/día", ""],
            ["Volumen útil de cisterna", f"{c['cist']:.2f} m³", f"1.75 × 1.55 × 2.40 m útil ≈ {c['cist'] * 1000 / c['vol_d']:.1f} días de reserva"],
            ["Unidades Hunter por apto. A o B / apto. C / total", f"{c['uh_apt']} / {c['uh_c']} / {c['uh']} UH", "inodoro de tanque 3, ducha 2, fregadero 2, lavamanos 1, lavadora 3"],
            ["Caudal máximo probable", f"{c['q']:.2f} L/s ({c['q'] * 15.85:.0f} gpm)", "curva de Hunter (aproximación)"],
            ["Carga dinámica total", f"{c['tdh']:.0f} m ({c['tdh'] * 1.42:.0f} psi)", f"estática {c['hstat']:.1f} m + fricción 6 m + residual 14 m"],
            ["Potencia de bomba", f"{c['p_kw']:.2f} kW → 2 HP", "eficiencia 50 %; 2 bombas alternadas, 1 en reserva"],
            ["Unidades de descarga (UD) por apto. A o B / apto. C / total", f"{c['dfu_apt']} / {c['dfu_c']} / {c['dfu']} UD", "colector Ø 4\" al 1.5 % admite ≈ 180 UD"],
            ["Área de azotea (proyección)", f"{c['roof']:.1f} m²", "la escalera abierta drena al jardín"],
            ["Caudal pluvial", f"{c['qll']:.1f} L/s", "i = 150 mm/h (verificar), C = 0.95; 4 BALL Ø 4\" + 1 Ø 3\""]]
    table(fr, 0.7, y - 0.15, [2.4, 1.6, 3.6], rows, fs=5.5, rh=0.17)
    leg = [(AFC, "-", "Agua fría (AF)"), (ACC, "-", "Agua caliente (AC)"), (ANC, "-", "Aguas negras (AN)"), (VC, "--", "Ventilación (V)"), (ALC, "-", "Aguas lluvias (ALL)")]
    yy = 10.45; fr.text(11.0, yy, "SIMBOLOGÍA HIDRÁULICA", fontsize=6.6, fontweight="bold"); yy -= 0.22
    for c_, ls, t in leg:
        fr.plot([11.0, 11.4], [yy, yy], color=c_, lw=1.4, ls=ls); fr.text(11.5, yy, t, fontsize=5.6, va="center"); yy -= 0.19
    for sym, t in (("■", "Caja de registro CR 0.60 × 0.60"), ("●", "Bajante (BAN / BALL) en planta"), ("⊗", "Llave de paso / válvula"), ("◎", "Coladera de piso / tragante"), ("M", "Medidor / submedidor")):
        fr.text(11.08, yy, sym, fontsize=6.5, va="center", ha="center"); fr.text(11.5, yy, t, fontsize=5.6, va="center"); yy -= 0.19
    save(pdf, fig)

def mk_box(ax, x, y, t, c, s=0.30, fs=3.8):
    rect(ax, x - s / 2, y - s / 2, x + s / 2, y + s / 2, fc="white", ec=c, lw=0.8, z=12); txt(ax, x, y + s / 2 + 0.17, t, fs=fs, color=c, bold=True, z=13, bg="white")

def H_plan(pdf, code, title, level, kind):
    fig, fr = page(code, title, "1:75")
    ax = plan_axes(fig)
    plans.plan(ax, level, "base")
    lv = "PB" if level == "PB" else "T"
    if kind == "AP":
        for pth in mep.AF.get(lv, []): pipe(ax, pth, AFC, 1.1)
        for pth in mep.AC.get(lv, []): pipe(ax, pth, ACC, 0.9, ls=(0, (6, 2)))
        if lv == "PB":
            mk_box(ax, mep.MG[0], mep.MG[1], "MG Ø3/4\"", AFC)          # Rev. L: medidor junto al eje 3, cisterna bajo el jardín poniente
            for t, (x, y) in (("válvula de flotador", (9.95, 8.45)), ("B-1 / B-2 2 HP", (7.28, 8.95)), ("TH 80 gal", (7.28, 10.40))):
                txt(ax, x, y - 0.45, t, fs=3.8, color=AFC, bg="white")
            txt(ax, 9.6, 6.05, "Ø 1¼\" AF bajo vigas (+2.38)", fs=4.0, color=AFC, bg="white")
            txt(ax, 8.75, 3.3, "Ø 1\" llenado cisterna", fs=4.0, color=AFC, rot=90, bg="white")
            txt(ax, 18.1, 6.05, "Ø 3/4\" AF al apto. C bajo vigas (+2.38)", fs=4.0, color=AFC, bg="white")
            for x, y, t in mep.METERS_PB: mk_box(ax, x - 0.45, y + 0.22, t, AFC, s=0.18, fs=3.2)
            txt(ax, 25.3, 7.75, "AC desde CI\n(12 kW)", fs=3.4, color=ACC, bg="white")
            arrow(ax, (12.2, 3.6), (12.2, 3.0), lw=0.6, c=AFC); txt(ax, 12.95, 2.55, "sube a N1/N2\nen ducto DH", fs=3.8, color=AFC)
        else:
            for x, y, t in mep.METERS_AP: mk_box(ax, x - 0.45, y, t, AFC, s=0.18, fs=3.2)
            for (x, y, t) in ((11.0, 4.5, "Ø 3/4\""), (7.0, 6.4, "Ø 3/4\""), (3.5, 7.7, "Ø 1/2\""), (19.0, 6.4, "Ø 3/4\""), (23.2, 7.9, "Ø 1/2\""), (13.4, 2.45, "Ø 1\"")):
                txt(ax, x, y, t, fs=3.8, color=AFC, bg="white")
            for (x, y) in ((11.30, 3.25), (14.70, 2.60), (3.30, 6.40), (24.47, 6.40), (23.0, 6.40)): ax.add_patch(Circle((x, y), 0.09, fc="white", ec=AFC, lw=0.8, zorder=12))
            txt(ax, 6.3, 5.95, "AC Ø 1/2\" CPVC desde calentador CI (C.S.)", fs=3.6, color=ACC, bg="white")
    elif kind == "AN":
        if lv == "PB":
            for pth in mep.AN_PB: pipe(ax, pth, ANC, 1.3)
            for k, (x, y) in mep.CR.items(): mk_box(ax, x, y, k, ANC)
            inv = mep.CR_INV
            for k, (x, y) in mep.CR.items(): txt(ax, x + 0.62, y - 0.30, f"fondo {inv[k]:+.2f}".replace("-", "−"), fs=3.4, color=ANC)
            for k, (x, y) in mep.BAN_PB.items(): ax.add_patch(Circle((x, y), 0.10, fc=ANC, ec="k", lw=0.4, zorder=12)); txt(ax, x + {"BAN-6": 0.5, "BAN-4": -0.48}.get(k, 0.45), y + {"BAN-6": -0.28, "BAN-4": 0.22}.get(k, 0.25), k, fs=3.8, color=ANC, bold=True)
            for (x, y) in mep.FD_PB: ax.add_patch(Circle((x, y), 0.08, fc="white", ec=ANC, lw=0.7, zorder=12))
            txt(ax, 6.5, 2.12, "Ø 4\" PVC bajo el piso (≥ 1.5 %)", fs=3.8, color=ANC, bg="white"); txt(ax, 18.2, 2.12, "Ø 4\" PVC bajo el piso (≥ 1.5 %)", fs=3.8, color=ANC, bg="white")
            arrow(ax, (17.4, 1.52), (18.6, 1.52), lw=0.6, c=ANC); arrow(ax, (5.2, 1.52), (6.4, 1.52), lw=0.6, c=ANC)
            txt(ax, 28.25, 4.7, "acometida Ø 6\"\na la avenida\n(verificar)", fs=3.6, color=ANC)
        else:
            for pth in mep.AN_T: pipe(ax, pth, ANC, 1.0)
            for k, (x, y) in mep.BAN.items():
                ax.add_patch(Circle((x, y), 0.10, fc=ANC, ec="k", lw=0.4, zorder=12)); txt(ax, x + 0.40, y + 0.28, k + (" Ø4\"" if k in ("BAN-1", "BAN-4") else " Ø3\""), fs=3.8, color=ANC, bold=True, bg="white")
            for (x, y) in mep.FD_T: ax.add_patch(Circle((x, y), 0.08, fc="white", ec=ANC, lw=0.7, zorder=12))
            txt(ax, 6.5, 7.4, "derivaciones Ø 2\" (lavamanos, ducha) y Ø 4\" (inodoro) bajo losa,\nen cielo del nivel inferior; pend. 2 %", fs=3.8, color=ANC, bg="white")
    elif kind == "ALL":
        for (x, y) in mep.BALL:
            ax.add_patch(Circle((x, y), 0.10, fc=ALC, ec="k", lw=0.4, zorder=12)); pipe(ax, [(x, y), (x, -0.30)], ALC, 1.2)
            txt(ax, x + 0.55, 0.30, "BALL Ø4\"", fs=3.6, color=ALC)
        for (x, y) in mep.TRAG: rect(ax, x - 0.2, y - 0.2, x + 0.2, y + 0.2, fc="white", ec=ALC, lw=0.8, z=12)
        for k_, pth in enumerate(mep.ALL_PATIO): pipe(ax, pth, ALC, 1.2 if k_ == len(mep.ALL_PATIO) - 1 else 1.0)
        txt(ax, 12.2, 3.6, "Ø 4\" bajo piso de vestíbulo\npend. 1 % a cordón", fs=3.6, color=ALC, rot=90, bg="white")
    plans.axes(ax, level); north(ax, 0.4, 13.2); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.56, 1, title.upper(), "1:75")
    notes(fr, 13.15, 10.45, H_NOTES[code], fs=5.2, width=74)
    save(pdf, fig)

H_NOTES = {
    "H-02": ["NOTAS — AGUA POTABLE PB", "1. Medidor ANDA Ø 3/4\" con válvulas; llenado de cisterna Ø 1\" con flotador; rebalse Ø 2\" a aguas lluvias.",
             "2. Succión independiente con pichancha; descarga con retención y compuerta; presostato y manómetro en TH.",
             "3. Principal Ø 1¼\" a la vista bajo las vigas del estacionamiento, eje +2.38 (abrazaderas @ 1.20 m), desde el cuarto de bombas hasta el ducto DH; en el vestíbulo, sobre el cielo de +2.30.",
             "4. Rev. L: cisterna bajo el jardín poniente, junto al cuarto de bombas; medidor ANDA junto al eje 3. El apto. C se alimenta con Ø 3/4\" desde su submedidor SM-C en el ducto DH, bajo las vigas del estacionamiento oriente; calentador instantáneo de 12 kW en su baño."],
    "H-03": ["NOTAS — AGUA POTABLE TÍPICA", "1. Submedidor y llave por apartamento en DH de cada nivel. Cruce a cada apartamento en y = 3.40 por camisa Ø 2\" en las vigas de los ejes 4 y 5 (G-05).", "2. Eje +2.70 en cocinas y pasillo común (plenum); +2.38 bajo vigas en pasillos y baños (cielo +2.30). Bajadas empotradas en muros.",
             "3. AC desde calentador instantáneo eléctrico de 18 kW en C.S. (entrada AF Ø 1/2\" con llave y filtro; caudal mínimo de encendido ≈ 2 L/min). Llave de paso por baño y en cocina.",
             "4. Salidas: lavamanos 0.55, inodoro 0.20, ducha 1.10 / 2.00, fregadero 0.55, torre lavadora-secadora en C.S. 1.10 (caja de lavadora empotrada con llaves y desagüe Ø 2\")."],
    "H-05": ["NOTAS — AGUAS NEGRAS PB", "1. Colectores Ø 4\" al 1.5 % mín.; fondos de caja referidos a NPT ±0.00; verificar cota del colector público.",
             "2. Cajas 0.60 × 0.60 con media caña y tapadera hermética (de tráfico en el estacionamiento).",
             "3. BAN con forro de bloque en estacionamiento y bodega; registro de limpieza en la base. BAN-5 y BAN-6 se desvían bajo la losa de N1 (junto a la columna B1 y al baño del apto. C). CR-1 queda al fondo del cajón E-1 (no dentro de una bodega). CR-F y acometida Ø 6\" según ANDA.",
             "4. Rev. M: el colector corre de poniente a oriente dentro del edificio, a unos 0.60 m bajo el piso del estacionamiento (la fachada sur toca el lindero en sus extremos y no deja lugar afuera). Cruza bajo el piso del apto. C y la acometida sale por el retiro oriente a la Av. Santiago. Los artefactos del apto. C descargan bajo su piso al tramo de BAN-4 (sin cajas dentro del apartamento). Verificar ubicación y profundidad del colector público con ANDA."],
    "H-06": ["NOTAS — AGUAS NEGRAS TÍPICA", "1. Derivaciones bajo losa, en el cielo del nivel inferior (en N1, expuestas en estacionamiento y bodega).",
             "2. Inodoro Ø 4\", ducha/coladera Ø 2\", lavamanos Ø 1½\", fregadero y lavadora Ø 2\"; pendiente 2 %. Lavadora y secadora de condensación descargan a BAN-5 / BAN-6 (Ø 3\", con VTR) en el C.S.",
             "3. Cada bajante sigue como VTR Ø 2\"; ventilación individual Ø 1½\" en inodoros a más de 1.80 m del bajante."],
    "H-07": ["NOTAS — AGUAS LLUVIAS", "1. Azotea: pendiente 1.5 % a 4 tragantes con rejilla y bajantes BALL Ø 4\" PVC dentro de pilastras, con descarga a cordón-cuneta (A-25).",
             "2. Patio: tragantes de 0.40 × 0.40 con rejilla, tubería Ø 4\" PVC con pendiente 1 % bajo el vestíbulo hasta la calle.",
             "3. Escalera abierta: sin cubierta; el agua de los descansos escurre al jardín. Grifo de riego en la azotea.",
             "4. Rev. M: el muro norte queda en colindancia (junta de 5 cm con sello y botaguas); retiro oriente con jardín y pendiente hacia Av. Santiago.",
             "5. El piso de E-1, E-2 y E-3 queda hasta 0.11 m bajo la acera (la calle sube al poniente): canaleta de concreto 0.20 × 0.15 con rejilla galvanizada en cada acceso, Ø 3\" PVC a cordón-cuneta. Rev. L: el tragante norponiente del patio pasa al andador para no cruzar sobre la cisterna."],
}

def H04(pdf):
    """Diagrama vertical de agua potable y de aguas negras."""
    fig, fr = page("H-04", "Diagramas verticales de agua potable y aguas negras", "Sin escala")
    ax = fig.add_axes([0.04, 0.17, 0.44, 0.78]); ax.set_xlim(0, 10); ax.set_ylim(-4, 10.5); ax.axis("off")
    for z, t in ((0, "PB ±0.00"), (3, "N1 +3.00"), (6, "N2 +6.00"), (9.05, "azotea")):
        line(ax, [(0.3, z), (9.7, z)], c="#999", lw=0.5, ls=(0, (6, 3))); txt(ax, 0.35, z + 0.2, t, fs=6, ha="left")
    rect(ax, 0.8, -3.1, 2.6, -0.2, fc="#e8f1fa", ec=AFC, lw=1.0, z=3); txt(ax, 1.7, -1.6, "CISTERNA\n6.5 m³", fs=6, color=AFC)
    for k, x in enumerate((3.3, 4.0)): ax.add_patch(Circle((x, 0.5), 0.25, fc="white", ec=AFC, lw=1.0, zorder=5)); txt(ax, x, 0.5, f"B{k + 1}", fs=5, color=AFC)
    rect(ax, 4.6, 0.2, 5.1, 1.6, fc="white", ec=AFC, lw=1.0, z=4); txt(ax, 4.85, 0.9, "TH", fs=5.5, color=AFC)
    pipe(ax, [(2.2, -2.8), (2.2, 0.5), (4.0, 0.5)], AFC, 1.4); pipe(ax, [(4.25, 0.5), (4.6, 0.5)], AFC, 1.4)
    pipe(ax, [(5.1, 1.2), (6.0, 1.2), (6.0, 2.6), (6.5, 2.6), (6.5, 7.4)], AFC, 1.8)
    txt(ax, 7.6, 1.3, "Ø 1¼\" principal", fs=5.5, color=AFC)
    for z in (3, 6):
        for k, (dx, t) in enumerate(((-1, "apto. A"), (1, "apto. B"))):
            x2 = 6.5 + dx * 1.6
            pipe(ax, [(6.5, z + 0.9), (x2, z + 0.9), (x2, z + 0.3)], AFC, 1.2)
            rect(ax, 6.5 + dx * 0.8 - 0.15, z + 0.75, 6.5 + dx * 0.8 + 0.15, z + 1.05, fc="white", ec=AFC, lw=0.8, z=6); txt(ax, 6.5 + dx * 0.8, z + 0.9, "M", fs=4.5, color=AFC)
            txt(ax, x2, z + 0.12, t + " Ø 1\"", fs=5, color=AFC)
    pipe(ax, [(0.3, 2.0), (1.0, 2.0), (1.0, -0.2)], AFC, 1.0); txt(ax, 0.4, 2.25, "acometida ANDA Ø 3/4\" → MG", fs=5, ha="left", color=AFC)
    pipe(ax, [(6.0, 2.0), (8.6, 2.0), (8.6, 0.3)], AFC, 1.2)                                     # Rev. L: ramal al apto. C (PB)
    rect(ax, 7.3 - 0.15, 1.85, 7.3 + 0.15, 2.15, fc="white", ec=AFC, lw=0.8, z=6); txt(ax, 7.3, 2.0, "M", fs=4.5, color=AFC); txt(ax, 8.6, 0.12, "apto. C Ø 3/4\"", fs=5, color=AFC)
    txt(ax, 5.0, 10.2, "DIAGRAMA VERTICAL DE AGUA POTABLE (esquemático)", fs=7.5, bold=True)
    ax2 = fig.add_axes([0.52, 0.17, 0.45, 0.78]); ax2.set_xlim(0, 10); ax2.set_ylim(-4, 10.5); ax2.axis("off")
    for z, t in ((0, "PB ±0.00"), (3, "N1 +3.00"), (6, "N2 +6.00"), (9.05, "azotea")):
        line(ax2, [(0.3, z), (9.7, z)], c="#999", lw=0.5, ls=(0, (6, 3))); txt(ax2, 0.35, z + 0.2, t, fs=6, ha="left")
    for k, (nm, d) in enumerate((("BAN-1", "4\""), ("BAN-2", "3\""), ("BAN-3", "3\""), ("BAN-4", "4\""))):
        x = 1.6 + k * 2.1
        pipe(ax2, [(x, 9.6), (x, -0.6)], ANC, 1.8); pipe(ax2, [(x, 9.15), (x, 9.9)], VC, 1.0, ls=(0, (4, 2)))
        txt(ax2, x, 10.15, f"VTR Ø2\"", fs=5, color=VC); txt(ax2, x + 0.15, 4.5, f"{nm} Ø{d}", fs=5.5, color=ANC, rot=90, ha="left")
        for z in (2.7, 5.7): pipe(ax2, [(x - 0.9, z + 0.25), (x, z)], ANC, 1.0)
        rect(ax2, x - 0.25, -0.95, x + 0.25, -0.45, fc="white", ec=ANC, lw=1.0, z=5)
    pipe(ax2, [(1.6, -0.7), (9.0, -0.9)], ANC, 1.6); txt(ax2, 5.0, -1.4, "colector Ø 4\" de poniente a oriente (≥ 1.5 %) → CR-F → acometida Ø 6\" ANDA", fs=5.5, color=ANC)
    pipe(ax2, [(8.8, -0.15), (7.9, -0.45)], ANC, 1.0); txt(ax2, 9.0, 0.35, "apto. C\n(PB)", fs=5, color=ANC)
    txt(ax2, 5.0, 10.2 + 0.0, "", fs=5)
    txt(ax2, 5.0, -3.0, "DIAGRAMA VERTICAL DE AGUAS NEGRAS (esquemático)", fs=7.5, bold=True)
    save(pdf, fig)

def H08(pdf):
    fig, fr = page("H-08", "Detalles hidrosanitarios", "1:20 / 1:50")
    # caja de registro 1:20 (planta y sección)
    ax = sax(fig, 0.8, 6.0, (-0.6, 0.6), (-0.6, 0.6), 20)
    rect(ax, -0.45, -0.45, 0.45, 0.45, fc="#e9e9e9", ec="k", lw=0.6, z=3, hatch="////"); rect(ax, -0.30, -0.30, 0.30, 0.30, fc="white", ec="k", lw=0.6, z=4)
    line(ax, [(-0.6, 0.0), (-0.30, 0.0)], lw=3, c=ANC, z=5); line(ax, [(0.30, 0.0), (0.6, 0.0)], lw=3, c=ANC, z=5); line(ax, [(-0.3, 0.0), (0.3, 0.0)], lw=1.0, c=ANC, ls=(0, (3, 2)), z=5)
    dim(ax, (-0.30, -0.30), (0.30, -0.30), -0.22, "0.60", fs=5)
    dtitle(fr, 0.7, 5.75, 1, "CAJA DE REGISTRO — PLANTA", "1:20")
    ax = sax(fig, 3.4, 5.6, (-0.6, 0.6), (-1.15, 0.25), 20)
    rect(ax, -0.6, -1.15, 0.6, 0.0, fc="none", ec="none", hatch="////", z=0); line(ax, [(-0.6, 0.0), (0.6, 0.0)], lw=0.9, z=6)
    crect(ax, -0.45, -1.00, 0.45, -0.90); crect(ax, -0.45, -0.90, -0.30, 0.0, "b"); crect(ax, 0.30, -0.90, 0.45, 0.0, "b")
    rect(ax, -0.32, -0.08, 0.32, 0.0, fc="#999", ec="k", lw=0.5, z=6)
    ax.add_patch(Arc((0, -0.90), 0.22, 0.22, theta1=180, theta2=360, lw=1.0, color=ANC, zorder=6))
    line(ax, [(-0.6, -0.80), (-0.30, -0.80)], lw=3, c=ANC, z=5); line(ax, [(0.30, -0.85), (0.6, -0.85)], lw=3, c=ANC, z=5)
    for z, t, dz in ((-0.04, "tapadera de concreto con marco metálico hermético", 0.12), (-0.5, "ladrillo de barro repellado y pulido", 0.12), (-0.88, "fondo con media caña", 0.22), (-0.97, "losa de fondo e = 0.10", -0.08)):
        leader(ax, (0.0 if z > -0.9 else -0.2, z), (0.15, z + dz), t, fs=4.4)
    dtitle(fr, 3.3, 5.35, 2, "CAJA DE REGISTRO — SECCIÓN", "1:20", "profundidad variable")
    # tragante 1:20
    ax = sax(fig, 7.4, 6.0, (-0.45, 0.45), (-0.75, 0.2), 20)
    rect(ax, -0.45, -0.75, 0.45, 0.0, fc="none", ec="none", hatch="////", z=0)
    crect(ax, -0.30, -0.65, 0.30, -0.55); crect(ax, -0.30, -0.55, -0.20, 0.0, "b"); crect(ax, 0.20, -0.55, 0.30, 0.0, "b")
    for k in range(7): line(ax, [(-0.2 + k * 0.066, -0.03), (-0.2 + k * 0.066, 0.0)], lw=1.2, c="#333", z=7)
    line(ax, [(0.30, -0.40), (0.45, -0.40)], lw=3, c=ALC, z=5)
    leader(ax, (0.0, -0.01), (0.05, 0.15), "rejilla de hierro fundido 0.40 × 0.40", fs=4.4)
    dtitle(fr, 7.3, 5.75, 3, "TRAGANTE DE PATIO", "1:20")
    # cisterna — accesorios (esquema)
    ax = sax(fig, 10.4, 5.4, (18.7, 21.6), (-3.3, 0.6), 50)
    rect(ax, 18.85, -3.10, 20.90, 0.0, fc="#e8f1fa", ec="k", lw=0.6, z=2)
    pipe(ax, [(18.7, 0.30), (19.2, 0.30), (19.2, -0.30)], AFC, 1.2); ax.add_patch(Circle((19.2, -0.45), 0.12, fc="white", ec=AFC, lw=0.8, zorder=5))
    pipe(ax, [(20.4, -2.85), (20.4, 0.40), (21.5, 0.40)], AFC, 1.2); rect(ax, 20.32, -2.95, 20.48, -2.82, fc=AFC, ec="k", lw=0.3, z=5)
    pipe(ax, [(20.7, -0.40), (21.5, -0.40)], ALC, 1.0)
    rect(ax, 19.55, -0.15, 20.05, 0.0, fc="white", ec="k", lw=0.6, z=5)
    for (x, z, t) in ((19.2, -0.45, "válvula de flotador"), (20.4, -2.9, "pichancha + válvula de pie"), (21.0, -0.40, "rebalse Ø 2\""), (19.8, -0.07, "tapadera hermética"), (20.0, -1.6, "electronivel (protección bomba)")):
        leader(ax, (x, z), (x + 0.15, z + 0.35), t, fs=4.4)
    dtitle(fr, 10.3, 5.15, 4, "CISTERNA — ACCESORIOS", "1:50", "esquema")
    notes(fr, 0.75, 4.6, [
        "NOTAS DE DETALLES",
        "1. Coladeras de piso en duchas con trampa y rejilla de acero inoxidable; ducha con mezcladora y sifón accesible.",
        "2. Registro de limpieza (cleanout) en la base de cada bajante y en cada cambio de dirección del colector.",
        "3. Distancias a la cisterna: caja de aguas negras más cercana {:.1f} m; tubería AN más cercana {:.1f} m (colector de BAN-2, bajo el estacionamiento): por estar a menos de 3.0 m, ese tramo va encamisado en tubo PVC Ø 6\" con juntas cementadas y prueba de estanqueidad; confirmar criterio con ANDA. Tapadera de cisterna hermética, con brocal de 0.10 m sobre la grama.".format(*_cist_dist()),
        "4. Calentadores instantáneos sin tanque: llave de paso y unión universal a la entrada y salida para mantenimiento; no requieren válvula T&P ni vaso de expansión (según fabricante).",
        "5. Pasos de tubería a través de vigas solo con camisa prevista y aprobada por el ingeniero estructural.",
    ], fs=5.5, width=150)
    save(pdf, fig)

def _cist_dist():
    from shapely.geometry import Point
    cb = box(*next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern"))          # Rev. L: cisterna bajo el jardín poniente
    dcr = min(cb.distance(Point(p)) for p in mep.CR.values())
    dp = min(cb.distance(LineString(p)) for p in mep.AN_PB)
    return dcr, dp

def H07(pdf):
    fig, fr = page("H-07", "Aguas lluvias: cubierta y planta baja", "1:150")
    ax = sax(fig, 0.6, 6.25, (-1.6, 29.0), (-1.2, 14.0), 150)
    roof_plan(ax, fade=False)
    for (x, y) in mep.BALL: ax.add_patch(Circle((x, 1.30), 0.14, fc=ALC, ec="k", lw=0.4, zorder=12))
    dtitle(fr, 0.55, 6.05, 1, "CUBIERTA — DRENAJE PLUVIAL", "1:150")
    ax2 = sax(fig, 0.6, 1.75, (-1.6, 29.0), (-1.2, 14.0), 150)
    plans.plan(ax2, "PB", "base")
    for (x, y) in mep.BALL:
        ax2.add_patch(Circle((x, y), 0.12, fc=ALC, ec="k", lw=0.4, zorder=12)); pipe(ax2, [(x, y), (x, -0.30)], ALC, 1.2)
    for (x, y) in mep.TRAG: rect(ax2, x - 0.2, y - 0.2, x + 0.2, y + 0.2, fc="white", ec=ALC, lw=0.8, z=12)
    for k_, pth in enumerate(mep.ALL_PATIO): pipe(ax2, pth, ALC, 1.2 if k_ == len(mep.ALL_PATIO) - 1 else 1.0)
    for (x0, x1) in ((0.98, 3.65), (4.25, 7.65), (8.25, 11.25)):          # Rev. K: canaletas con rejilla en accesos bajo la acera
        rect(ax2, x0, 0.72, x1, 0.92, fc="white", ec=ALC, lw=0.8, z=12, hatch="||||")
        pipe(ax2, [((x0 + x1) / 2, 0.72), ((x0 + x1) / 2 - 0.4, -0.30)], ALC, 1.0)
    txt(ax2, 6.1, 1.25, "canaletas c/rejilla", fs=3.8, color=ALC)
    dtitle(fr, 0.55, 1.55, 2, "PLANTA BAJA — DRENAJE PLUVIAL", "1:150")
    notes(fr, 9.6, 10.45, H_NOTES["H-07"] + ["6. Caudal de diseño y diámetros en H-01."], fs=5.6, width=100)
    save(pdf, fig)

def H02(pdf): H_plan(pdf, "H-02", "Agua potable planta baja", "PB", "AP")
def H03(pdf): H_plan(pdf, "H-03", "Agua potable planta típica (N1 y N2)", "N1", "AP")
def H05(pdf): H_plan(pdf, "H-05", "Aguas negras planta baja", "PB", "AN")
def H06(pdf): H_plan(pdf, "H-06", "Aguas negras planta típica (N1 y N2)", "N1", "AN")
