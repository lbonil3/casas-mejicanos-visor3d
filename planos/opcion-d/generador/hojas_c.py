# -*- coding: utf-8 -*-
"""Opción D — fachadas, cortes y escalera."""
import math
import dr, dd, md, ds
from dd import page, plan, Yn, YT, fz
from dr import txt, line, rect, shp, dim, table, notes, dtitle, sax

ZL = (-1.15, 12.55)
def _marks(ax, x, side="R", fs=4.4):
    ds.niveles(ax, x, side=side, fs=fs, extra=[(12.02, "+12.02 · pérgola")])

def _brk(ax, x, z0=-0.6, z1=11.4):
    line(ax, [(x, z0), (x, z1)], c="#777", lw=0.35, z=12, ls=(0, (10, 2, 2, 2)))

def A12(pdf):
    fig, fr = page("A-12", "Fachada sur, sobre el Pasaje Quinta Amalia", "1:75")
    ax = sax(fig, 0.7, 2.95, (-2.35, 24.3), ZL, 75)
    ds.fachada(ax, s0=-0.75, s1=24.3, people=((3.1, 1), (15.55, 2), (18.9, 0)), fs=4.2)
    _marks(ax, -1.05, side="L")
    zc = lambda s: md.z_acera(s)
    dim(ax, (0, -0.95), (md.S_E, -0.95), 0, f"{md.SIDES['sur1']:.2f} · tramo poniente del lindero", fs=4.4, ext=False)
    dim(ax, (md.S_E, -0.95), (md.S_D, -0.95), 0, f"{md.SIDES['sur2']:.2f} · tramo oriente del lindero", fs=4.4, ext=False)
    for (xa, xb, lab) in md.RAMPAS:
        a, b = ds.s_of_x(xa), ds.s_of_x(xb)
        line(ax, [(a, zc(a) - 0.03), (b, zc(b) - 0.03)], c=dr.ACCENT, lw=1.8, z=9); txt(ax, (a + b) / 2, zc((a + b) / 2) - 0.32, lab.lower(), fs=4.0, color=dr.ACCENT, bg="white")
    for (nm, g, acc) in md.STALLS:
        x0, _, x1, _ = g.bounds; s = ds.s_of_x((x0 + x1) / 2); txt(ax, s, 2.75, nm, fs=4.6, bold=True, color="#333")
    dim(ax, (ds.s_of_x(2.0), zc(ds.s_of_x(2.0))), (ds.s_of_x(2.0), 3.40 - md.VIGA), 0, fs=4.0, ext=False)
    dim(ax, (ds.s_of_x(9.4), zc(ds.s_of_x(9.4))), (ds.s_of_x(9.4), 3.40 - md.VIGA), 0, fs=4.0, ext=False)
    dr.leader(ax, (6.3, 8.1), (7.45, 9.0), "puerta-ventana corrediza con baranda metálica", fs=4.2)
    dr.leader(ax, (1.9, 8.2), (2.6, 8.95), "ventana corrediza de aluminio y vidrio, con alero", fs=4.2)
    dr.leader(ax, (9.3, 10.1), (10.2, 10.4), "pretil de azotea 1.20 m", fs=4.2)
    _brk(ax, md.S_D + 0.9); txt(ax, md.S_D + 1.15, 11.75, "continúa\nen A-13", fs=4.0, color="#555", ha="left")
    txt(ax, md.S_D / 2, 12.2, "PASAJE QUINTA AMALIA · la acera sube 5 % hacia el poniente", fs=4.6, color="#444", bold=True)
    dtitle(fr, 0.78, 1.82, 1, "FACHADA SUR DESARROLLADA", "1:75", "frente sobre el pasaje, visto desde la calle; el quiebre del lindero se dibuja desplegado")
    notes(fr, 7.3, 2.72, ["1. Planta baja abierta al pasaje: cuatro plazas bajo los apartamentos, entre columnas de 0.40 × 0.55 m.",
                          "2. La altura libre bajo la viga de fachada crece hacia el oriente porque el pasaje baja: 2.16 m en la plaza E1 y 2.63 m en la E4 (ver A-11).",
                          "3. Niveles 2 y 3: muros de bloque repellados, afinados y pintados; ventanas de aluminio con vidrio claro."], fs=5.2, width=74)
    notes(fr, 12.1, 2.72, ["4. Las puertas-ventana llevan baranda metálica de 1.00 m por dentro del vano: no hay balcones volados sobre la línea de propiedad.",
                           "5. Colores y despiece de fachada, por definir con el arquitecto."], fs=5.2, width=66)
    dr.save(pdf, fig)

def A13(pdf):
    fig, fr = page("A-13", "Fachada de esquina y Av. Santiago · Elevación del patio", "1:75")
    ax = sax(fig, 0.7, 2.95, (2.55, 18.75), ZL, 75)
    ds.patio_sur(ax); _marks(ax, 4.45, side="L")
    txt(ax, 9.6, 0.55, "JARDÍN · suelo permeable", fs=4.4, color="#3d6b35", bold=True)
    txt(ax, 5.55, 4.12, "cocina apto. A", fs=3.6, color="#444"); txt(ax, 9.0, 4.55, "galería de acceso 1.20 m", fs=4.0, color="#444", bg="#f7f5f0")
    dr.leader(ax, (9.9, 7.35), (10.05, 9.0), "baranda metálica 1.05 m", fs=4.2)
    dr.leader(ax, (12.9, 5.4), (13.9, 5.9), "ventana alta, antepecho 1.75 m", fs=4.2)
    txt(ax, 15.0, 11.3, "La escalera abierta queda delante de este plano\n(se omite para ver la galería). Ver A-16.", fs=4.2, color="#555", style="italic")
    dim(ax, (md.CT[0], -0.85), (md.CT[2], -0.85), 0, "12.45 · largo libre del patio", fs=4.4, ext=False)
    dtitle(fr, 0.78, 1.82, 1, "ELEVACIÓN INTERIOR DEL PATIO", "1:75", "frente de la galería, visto hacia el sur")
    bx = sax(fig, 9.55, 2.95, (20.9, 33.75), ZL, 75)
    ds.fachada(bx, s0=20.9, s1=33.75, people=((24.9, 0), (29.6, 2)), cars=False, fs=4.2); _marks(bx, md.S_NE + 0.35, side="R")
    _brk(bx, md.S_D - 0.9); txt(bx, md.S_D - 1.1, 11.75, "viene\nde A-12", fs=4.0, color="#555", ha="right")
    dim(bx, (md.S_D, -0.95), (md.S_C, -0.95), 0, f"{md.SIDES['ochave']:.2f} · ochave", fs=4.4, ext=False)
    dim(bx, (md.S_C, -0.95), (md.S_NE, -0.95), 0, f"{md.SIDES['oriente']:.2f} · Av. Santiago", fs=4.4, ext=False)
    dr.leader(bx, (26.0, 7.6), (27.3, 9.05), "ventanal de la sala del apto. C", fs=4.2)
    txt(bx, 30.75, 2.25, "vitrina\ndel local", fs=3.8, color="#333")
    dtitle(fr, 9.6, 1.82, 2, "FACHADA DE ESQUINA Y AV. SANTIAGO", "1:75", "ochave y frente oriente, desplegados")
    notes(fr, 5.1, 2.72, ["1. El patio mide 12.45 × 3.70 m libres y da luz y aire a la cocina y al dormitorio 1 del apartamento A, y a las cocinas, lavado y baño del B.",
                          "2. Los muros del patio se repellan y pintan en color claro para reflejar la luz."], fs=5.2, width=60)
    notes(fr, 13.4, 2.72, ["3. La terraza cubierta del local ocupa el ochave: deja libre la visibilidad de la esquina y da sombra al acceso.",
                           "4. Sobre la terraza vuela la sala del apartamento C, apoyada en las columnas D-9 y C-10."], fs=5.2, width=54)
    dr.save(pdf, fig)

def _corte(fig, fr, n, letter, C, x0, y0, xlim, xm, people, sub, xd=None):
    ax = sax(fig, x0, y0, xlim, ZL, 75)
    ds.draw_corte(ax, C, people=people, fs=4.0); _marks(ax, xm, side="R")
    if xd is not None: ds.cotas_altura(ax, xd)
    dtitle(fr, x0 + 0.05, y0 - 0.38, n, f"CORTE {letter}–{letter}", "1:75", sub)
    return ax

def A14(pdf):
    fig, fr = page("A-14", "Cortes transversales A–A y B–B", "1:75")
    ye = md.ys_edge(5.6)
    ax = _corte(fig, fr, 1, "A", ds.Corte("x", 5.60, -1.1, ye + 1.6), 0.6, 3.2, (-1.1, 15.0), ye + 1.95, ((7.4, 0), (ye + 0.8, 1)), "por el apto. A, el jardín y la plaza E2 · vista al oriente", xd=-0.7)
    txt(ax, 2.05, 0.55, "suelo permeable", fs=3.8, color="#3d6b35")
    txt(ax, -0.5, 11.6, "colindancia\nnorte", fs=3.8, color="#555", style="italic"); txt(ax, ye + 0.85, -0.95, "acera del pasaje", fs=4.0, color="#555", style="italic")
    for z in (3.40, 6.46): txt(ax, 7.2, z + 2.62, "cielo falso a 2.50", fs=3.4, color="#666")
    dim(ax, (9.3, md.z_parq(5.6, 9.3)), (9.3, 3.40 - md.LOSA), 0, fs=4.0, ext=False)
    dim(ax, (10.6, 3.40), (10.6, 3.40 + md.CIELO), 0, fs=4.0, ext=False); dim(ax, (10.6, 6.46), (10.6, 6.46 + md.CIELO), 0, fs=4.0, ext=False)
    dim(ax, (0.2, -0.9), (3.9, -0.9), 0, "3.70 patio", fs=4.2, ext=False)
    ye2 = md.ys_edge(21.3)
    bx = _corte(fig, fr, 2, "B", ds.Corte("x", 21.30, -1.1, ye2 + 1.6), 9.25, 3.2, (-1.1, 11.95), ye2 + 1.95, ((5.3, 2),), "por el apto. C y el local · vista al oriente")
    txt(bx, -0.5, 11.6, "colindancia\nnorte", fs=3.8, color="#555", style="italic"); txt(bx, ye2 + 0.85, 0.35, "acera del\nochave", fs=3.8, color="#555", style="italic")
    dim(bx, (3.2, md.NPT_LOCAL), (3.2, 3.40 - md.LOSA), 0, fs=4.0, ext=False)
    notes(fr, 4.75, 2.72, ["1. Entrepisos de 3.06 m (niveles 2 y 3) y de 3.40 m en planta baja; losa de 0.25 m y vigas de 0.55 m de peralte total.",
                          "2. Altura libre de 2.50 m bajo cielo falso en los apartamentos; 2.81 m bajo losa."], fs=5.2, width=62)
    notes(fr, 12.6, 2.72, ["3. El local queda a −0.35, al nivel de la acera del ochave, con 3.50 m libres bajo losa.",
                            "4. Estructura y cimentación son indicativas: las define el ingeniero estructural con el estudio de suelos."], fs=5.2, width=58)
    dr.save(pdf, fig)

def A15(pdf):
    fig, fr = page("A-15", "Corte longitudinal C–C", "1:75")
    xe = md.pt_at_ys(9.0)[0]
    ax = _corte(fig, fr, 1, "C", ds.Corte("ys", 9.00, -1.1, xe + 1.7), 0.6, 3.2, (-1.1, 22.9), xe + 2.05, ((5.3, 0), (17.2, 2), (xe + 0.9, 1)), "por dormitorios y salas, el estacionamiento, el acceso y el local · vista al norte", xd=-0.75)
    txt(ax, -0.5, 11.6, "colindancia\nponiente", fs=3.8, color="#555", style="italic")
    for (nm, g, acc) in md.STALLS:
        x0, _, x1, _ = g.bounds; txt(ax, (x0 + x1) / 2, md.z_parq((x0 + x1) / 2, 9.0) + 0.55, nm, fs=4.6, bold=True, color="#333")
        dim(ax, (x1 - 0.35, md.z_parq(x1 - 0.35, 9.0)), (x1 - 0.35, 3.40 - md.LOSA), 0, fs=3.8, ext=False)
    dr.arrow(ax, (12.9, -0.72), (1.3, -0.72), lw=0.5, c="#555", hw=0.12); txt(ax, 7.1, -0.9, "el piso del estacionamiento sigue la acera: sube 5 % hacia el poniente", fs=4.0, color="#555")
    dim(ax, (17.5, md.NPT_LOCAL), (17.5, 3.40 - md.LOSA), 0, fs=4.0, ext=False)
    for z, t in ((3.40, "APTO. A"), (6.46, "APTO. A")): txt(ax, 3.9, z + 2.66, t, fs=3.6, color="#666")
    for z in (3.40, 6.46): txt(ax, 12.2, z + 2.66, "APTO. B", fs=3.6, color="#666"); txt(ax, 18.3, z + 2.66, "APTO. C", fs=3.6, color="#666")
    rows = [["Nivel", "NPT", "Entrepiso", "Libre bajo cielo", "Libre bajo losa"], ["Azotea", "+9.52", "—", "—", "—"], ["Nivel 3", "+6.46", "3.06", "2.50", "2.81"], ["Nivel 2", "+3.40", "3.06", "2.50", "2.81"],
            ["Acceso (PB)", "±0.00", "3.40", "—", "3.15"], ["Local (PB)", "−0.35", "3.75", "—", "3.50"], ["Estacionamiento", "+0.13 a +0.67", "—", "—", "2.48 a 2.97"]]
    dr.heading(fr, 13.45, 9.7, "ALTURAS (m)")
    table(fr, 13.45, 9.48, [0.95, 0.66, 0.5, 0.46, 0.46], rows, fs=5.0, rh=0.2, align=["l", "c", "c", "c", "c"], wrap=[None, 9, None, 8, 8])
    dr.heading(fr, 13.45, 7.3, "NOTAS")
    notes(fr, 13.45, 7.08, ["1. El corte pasa por el frente del edificio: dormitorios y salas arriba; plazas, acceso y local abajo.",
                           "2. Las vigas del eje de fachada bajan 0.30 m más que la losa; por eso la altura libre al entrar a las plazas es menor que adentro (ver A-11).",
                           "3. El muro oriente se ve grueso porque el corte lo atraviesa en diagonal, donde el frente gira hacia el ochave.",
                           "4. Losa de vigueta y bovedilla de 0.25 m, indicativa.",
                           "5. Pretil de azotea de 1.20 m; la terraza común drena con 2 % hacia bajadas en los ductos."], fs=5.2, width=52)
    dr.save(pdf, fig)

def _stairplan(fig, fr, n, lv, x0, y0, t, sub):
    xlim, ylim = (11.55, 18.05), (YT - 4.45, YT + 0.35)
    ax = sax(fig, x0, y0, xlim, ylim, 50); ax._clip = True
    plan(ax, lv, furn=False, only_fixed=True, labels=None, tags=False, npt=False, ctx=False, names=False)
    s = md.STAIR["PB" if lv == "PB" else "T"]; xe = md.X_LAND_E
    y = Yn(3.15)
    dim(ax, (md.ST[0], y), (s["x2b"], y), 0, fs=4.4, ext=False); dim(ax, (s["x2b"], y), (xe, y), 0, f"{xe - s['x2b']:.2f} = {s['r2'] - 1} H", fs=4.4, ext=False); dim(ax, (xe, y), (md.ST[2], y), 0, fs=4.4, ext=False)
    if lv == "PB": dim(ax, (s["x1a"], YT + 0.02), (xe, YT + 0.02), 0, f"{xe - s['x1a']:.2f} = {s['r1'] - 1} H", fs=4.4, ext=False, col=dr.ACCENT)
    xd = 12.28
    dim(ax, (xd, Yn(md.ST[1])), (xd, Yn(md.ST[1] + md.FLIGHT_W)), 0, fs=4.4, ext=False); dim(ax, (xd, Yn(md.ST[3] - md.FLIGHT_W)), (xd, Yn(md.ST[3])), 0, fs=4.4, ext=False)
    if lv != "PB": dim(ax, (xd, Yn(md.GA[1])), (xd, Yn(md.GA[3])), 0, fs=4.4, ext=False)
    dr.cutmark(ax, (11.85, Yn(2.1)), (17.8, Yn(2.1)), "D", "A-16", look=(0, 1), r=0.2, fs=4.6, ends=0.35)
    z0 = 0.0 if lv == "PB" else 3.40
    zl = z0 + s["r1"] * md.RISER
    txt(ax, (xe + md.ST[2]) / 2, Yn(1.45), "descanso\n" + (fz(zl) if lv == "PB" else f"{fz(zl)} / {fz(zl + 3.06)}"), fs=4.2, bg="white")
    txt(ax, (md.ST[0] + s["x2b"]) / 2, Yn(1.45), ("llega a\n+3.40" if lv == "PB" else "NPT\n+3.40 / +6.46"), fs=4.2, bg="white")
    if lv == "PB": txt(ax, 12.9, Yn(3.55), "VESTÍBULO ±0.00", fs=4.6, bold=True); txt(ax, 15.15, Yn(4.2), "acceso", fs=4.0, color="#444")
    else: txt(ax, 14.6, Yn(3.52), "GALERÍA DE ACCESO", fs=4.6, bold=True)
    dtitle(fr, x0 + 0.02, y0 - 0.27, n, t, "1:50", sub, fs=7.0)
    return ax

def A16(pdf):
    fig, fr = page("A-16", "Escalera abierta: plantas, corte y detalle", "Indicada")
    _stairplan(fig, fr, 1, "PB", 0.7, 6.55, "ESCALERA · PLANTA BAJA", "arranque en el vestíbulo · 20 contrahuellas hasta +3.40")
    _stairplan(fig, fr, 2, "T", 0.7, 2.1, "ESCALERA · NIVELES 2 Y 3", "18 contrahuellas por entrepiso · igual hasta la azotea")
    ax = sax(fig, 6.35, 2.75, (10.6, 20.2), ZL, 75)
    ds.draw_corte(ax, ds.Corte("ys", 2.10, 10.6, 18.15), rooms_lab=False, beams=False, people=((11.6, 1),)); ds.escalera_corte(ax); _marks(ax, 18.5, side="R")
    txt(ax, 11.4, 5.0, "PATIO", fs=4.2, color="#666", style="italic"); txt(ax, 11.4, 8.0, "PATIO", fs=4.2, color="#666", style="italic")
    for z0, key in ((0.0, "PB"), (3.40, "T"), (6.46, "T")):
        s = md.STAIR[key]; zl = z0 + s["r1"] * md.RISER
        txt(ax, 16.75, zl + 0.3, fz(zl), fs=3.8, bg="white"); txt(ax, 14.9, z0 + 0.5 * (zl - z0) - 0.55, f"{s['r1']} CH", fs=3.6, color="#555"); txt(ax, 15.3, zl + 0.5 * (z0 + (s['r1'] + s['r2']) * md.RISER - zl) + 0.75, f"{s['r2']} CH", fs=3.6, color="#222")
    dr.leader(ax, (14.6, 9.52 + 0.95), (15.4, 11.45), "pasamanos a 0.95 m", fs=4.0)
    dtitle(fr, 6.4, 2.48, 3, "CORTE D–D", "1:75", "por el tramo sur de la escalera · vista al norte", fs=7.0)
    # detalle de peldaños 1:25
    cx = sax(fig, 12.0, 7.1, (-0.7, 1.45), (-0.45, 1.72), 25)
    T_, R_ = md.TREAD, md.RISER; pts = [(-0.35, 0), (0, 0)]
    x, z = 0.0, 0.0
    for i in range(3):
        z += R_; pts.append((x, z)); x += T_; pts.append((x, z))
    g = 0.15 / math.cos(math.atan(R_ / T_))
    cx.add_patch(dr.MPoly(pts + [(x, z - R_ - g), (0, -g), (-0.35, -g)], closed=True, fc=ds.CONC, ec="k", lw=0.6, zorder=3))
    for i in range(3): line(cx, [(i * T_ - 0.025, (i + 1) * R_ + 0.012), (i * T_ + 0.05, (i + 1) * R_ + 0.012)], c=dr.ACCENT, lw=1.6, z=5)
    hz = lambda q: 0.95 + R_ + q * R_ / T_                              # pasamanos: 0.95 m sobre la línea de narices
    for i in range(3): line(cx, [(i * T_ + 0.04, (i + 1) * R_), (i * T_ + 0.04, hz(i * T_ + 0.04))], c="k", lw=0.7, z=6)
    line(cx, [(-0.08, hz(-0.08)), (2 * T_ + 0.2, hz(2 * T_ + 0.2))], c="k", lw=1.5, z=6)
    dim(cx, (T_, 2 * R_), (2 * T_, 2 * R_), 0.1, "0.29", fs=4.4, ext=False); dim(cx, (3 * T_ + 0.12, 2 * R_), (3 * T_ + 0.12, 3 * R_), 0, "0.17", fs=4.4, ext=False)
    dim(cx, (2 * T_ + 0.2, 3 * R_), (2 * T_ + 0.2, 3 * R_ + 0.95), 0, "0.95", fs=4.4, ext=False)
    dr.leader(cx, (-0.01, R_ + 0.012), (-0.12, 0.62), "nariz antideslizante", fs=4.4, ha="right")
    dr.leader(cx, (0.5, 0.2), (0.72, -0.3), "losa de concreto, garganta 0.15", fs=4.4)
    txt(cx, 1.12, 0.62, "huella 0.29\ncontrahuella 0.17", fs=4.2, color="#444")
    dtitle(fr, 12.05, 6.78, 4, "DETALLE DE PELDAÑOS", "1:25", fs=7.0)
    rows = [["Dato", "Planta baja", "Niveles 2, 3 y azotea"], ["Altura por salvar", "3.40 m", "3.06 m"], ["Contrahuellas", "20 de 0.17 (11 + 9)", "18 de 0.17 (9 + 9)"], ["Huella", "0.29 m", "0.29 m"],
            ["2 CH + H", "0.63 m", "0.63 m"], ["Ancho de tramo", "1.20 m", "1.20 m"], ["Descansos", "1.20 m o más", "1.20 m o más"], ["Pasamanos", "0.95 m, a ambos lados", "0.95 m, a ambos lados"]]
    dr.heading(fr, 12.05, 5.6, "DATOS DE LA ESCALERA")
    yb = table(fr, 12.05, 5.38, [1.25, 1.45, 1.6], rows, fs=5.2, rh=0.17, align=["l", "c", "c"])
    notes(fr, 12.05, 3.7, ["1. Escalera abierta al patio en todos sus niveles, de concreto, con pasamanos metálico; sube hasta la azotea.",
                           "2. Huella de 0.29 m y contrahuella de 0.17 m, constantes en todo el recorrido.",
                           "3. De la puerta más lejana (apartamento A) a la escalera hay unos 6 m por la galería.",
                           "4. Peldaños de concreto martelinado con nariz antideslizante; iluminación de emergencia en cada descanso."], fs=5.2, width=66)
    dr.save(pdf, fig)
