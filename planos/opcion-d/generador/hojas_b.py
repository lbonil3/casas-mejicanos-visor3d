# -*- coding: utf-8 -*-
"""Opción D — hojas de detalle: apartamentos, local, estacionamiento, baños y cocinas."""
import math
import dr, dd, md
from dd import page, plan, chain, Yn, YT, fz
from dr import txt, line, rect, shp, dim, table, notes, dtitle, sax

VENT = {"calle": "ventana a calle", "patio": "ventana al patio", "galería": "ventana alta a galería"}
def _vent(r, lv):
    hs = sorted({w["host"] for w in md.WINDOWS if w["lv"] == lv and w["sub"].distance(r["g"]) < 0.26})
    if hs: return " + ".join(VENT.get(h, h) for h in hs)
    return {"wet": "ducto y extractor", "circ": "por ambiente contiguo", "liv": "—"}.get(r["cls"], "—")

def amb_table(fr, x, y, lv, codes, fs=5.2, w=(0.42, 1.5, 0.62, 1.9)):
    rows = [["Cód.", "Ambiente", "Área (m²)", "Luz y ventilación"]]; tot = 0.0
    for c in codes:
        r = md.room(lv, c); tot += r["g"].area
        rows.append([c, r["name"], f"{r['g'].area:.2f}", _vent(r, lv)])
    rows.append(["", "Área útil", f"{tot:.2f}", ""])
    return table(fr, x, y, list(w), rows, fs=fs, rh=0.165, align=["c", "l", "r", "l"], bold_rows=(len(rows) - 1,))

def _view(fig, lv, scale, x0, y0, xlim, ylim, **kw):
    ax = sax(fig, x0, y0, xlim, ylim, scale)
    plan(ax, lv, names=False, **kw); dd.clip_view(ax)
    return ax

def _apto(pdf, code, title, unit, s1, lim, v2, tab_xy, H, V, notas, nota_xy):
    fig, fr = page(code, title, f"1:{s1} y 1:75")
    xlim, ylim = lim
    ax = _view(fig, "T", s1, 0.75, 1.45, xlim, ylim, npt=False, fs=5.6)
    w1, h1 = dr.size_in(xlim, ylim, s1)
    dtitle(fr, 0.8, 1.45 + h1 + 0.24, 1, f"APARTAMENTO {unit} · PLANTA AMUEBLADA", f"1:{s1}", "igual en niveles 2 y 3 · NPT +3.40 y +6.46")
    ax2 = _view(fig, "T", 75, v2[0], v2[1], xlim, ylim, furn=False, only_fixed=True, labels="code", tags=False, npt=False)
    for (ys, lo, hi) in H: chain(ax2, "T", "h", ys, lo, hi, fs=4.1, walls=True)
    for (x, lo, hi) in V: chain(ax2, "T", "v", x, lo, hi, fs=4.1, walls=True)
    w2, h2 = dr.size_in(xlim, ylim, 75)
    dtitle(fr, v2[0] + 0.05, v2[1] + h2 + 0.3, 2, f"APARTAMENTO {unit} · PLANTA ACOTADA", "1:75", "cotas libres entre caras de muro; espesores de muro en gris")
    codes = [r["code"] for r in md.rooms["T"] if r["unit"] == unit]
    dr.heading(fr, tab_xy[0], tab_xy[1] + 0.22, "CUADRO DE AMBIENTES")
    yb = amb_table(fr, tab_xy[0], tab_xy[1], "T", codes)
    dr.heading(fr, nota_xy[0], nota_xy[1], "NOTAS")
    notes(fr, nota_xy[0], nota_xy[1] - 0.22, notas, fs=5.4, width=nota_xy[2])
    dr.save(pdf, fig)

def A07(pdf):
    _apto(pdf, "A-07", "Apartamento A: plantas amueblada y acotada", "A", 60, ((-0.75, 8.35), (-0.45, 12.95)), (7.15, 2.6), (12.2, 9.75),
          [(1.25, 0, 5.0), (3.2, 0, 5.0), (4.9, 0, 7.8), (6.9, 0, 7.8), (10.3, 0, 7.8)], [(1.0, 0, 12.3), (3.05, 0, 12.3), (5.9, 3.9, 12.3)],
          ["1. Sala, comedor y cocina en un solo ambiente, con ventanal a la calle y ventana de cocina al patio: ventilación cruzada.",
           "2. Dormitorio 1 al patio, con baño propio y clóset vestidor. Dormitorio 2 a la calle, con clóset de 1.90 m.",
           "3. Baños sin ventana: extracción mecánica a ducto de 0.30 × 0.30 que sube hasta la azotea.",
           "4. Lavado con torre de lavadora y secadora, pila y calentador eléctrico de paso.",
           "5. Las columnas (0.40 × 0.55) quedan en las uniones de muros; la mesa de cocina las rodea.",
           "6. Puertas y ventanas: ver cuadro en A-19. Acabados: ver A-20."], (12.2, 6.2, 62))

def A08(pdf):
    _apto(pdf, "A-08", "Apartamento B: plantas amueblada y acotada", "B", 50, ((7.25, 17.8), (-0.1, 10.2)), (9.75, 4.55), (9.8, 3.95),
          [(4.9, 7.5, 17.6), (7.05, 7.5, 17.6), (9.1, 7.5, 17.6)], [(8.45, 3.9, 12.3), (12.45, 3.9, 12.3), (14.62, 3.9, 12.3), (16.5, 3.9, 12.3)],
          ["1. Los dos dormitorios y la sala dan a la calle; cocina, lavado y baño 1 ventilan a la galería con ventana alta (antepecho 1.75 m).",
           "2. Dormitorio 1 con baño propio y clóset vestidor. Baño 2 sin ventana, con extracción a ducto.",
           "3. Acceso desde la galería común de 1.20 m. Puertas y ventanas en A-19; acabados en A-20."], (14.4, 3.9, 36))

def A09(pdf):
    _apto(pdf, "A-09", "Apartamento C: plantas amueblada y acotada", "C", 50, ((17.05, 26.75), (2.3, 12.9)), (9.05, 4.45), (9.1, 3.9),
          [(1.3, 17.2, 26.2), (4.4, 17.2, 26.2), (7.0, 17.2, 26.2)], [(18.8, 0, 10.0), (21.2, 0, 10.0), (23.9, 0, 10.0)],
          ["1. Apartamento de esquina: la sala ocupa el ochave con un ventanal continuo de 5.25 m entre columnas.",
           "2. Dormitorio 1 a la Av. Santiago y dormitorio 2 al pasaje. Cocina abierta al comedor, con campana a ducto.",
           "3. Torre de lavadora y secadora en la cocina. Baño sin ventana, con extracción a ducto.",
           "4. Puertas y ventanas en A-19; acabados en A-20."], (13.7, 3.85, 44))

def A10(pdf):
    fig, fr = page("A-10", "Local comercial y terraza cubierta", "1:50")
    xlim, ylim = (13.7, 26.75), (1.9, 12.9)
    ax = _view(fig, "PB", 50, 0.75, 1.5, xlim, ylim, npt=True, fs=5.8)
    for (ys, lo, hi) in [(3.1, 15.9, 26.2), (6.0, 15.9, 22.0)]: chain(ax, "PB", "h", ys, lo, hi, fs=4.4)
    for (x, lo, hi) in [(17.0, 3.9, 10.5), (19.6, 0, 9.5), (23.6, 0, 4.7)]: chain(ax, "PB", "v", x, lo, hi, fs=4.4)
    dim(ax, (md.X_LOB[0], Yn(8.2)), (md.X_LOB[1], Yn(8.2)), 0, fs=4.4, ext=False, col=dr.ACCENT)
    I = md.info()
    dtitle(fr, 11.45, 10.3, 1, "LOCAL DE ESQUINA", "1:50", f"NPT {fz(md.NPT_LOCAL)} · altura libre 3.50 m bajo losa")
    dr.heading(fr, 11.45, 9.7, "CUADRO DE AMBIENTES")
    yb = amb_table(fr, 11.45, 9.5, "PB", ["L1", "L2", "L3"], w=(0.42, 1.5, 0.62, 2.3))
    dr.heading(fr, 11.45, yb - 0.3, "NOTAS")
    notes(fr, 11.45, yb - 0.52, [
        f"1. Local de {I['local']:.1f} m² con baño, más terraza cubierta de {I['terr']:.1f} m² bajo la sala del apartamento C. La terraza abre el ochave y deja visibilidad en la esquina.",
        "2. Acceso por la terraza con puerta doble de vidrio. Vitrinas fijas hacia el pasaje, la terraza y la Av. Santiago.",
        "3. Piso a −0.35, al nivel de la acera en la esquina: acceso sin gradas desde el ochave. La acera del pasaje queda 0.10 a 0.25 m más alta frente a las vitrinas.",
        "4. Zona de cocina contra la colindancia norte, con mesa de 5.05 m, pila, dos planchas o cocinas y refrigerador. Extracción por ducto hasta la azotea y trampa de grasa en el desagüe: apto para cafetería o pupusería.",
        "5. Dos columnas exentas dentro del local (ejes C-8 y C-9) y dos en la terraza (D-9 y C-10).",
        "6. El acceso de los apartamentos (1.50 m libres, con portón, buzones y medidores) es independiente del local.",
        "7. El mobiliario es indicativo: 5 mesas adentro y 2 en la terraza, 26 asientos."], fs=5.4, width=74)
    dr.save(pdf, fig)

def A11(pdf):
    fig, fr = page("A-11", "Estacionamiento, rampas de acera y niveles de planta baja", "1:50")
    xlim, ylim = (-0.9, 16.5), (-2.3, 7.45)
    ax = _view(fig, "PB", 50, 0.75, 1.5, xlim, ylim, npt=False, cars=True, labels=None, tags=False)
    for (nm, g, acc) in md.STALLS:
        x0, y0, x1, y1 = g.bounds
        txt(ax, x0 + 0.3, y1 - 0.25, nm, fs=6.5, bold=True, bg="white")
        dim(ax, (x0, y1 + 0.0), (x1, y1 + 0.0), 0.22, fs=4.6, col=dr.ACCENT); dim(ax, (x0, y0), (x0, y1), -0.0 if nm != "E1" else 0.0, fs=4.6, ext=False, col=dr.ACCENT)
        xm = (x0 + x1) / 2
        for ys, dy in ((Yn(y1) + 0.35, 0), (Yn(y0) - 0.35, 0)):
            z = md.z_parq(xm, ys); ax.add_patch(dr.Rectangle((xm + 0.55 - 0.36, Yn(ys) - 0.12), 0.72, 0.24, fc="white", ec="k", lw=0.35, zorder=9)); ax.text(xm + 0.55, Yn(ys), fz(round(z, 2)), fontsize=4.4, ha="center", va="center", zorder=10)
        dr.arrow(ax, (x0 + 0.25, Yn(8.2)), (x0 + 0.25, Yn(10.4)), lw=0.5, c="#444", hw=0.10); txt(ax, x0 + 0.42, Yn(9.3), "1 %", fs=4.2, rot=90, color="#444")
    txt(ax, (md.AISLE.bounds[0] + md.AISLE.bounds[2]) / 2, Yn(7.0), "franja de\ntransferencia", fs=4.0, color="#333", bg="white")
    txt(ax, 6.93, Yn(6.35), "MOTOS Y BICICLETAS", fs=4.2, bold=True, bg="white")
    for (xa, xb, lab) in md.RAMPAS:
        g = dd.ramp_line(xa, xb, off=0.14); c = list(g.coords)
        pm = md.pt_at_x((xa + xb) / 2 - (1.3 if xb > 11 else 0)); txt(ax, pm[0], pm[1] - 0.45, lab.upper(), fs=4.6, color=dr.ACCENT, bold=True, bg="#e9e9e6")
    pa, pb = md.pt_at_x(6.45), md.pt_at_x(7.88); dim(ax, pb, pa, 0.5, "arriate 1.43", fs=4.4)
    for x in (0.9, 3.4, 6.45, 7.88, 10.38, 13.88, 15.15):
        p = md.pt_at_x(x); txt(ax, p[0], p[1] - 1.05, "acera " + fz(round(md.z_acera_x(x), 2)), fs=4.2, color="#555", style="italic", rot=0)
    dr.arrow(ax, (12.5, -1.75), (2.0, -1.75), lw=0.7, c="#444", hw=0.14); txt(ax, 7.2, -1.55, "EL PASAJE SUBE 5 % HACIA EL PONIENTE", fs=4.6, color="#444", bold=True)
    txt(ax, 15.15, Yn(9.6), "ACCESO\nNPT ±0.00", fs=5.0, bold=True, bg="white")
    txt(ax, 12.2, Yn(4.9), "BASURA", fs=4.6, bold=True, bg="white")
    for i, x0 in enumerate(md.BOD_X): txt(ax, x0 + md._BW / 2, Yn(5.0), f"B{i+1}\n{fz(round(md.z_parq(x0 + md._BW / 2, 6.2), 2))}", fs=4.4, bg="white")
    dd.north_rot(ax, 15.6, -1.4, r=0.42); dr.scalebar(ax, 8.6, -2.15, L=5.0)
    dtitle(fr, 0.8, 10.38, 1, "ESTACIONAMIENTO Y ACCESOS", "1:50", "plazas, rampas de acera, pendientes y niveles de piso terminado")
    rows = [["Plaza", "Medida (m)", "Acera", "Piso al frente", "Piso al fondo", "Libre bajo viga de fachada", "Libre bajo losa"]]
    for (nm, g, acc) in md.STALLS:
        x0, y0, x1, y1 = g.bounds; xm = (x0 + x1) / 2; zf, zb = md.z_parq(xm, Yn(y0)), md.z_parq(xm, Yn(y1))
        rows.append([nm + (" accesible" if acc else ""), f"{x1 - x0:.2f} × {y1 - y0:.2f}", fz(round(md.z_acera_x(xm), 2)), fz(round(zf, 2)), fz(round(zb, 2)),
                     f"{md.NPT['N2'] - md.VIGA - md.z_parq(x0, Yn(y0)):.2f} m", f"{md.NPT['N2'] - md.LOSA - zb:.2f} m"])
    table(fr, 6.6, 10.55, [1.05, 0.95, 0.6, 0.9, 0.9, 1.6, 1.05], rows, fs=5.3, rh=0.165, align=["l", "c", "c", "c", "c", "c", "c"])
    notes(fr, 13.75, 10.52, ["Plazas de 2.50 × 5.00 m y una accesible de 3.50 × 5.00 m (Art. V.46 y VI.34). Rampas de acera de 6.00 m como máximo, con arriate de 1.20 m o más entre ellas y a más de 4.00 m de la curva de la esquina (Art. VI.8).",
                             "El piso sigue la acera en el acceso y sube 1 % hacia el fondo para drenar a la calle. Altura libre mínima 2.10 m."], fs=5.0, width=50)
    dr.save(pdf, fig)

def _det(fig, fr, n, t, box_, x0, y0, H, V, fs=5.0):
    """Detalle 1:25 de un recorte de la planta tipo. box_ = (x0, ys0, x1, ys1)."""
    xa, ya, xb, yb = box_; xlim, ylim = (xa, xb), (YT - yb, YT - ya)
    ax = _view(fig, "T", 25, x0, y0, xlim, ylim, npt=False, labels=None, tags=True, ctx=False)
    for (ys, lo, hi) in H: chain(ax, "T", "h", ys, lo, hi, fs=fs, walls=True)
    for (x, lo, hi) in V: chain(ax, "T", "v", x, lo, hi, fs=fs, walls=True)
    dtitle(fr, x0 + 0.02, y0 - 0.27, n, t, "1:25", fs=6.8)
    return ax

def A17(pdf):
    fig, fr = page("A-17", "Baños tipo", "1:25")
    a1 = _det(fig, fr, 1, "APTO. A · BAÑO 1", (0.0, 0.0, 2.05, 2.65), 0.85, 6.2, [(1.75, 0, 2.0)], [(1.25, 0, 2.6)])
    a2 = _det(fig, fr, 2, "APTO. A · BAÑO 2", (0.15, 5.5, 2.75, 8.05), 4.6, 6.2, [(7.25, 0, 2.7)], [(1.95, 5.5, 8.0)])
    a5 = _det(fig, fr, 3, "APTO. C · BAÑO", (20.15, 0.0, 22.35, 2.45), 9.2, 6.2, [(1.25, 20.2, 22.3)], [(21.3, 0, 2.4)])
    a4 = _det(fig, fr, 4, "APTO. B · BAÑO 2", (7.55, 5.85, 10.8, 7.95), 0.85, 2.0, [(7.5, 7.6, 10.8)], [(9.4, 5.9, 7.9)])
    a3 = _det(fig, fr, 5, "APTO. B · BAÑO 1", (15.45, 3.85, 17.55, 6.7), 13.0, 2.0, [(5.62, 15.5, 17.5)], [(16.75, 3.9, 6.6)])
    for ax, items in ((a1, [(0.75, 0.3, "ducha 0.88"), (1.55, 1.5, "inodoro"), (1.45, 2.3, "lavamanos")]), (a2, [(1.0, 5.75, "ducha 0.85"), (1.6, 6.75, "inodoro"), (1.5, 7.75, "lavamanos")]),
                      (a3, [(16.3, 4.15, "ducha 0.90"), (16.55, 5.05, "lavamanos"), (16.4, 6.42, "inodoro")]), (a4, [(8.15, 6.2, "ducha 0.90"), (9.02, 7.6, "inodoro"), (9.9, 7.0, "lavamanos")]),
                      (a5, [(21.25, 0.35, "ducha 0.90"), (21.0, 1.75, "inodoro"), (21.3, 2.12, "lavamanos")])):
        for (x, ys, t) in items: txt(ax, x, Yn(ys), t, fs=4.6, color="#333", bg="white", style="italic")
    dr.heading(fr, 13.0, 10.3, "NOTAS")
    notes(fr, 13.0, 10.08, [
        "1. Duchas de 0.85 a 0.90 m de fondo, a nivel de piso, con mampara de vidrio templado y pendiente de 2 % a la coladera.",
        "2. Inodoro de tanque bajo: eje a 0.40 m o más de cualquier muro o mueble y 0.60 m libres al frente.",
        "3. Lavamanos sobre mueble de 0.55 × 0.45 m (0.50 de ancho en el baño del apartamento C).",
        "4. Baños sin ventana: extractor de 100 mm conectado al ducto de 0.30 × 0.30 m, que sube hasta la azotea con sombrero. El baño 1 del apartamento B, además, tiene ventana alta a la galería.",
        "5. Enchape cerámico a 2.10 m en todo el baño; piso cerámico antideslizante.",
        "6. Puertas de baño de 0.80 m (P-3) y de 0.70 m en el baño 1 del apartamento A (P-4), que abre hacia el dormitorio.",
        "7. Las columnas que quedan dentro de una ducha se enchapan con el resto del baño.",
        "8. Cotas libres entre caras de muro terminado; espesores de muro en gris. Verificar con los artefactos que se compren."], fs=5.3, width=66)
    rows = [["Artefacto", "Apto. A", "Apto. B", "Apto. C", "Edificio (6 aptos.)"], ["Inodoros", "2", "2", "1", "10"], ["Lavamanos", "2", "2", "1", "10"], ["Duchas", "2", "2", "1", "10"],
            ["Extractores a ducto", "2", "2", "1", "10"], ["Calentadores de paso", "1", "1", "1", "6"], ["Torres de lavadora y secadora", "1", "1", "1", "6"]]
    dr.heading(fr, 6.9, 5.0, "ARTEFACTOS POR APARTAMENTO")
    table(fr, 6.9, 4.78, [2.1, 0.7, 0.7, 0.7, 1.3], rows, fs=5.4, rh=0.17, align=["l", "c", "c", "c", "c"])
    fr.text(6.9, 3.38, "El local de planta baja suma un inodoro y un lavamanos (ver A-10).", fontsize=5.4, va="center", color="#444")
    dr.save(pdf, fig)

def A18(pdf):
    fig, fr = page("A-18", "Cocinas y lavado tipo", "1:25")
    k1 = _det(fig, fr, 1, "APTO. A · COCINA", (3.45, 3.85, 7.75, 6.0), 0.85, 7.0, [(5.2, 3.5, 7.7)], [(5.9, 3.9, 6.0)])
    k2 = _det(fig, fr, 2, "APTO. A · LAVADO", (0.15, 3.9, 2.75, 5.75), 8.3, 7.0, [(5.0, 0, 2.7)], [(1.95, 3.9, 5.7)])
    k3 = _det(fig, fr, 3, "APTO. B · COCINA", (10.6, 3.85, 14.45, 6.6), 0.85, 2.0, [(5.3, 10.6, 14.4)], [(12.0, 3.9, 6.6)])
    k4 = _det(fig, fr, 4, "APTO. C · COCINA", (17.3, 0.0, 20.45, 2.75), 7.6, 2.0, [(1.6, 17.4, 20.4)], [(19.3, 0, 2.7)])
    for ax, items in ((k1, [(5.7, 4.83, "pila doble bajo la ventana"), (4.75, 5.1, "cocina de 4 quemadores"), (7.2, 5.82, "refrigerador")]),
                      (k2, [(1.07, 4.9, "lavadora y secadora"), (1.68, 4.72, "pila"), (2.22, 4.45, "calentador")]),
                      (k3, [(12.85, 4.83, "pila doble"), (13.1, 5.1, "cocina"), (13.72, 6.5, "refrigerador")]),
                      (k4, [(18.85, 0.98, "pila doble"), (19.7, 0.95, "cocina"), (18.75, 1.2, "lavadora y secadora"), (18.6, 2.07, "refrigerador")])):
        for (x, ys, t) in items: txt(ax, x, Yn(ys), t, fs=4.6, color="#333", bg="white", style="italic")
    dr.heading(fr, 13.0, 10.3, "NOTAS")
    notes(fr, 13.0, 10.08, [
        "1. Mesa de cocina de 0.60 m de fondo y 0.90 m de alto, con cubierta de granito o cuarzo y mueble bajo de melamina; gabinetes altos de 0.35 m de fondo.",
        "2. Pila doble de acero inoxidable. En los apartamentos A y B queda bajo la ventana (al patio en A, alta a la galería en B).",
        "3. Cocina de 4 quemadores, eléctrica o de gas, con campana conectada a ducto hasta la azotea.",
        "4. Espacio para refrigerador de 0.70 × 0.70 m con toma dedicada.",
        "5. Donde una columna cae en la línea de la mesa, la mesa la rodea y conserva al menos 0.45 m de fondo útil.",
        "6. Lavado de los apartamentos A y B: torre de lavadora y secadora de 0.65 × 0.65 m, pila de 0.50 × 0.45 m y calentador eléctrico de paso. En el apartamento C la torre va en la cocina.",
        "7. Enchape cerámico de 0.60 m sobre la mesa; el resto de la pared, pintura lavable."], fs=5.3, width=66)
    rows = [["Apto.", "Mesa (m)", "Forma", "Ventilación"], ["A", "2.70 + 0.90", "en L", "ventana al patio (V-8) y campana"], ["B", "2.12 + 0.95", "en L", "ventana alta a galería y campana"], ["C", "2.68", "lineal, abierta al comedor", "campana a ducto"]]
    dr.heading(fr, 13.0, 5.6, "COCINAS")
    table(fr, 13.0, 5.38, [0.45, 0.85, 1.25, 1.0], rows, fs=5.2, rh=0.17, align=["c", "c", "l", "l"], wrap=[None, None, 18, 16])
    dr.save(pdf, fig)
