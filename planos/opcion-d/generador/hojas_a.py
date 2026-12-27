# -*- coding: utf-8 -*-
"""Opción D — hojas de arquitectura: plantas generales, acotadas y de detalle."""
import math
import dr, dd, md
from dd import page, plan, plan_axes, finish, chain, lot_dims, ejes, Yn, YT
from dr import txt, line, rect, shp, dim, table, notes, dtitle

def _tags_top(ax, items, y=YT + 0.95, fs=5.6):
    for (x0, x1, t, s) in items:
        ax.plot([x0, x0, x1, x1], [y - 0.22, y, y, y - 0.22], color="k", lw=0.5, zorder=9)
        txt(ax, (x0 + x1) / 2, y + (0.42 if s else 0.2), t, fs=fs, bold=True)
        if s: txt(ax, (x0 + x1) / 2, y + 0.17, s, fs=fs - 1.6, color="#444")

def _legend(fr, x, y, items, fs=5.2):
    for k, (sym, t) in enumerate(items):
        yy = y - k * 0.165
        if sym == "lot": fr.plot([x, x + 0.34], [yy, yy], color=dr.ACCENT, lw=0.8, ls=(0, (9, 2.5, 1.5, 2.5)))
        elif sym == "col": fr.add_patch(dr.Rectangle((x + 0.11, yy - 0.05), 0.08, 0.10, fc="#111", ec="none"))
        elif sym == "win": fr.plot([x, x + 0.34], [yy, yy], color="#3f7fb0", lw=1.0)
        elif sym == "hi": fr.plot([x, x + 0.34], [yy, yy], color="#3f7fb0", lw=0.7, ls=(0, (3, 1.2)))
        elif sym == "ramp": fr.plot([x, x + 0.34], [yy, yy], color=dr.ACCENT, lw=1.8)
        elif sym == "stall": fr.plot([x, x + 0.34], [yy, yy], color="#666", lw=0.6, ls=(0, (5, 2.5)))
        elif sym == "duct":
            fr.add_patch(dr.Rectangle((x + 0.11, yy - 0.05), 0.10, 0.10, fc="white", ec="k", lw=0.4)); fr.plot([x + 0.11, x + 0.21], [yy - 0.05, yy + 0.05], color="k", lw=0.25)
        fr.text(x + 0.44, yy, t, fontsize=fs, va="center")

# ------------------------------------------------------------------ plantas arquitectónicas (amuebladas)
def A02(pdf):
    fig, fr = page("A-02", "Planta arquitectónica de planta baja", "1:75")
    ax = plan_axes(fig); plan(ax, "PB", cars=True)
    I = md.info()
    _tags_top(ax, [(0.2, 14.25, "ESTACIONAMIENTO Y SERVICIOS", "4 plazas (1 accesible) · motos y bicicletas · 5 bodegas · cisterna"),
                   (14.40, 15.90, "ACCESO", None), (16.10, 26.05, "LOCAL DE ESQUINA", f"{I['local']:.1f} m² con baño · terraza cubierta {I['terr']:.1f} m²")])
    for (nm, g, acc) in md.STALLS:
        x0, y0, x1, y1 = g.bounds
        txt(ax, x0 + 0.33, y0 + 0.2, nm, fs=5.0, bold=True, bg="white")
        if acc: txt(ax, (md.AISLE.bounds[0] + md.AISLE.bounds[2]) / 2, (y0 + y1) / 2 + 1.2, "franja de transferencia 1.00", fs=3.6, rot=90, color="#444", bg="white")
    txt(ax, 6.93, Yn(6.95), "motos y\nbicicletas", fs=3.6, color="#444", bg="white")
    for (xa, xb, lab) in md.RAMPAS:
        pm = md.pt_at_x((xa + xb) / 2 - (1.2 if xb > 11 else 0)); txt(ax, pm[0], pm[1] - 0.42, lab, fs=3.8, color=dr.ACCENT, bg="#e9e9e6")
    txt(ax, 7.16, md.pt_at_x(7.16)[1] - 0.36, "arriate 1.43", fs=3.6, color="#444", bg="#e9e9e6")
    txt(ax, 22.0, Yn(1.6), "zona de cocina del local\nextracción a ducto hasta la azotea", fs=3.7, color="#444", style="italic")
    txt(ax, 15.15, md.pt_at_x(15.15)[1] + 0.3, "portón", fs=3.6, color="#444", bg="white")
    dd.cortes(ax); finish(ax)
    dtitle(fr, 0.78, 1.82, 1, "PLANTA BAJA", "1:75", "NPT ±0.00 en el acceso · local a −0.35 · estacionamiento sigue la acera")
    _legend(fr, 6.9, 1.98, [("lot", "Lindero catastral (referencial)"), ("col", "Columna de concreto 0.40 × 0.55"), ("stall", "Plaza de estacionamiento"), ("ramp", "Rampa de acera")])
    _legend(fr, 9.15, 1.98, [("win", "Vitrina o ventana"), ("duct", "Ducto de ventilación")])
    dr.save(pdf, fig)

def A03(pdf):
    fig, fr = page("A-03", "Planta arquitectónica tipo, niveles 2 y 3", "1:75")
    ax = plan_axes(fig); plan(ax, "T")
    U = md.info()["units"]
    _tags_top(ax, [(0.2, 7.60, "APARTAMENTO A", f"2 dormitorios · 2 baños · {U['A']:.1f} m²"), (7.70, 17.35, "APARTAMENTO B", f"2 dormitorios · 2 baños · {U['B']:.1f} m²"),
                   (17.50, 26.05, "APARTAMENTO C", f"2 dormitorios · 1 baño · {U['C']:.1f} m²")])
    dd.cortes(ax); finish(ax)
    dtitle(fr, 0.78, 1.82, 1, "PLANTA TIPO · NIVELES 2 Y 3", "1:75", "NPT +3.40 y +6.46 · áreas libres interiores, sin muros")
    _legend(fr, 6.9, 1.98, [("lot", "Lindero catastral (referencial)"), ("col", "Columna de concreto 0.40 × 0.55"), ("win", "Ventana a calle o patio"), ("hi", "Ventana alta a galería")])
    _legend(fr, 9.15, 1.98, [("duct", "Ducto de ventilación de baño")])
    dr.save(pdf, fig)

def A04(pdf):
    fig, fr = page("A-04", "Planta de azotea", "1:75")
    ax = plan_axes(fig); plan(ax, "AZ", tags=False)
    _tags_top(ax, [(0.2, 26.05, "AZOTEA COMÚN", "pretil de 1.20 m en todo el perímetro y alrededor del patio · llega la misma escalera")])
    txt(ax, 21.4, Yn(1.9), "PÉRGOLA 7.25 × 2.90\ncomedor exterior y parrilla", fs=4.0, color="#444", bg="white")
    txt(ax, 20.3, Yn(8.0), "PÉRGOLA 4.10 × 2.90 · sala exterior", fs=4.0, color="#444", bg="white")
    txt(ax, 2.9, Yn(1.85), "paneles solares 4 × (2.00 × 1.05)", fs=3.8, color="#444", bg="white")
    txt(ax, 8.15, Yn(9.6), "tendederos", fs=3.8, color="#444", bg="white")
    for (x, ys) in [(13.0, 11.0), (24.6, 4.6), (3.0, 11.3)]:
        txt(ax, x, Yn(ys), "pend. 1.5 % a tragante", fs=3.5, color="#666", style="italic")
    finish(ax)
    dtitle(fr, 0.78, 1.82, 1, "PLANTA DE AZOTEA", "1:75", "NPT +9.52 · losa impermeabilizada con piso transitable")
    dr.save(pdf, fig)

# ------------------------------------------------------------------ plantas acotadas
H_T = [(1.25, 0.0, 26.2), (4.95, 0.0, 26.2), (7.05, 0.0, 26.2), (10.6, 0.0, 14.3)]
V_T = [(1.0, 0, 12.3), (3.05, 0, 12.3), (5.6, 3.9, 12.3), (9.15, 0, 12.3), (12.45, 3.9, 12.3), (16.4, 3.9, 12.3), (18.9, 0, 12.3), (21.3, 0, 12.3), (24.3, 0, 12.3)]
H_P = [(1.55, 0.0, 26.2), (4.95, 0.0, 26.2), (8.6, 0.0, 26.2)]
V_P = [(0.95, 0, 12.3), (5.4, 0, 12.3), (9.15, 0, 12.3), (12.35, 0, 12.3), (15.15, 3.5, 12.3), (18.95, 0, 12.3), (22.9, 0, 12.3)]
def _acot(ax, lv, H, V, fs=4.0):
    for (ys, lo, hi) in H: chain(ax, lv, "h", ys, lo, hi, fs=fs)
    for (x, lo, hi) in V: chain(ax, lv, "v", x, lo, hi, fs=fs)
    lot_dims(ax)
    ejes(ax)

def A05(pdf):
    fig, fr = page("A-05", "Planta acotada de planta baja", "1:75")
    ax = plan_axes(fig); plan(ax, "PB", furn=False, labels="code", tags=False, npt=False, only_fixed=False, names=False)
    _acot(ax, "PB", H_P, V_P)
    for (nm, g, acc) in md.STALLS:
        x0, y0, x1, y1 = g.bounds; dim(ax, (x0, y0 + 0.5), (x1, y0 + 0.5), 0, fs=4.0, ext=False, col=dr.ACCENT); dim(ax, (x0 + 0.45, y0), (x0 + 0.45, y1), 0, fs=4.0, ext=False, col=dr.ACCENT)
    dim(ax, (md.X_LOB[0], Yn(9.0)), (md.X_LOB[1], Yn(9.0)), 0, fs=4.0, ext=False, col=dr.ACCENT)
    finish(ax, north=(26.9, -1.55), bar=(19.6, -2.2))
    dtitle(fr, 0.78, 1.82, 1, "PLANTA ACOTADA · PLANTA BAJA", "1:75", "cotas libres entre caras de muro terminado · ejes a centros de columna")
    fr.text(4.3, 1.8, "Muros: exteriores y de colindancia 0.20 · interiores 0.12 · hacia el patio 0.15. Plazas en rojo: 2.50 × 5.00 y 3.50 × 5.00 (accesible).\nCódigos de ambiente: ver cuadro de áreas en G-01 y planta A-02.", fontsize=5.0, va="center", linespacing=1.3)
    dr.save(pdf, fig)

def A06(pdf):
    fig, fr = page("A-06", "Planta acotada tipo, niveles 2 y 3", "1:75")
    ax = plan_axes(fig); plan(ax, "T", furn=False, labels="code", tags=False, npt=False, names=False)
    _acot(ax, "T", H_T, V_T)
    dim(ax, (md.CT[0], Yn(0.75)), (md.CT[2], Yn(0.75)), 0, fs=4.2, ext=False, col=dr.ACCENT)
    dim(ax, (11.6, Yn(md.GA[1])), (11.6, Yn(md.GA[3])), 0, fs=4.0, ext=False, col=dr.ACCENT)
    dim(ax, (7.2, Yn(md.CT[1])), (7.2, Yn(md.CT[3])), 0, fs=4.2, ext=False, col=dr.ACCENT)
    finish(ax)
    dtitle(fr, 0.78, 1.82, 1, "PLANTA ACOTADA · NIVELES 2 Y 3", "1:75", "cotas libres entre caras de muro terminado · ejes a centros de columna")
    fr.text(4.3, 1.8, "Muros: exteriores y de colindancia 0.20 · interiores 0.12 · hacia el patio 0.15. En rojo: patio 12.45 × 3.70 y galería 1.20.\nCódigos de ambiente: ver cuadro de áreas en G-01 y planta A-03.", fontsize=5.0, va="center", linespacing=1.3)
    dr.save(pdf, fig)
