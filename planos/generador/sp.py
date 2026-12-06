"""Hojas de presentación (Rev. I): P-01 perspectivas, P-02/P-03 fachadas a color, P-04/P-05 plantas de presentación."""
import rutas
import math, random, contextlib
import numpy as np
import matplotlib.image as mpimg
import m, elev, plans, sb
from dr import *
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

# ------------------------------------------------------------------ P-01 perspectivas
VIEWS = [("esq", "ESQUINA PJE. QUINTA AMALIA Y AV. SANTIAGO", "vista desde el sureste"),
         ("calle", "PJE. QUINTA AMALIA", "acceso a estacionamientos, vista desde el poniente"),
         ("frente", "FACHADA PRINCIPAL", "núcleo de escalera con columnas de ladrillo"),
         ("aerea", "VISTA AÉREA", "azotea transitable con pérgolas"),
         ("norte", "JARDÍN Y ESCALERA ABIERTA", "vista desde el norte"),
         ("techo", "AZOTEA", "pérgolas y pretiles")]

def P01(pdf):
    fig, fr = page("P-01", "Perspectivas renderizadas del modelo 3D", "Sin escala")
    W, H = 5.22, 3.19; gx, gy = 0.18, 0.62
    x0s = [0.62 + k * (W + gx) for k in range(3)]; y0s = [6.68, 2.85]
    for i, (key, t, sub) in enumerate(VIEWS):
        x0 = x0s[i % 3]; y0 = y0s[i // 3]
        ax = fig.add_axes([x0 / PW, y0 / PH, W / PW, H / PH])
        import os as _os
        fn_ = rutas.aqui(f"persp_{key}_r.jpg")
        im = mpimg.imread(fn_ if _os.path.exists(fn_) else rutas.aqui(f"persp_{key}.png"))   # Rev. J: renders de Blender
        h_, w_ = im.shape[:2]; r = W / H
        if w_ / h_ > r: c = int((w_ - h_ * r) / 2); im = im[:, c:w_ - c]
        else: c = int((h_ - w_ / r) / 2); im = im[c:h_ - c]
        ax.imshow(im, interpolation="lanczos"); ax.set_xticks([]); ax.set_yticks([])
        for s_ in ax.spines.values(): s_.set_linewidth(0.6)
        dtitle(fr, x0 - 0.05, y0 - 0.25, i + 1, t, "sin escala", sub, fs=7.2)
    notes(fr, 0.62, 2.12, ["Renders del modelo 3D (Blender Cycles) con la misma geometría de los planos: retiro de 1.00 m a la Av. Santiago, ochave, columnas 0.40 × 0.55 y azotea con pérgolas.",
                            "Colores, texturas, vegetación, mobiliario urbano y vehículos son ilustrativos. Modelo navegable y en realidad aumentada en el visor 3D del proyecto."], fs=5.4, width=170)
    save(pdf, fig)

# ------------------------------------------------------------------ fachadas a color
STUCCO = "#f3eee4"
CMAP = {"#f4f4f4": "#e9e2d4", "#e9e9e9": "#dcd3c3", "#f7f7f7": "#eee8dc", "#777": "#5f6368", "#e6e6e6": "#6f7b87",
        "#d0d0d0": "#d9d3c6", "#ededed": "#f7f2e9", "#9a9a9a": "#8e959c", "#ccc": "#cfc8bb", "#bbb": "#9aa1a8",
        "#d8c4a4": "#6e4b32", "#bdbdbd": "#b9b4aa", "#e2e2e2": "#ddd7cb", "#cfcfcf": "#e7e1d6", "#d9d9d9": "#cbc5b9", "white": STUCCO}
SHADOW = dict(fc="k", ec="none", alpha=0.16)

def _rect_color(orig):
    def r(ax, x0, y0, x1, y1, fc="none", ec="k", lw=0.5, z=3, ls="-", hatch=None, alpha=1.0):
        fcn = CMAP.get(fc, fc)
        o = orig(ax, x0, y0, x1, y1, fc=fcn, ec=("#444" if ec == "k" else ec), lw=lw * 0.8, z=z, ls=ls, hatch=hatch, alpha=alpha)
        if fc == "#e6e6e6" or fc == "#d0d0d0":            # bandas y remate: sombra bajo el vuelo
            orig(ax, min(x0, x1), min(y0, y1) - 0.14, max(x0, x1), min(y0, y1), z=z + 0.05, **SHADOW)
        if fc == "#ededed":                                   # pilastras: sombra a la derecha
            orig(ax, max(x0, x1), y0 + 0.05, max(x0, x1) + 0.16, y1 - 0.15, z=z - 0.5, **SHADOW)
        return o
    return r

def _wall_face(ax, s0, s1, z0, z1, fc="white", lw=0.6):
    rect(ax, s0, z0, s1, z1, fc=CMAP.get(fc, fc), ec="#444", lw=lw * 0.8, z=3)

def _glass(ax, s0, s1, zs, zh, z, frost=False):
    base = "#9dbdd3" if not frost else "#d6e2ea"
    rect(ax, s0, zs, s1, zh, fc=base, ec="#2f3338", lw=0.6, z=z)
    h = zh - zs
    for k, (a, w) in enumerate(((0.15, 0.22), (0.55, 0.10))):          # reflejos diagonales
        xa = s0 + (s1 - s0) * a
        P = [(xa, zs), (xa + w * (s1 - s0), zs), (min(s1, xa + w * (s1 - s0) + h * 0.45), zh), (min(s1, xa + h * 0.45), zh)]
        ax.add_patch(MPoly(P, closed=True, fc="white", ec="none", alpha=0.28 - 0.1 * k, zorder=z + 0.1))
    rect(ax, s0, zh - 0.12, s1, zh, z=z + 0.2, **SHADOW)                # sombra del dintel
    rect(ax, s0, zs, s0 + 0.07, zh, z=z + 0.2, **SHADOW)

def _win(ax, s0, s1, zs, zh, kind="V", frost=False, rail=False, z=6):
    _glass(ax, s0, s1, zs, zh, z, frost)
    n = max(2, round((s1 - s0) / 0.9)); w = (s1 - s0) / n
    for k in range(1, n): line(ax, [(s0 + k * w, zs), (s0 + k * w, zh)], lw=0.6, c="#2f3338", z=z + 0.3)
    rect(ax, s0 - 0.05, zs - 0.06, s1 + 0.05, zs, fc="#d8d1c4", ec="#444", lw=0.3, z=z + 0.3)
    if rail:
        line(ax, [(s0, zs + 0.95), (s1, zs + 0.95)], lw=0.9, c="#2f3338", z=z + 0.4)
        for k in range(int((s1 - s0) / 0.12)): line(ax, [(s0 + 0.06 + k * 0.12, zs), (s0 + 0.06 + k * 0.12, zs + 0.95)], lw=0.25, c="#2f3338", z=z + 0.4)

def _door(ax, s0, s1, z0, zh, dbl=False, z=6, fc="#e9e2d6"):
    if fc == "#dfe7ec":                                                  # Rev. L: P-1 de aluminio y vidrio templado
        _glass(ax, s0, s1, z0, zh, z, False)
        rect(ax, s0, z0, s1, z0 + 0.10, fc="#2f3338", ec="#2f3338", lw=0.3, z=z + 0.3)
        if dbl: line(ax, [((s0 + s1) / 2, z0), ((s0 + s1) / 2, zh)], lw=0.7, c="#2f3338", z=z + 0.3)
        for xx in ((s0 + s1) / 2 - 0.06, (s0 + s1) / 2 + 0.06): line(ax, [(xx, z0 + 0.95), (xx, z0 + 1.35)], lw=0.9, c="#2f3338", z=z + 0.4)
        return
    c = "#8b5e3c" if fc == "#e9e2d6" else "#3b3f44"
    rect(ax, s0, z0, s1, zh, fc=c, ec="#2a2a2a", lw=0.5, z=z)
    for k in range(1, 6): line(ax, [(s0 + 0.04, z0 + k * (zh - z0) / 6), (s1 - 0.04, z0 + k * (zh - z0) / 6)], lw=0.15, c="#00000055", z=z + 0.1)
    rect(ax, s0, zh - 0.10, s1, zh, z=z + 0.2, **SHADOW)
    if dbl: line(ax, [((s0 + s1) / 2, z0), ((s0 + s1) / 2, zh)], lw=0.4, c="#2a2a2a", z=z + 0.2)

def _cort(ax, s0, s1, z0, zh, z=6):
    rect(ax, s0, z0, s1, zh, fc="#8d949b", ec="#2f3338", lw=0.5, z=z)
    k = z0 + 0.08
    while k < zh:
        line(ax, [(s0, k), (s1, k)], lw=0.25, c="#5d6369", z=z + 0.1); k += 0.08
    rect(ax, s0, zh - 0.18, s1, zh, z=z + 0.2, **SHADOW)

def _brick(ax, s0, s1, z0, z1, z=5):
    rect(ax, s0, z0, s1, z1, fc="#a9583a", ec="#5c2e1d", lw=0.4, z=z)
    k = z0; row = 0
    while k < z1:
        line(ax, [(s0, k), (s1, k)], lw=0.18, c="#e4d3c4", z=z + 0.1)
        off = (s1 - s0) / 4 * (row % 2)
        for xx in np.arange(s0 + off, s1, (s1 - s0) / 2): line(ax, [(xx, k), (xx, min(z1, k + 0.075))], lw=0.15, c="#e4d3c4", z=z + 0.1)
        k += 0.075; row += 1
    rect(ax, s1, z0 + 0.05, s1 + 0.14, z1 - 0.1, z=z - 0.5, **SHADOW)

@contextlib.contextmanager
def color_mode():
    saved = {n: getattr(elev, n) for n in ("rect", "wall_face", "win_elev", "door_elev", "cort_elev", "brick")}
    saved_sb = sb.rect
    try:
        elev.rect = _rect_color(saved["rect"]); sb.rect = _rect_color(saved_sb)
        elev.wall_face = _wall_face; elev.win_elev = _win; elev.door_elev = _door; elev.cort_elev = _cort; elev.brick = _brick
        yield
    finally:
        for n, f in saved.items(): setattr(elev, n, f)
        sb.rect = saved_sb

def sky(ax, x0, x1, z0, z1):
    g = np.linspace(0, 1, 256).reshape(-1, 1)
    top = np.array([0.66, 0.80, 0.92]); bot = np.array([0.95, 0.97, 0.99])
    img = bot + (top - bot) * g
    ax.imshow(img[::-1].reshape(256, 1, 3), extent=(x0, x1, z0, z1), aspect="auto", zorder=-10, interpolation="bicubic")

def tree(ax, x, z0, h=6.0, r=1.9, seed=1, z=9, alpha=0.92):
    rnd = random.Random(seed)
    rect(ax, x - 0.12, z0, x + 0.12, z0 + h * 0.45, fc="#5a4030", ec="none", z=z)
    cols = ["#4f7a3a", "#5e8c45", "#6f9e52", "#86b265"]
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, r * 0.75)
        cx, cz = x + d * math.cos(a), z0 + h - r + d * math.sin(a) * 0.85
        rr = rnd.uniform(0.45, 0.85) * r * 0.55
        c = cols[min(3, int((cz - (z0 + h - 2 * r)) / (2 * r) * 4 + rnd.uniform(-0.6, 0.6)))] if True else cols[0]
        ax.add_patch(Circle((cx, cz), rr, fc=c, ec="none", alpha=alpha, zorder=z + 0.01 * k))

def person(ax, x, z0, h=1.70, c="#4d5a66", z=10, sign=1, kind=None):
    """Rev. K: persona de presentación a color (fig2d)."""
    import fig2d
    if kind is None: kind = 3 if h < 1.3 else (2 if h < 1.65 else (1 if sign < 0 else 0))
    fig2d.person2d(ax, x, z0, h=h, kind=kind, color=True, z=z, sign=sign, seed=int(abs(x) * 7))

def street(ax, x0, x1, slope=False, z0=0.0, zf=None):
    if zf is not None:     # Rev. K: calle con perfil arbitrario (Av. Santiago, sube al norte)
        from matplotlib.patches import Polygon as MP
        xs = [x0 + (x1 - x0) * i / 200 for i in range(201)]; zb = min(zf(x) for x in xs) - 1.2
        ax.add_patch(MP([(x, zf(x)) for x in xs] + [(x, zf(x) - 0.15) for x in xs[::-1]], closed=True, fc="#d2cec6", ec="#777", lw=0.3, zorder=8))
        ax.add_patch(MP([(x, zf(x) - 0.15) for x in xs] + [(x1, zb), (x0, zb)], closed=True, fc="#6a6d71", ec="none", zorder=8))
        return
    if slope:     # Rev. K: acera y calle con la pendiente del Pje. Quinta Amalia (delante del edificio)
        from matplotlib.patches import Polygon as MP
        xs = [x0 + (x1 - x0) * i / 200 for i in range(201)]; zb = min(m.acera(x) for x in xs) - 1.2
        ax.add_patch(MP([(x, m.acera(x)) for x in xs] + [(x, m.acera(x) - 0.15) for x in xs[::-1]], closed=True, fc="#d2cec6", ec="#777", lw=0.3, zorder=8))
        ax.add_patch(MP([(x, m.acera(x) - 0.15) for x in xs] + [(x1, zb), (x0, zb)], closed=True, fc="#6a6d71", ec="none", zorder=8))
        return
    zz = 8 if z0 else 1
    rect(ax, x0, z0 - 0.15, x1, z0, fc="#d2cec6", ec="#777", lw=0.3, z=zz)
    rect(ax, x0, z0 - 1.0, x1, z0 - 0.15, fc="#6a6d71", ec="none", z=zz)
    rect(ax, x0, z0 - 0.30, x1, z0 - 0.15, fc="#bdb9b1", ec="none", z=zz + 0.1)

MATS = [("#f3eee4", "M-1", "Repello afinado, pintura látex blanco hueso"), ("#6f7b87", "M-2", "Franja de entrepiso, pintura gris pizarra"),
        ("#a9583a", "M-3", "Ladrillo de barro visto (núcleo de escalera)"), ("#9dbdd3", "M-4", "Ventanería de aluminio negro y vidrio claro 6 mm"),
        ("#8d949b", "M-5", "Cortina metálica enrollable, gris"), ("#6e4b32", "M-6", "Pérgolas de madera tratada / metal color nogal"),
        ("#5f6368", "M-7", "Zócalo de concreto texturizado"), ("#d9d3c6", "M-8", "Remate de pretil con botaguas")]

def palette(fr, x, y, cols=1, colw=4.0):
    fr.text(x, y, "PALETA DE MATERIALES", fontsize=6.6, fontweight="bold"); y -= 0.25
    per = math.ceil(len(MATS) / cols)
    for k, (c, code, t) in enumerate(MATS):
        cx = x + (k // per) * colw; cy = y - (k % per) * 0.25
        fr.add_patch(Rectangle((cx, cy - 0.08), 0.30, 0.17, fc=c, ec="#333", lw=0.4))
        fr.text(cx + 0.40, cy + 0.005, f"{code}  {t}", fontsize=5.3, va="center")
    return y - per * 0.25

def P02(pdf):
    fig, fr = page("P-02", "Fachada sur a color (Pje. Quinta Amalia)", "1:75")
    ax = sax(fig, 0.75, 1.95, (-1.6, 28.6), (-1.6, 11.9), 75)
    sky(ax, -1.6, 28.6, -0.8, 11.9); street(ax, -1.6, 28.6, slope=True)
    with color_mode():
        elev.facade_south(ax); sb.pergola_elev(ax, "x")
    for x, s in ((-0.6, 3), (27.4, 5)): tree(ax, x, m.acera(x), h=6.2, r=1.9, seed=s)
    for x, h, c, s in ((5.2, 1.72, "#3f4a55", 1), (6.0, 1.60, "#6b5a4d", -1), (13.4, 1.68, "#465a4a", 1), (20.2, 1.10, "#7a6a5a", 1), (20.7, 1.66, "#4d5a66", -1)):
        person(ax, x, m.acera(x), h, c, sign=s)
    dtitle(fr, 0.65, 1.72, 1, "FACHADA SUR — PJE. QUINTA AMALIA", "1:75", "presentación; vanos y cotas en A-10", fs=7.6)
    palette(fr, 0.85, 10.45, cols=2, colw=4.2)
    notes(fr, 10.6, 10.45, ["NOTAS DE PRESENTACIÓN", "1. Colores y texturas ilustrativos; rige la especificación de A-23 y A-25.",
                             "2. Vegetación y personas solo dan escala.", "3. Sombras con sol a 45° (ilustrativas)."], fs=5.3, width=95)
    save(pdf, fig)

def P03(pdf):
    fig, fr = page("P-03", "Fachadas oriente y norte a color", "1:100")
    ax = sax(fig, 0.6, 4.75, (0.3, 14.2), (-1.6, 12.4), 100)
    ZF = lambda y_: m.terrain(m.xle(y_), y_); ZE = ZF(0.0)   # Rev. K: Av. Santiago sube ≈ 3 % al norte
    sky(ax, 0.3, 14.2, ZE, 12.4); street(ax, 0.3, 14.2, zf=ZF)
    with color_mode():
        elev.facade_east(ax); sb.pergola_elev(ax, "y")
    tree(ax, 13.6, ZF(13.6), h=6.0, r=1.5, seed=7); person(ax, 3.0, ZF(3.0), 1.70, "#3f4a55"); person(ax, 8.6, ZF(8.6), 1.62, "#6b5a4d", sign=-1)
    dtitle(fr, 0.55, 4.52, 1, "FACHADA ORIENTE — AV. SANTIAGO", "1:100", "retiro 1.00 m; vanos y cotas en A-11", fs=7.6)
    ax = sax(fig, 6.35, 4.75, (27.6, 2.3), (-1.0, 12.4), 100)          # Rev. L: vista desde el norte, con el oriente a la izquierda (como A-12)
    sky(ax, 2.3, 27.6, 0.0, 12.4)
    rect(ax, 2.3, -1.0, 27.6, 0.0, fc="#a9c98f", ec="none", z=0.5)
    with color_mode():
        elev.facade_north(ax); sb.pergola_elev(ax, "x")
    for k, (x, y_, r_) in enumerate(m.TREES_PLAN): tree(ax, x, 0.0, h=5.0, r=1.4, seed=11 + k, z=7, alpha=0.85)          # Rev. L: el árbol del modelo (jardín poniente)
    person(ax, 13.0, 0.0, 1.70, "#465a4a")
    dtitle(fr, 6.25, 4.52, 2, "FACHADA NORTE — JARDÍN Y ESCALERA ABIERTA", "1:100", "tapia de lindero en trazos", fs=7.6)
    palette(fr, 0.75, 3.45)
    notes(fr, 6.35, 3.45, ["NOTAS DE PRESENTACIÓN", "1. Colores y texturas ilustrativos; la especificación rige en A-23 (acabados) y A-25 (detalles exteriores).",
                           "2. Vegetación, personas y vehículos solo dan escala; no forman parte del contrato.",
                           "3. Sombras con sol a 45° desde el noroeste (ilustrativas)."], fs=5.3, width=100)
    save(pdf, fig)

# ------------------------------------------------------------------ plantas de presentación
FLOORC = {"PB-PQ": ("#d9d6cf", 2.50, "#bdb8ae"), "VES": ("#efe6d6", 0.45, "#d8ccb7"), "SERV": ("#e3e0d9", 0.0, None),
          "SOC": ("#ecdcc4", 0.45, "#d6c3a5"), "DOR": ("#e4cfae", 0.45, "#cdb38e"), "BAN": ("#dbe6ec", 0.30, "#bccdd8"), "COC": ("#efe3cf", 0.45, "#d7c6aa")}

def grid_in(ax, g, s, c, z=1.2, lw=0.2):
    if s <= 0 or g.is_empty: return
    x0, y0, x1, y1 = g.bounds
    from shapely.geometry import LineString
    xs = np.arange(math.floor(x0 / s) * s, x1 + s, s); ys = np.arange(math.floor(y0 / s) * s, y1 + s, s)
    for x in xs:
        seg = LineString([(x, y0 - 1), (x, y1 + 1)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c=c, lw=lw, z=z)
    for y in ys:
        seg = LineString([(x0 - 1, y), (x1 + 1, y)]).intersection(g)
        for sg in getattr(seg, "geoms", [seg]):
            if not sg.is_empty and sg.geom_type == "LineString": line(ax, list(sg.coords), c=c, lw=lw, z=z)

def tree_top(ax, x, y, r, seed=1, z=7.5):
    rnd = random.Random(seed)
    ax.add_patch(Circle((x + r * 0.25, y - r * 0.25), r, fc="k", ec="none", alpha=0.16, zorder=z - 0.1))
    ax.add_patch(Circle((x, y), r, fc="#6f9e52", ec="#4f7a3a", lw=0.5, alpha=0.9, zorder=z))
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0.1, 0.6) * r
        ax.add_patch(Circle((x + d * math.cos(a), y + d * math.sin(a)), r * rnd.uniform(0.25, 0.4), fc="#86b265", ec="none", alpha=0.7, zorder=z + 0.01))
    ax.add_patch(Circle((x - r * 0.25, y + r * 0.25), r * 0.3, fc="#a7c98a", ec="none", alpha=0.6, zorder=z + 0.02))

def car_top(ax, x, y, ang=90, c="#8f1d18", L=4.4, W=1.8, z=7.4):
    import matplotlib.transforms as mt
    from matplotlib.patches import FancyBboxPatch
    tr = mt.Affine2D().rotate_deg_around(x, y, ang) + ax.transData
    ax.add_patch(FancyBboxPatch((x - L / 2 + 0.12, y - W / 2 - 0.12), L, W, boxstyle="round,pad=0,rounding_size=0.35", fc="k", ec="none", alpha=0.18, zorder=z - 0.1, transform=tr))
    ax.add_patch(FancyBboxPatch((x - L / 2, y - W / 2), L, W, boxstyle="round,pad=0,rounding_size=0.35", fc=c, ec="#222", lw=0.5, zorder=z, transform=tr))
    ax.add_patch(FancyBboxPatch((x - 0.35, y - W / 2 + 0.18), 1.6, W - 0.36, boxstyle="round,pad=0,rounding_size=0.2", fc="#2a3440", ec="none", alpha=0.85, zorder=z + 0.01, transform=tr))
    ax.add_patch(FancyBboxPatch((x - 0.05, y - W / 2 + 0.25), 1.0, W - 0.5, boxstyle="round,pad=0,rounding_size=0.15", fc=c, ec="none", zorder=z + 0.02, transform=tr))

def garden_trees(ax, shrubs=True):
    """Rev. L: vegetación del patio tomada del modelo (un árbol pequeño al poniente; arbustos y seto del patio del apto. C)."""
    for k, (x, y, r) in enumerate(m.TREES_PLAN): tree_top(ax, x, y, 0.95, 1 + k)
    if shrubs:
        for k, f in enumerate(g for g in m.GARDEN_ITEMS if g["t"] == "shrub"): tree_top(ax, f["a"][0], f["a"][1], f["r"] * 1.15, 2 + k % 5)

def pres_plan(ax, level):
    # entorno: calle, acera, lote
    shp(ax, box(-1.4, -1.9, 26.2, -0.30), fc="#75787c", ec="none", z=0.2)
    shp(ax, Polygon([(26.2, -1.9), (30.5, -1.9), (30.5, 14.5), (28.5, 14.5), (26.6, -0.30)]), fc="#75787c", ec="none", z=0.2)
    for x in np.arange(-1.0, 26.0, 3.0): line(ax, [(x, -1.10), (x + 1.5, -1.10)], c="#f2f2f2", lw=0.8, z=0.3)
    shp(ax, box(-1.4, -0.30, 26.2, 0.0).union(Polygon([(26.11, 0.0), (26.6, -0.30), (28.55, 8.60), (28.08, 8.72)])), fc="#cfcbc3", ec="#999", lw=0.3, z=0.25)
    lot = m.LOTP.difference(Polygon(m.ENV))
    shp(ax, lot, fc="#b7d39c", ec="none", z=0.3)
    # pisos
    for r in m.room_polys(level):
        fc, s, gc = FLOORC.get(r["fin"], ("#eeeeee", 0, None))
        shp(ax, r["poly"], fc=fc, ec="none", z=1)
        if s: grid_in(ax, r["poly"], s, gc)
    if level == "PB":
        P = m.PATIO.difference(m.stair_poly().buffer(0.02))
        garden = P.difference(box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60)).difference(box(11.0, 6.75, 15.0, 12.0))
        shp(ax, garden, fc="#a9c98f", ec="none", z=1)
        rnd = random.Random(4)
        for k in range(260):
            x = rnd.uniform(8.1, 17.9); y = rnd.uniform(6.8, 12.4)
            from shapely.geometry import Point
            if garden.contains(Point(x, y)): ax.add_patch(Circle((x, y), 0.03, fc="#7da567", ec="none", zorder=1.1))
        walk = box(m.PATIO_X0, 6.75, m.PATIO_X1, 7.60).union(box(11.0, 7.60, 15.0, 12.0)).intersection(m.PATIO).difference(m.stair_poly())
        shp(ax, walk, fc="#e8e3d9", ec="none", z=1); grid_in(ax, walk, 0.60, "#cfc8bb")
        garden_trees(ax)
        import furn2, plans as _pl
        cars = [f for f in m.FURN["PB"] if f["t"] == "car"]          # Rev. L: 5 autos en las posiciones del modelo (E-1 compacto)
        for f, c in zip(cars, ("#e8e6e1", "#8f1d18", "#1f3b5c", "#d9d9d6", "#2b2b2b")):
            from matplotlib.patches import Ellipse
            x, y = f["a"][:2]; L_, W_ = f.get("L", 4.60), f.get("W", 1.85)
            ax.add_patch(Ellipse((x + 0.12, y - 0.12), W_ + 0.15, L_ + 0.10, fc="k", alpha=0.15, ec="none", zorder=7.3))
            furn2.car(ax, x, y, L_, W_, "#222", color=c, zb=1.5)
        for f in m.GARDEN_ITEMS:
            if f["t"] != "shrub": _pl.FX2[f["t"]](ax, f, "#555", 0.3)
        for (x, y, s) in ((-0.6, -0.55, 5), (24.0, -0.65, 6)): tree_top(ax, x, y, 1.0, s, z=11)
    else:
        P = m.PATIO.difference(m.stair_poly().buffer(0.02))
        shp(ax, P, fc="#c4dcb0", ec="none", z=1, alpha=0.8)
        garden_trees(ax)
        txt(ax, 9.75, 7.35, "vacío sobre jardín", fs=4.6, color="#3d5a2c", style="italic")
    # sombra de muros
    wl = unary_union([m.ext_walls(level), m.int_walls(level)] + [m.col_poly(c) for c in m.COLUMNS + m.ST_COLS])
    from shapely import affinity
    shp(ax, affinity.translate(wl, 0.14, -0.14).difference(wl), fc="k", ec="none", z=3.5, alpha=0.22)
    plans.WALL_FC, plans.COL_FC = "#2e2e2e", "#111111"
    plans.draw_walls(ax, level)
    plans.draw_openings(ax, level, tags=False, ext_tags=False)
    plans.stair(ax, level); plans.draw_furniture(ax, level)
    plans.room_labels(ax, level, area=True, codes=False, npt=False, fs=5.0)
    plans.WALL_FC, plans.COL_FC = "#4a4a4a", "#111111"

def P04(pdf, level="PB", code="P-04", t="Planta de presentación — planta baja"):
    fig, fr = page(code, t, "1:75")
    ax = sax(fig, 0.55, 1.95, (-1.4, 29.0), (-1.9, 14.2), 75)
    pres_plan(ax, level)
    north(ax, 0.2, 13.4); scalebar(ax, 15.0, -1.70, L=5, step=1)
    dtitle(fr, 0.6, 1.72, 1, t.upper(), "1:75", "colores y mobiliario ilustrativos", fs=7.6)
    y = 10.45
    fr.text(13.5, y, "ACABADOS DE PISO (ilustrativo)", fontsize=6.4, fontweight="bold"); y -= 0.24
    for k, (code_, lab) in enumerate((("SOC", "Sala-comedor y pasillos: cerámica 45 × 45"), ("DOR", "Dormitorios: cerámica 45 × 45 tono madera"),
                                      ("COC", "Cocina: cerámica 45 × 45"), ("BAN", "Baños: cerámica antideslizante 30 × 30"),
                                      ("VES", "Vestíbulo y pasillo común: cerámica 45 × 45"), ("PB-PQ", "Estacionamiento: concreto escobillado"))):
        fr.add_patch(Rectangle((13.5, y - 0.07), 0.28, 0.15, fc=FLOORC[code_][0], ec="#333", lw=0.4))
        fr.text(13.88, y, lab, fontsize=5.2, va="center"); y -= 0.22
    save(pdf, fig)

def P05(pdf): P04(pdf, "N1", "P-05", "Planta de presentación — niveles 1 y 2")
