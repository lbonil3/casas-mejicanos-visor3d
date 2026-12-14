"""Hojas de arquitectura: puertas, ventanas, acabados, seguridad, detalles exteriores (A-21 a A-25)."""
import math
from collections import OrderedDict
import m, mep, plans, elev
from dr import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union
from sc import crect, CON, BLK

DOOR_SPEC = OrderedDict([
    ("P-1", ("Acceso al edificio", "Doble, aluminio y vidrio templado 6 mm, cierrapuertas, barra antipánico, cerradura eléctrica con intercomunicador; abre hacia afuera")),
    ("P-2", ("Entrada a apartamento", "Metálica tipo tambor con relleno aislante (RF 30 min recomendado), cerradura de seguridad, mirilla, cierrapuertas")),
    ("P-3", ("Dormitorios", "Tambor de MDF 6 mm con marco de madera, chapa de pomo con llave")),
    ("P-4", ("Baños", "Tambor de MDF hidrófugo / PVC, chapa de baño, rejilla inferior 2 cm")),
    ("P-5", ("Bodegas y pasillo de bodegas", "Lámina de acero cal. 18 con celosía superior e inferior, porta-candado")),
    ("P-7", ("Cuarto de bombas (desde el jardín)", "Lámina cal. 18 con celosía, cerradura, abre hacia el cuarto")),
    ("P-8", ("Vestíbulo — estacionamiento", "Metálica tipo tambor con cierrapuertas y mirilla de vidrio")),
    ("P-9", ("Entrada del apto. C (por el ochave)", "Metálica de seguridad con relleno aislante, cerradura multipunto, mirilla y sello contra lluvia; abre hacia adentro, 3 gradas frente al ochave, dentro del lote")),
    ("P-10", ("Dormitorio del apto. C al jardín", "Aluminio y vidrio templado 6 mm con película esmerilada hasta 1.50 m, cerradura y reja abatible; umbral de 5 cm, sin gradas")),
    ("P-11", ("Cuarto de basura", "Lámina de acero cal. 18 con celosía superior e inferior y cerradura")),
    ("R-1", ("Estacionamiento E-1 (compacto)", "Cortina enrollable de lámina galvanizada cal. 24, eje con resortes, guías y cerradura")),
    ("R-2", ("Estacionamientos E-2 a E-5", "Cortina enrollable de lámina galvanizada cal. 24 (motor opcional)")),
])

def door_rows():
    cnt = OrderedDict()
    for o in m.OPEN:
        if o["kind"] not in ("P", "CORT"): continue
        key = (o["tag"], round(o["b"] - o["a"], 2), o["head"])
        cnt[key] = cnt.get(key, 0) + len(o["levels"])
    rows = [["Tipo", "Ubicación", "Ancho × alto", "Cant.", "Especificación"]]
    for (t, w, h), n in sorted(cnt.items(), key=lambda k: (k[0][0][0], int(k[0][0].split("-")[1]), k[0][1])):
        rows.append([t, DOOR_SPEC[t][0], f"{w:.2f} × {h:.2f}", str(n), DOOR_SPEC[t][1]])
    return rows, cnt

def A21(pdf):
    fig, fr = page("A-21", "Cuadro y tipos de puertas y cortinas", "1:50")
    rows, cnt = door_rows()
    yb_ = table(fr, 0.7, 10.5, [0.45, 1.6, 0.85, 0.4, 5.6], rows, fs=5.4, rh=0.17, wrap=[None, None, None, None, 120])
    notes(fr, 10.0, 10.45, ["Notas: medidas de vano en obra gris; hojas 2 cm menores. Herrajes de acero inoxidable. La salida del edificio P-1 abre hacia afuera (Art. VI.14); las puertas de apartamento P-2 abren hacia el interior de la unidad, práctica usual para cargas menores de 50 personas (NFPA 101) — confirmar criterio con OPAMSS y Bomberos. Cortinas R-2: verificar ancho libre de ingreso entre pilastras (3.10 m mín.)."], fs=5.3, width=96)
    seen = []
    x, xr = 0.8, 0.8
    for (t, w, h), n in sorted(cnt.items(), key=lambda k: (k[0][0][0], int(k[0][0].split("-")[1]), -k[0][1])):
        if t in seen: continue
        seen.append(t)
        W = max(w, 0.7)
        if t.startswith("R"): ax = sax(fig, xr, 1.95, (-0.3, W + 0.3), (-0.3, 2.85), 50); xr += (W + 0.6) * K / 50 + 0.3
        else: ax = sax(fig, x, 4.75, (-0.3, W + 0.3), (-0.3, 2.85), 50); x += (W + 0.6) * K / 50 + 0.25
        if t.startswith("R"): elev.cort_elev(ax, 0, w, 0, h)
        else:
            elev.door_elev(ax, 0, w, 0, h, dbl=(t == "P-1"), fc="#e9e2d6" if t in ("P-2", "P-3", "P-4", "P-8", "P-9") else ("#dbe7ef" if t in ("P-1", "P-10") else "#bdbdbd"))
            if t in ("P-5", "P-7", "P-11"):
                for k in range(5): line(ax, [(0.1, 0.15 + k * 0.06), (w - 0.1, 0.15 + k * 0.06)], lw=0.3, z=7); line(ax, [(0.1, h - 0.45 + k * 0.06), (w - 0.1, h - 0.45 + k * 0.06)], lw=0.3, z=7)
            ax.add_patch(Circle((w - 0.08 if t != "P-1" else w / 2 + 0.08, 1.0), 0.03, fc="k", zorder=8))
        dim(ax, (0, -0.12), (w, -0.12), 0, f"{w:.2f}", fs=4.6, ext=False); dim(ax, (W + 0.15, 0), (W + 0.15, h), 0, f"{h:.2f}", fs=4.6, ext=False)
        line(ax, [(-0.25, 0), (W + 0.25, 0)], lw=0.8, z=8)
        tagp(ax, w / 2, h + 0.30, t, r=0.15, fs=4.2)
    fr.text(0.8, 4.5, "ELEVACIONES DE PUERTAS (vistas desde el lado de abatimiento) — ESC. 1:50", fontsize=6.4, fontweight="bold")
    fr.text(0.8, 1.72, "ELEVACIONES DE CORTINAS (R-2 se muestra con el vano mayor; ver cuadro) — ESC. 1:50", fontsize=6.4, fontweight="bold")
    save(pdf, fig)

def window_rows():
    cnt = OrderedDict()
    for o in m.OPEN:
        if o["kind"] not in ("V", "RJ"): continue
        key = (o["tag"], round(o["b"] - o["a"], 2), round(o["head"] - o["sill"], 2), o["sill"])
        cnt[key] = cnt.get(key, 0) + len(o["levels"])
    return cnt

WSPEC = {"V-11": "corrediza, vidrio esmerilado 6 mm", "V-9": "proyectable, vidrio esmerilado 6 mm", "V-4": "fija + proyectable inferior",
         "V-2": "corrediza 4 hojas + barandal de vidrio h 1.00", "V-5": "corrediza 3 hojas + barandal de vidrio h 1.00",
         "V-10": "corrediza 2 hojas + barandal de vidrio h 1.00", "RJ-1": "rejilla fija de aluminio con malla antiinsectos",
         "V-13": "PB apto. C: corrediza, vidrio claro 6 mm, reja de protección", "V-14": "PB apto. C: corrediza, vidrio claro 6 mm, reja de protección",
         "V-15": "PB apto. C: corrediza, película esmerilada hasta 1.50, reja"}

def light_rows():
    rows = [["Espacio", "Área m²", "Ventanas", "Ventana m²", "Relación", "≥ 1/6", "Ventilación"]]
    RP = {r["code"]: r for r in m.room_polys("N1")}
    # sala-comedor, cocina-recibidor y pasillo forman un solo espacio abierto: se evalúan juntos
    GROUPS = [("A-02/03/04 Sala, comedor, cocina y pasillo (abierto)", ("A-02", "A-03", "A-04")), ("A-01 Dormitorio 2", ("A-01",)), ("A-08 Dormitorio principal", ("A-08",)),
              ("B-01/02/04 Sala, comedor, cocina y pasillo (abierto)", ("B-01", "B-02", "B-04")), ("B-03 Dormitorio principal", ("B-03",)), ("B-05 Dormitorio 2", ("B-05",))]
    RPB = {r["code"]: r for r in m.room_polys("PB")}          # Rev. L: apto. C en planta baja
    GROUPS = [g + ("N1",) for g in GROUPS] + [("C-01 Sala-comedor-cocina (apto. C, PB)", ("C-01",), "PB"), ("C-02 Dormitorio (apto. C, PB)", ("C-02",), "PB")]
    for name, codes, lv_ in GROUPS:
        RP_ = RP if lv_ == "N1" else RPB
        poly = unary_union([RP_[c]["poly"] for c in codes]); area = sum(RP_[c]["area"] for c in codes)
        ws = [o for o in m.openings(lv_) if o["kind"] == "V" and m.open_cut(o).intersects(poly.buffer(0.25))]
        ag = sum((o["b"] - o["a"]) * (o["head"] - o["sill"]) for o in ws)
        rows.append([name, f"{area:.2f}", ", ".join(sorted(set(o["tag"] for o in ws), key=lambda t: int(t.split("-")[1]))), f"{ag:.2f}", f"1/{area / ag:.1f}" if ag else "—",
                     "cumple" if ag >= area / 6 else "NO", f"{ag * 0.5:.2f} m² (50 %)"])
    return rows

def A22(pdf):
    fig, fr = page("A-22", "Cuadro de ventanas e iluminación y ventilación", "1:50")
    cnt = window_rows()
    rows = [["Tipo", "Ancho", "Alto", "Antepecho", "Cant.", "Descripción"]]
    for (t, w, h, s), n in sorted(cnt.items(), key=lambda k: (k[0][0][:2], int(k[0][0].split("-")[1]))):
        rows.append([t, f"{w:.2f}", f"{h:.2f}", f"{s:.2f}", str(n), WSPEC.get(t, "corrediza de aluminio, vidrio claro 6 mm")])
    yb_ = table(fr, 0.7, 10.5, [0.45, 0.5, 0.5, 0.6, 0.4, 3.2], rows, fs=5.3, rh=0.165)
    lr = light_rows()
    y2 = table(fr, 7.2, 10.5, [1.95, 0.55, 0.85, 0.8, 0.6, 0.55, 1.2], lr, fs=5.3, rh=0.165)
    notes(fr, 7.2, y2 - 0.1, ["Iluminación natural: criterio de diseño de ventana ≥ 1/6 del área del piso (el Art. VI.7 lo exige a centros de trabajo). Baños sin ventana con extracción mecánica a ducto; B-07 y C-04 con V-9. En C-02 no se cuenta la puerta vidriada P-10.",
                             "Todas las ventanas de habitaciones dan a calle, retiro o patio interior ≥ 3 × 3 m (Art. VI.6); ninguna a colindancia (Art. VI.5)."], fs=5.3, width=110)
    x = 0.8; row = 0
    seen = set()
    for (t, w, h, s), n in sorted(cnt.items(), key=lambda k: (k[0][0][:2], int(k[0][0].split("-")[1]))):
        if t in seen: continue
        seen.add(t)
        if x + (w + 0.55) * K / 50 > 16.4: x = 0.8; row = 1
        ax = sax(fig, x, 4.75 if row == 0 else 1.95, (-0.2, w + 0.35), (-0.2, 2.6), 50)
        rect(ax, -0.15, 0, w + 0.15, 2.45, fc="#f7f7f7", ec="#999", lw=0.3, z=1)
        if t == "RJ-1": rect(ax, 0, s, w, s + h, fc="#ccc", ec="k", lw=0.5, z=3, hatch="----")
        else: elev.win_elev(ax, 0, w, s, s + h, rail=t in ("V-2", "V-5", "V-10"), frost=t in ("V-9", "V-11"))
        line(ax, [(-0.15, 0), (w + 0.15, 0)], lw=0.8, z=4)
        dim(ax, (0, -0.1), (w, -0.1), 0, f"{w:.2f}", fs=4.4, ext=False); dim(ax, (w + 0.22, s), (w + 0.22, s + h), 0, f"{h:.2f}", fs=4.2, ext=False)
        if s > 0: dim(ax, (w + 0.22, 0), (w + 0.22, s), 0, f"{s:.2f}", fs=4.0, ext=False)
        tagv(ax, w / 2, 2.32, t, r=0.13, fs=3.6) if t != "RJ-1" else tagp(ax, w / 2, 2.32, t, r=0.13, fs=3.2)
        x += (w + 0.55) * K / 50 + 0.1
    fr.text(0.8, 7.2, "ELEVACIONES DE TIPOS (vistas desde el exterior) — ESC. 1:50 · línea de piso terminado en la base", fontsize=6.4, fontweight="bold")
    save(pdf, fig)

FIN = OrderedDict([
    ("PB-PQ", ("Estacionamientos (autos, motos y bicicletas)", "Concreto escobillado e = 0.12, juntas @ 3 m, señalización con pintura de tráfico", "Zócalo de pintura epóxica gris h 1.20; resto repello + pintura látex", "Losa expuesta, pintura látex")),
    ("VES", ("Vestíbulo y pasillos comunes", "Cerámica 45 × 45 PEI IV antideslizante, zócalo 8 cm", "Repello + afinado + pintura látex lavable", "Tablayeso 1/2\" + pintura (+2.30 en PB, +2.45 en N1 y N2)")),
    ("SERV", ("Bodegas, cuarto de basura y cuarto de bombas", "Concreto pulido con endurecedor; en basura y bombas, pendiente 1 % a coladera", "Repello + pintura látex; cuarto de basura con azulejo a 1.20", "Losa expuesta, pintura")),
    ("SOC", ("Sala-comedor, pasillos de apartamento y sala-comedor-cocina del apto. C", "Cerámica 45 × 45 PEI IV, zócalo 8 cm", "Repello + afinado + pintura látex (apto. C: salpicadero de azulejo en la cocina)", "Sala-comedor: losa repellada + pintura (vigas vistas); pasillos: tablayeso 1/2\" a +2.30")),
    ("DOR", ("Dormitorios y clósets", "Cerámica 45 × 45 PEI IV, zócalo 8 cm", "Repello + afinado + pintura látex", "Losa repellada + pintura (vigas vistas)")),
    ("COC", ("Cocinas y recibidor", "Cerámica 45 × 45 PEI IV", "Pintura látex lavable; salpicadero de azulejo entre muebles", "Tablayeso RH 1/2\" + pintura (+2.45)")),
    ("BAN", ("Baños", "Porcelanato 30 × 30 antideslizante R11, pend. 1.5 % a coladera", "Azulejo 30 × 60 a 2.10 en ducha y 1.20 en resto; arriba pintura anti-hongos", "Tablayeso RH 1/2\" + pintura anti-hongos (+2.30)")),
    ("ESC", ("Escalera y descansos", "Cerámica antideslizante R11 en huellas con nariz antideslizante; descansos igual", "Muro central: repello + pintura elastomérica", "Sin cubierta (escalera abierta hasta la azotea); bajo rampas: repello + pintura")),
    ("EXT", ("Patio, retiro y franja frontal", "Andadores de concreto escobillado; jardín engramado; franja frontal de concreto", "Tapias: repello + pintura elastomérica", "—")),
])

def A23(pdf):
    fig, fr = page("A-23", "Cuadro de acabados y especificaciones", "Sin escala")
    rows = [["Código", "Ambientes", "Piso", "Paredes", "Cielo"]]
    for k, (a, p, w, c) in FIN.items(): rows.append([k, a, p, w, c])
    yb_ = table(fr, 0.7, 10.5, [0.55, 2.4, 3.6, 4.6, 2.6], rows, fs=5.6, rh=0.19, wrap=[None, 48, 72, 92, 52])
    rows2 = [["Código", "Ambientes que lo usan"]]
    for k in FIN:
        rr = sorted(set(f"{r['code']} {r['name']}" for lv in ("PB", "N1") for r in m.room_polys(lv) if r["fin"] == k))
        if rr: rows2.append([k, "; ".join(rr)])
    yb2 = table(fr, 0.7, yb_ - 0.25, [0.55, 13.2], rows2, fs=5.4, rh=0.17, wrap=[None, 300])
    notes(fr, 0.7, yb2 - 0.2, [
        "ESPECIFICACIONES GENERALES DE ACABADOS",
        "1. Repellos: mortero 1:4 cemento-arena, e = 1.5 cm, a plomo y regla; afinado con mortero 1:2 de arena fina. Curado mínimo 3 días.",
        "2. Pinturas: interiores látex acrílico 2 manos sobre sellador; exteriores elastomérica 2 manos; metales con anticorrosivo + esmalte alquídico.",
        "3. Pisos cerámicos/porcelanato: pegamento cementicio con llana dentada, junta 2–3 mm con fragua; pendientes indicadas en planta; juntas de dilatación perimetrales.",
        "4. Impermeabilización de duchas, canal y bordes de losa expuestos con producto cementicio o poliuretano; prueba de agua 24 h.",
        "5. Muebles de cocina y clósets de MDF hidrófugo con herrajes de cierre suave; cubiertas postformadas (granito o cuarzo opcional).",
        "6. Los colores y modelos definitivos se seleccionan con muestras aprobadas por el propietario antes de la compra.",
    ], fs=5.6, width=180)
    save(pdf, fig)

def evac_plan(ax, level):
    plans.plan(ax, level, "base")
    g = "#1b8a3a"
    S = m.ST
    if level == "PB":
        for p, q in (((12.3, 8.8), (12.3, 6.9)), ((12.5, 6.6), (13.0, 1.4)), ((13.0, 1.0), (13.0, -1.1))): arrow(ax, p, q, lw=1.4, c=g, hw=0.25)
        for x in (6.55, 9.75, 16.25, 19.87, 2.6): arrow(ax, (x, 4.5), (x, 0.4), lw=0.9, c=g, hw=0.2)
        for p, q in (((19.6, 9.0), (21.9, 8.3)), ((21.9, 8.3), (22.4, 6.2)), ((22.5, 5.9), (22.55, 1.5)), ((22.55, 1.3), (22.55, -0.3))): arrow(ax, p, q, lw=1.1, c=g, hw=0.2)          # Rev. L: apto. C
        txt(ax, 13.0, -1.55, "PUNTO DE REUNIÓN (acera)", fs=5.2, color=g, bold=True)
        for (x, y) in [f["a"] for f in m.FURN["PB"] if f["t"] == "ext"]: ax.add_patch(RegularPolygon((x + 0.25, y), 3, radius=0.35, fc="#d33", ec="k", lw=0.4, zorder=12))
    else:
        for path in ([(3.0, 10.5), (5.5, 8.0), (5.5, 6.05), (9.5, 6.05), (10.5, 2.0), (11.4, 1.9)], [(23.0, 3.5), (22.6, 6.05), (17.0, 6.05), (15.6, 2.0), (14.6, 1.9)],
                     [(11.8, 1.9), (13.7, 2.2), (13.7, 7.2)], [(14.2, 1.9), (13.7, 2.2)]):
            for p, q in zip(path[:-1], path[1:]): arrow(ax, p, q, lw=1.2, c=g, hw=0.22)
        arrow(ax, (13.7, 7.3), (13.7, 8.7), lw=1.2, c=g, hw=0.22)
        ax.add_patch(RegularPolygon((11.86, 4.60), 3, radius=0.35, fc="#d33", ec="k", lw=0.4, zorder=12))
    for (x, y, t, c) in mep.LUM["PB" if level == "PB" else "T"]:
        if t == "E": rect(ax, x - 0.3, y - 0.12, x + 0.3, y + 0.12, fc="#ffd84a", ec="k", lw=0.4, z=12)
    for (x, y) in (((13.0, 0.4),) if level == "PB" else ((13.0, 6.25),)): rect(ax, x - 0.45, y - 0.15, x + 0.45, y + 0.15, fc=g, ec="k", lw=0.3, z=12); txt(ax, x, y, "SALIDA", fs=3.6, color="white", z=13)

def A24(pdf):
    fig, fr = page("A-24", "Plan de seguridad y evacuación", "1:150")
    ax = sax(fig, 0.6, 6.40, (-1.6, 29.0), (-2.0, 13.8), 150); evac_plan(ax, "PB")
    dtitle(fr, 0.6, 6.17, 1, "EVACUACIÓN PLANTA BAJA", "1:150")
    ax2 = sax(fig, 0.6, 1.90, (-1.6, 29.0), (-2.0, 13.8), 150); evac_plan(ax2, "N1")
    dtitle(fr, 0.6, 1.70, 2, "EVACUACIÓN PLANTA TÍPICA (N1 y N2)", "1:150")
    # distancias de recorrido (punto más lejano → descanso/salida)
    dA = math.dist((3.0, 12.2), (5.5, 8.0)) + math.dist((5.5, 8.0), (5.5, 6.05)) + math.dist((5.5, 6.05), (9.5, 6.05)) + math.dist((9.5, 6.05), (11.5, 1.9)) + math.dist((11.6, 1.9), (12.3, 6.75))
    dB = math.dist((24.4, 1.8), (22.6, 6.05)) + math.dist((22.6, 6.05), (17.0, 6.05)) + math.dist((17.0, 6.05), (14.5, 1.9)) + math.dist((14.4, 1.9), (13.7, 6.75))
    leg = [("#1b8a3a", "Ruta de evacuación"), ("#d33", "Extintor PQS 10 lb (ABC) a 1.50 m"), ("#ffd84a", "Luz de emergencia 90 min"), ("#1b8a3a", "Rótulo SALIDA fotoluminiscente")]
    y = 10.45; fr.text(8.9, y, "SIMBOLOGÍA", fontsize=6.6, fontweight="bold"); y -= 0.22
    for c, t in leg: fr.add_patch(Rectangle((8.9, y - 0.06), 0.3, 0.12, fc=c, ec="k", lw=0.3)); fr.text(9.3, y, t, fontsize=5.6, va="center"); y -= 0.19
    notes(fr, 8.9, y - 0.1, [
        "CRITERIOS DE SEGURIDAD HUMANA",
        "1. Medio de egreso: escalera abierta común (ancho 1.25 m) → vestíbulo PB → puerta P-1 (1.20 m, abre hacia afuera) → acera. Cumple Art. VI.13, VI.14, VI.17 y VI.18 de OPAMSS (escalera exterior abierta al norte y con celosías permeables a los costados; confirmar con OPAMSS que sigue eximiendo de escalera de escape).",
        f"2. Recorrido máximo desde el punto más alejado de un apartamento hasta la escalera: A ≈ {dA:.1f} m, B ≈ {dB:.1f} m (referencia NFPA 101 para edificios de apartamentos sin rociadores: ≤ 23 m dentro de la unidad y ≤ 53 m hasta la salida).",
        "3. Carga de ocupantes estimada: 4 apartamentos × 5 personas + apto. C × 2 = 22 personas; capacidad de la escalera y de P-1 muy superior a la demanda.",
        "4. Extintores PQS 10 lb en vestíbulo PB, pasillo común de cada nivel y estacionamiento oriente; detector de humo autónomo (batería) en cada pasillo de apartamento, en el hall del apto. C y en el pasillo común.",
        "5. Luces de emergencia en vestíbulo, pasillos comunes, descansos de escalera y estacionamiento; rótulos SALIDA fotoluminiscentes.",
        "6. Separación entre apartamentos y pasillo común con muros de bloque de concreto; puertas P-2 metálicas recomendadas RF 30 min. Apto. C: muros de 15 cm hacia el estacionamiento, salida directa a la calle por el ochave (P-9) y segunda salida al jardín (P-10).",
        "7. Validar con el Cuerpo de Bomberos de El Salvador y la normativa vigente al tramitar el permiso.",
    ], fs=5.5, width=118)
    save(pdf, fig)

def A25(pdf):
    fig, fr = page("A-25", "Detalles exteriores", "1:20 / 1:25 / 1:50")
    # 1 cortina metálica — sección 1:20
    ax = sax(fig, 0.8, 7.45, (0.4, 2.0), (1.65, 3.05), 20)
    crect(ax, 1.0, 2.55, 1.25, 3.0); crect(ax, 1.25, 2.75, 2.0, 3.0)
    line(ax, [(0.5, 1.75), (1.9, 1.75)], lw=0.4, ls=(0, (6, 2, 1, 2)), z=6); txt(ax, 1.65, 1.82, "(corte: altura total 2.40)", fs=4.4)
    ax.add_patch(Circle((1.40, 2.33), 0.19, fc="white", ec="k", lw=0.6, zorder=6)); ax.add_patch(Circle((1.40, 2.33), 0.04, fc="k", zorder=6))
    rect(ax, 1.15, 2.10, 1.65, 2.55, fc="none", ec="k", lw=0.4, ls=(0, (3, 2)), z=6)
    line(ax, [(1.22, 2.30), (1.22, 0.0)], lw=1.2, c="#444", z=6); rect(ax, 1.17, 0.0, 1.27, 0.04, fc="#333", ec="k", lw=0.3, z=7)
    for z, t in ((2.35, "eje Ø 2\" con resortes y caja de lámina"), (1.95, "cortina lámina galv. cal. 24 en guías U"), (2.8, "viga V-1 eje A")):
        leader(ax, (1.25, z), (1.45, z + 0.22), t, fs=4.8)
    dtitle(fr, 0.7, 7.2, 1, "CORTINA METÁLICA R-1/R-2", "1:20", "parte superior")
    # 2 pilastra con bajante — planta 1:10
    ax = sax(fig, 4.55, 8.3, (3.45, 4.45), (0.65, 1.45), 20)
    rect(ax, 3.80, 1.0, 4.10, 1.30, fc="#d9d9d9", ec="k", lw=0.6, z=4, hatch="..")
    rect(ax, 3.75, 0.80, 4.15, 1.0, fc="#efefef", ec="k", lw=0.6, z=4)
    ax.add_patch(Circle((3.95, 0.90), 0.055, fc="white", ec="k", lw=0.6, zorder=5))
    rect(ax, 3.5, 1.0, 3.80, 1.15, fc="#efefef", ec="k", lw=0.4, z=3, hatch="////"); rect(ax, 4.10, 1.0, 4.4, 1.15, fc="#efefef", ec="k", lw=0.4, z=3, hatch="////")
    dim(ax, (3.75, 0.80), (4.15, 0.80), -0.08, "0.40", fs=5); dim(ax, (4.15, 0.80), (4.15, 1.0), -0.12, "0.20", fs=5)
    leader(ax, (3.95, 0.90), (3.50, 1.33), "BALL Ø4\"", fs=5); leader(ax, (3.95, 1.15), (4.2, 1.38), "columna C-1", fs=5)
    dtitle(fr, 4.45, 8.05, 2, "PILASTRA CON BAJANTE", "1:20", "planta")
    # 3 descarga a cordón — sección 1:20
    ax = sax(fig, 7.3, 7.35, (-1.3, 1.3), (-0.6, 1.2), 25)
    rect(ax, -1.3, -0.6, 1.3, -0.10, fc="none", ec="none", hatch="////", z=0)
    line(ax, [(-1.3, -0.25), (-0.9, -0.25), (-0.9, -0.10), (0.0, -0.10), (1.0, 0.0), (1.3, 0.0)], lw=0.9, z=6)
    rect(ax, 0.90, 0.0, 1.10, 1.2, fc="#efefef", ec="k", lw=0.5, z=4)
    line(ax, [(1.0, 1.2), (1.0, -0.05), (0.85, -0.18), (-0.88, -0.18)], lw=2.0, c="#2c6fb7", z=6)
    rect(ax, 0.75, -0.40, 1.15, 0.0, fc="none", ec="k", lw=0.5, z=5)
    for p, q, t in (((-0.3, -0.18), (-0.25, 0.30), "tubo PVC Ø4\" bajo acera, pend. 1 %"), ((0.95, -0.3), (1.05, 0.15), "caja con rejilla 0.40 × 0.40"),
                    ((1.0, 0.6), (0.2, 0.95), "BALL en pilastra"), ((-0.88, -0.20), (-1.45, 1.40), "descarga en cordón-cuneta (permiso municipal)")):
        leader(ax, p, q, t, fs=4.6)
    dtitle(fr, 7.2, 7.1, 3, "DESCARGA DE AGUAS LLUVIAS", "1:25")
    # 4 tapia de colindancia — sección 1:25
    ax = sax(fig, 12.3, 7.35, (-0.6, 1.6), (-1.0, 2.7), 50)
    rect(ax, -0.6, -1.0, 0.9, 0.0, fc="none", ec="none", hatch="////", z=0); line(ax, [(-0.6, 0.0), (0.9, 0.0)], lw=0.9, z=6)
    crect(ax, -0.20, -0.60, 0.35, -0.35); crect(ax, -0.05, -0.35, 0.20, 0.10); crect(ax, 0.0, 0.10, 0.15, 2.40, "b"); crect(ax, 0.0, 2.40, 0.15, 2.50)
    dim(ax, (0.55, 0.0), (0.55, 2.50), 0, "2.50", fs=5, ext=False)
    for z, t in ((2.45, "solera de remate 0.15 × 0.10"), (1.3, "bloque 15 × 20 × 40, refuerzo Ø3/8\" @ 0.60"), (-0.1, "solera de fundación SF-T 0.25 × 0.45"), (-0.5, "zapata corrida 0.55 × 0.25")):
        leader(ax, (0.08, z), (0.3, z + 0.18), t, fs=4.6)
    dtitle(fr, 12.2, 7.1, 4, "TAPIA DE COLINDANCIA", "1:50", "columnas 0.15 × 0.15 @ 3.00 m")
    # 5 cubierta de escalera — sección 1:25
    ax = sax(fig, 0.8, 2.6, (-0.4, 4.0), (8.6, 11.8), 50)
    crect(ax, -0.4, 8.75, 3.9, 9.00, "c"); rect(ax, -0.4, 9.00, 3.9, 9.05, fc="#d9c7a7", ec="k", lw=0.4, z=6)
    for x in (0.0, 3.10):
        rect(ax, x - 0.06, 9.05, x + 0.06, 11.25, fc="#d8c4a4", ec="#7a5230", lw=0.5, z=6)
        rect(ax, x - 0.12, 9.05, x + 0.12, 9.08, fc="#666", ec="k", lw=0.3, z=7)
    rect(ax, -0.25, 11.05, 3.35, 11.25, fc="#d8c4a4", ec="#7a5230", lw=0.5, z=7)
    for x in np_range(-0.15, 3.3, 0.40): rect(ax, x - 0.025, 11.25, x + 0.025, 11.45, fc="#c9ae86", ec="#7a5230", lw=0.3, z=8)
    dim(ax, (3.6, 9.05), (3.6, 11.45), 0, "2.40", fs=5, ext=False)
    for (p, q, t) in (((1.6, 11.35), (2.3, 11.72), "listones 0.05 × 0.15 @ 0.40"), ((1.6, 11.15), (2.3, 10.80), "viga 0.05 × 0.20 doble"), ((0.0, 10.2), (0.5, 10.35), "poste 0.12 × 0.12 madera tratada"),
                      ((0.0, 9.07), (0.5, 9.45), "placa de anclaje con pernos a la losa"), ((2.2, 8.9), (2.6, 9.25), "losa de azotea + piso")):
        leader(ax, p, q, t, fs=4.6)
    dtitle(fr, 0.7, 2.35, 5, "PÉRGOLA DE AZOTEA", "1:50", "sin cubierta; dos unidades (A-07)")
    # 6 rejilla RJ-1 — 1:10
    ax = sax(fig, 8.4, 2.9, (-0.1, 1.45), (-0.15, 0.65), 20)
    rect(ax, 0.0, 0.0, 1.2, 0.5, fc="#ddd", ec="k", lw=0.6, z=3)
    for k in range(9): line(ax, [(0.03, 0.04 + k * 0.05), (1.17, 0.07 + k * 0.05)], lw=0.5, z=4)
    dim(ax, (0, -0.05), (1.2, -0.05), 0, "1.20 / 1.00 / 0.80", fs=5, ext=False); dim(ax, (1.25, 0), (1.25, 0.5), 0, "0.50", fs=5, ext=False)
    dtitle(fr, 8.3, 2.65, 6, "REJILLA RJ-1", "1:20", "aluminio + malla antiinsectos")
    notes(fr, 11.8, 5.9, [
        "NOTAS",
        "1. Todas las piezas metálicas exteriores: galvanizadas o con anticorrosivo + esmalte; tornillería galvanizada o inoxidable.",
        "2. La descarga de aguas lluvias a la vía pública requiere autorización de la municipalidad de Mejicanos.",
        "3. Tapias: refuerzo según detalles típicos E-06; altura máxima 2.50 m salvo indicación de OPAMSS.",
        "4. La escalera común sube a la azotea; sin cubierta. Pérgolas de azotea (etapa 2) según detalle 5 y A-07.",
    ], fs=5.4, width=72)
    save(pdf, fig)

def np_range(a, b, s):
    out = []; x = a
    while x < b: out.append(x); x += s
    return out
