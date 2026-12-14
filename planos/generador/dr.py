"""Primitivas de dibujo para el juego de planos 11x17 (matplotlib)."""
import math, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle, Arc, RegularPolygon, PathPatch, Ellipse, FancyArrowPatch, FancyBboxPatch
from matplotlib.path import Path
from shapely.geometry import Polygon, MultiPolygon, LineString, GeometryCollection, box

import os, glob as _glob
from matplotlib import font_manager as _fm
for _f in _glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "*.ttf")): _fm.fontManager.addfont(_f)
plt.rcParams["font.family"] = ["Barlow Semi Condensed", "Liberation Sans Narrow", "DejaVu Sans"]   # Rev. M: tipografía técnica (Barlow) con respaldo para símbolos
plt.rcParams["hatch.linewidth"] = 0.25
plt.rcParams["lines.solid_joinstyle"] = "miter"; plt.rcParams["pdf.fonttype"] = 42
INK = "#16181a"; MUTE = "#8a8d90"
plt.rcParams["text.parse_math"] = False         # Rev. J: los textos con "US$" no se interpretan como fórmulas
K = 1000 / 25.4                    # pulgadas por metro a escala 1:1
PW, PH = 17.0, 11.0
PROJ = "EDIFICIO DE 5 APARTAMENTOS — MEJICANOS, SAN SALVADOR"
OWNER = "Propietario: Luis Bonilla"
DATE = "13/12/2026"
REV = "Rev. M — lote según parcela catastral 0608U180097 (262.6 m²)"
SHEETS = []                        # (code, title, scale, fn)
INDEX = {}

# ------------------------------------------------------------------ página y cajetín
REVS = [("A", "30/11/26", "Anteproyecto inicial"), ("B", "01/12/26", "Rediseño: escalera abierta"), ("C", "01/12/26", "QA/QC del anteproyecto"),
        ("D", "01/12/26", "Azotea y columnas 0.40"), ("E", "01/12/26", "Ampliación oriente, retiro 1.00"), ("F", "01/12/26", "Estructura s/ análisis sísmico"),
        ("G", "01/12/26", "Columnas 0.40 × 0.55, acabados"), ("H", "01/12/26", "Detalles estructurales, OPAMSS"), ("I", "01/12/26", "Presentación y complementos"), ("J", "02/12/26", "Coordinación, detalles y fases de obra"),
        ("K", "02/12/26", "Mobiliario y artefactos detallados"), ("L", "04/12/26", "Apto. C en PB, 5 cajones, baños A"), ("M", "13/12/26", "Lote catastral 262.6 m², sin retiros")]

# plano llave: ('lvl', 'PB'|'N1'|'N2'|'T'|'AZ') · ('fac', 'SENW') · ('cut', [(eje, valor, letra)]) · ('area', nombre) · ('lines', 'L'|'T')
KEYMAP = {"A-02": ("lvl", "PB"), "A-03": ("lvl", "N1"), "A-04": ("lvl", "N2"), "A-05": ("lvl", "PB"), "A-06": ("lvl", "T"), "A-07": ("lvl", "AZ"),
          "A-08": ("lvl", "PB"), "A-09": ("lvl", "T"), "A-10": ("fac", "S"), "A-11": ("fac", "EW"), "A-12": ("fac", "N"),
          "A-13": ("cut", [("y", 4.0, "A")]), "A-14": ("cut", [("x", 12.30, "B"), ("x", 6.0, "C")]), "A-15": ("cut", [("x", 22.60, "D"), ("y", 8.30, "E")]),
          "A-16": ("area", "stair"), "A-17": ("fac", "S"), "A-18": ("area", "banA"), "A-19": ("area", "banB"), "A-20": ("area", "coc"),
          "A-26": ("lvl", "T"), "A-28": ("area", "garden"), "A-32": ("lvl", "PB"),
          "E-02": ("lvl", "PB"), "E-03": ("lvl", "PB"), "E-04": ("lvl", "T"), "E-05": ("lvl", "AZ"), "E-07": ("area", "stair"),
          "E-09": ("lines", "L"), "E-10": ("lines", "T"), "E-13": ("lvl", "ALL"),
          "H-02": ("lvl", "PB"), "H-03": ("lvl", "T"), "H-05": ("lvl", "PB"), "H-06": ("lvl", "T"), "H-07": ("lvl", "AZ"), "H-09": ("lvl", "T"),
          "EL-02": ("lvl", "PB"), "EL-03": ("lvl", "T"), "EL-04": ("lvl", "PB"), "EL-05": ("lvl", "T"), "EL-07": ("lvl", "PB"),
          "P-02": ("fac", "S"), "P-03": ("fac", "EN"), "P-04": ("lvl", "PB"), "P-05": ("lvl", "T"),
          "G-03": ("lvl", "ALL"), "G-05": ("lvl", "T"), "A-30": ("lvl", "AZ"), "A-31": ("area", "coc"), "A-29": ("fac", "S"),
          "EL-08": ("lvl", "ALL"), "EL-09": ("lvl", "ALL"), "F-01": ("lvl", "PB"), "F-02": ("lvl", "ALL"), "F-03": ("lvl", "ALL"), "F-06": ("lvl", "T")}

def keyplan(fr, code, x0, y0, w):
    """Plano llave del edificio en el cajetín: lote, huella y zona o nivel que muestra la hoja."""
    import m
    from shapely.geometry import box as _box
    sc = w / 28.5; T = lambda p: (x0 + p[0] * sc, y0 + p[1] * sc)
    ACC = "#b3261e"
    fr.add_patch(MPoly([T(p) for p in m.LOT], closed=True, fc="none", ec="#999", lw=0.35, ls=(0, (3, 1.5))))
    spec = KEYMAP.get(code)
    fill = "#f3d9d6" if spec and spec[0] == "lvl" else "#e6e6e6"
    fr.add_patch(MPoly([T(p) for p in m.ENV], closed=True, fc=fill, ec="#333", lw=0.45))
    px = m.PATIO_X0, m.PATIO_X1
    fr.add_patch(MPoly([T(p) for p in [(px[0], m.PATIO_Y0), (px[1], m.PATIO_Y0), (px[1], m.yb(px[1])), (px[0], m.yb(px[0]))]], closed=True, fc="white", ec="#333", lw=0.35))
    if not spec: return
    k, v = spec
    if k == "lvl":
        fr.text(x0 + w * 0.5, y0 + 13.6 * sc + 0.02, {"PB": "PLANTA BAJA", "N1": "NIVEL 1", "N2": "NIVEL 2", "T": "NIVELES 1 Y 2", "AZ": "AZOTEA", "ALL": "TODO EL EDIFICIO"}[v],
                fontsize=4.2, ha="center", va="bottom", color=ACC, fontweight="bold")
    elif k == "fac":
        E = m.ENV
        segs = {"S": [E[0], E[1], E[2]], "E": [E[2], E[3]], "N": [E[3], E[4]], "W": [E[4], E[0]]}
        for f in v:
            P = [T(p) for p in segs[f]]
            fr.plot([p[0] for p in P], [p[1] for p in P], color=ACC, lw=2.0, solid_capstyle="butt")
    elif k == "cut":
        for (axn, val, letter) in v:
            if axn == "y": a, b = T((-0.6, val)), T((28.4, val))
            else: a, b = T((val, -0.6)), T((val, 13.8))
            fr.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.8, ls=(0, (4, 1.5, 1, 1.5)))
            for p in (a, b): fr.text(p[0], p[1], letter, fontsize=4.6, color=ACC, fontweight="bold", ha="center", va="center",
                                     bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec=ACC, lw=0.4))
    elif k == "area":
        g = {"stair": m.stair_poly(), "banA": _box(4.0, 6.75, 8.1, 10.5), "banB": _box(17.9, 6.75, 22.0, 10.0),
             "coc": _box(7.9, 1.0, 18.1, 6.75), "garden": _box(px[0], m.PATIO_Y0, px[1], 12.6)}[v]
        x_, y_ = g.exterior.xy if hasattr(g, "exterior") else (None, None)
        fr.add_patch(MPoly([T(p) for p in zip(x_, y_)], closed=True, fc=ACC, ec=ACC, lw=0.3, alpha=0.55))
    elif k == "lines":
        if v == "L":
            for yy in (1.15, 6.60):
                a, b = T((0.3, yy)), T((27.2, yy)); fr.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=1.1)
        else:
            for xx in (0.54, 4.0, 8.0, 11.6, 14.4, 18.0, 21.7, 24.9):
                a, b = T((xx, 1.0)), T((xx + 0.5, 12.0)); fr.plot([a[0], b[0]], [a[1], b[1]], color=ACC, lw=0.7)

BRAND = "#1c1c1c"; ACCENT = "#b3261e"
def brand_mark(fr, x, y, sz, inverse=False):
    """Rev. J: marca del proyecto — fachada abstracta (3 losas, núcleo y pérgola) en un cuadro."""
    fg, bg = ("white", BRAND) if not inverse else (BRAND, "white")
    fr.add_patch(Rectangle((x, y), sz, sz, fc=bg, ec=BRAND, lw=0.6))
    u = sz
    for k, zf in enumerate((0.15, 0.37, 0.58, 0.79)):                 # terreno + losas
        x0_ = x + u * (0.10 if k == 0 else 0.16); x1_ = x + u * (0.90 if k == 0 else 0.84)
        fr.add_patch(Rectangle((x0_, y + u * zf), x1_ - x0_, u * 0.035, fc=fg, ec="none"))
    for xf in (0.455, 0.53):                                           # núcleo de escalera (pilastras)
        fr.add_patch(Rectangle((x + u * xf, y + u * 0.15), u * 0.035, u * 0.675, fc=fg, ec="none"))
    for xf in (0.20, 0.30, 0.66, 0.76):                                # ventanas
        for zf in (0.43, 0.64):
            fr.add_patch(Rectangle((x + u * xf, y + u * zf), u * 0.075, u * 0.09, fc=fg, ec="none", alpha=0.55))
    fr.add_patch(Rectangle((x + u * 0.62, y + u * 0.86), u * 0.22, u * 0.03, fc=ACCENT, ec="none"))   # pérgola
    for xf in (0.63, 0.81): fr.add_patch(Rectangle((x + u * xf, y + u * 0.79), u * 0.02, u * 0.08, fc=ACCENT, ec="none"))

def _cap(fr, x, y, t, **kw):
    """Rótulo pequeño de campo del cajetín (versalitas espaciadas)."""
    return fr.text(x, y, " ".join(t) if len(t) < 14 else t, fontsize=4.6, color=MUTE, fontweight="medium", va="center", **kw)

def page(code, title, scale="Indicada"):
    fig = plt.figure(figsize=(PW, PH)); fig._code = code; fig._title = title
    fr = fig.add_axes([0, 0, 1, 1]); fr.axis("off"); fr.set_xlim(0, PW); fr.set_ylim(0, PH); fr._frame = True
    y0, h = 0.3, 1.0
    xs = [0.35, 5.3, 8.6, 10.55, 14.5, PW - 0.35]
    # Rev. M: cajetín con banda de marca, rótulos de campo y franja de acento sobre el número de hoja
    fr.add_patch(Rectangle((0.35, y0), 0.86, h, fc=BRAND, ec="none"))
    fr.add_patch(Rectangle((xs[4], y0 + h - 0.045), xs[5] - xs[4], 0.045, fc=ACCENT, ec="none"))
    fr.add_patch(Rectangle((0.35, 0.3), PW - 0.7, PH - 0.6, fill=False, lw=1.3, ec=INK))
    fr.plot([0.35, PW - 0.35], [y0 + h, y0 + h], color=INK, lw=0.9)
    for x in xs[1:-1]: fr.plot([x, x], [y0, y0 + h], color=INK, lw=0.45)
    brand_mark(fr, 0.47, 0.49, 0.62)
    fr.text(1.36, 1.10, PROJ, fontsize=8.6, fontweight="bold", va="center", color=INK); fr.text(1.36, 0.91, OWNER, fontsize=6.8, va="center", color="#333")
    fr.text(1.36, 0.745, "Lote 262.6 m² · 5 apartamentos (4 de 2 dormitorios y 1 de 1 dormitorio) · PB con 5 estacionamientos + 2 niveles", fontsize=5.9, va="center", color="#333")
    fr.plot([1.36, 5.16], [0.635, 0.635], color="#cfcfcf", lw=0.35)
    fr.text(1.36, 0.485, "ANTEPROYECTO — no apto para construcción sin revisión, cálculo y firma de\narquitecto e ingenieros responsables, y sin aprobación de OPAMSS.", fontsize=5.5, color=ACCENT, va="center", linespacing=1.15)
    _cap(fr, 5.45, 1.16, "CONTENIDO")
    fr.text(5.45, 0.74, "\n".join(textwrap.wrap(title, 34)), fontsize=8.0, fontweight="semibold", va="center", linespacing=1.15, color=INK)
    _cap(fr, 8.75, 1.16, "ESCALA"); t_ = fr.text(8.75, 0.84, scale, fontsize=9, va="center", fontweight="semibold", color=INK); t_._scale_txt = True
    t_ = fr.text(8.75, 0.50, "Formato 11 × 17 in (tabloide).\nCotas en metros.", fontsize=5.4, color="#555", va="center", linespacing=1.15); t_._fmt_txt = True
    # cuadro de revisiones (dos columnas) y fecha
    _cap(fr, 10.7, 1.16, "REVISIONES"); fr.text(14.38, 1.16, f"FECHA  {DATE}", fontsize=5.4, color="#333", ha="right", va="center", fontweight="medium")
    for k, (r, f, t) in enumerate(REVS):
        col, row = divmod(k, 7)
        x = 10.7 + col * 1.92; y = 1.00 - row * 0.102
        cur = (k == len(REVS) - 1)
        if cur: fr.add_patch(Rectangle((x - 0.04, y - 0.046), 1.84, 0.092, fc="#f6e7e5", ec="none"))
        fr.text(x, y, r, fontsize=4.9, fontweight="bold", va="center", color=ACCENT if cur else INK)
        fr.text(x + 0.13, y, f"{f} · {t}", fontsize=4.6, va="center", color=INK if cur else "#444", fontweight="semibold" if cur else "normal")
    fr.plot([12.58, 12.58], [0.36, 1.06], color="#cfcfcf", lw=0.35)
    _cap(fr, 14.65, 1.16, "HOJA")
    keyplan(fr, code, 14.62, 0.37, 0.92)
    fr.text(16.5, 0.63, code, fontsize=18, fontweight="bold", ha="right", va="center", color=INK)
    n = [s[0] for s in SHEETS].index(code) + 1 if code in [s[0] for s in SHEETS] else 0
    fr.text(16.5, 1.16, f"{n} / {len(SHEETS)}", fontsize=6.6, ha="right", va="center", color="#333", fontweight="medium")
    return fig, fr

def sax(fig, x0, y0, xlim, ylim, scale):
    """Ejes en metros con escala real 1:scale, esquina inferior izquierda en (x0, y0) pulgadas."""
    k = K / scale
    w, h = abs(xlim[1] - xlim[0]) * k, abs(ylim[1] - ylim[0]) * k
    ax = fig.add_axes([x0 / PW, y0 / PH, w / PW, h / PH]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    ax._scale = scale; ax._clip = True
    return ax

def size_in(xlim, ylim, scale):
    k = K / scale; return (xlim[1] - xlim[0]) * k, (ylim[1] - ylim[0]) * k

def heading(fr, x, y, t, sub=None, fs=9):
    t1 = fr.text(x, y, t, fontsize=fs, fontweight="bold")
    ln, = fr.plot([x, x + 0.075 * len(t) * fs / 9], [y - 0.06, y - 0.06], color="k", lw=0.8)
    fr.figure.__dict__.setdefault("_ul", []).append((t1, ln, x, 0.0))
    if sub: fr.text(x, y - 0.24, sub, fontsize=6.3, color="#333")

def title_under(fr, ax, t, sub=None, dx=0.0, dy=0.32, fs=8.5):
    bb = ax.get_position()
    x = bb.x0 * PW + dx; y = bb.y0 * PH - dy
    n0, l0, t0 = len(fr.patches), len(fr.lines), len(fr.texts)
    fr.figure.__dict__.setdefault("_tu", []).append((fr, x, y, n0, l0, t0))
    t1 = fr.text(x, y, t, fontsize=fs, fontweight="bold", va="center")
    ln, = fr.plot([x, x + 0.07 * len(t) * fs / 9], [y - 0.1, y - 0.1], color="k", lw=0.7)
    fr.figure.__dict__.setdefault("_ul", []).append((t1, ln, x, 0.0))
    if sub: fr.text(x, y - 0.24, sub, fontsize=6.0, color="#333", va="center")

def notes(fr, x, y, items, fs=6.0, width=None, dy=None, lh=1.32):
    """Bloque de notas con ajuste de línea; devuelve la y final."""
    dy = dy or fs / 72 * lh
    for t in items:
        lines = textwrap.wrap(t, width) if width else [t]
        for i, ln in enumerate(lines):
            fr.text(x + (0.12 if i and t[:2] in ("• ", "- ") else 0) + (0.12 if i and t[:1].isdigit() else 0), y, ln, fontsize=fs, va="top")
            y -= dy
        y -= dy * 0.25
    return y

# ------------------------------------------------------------------ geometría → parches
def shp(ax, g, fc="none", ec="k", lw=0.5, hatch=None, z=2, alpha=1.0, ls="-"):
    if g is None or g.is_empty: return
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        for gg in g.geoms: shp(ax, gg, fc, ec, lw, hatch, z, alpha, ls)
        return
    if g.geom_type != "Polygon": return
    verts, codes = [], []
    for ring in [g.exterior] + list(g.interiors):
        c = list(ring.coords); verts += c; codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z, alpha=alpha, ls=ls))

def line(ax, pts, c="k", lw=0.5, ls="-", z=3, **kw):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, ls=ls, zorder=z, solid_capstyle="butt", **kw)

def rect(ax, x0, y0, x1, y1, fc="none", ec="k", lw=0.5, z=3, ls="-", hatch=None, alpha=1):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls, hatch=hatch, alpha=alpha))

def txt(ax, x, y, t, fs=5.5, ha="center", va="center", z=9, rot=0, bold=False, color="k", bg=None, style="normal"):
    kw = dict(fontsize=fs, ha=ha, va=va, zorder=z, rotation=rot, color=color, fontweight="bold" if bold else "normal", style=style)
    if bg: kw["bbox"] = dict(fc=bg, ec="none", pad=0.4, alpha=0.92)
    ax.text(x, y, t, **kw)

# ------------------------------------------------------------------ cotas
def dim(ax, p, q, off, txt_=None, fs=4.6, ext=True, rot=None, prec=2, z=6, col="k", ext_from=None):
    (x1, y1), (x2, y2) = p, q
    L_ = math.hypot(x2 - x1, y2 - y1)
    if L_ < 1e-6: return
    ux, uy = (x2 - x1) / L_, (y2 - y1) / L_; nx, ny = -uy, ux
    a = (x1 + nx * off, y1 + ny * off); b = (x2 + nx * off, y2 + ny * off)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=col, lw=0.35, zorder=z)
    k_ = min(1.0, getattr(ax, "_scale", 75) / 75)          # marcas de tamaño constante en el papel
    if ext and abs(off) > 0.05 * k_:
        s = 1 if off > 0 else -1
        for (px, py), (qx, qy) in ((p, a), (q, b)):
            ax.plot([px + nx * 0.08 * k_ * s, qx + nx * 0.1 * k_ * s], [py + ny * 0.08 * k_ * s, qy + ny * 0.1 * k_ * s], color=col, lw=0.25, zorder=z)
    for (cx, cy) in (a, b):
        t_ = 0.07 * k_
        ax.plot([cx - (ux + nx) * t_, cx + (ux + nx) * t_], [cy - (uy + ny) * t_, cy + (uy + ny) * t_], color=col, lw=0.6, zorder=z)
    t = txt_ if txt_ is not None else f"{L_:.{prec}f}"
    ang = math.degrees(math.atan2(uy, ux)) if rot is None else rot
    if ang > 90.1 or ang < -89.9: ang += 180
    sc = getattr(ax, "_scale", 75) / 75
    ax.text((a[0] + b[0]) / 2 + nx * 0.12 * sc, (a[1] + b[1]) / 2 + ny * 0.12 * sc, t, fontsize=fs, ha="center", va="center", rotation=ang, zorder=z + 1,
            color=col, bbox=dict(fc="white", ec="none", pad=0.12, alpha=0.85))

def chainx(ax, xs, y, fs=4.4, y_from=None, **kw):
    xs = sorted(xs)
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a > 1e-3: dim(ax, (a, y), (b, y), 0, fs=fs, ext=False, **kw)
    if y_from is not None:
        for x in xs: ax.plot([x, x], [y_from, y], color="k", lw=0.2, zorder=5)

def chainy(ax, ys, x, fs=4.4, x_from=None, **kw):
    ys = sorted(ys)
    for a, b in zip(ys[:-1], ys[1:]):
        if b - a > 1e-3: dim(ax, (x, a), (x, b), 0, fs=fs, ext=False, **kw)
    if x_from is not None:
        for y in ys: ax.plot([x_from, x], [y, y], color="k", lw=0.2, zorder=5)

# ------------------------------------------------------------------ símbolos
def grid(ax, xs, ys, xlab, ylab, ylo, yhi, xlo, xhi, r=0.24, fs=5.5, both=False):
    for x, t in zip(xs, xlab):
        ax.plot([x, x], [ylo, yhi], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
        for yy in ([yhi + r] + ([ylo - r] if both else [])):
            ax.add_patch(Circle((x, yy), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(x, yy, t, fontsize=fs, ha="center", va="center", zorder=9)
    for y, t in zip(ys, ylab):
        ax.plot([xlo, xhi], [y, y], color="#888", lw=0.25, ls=(0, (12, 3, 2, 3)), zorder=1)
        for xx in ([xlo - r] + ([xhi + r] if both else [])):
            ax.add_patch(Circle((xx, y), r, fc="white", ec="k", lw=0.5, zorder=8)); ax.text(xx, y, t, fontsize=fs, ha="center", va="center", zorder=9)

def north(ax, x, y, r=0.45):
    """Rev. M: norte con aguja partida (mitad llena, mitad vacía) dentro de un círculo fino."""
    ax.add_patch(Circle((x, y), r, fc="white", ec=INK, lw=0.45, zorder=8))
    tip, tail, wl, wr = (x, y + r * 0.92), (x, y - r * 0.30), (x - r * 0.42, y - r * 0.62), (x + r * 0.42, y - r * 0.62)
    ax.add_patch(MPoly([tip, wl, tail], fc=INK, ec=INK, lw=0.35, zorder=8.1, joinstyle="miter"))
    ax.add_patch(MPoly([tip, wr, tail], fc="white", ec=INK, lw=0.35, zorder=8.1, joinstyle="miter"))
    ax.text(x, y + r + 0.20, "N", fontsize=7, ha="center", fontweight="bold", zorder=8, color=INK)

def tagv(ax, x, y, t, r=0.25, fs=3.9):
    ax.add_patch(RegularPolygon((x, y), 6, radius=r, fc="white", ec="k", lw=0.45, zorder=10))
    ax.text(x, y, t.replace("V-", "V"), fontsize=fs, ha="center", va="center", zorder=11)

def tagp(ax, x, y, t, r=0.23, fs=3.9):
    ax.add_patch(Circle((x, y), r, fc="white", ec="k", lw=0.45, zorder=10))
    ax.text(x, y, t.replace("P-", "P").replace("R-", "R").replace("RJ-", "RJ"), fontsize=fs, ha="center", va="center", zorder=11)

def lvl_plan(ax, x, y, t, fs=4.6):
    ax.add_patch(Rectangle((x - 0.42, y - 0.13), 0.84, 0.26, fc="white", ec="k", lw=0.4, zorder=9))
    ax.text(x, y, t, fontsize=fs, ha="center", va="center", zorder=10)

def lvl_elev(ax, x, z, t, side="R", fs=5.0, L=0.9):
    """Rev. M: marca de nivel — la línea queda en la cota y el triángulo (medio lleno) se apoya en ella."""
    sgn = 1 if side == "R" else -1
    ax.plot([x - sgn * 0.16, x + sgn * L], [z, z], color=INK, lw=0.4, zorder=9)
    ax.add_patch(MPoly([(x, z), (x - 0.12, z + 0.19), (x + 0.12, z + 0.19)], fc="white", ec=INK, lw=0.4, zorder=9))
    ax.add_patch(MPoly([(x, z), (x - 0.12, z + 0.19), (x, z + 0.19)], fc=INK, ec=INK, lw=0.2, zorder=9.1))
    xl = ax.get_xlim(); vis = sgn * (-1 if xl[0] > xl[1] else 1)                       # eje invertido (vistas desde el norte o el poniente)
    t_ = ax.text(x + sgn * 0.20, z + 0.045, t, fontsize=fs, ha="left" if vis > 0 else "right", va="bottom", zorder=9, color=INK); t_._noclip = True

def cutmark(ax, p, q, label, sheet, look=(0, 1), r=0.3, fs=6, ends=1.1):
    """Línea de corte (delgada en el recorrido, gruesa en los extremos) con burbujas y flechas de vista."""
    ax.plot([p[0], q[0]], [p[1], q[1]], color="#777", lw=0.25, ls=(0, (14, 3, 2, 3)), zorder=12)
    L_ = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / L_, (q[1] - p[1]) / L_
    for (x, y), s in ((p, 1), (q, -1)):
        ax.plot([x + ux * r * s, x + ux * (r + ends) * s], [y + uy * r * s, y + uy * (r + ends) * s], color="k", lw=1.1, zorder=12, solid_capstyle="butt")
    for (x, y) in (p, q):
        ax.add_patch(Circle((x, y), r, fc="white", ec="k", lw=0.6, zorder=13))
        ax.plot([x - r, x + r], [y, y], color="k", lw=0.4, zorder=14)
        ax.text(x, y + r * 0.45, label, fontsize=fs, ha="center", va="center", zorder=14, fontweight="bold")
        ax.text(x, y - r * 0.48, sheet, fontsize=fs * 0.62, ha="center", va="center", zorder=14)
        ax.add_patch(MPoly([(x + look[0] * r * 2.2, y + look[1] * r * 2.2), (x - look[1] * r * 0.9 + look[0] * r, y + look[0] * r * 0.9 + look[1] * r),
                            (x + look[1] * r * 0.9 + look[0] * r, y - look[0] * r * 0.9 + look[1] * r)], fc="k", zorder=13))

def elevmark(ax, x, y, label, sheet, look=(0, -1), r=0.3, fs=6):
    ax.add_patch(Circle((x, y), r, fc="white", ec="k", lw=0.6, zorder=13))
    ax.plot([x - r, x + r], [y, y], color="k", lw=0.4, zorder=14)
    ax.text(x, y + r * 0.45, label, fontsize=fs, ha="center", va="center", zorder=14, fontweight="bold")
    ax.text(x, y - r * 0.48, sheet, fontsize=fs * 0.62, ha="center", va="center", zorder=14)
    ax.add_patch(MPoly([(x + look[0] * r * 2.0, y + look[1] * r * 2.0), (x - look[1] * r * 0.95 + look[0] * r * 0.7, y + look[0] * r * 0.95 + look[1] * r * 0.7),
                        (x + look[1] * r * 0.95 + look[0] * r * 0.7, y - look[0] * r * 0.95 + look[1] * r * 0.7)], fc="k", zorder=13))

def detbubble(ax, x, y, num, sheet, r=0.3, fs=6):
    ax.add_patch(Circle((x, y), r, fc="white", ec="k", lw=0.6, zorder=13))
    ax.plot([x - r, x + r], [y, y], color="k", lw=0.4, zorder=14)
    ax.text(x, y + r * 0.45, num, fontsize=fs, ha="center", va="center", zorder=14, fontweight="bold")
    ax.text(x, y - r * 0.48, sheet, fontsize=fs * 0.62, ha="center", va="center", zorder=14)

def _group(fr, x, y, n0, l0, t0):
    """Registra los artistas recién creados en fr como un grupo de título (se mueve con su dibujo en formato OPAMSS)."""
    g = dict(x=x, y=y, art=fr.patches[n0:] + fr.lines[l0:] + fr.texts[t0:])
    fr.figure.__dict__.setdefault("_dtitles", []).append(g)

def dtitle(fr, x, y, num, t, scale, sub=None, fs=8.0):
    """Título de dibujo con burbuja (estilo estándar): número / título / escala."""
    n0, l0, t0 = len(fr.patches), len(fr.lines), len(fr.texts)
    fr.add_patch(Circle((x + 0.17, y), 0.17, fc=BRAND, ec=BRAND, lw=0.7))
    fr.text(x + 0.17, y, str(num), fontsize=7.4, ha="center", va="center", fontweight="bold", color="white")
    t1 = fr.text(x + 0.42, y + 0.03, t, fontsize=fs, fontweight="bold", va="center")
    w = 0.068 * len(t) * fs / 9 + 0.3
    ln, = fr.plot([x + 0.38, x + 0.42 + w], [y - 0.1, y - 0.1], color="k", lw=0.8)
    fr.figure.__dict__.setdefault("_ul", []).append((t1, ln, x + 0.42, 0.10))
    fr.text(x + 0.42, y - 0.22, f"ESC. {scale}" + (f" · {sub}" if sub else ""), fontsize=5.8, va="center", color="#555")
    _group(fr, x, y, n0, l0, t0)

def scalebar(ax, x, y, L=5.0, step=1.0, h=0.12, fs=4.5):
    """Rev. M: escala gráfica de dos filas alternadas, con el primer tramo subdividido."""
    n = int(round(L / step)); hh = h * 0.7; h = hh * 2
    for i in range(n):
        for r_ in (0, 1):
            ax.add_patch(Rectangle((x + i * step, y + r_ * hh), step, hh, fc=INK if (i + r_) % 2 == 0 else "white", ec=INK, lw=0.3, zorder=8))
    for j in range(1, 4): ax.plot([x + j * step / 4] * 2, [y, y + h], color="white" if j % 2 else INK, lw=0.0, zorder=8)
    for i in range(n + 1):
        ax.plot([x + i * step] * 2, [y + h, y + h + 0.05], color=INK, lw=0.3, zorder=8)
        ax.text(x + i * step, y + h + 0.08, f"{i * step:g}", fontsize=fs, ha="center", va="bottom", zorder=8, color=INK)
    ax.text(x + L + 0.2, y + h / 2, "m", fontsize=fs, va="center", zorder=8, color=INK)

def table(fr, x, y, widths, rows, fs=5.6, rh=0.17, head=1, headfc="#e4e4e4", wrap=None, align=None, bold_rows=()):
    dark = headfc == "#e4e4e4"                              # Rev. M: encabezado oscuro con texto blanco, filas con líneas finas y marco exterior
    if dark: headfc = "#2a2e33"
    """Tabla en coordenadas de página (pulgadas). rows: listas de celdas. Devuelve y inferior."""
    W = sum(widths); yy = y
    reg = fr.figure.__dict__.setdefault("_tables", [])
    tid = len(reg); reg.append(dict(x0=x, x1=x + W, y1=y, y0=None, cells=[]))
    for ri, r in enumerate(rows):
        cells = [str(c) for c in r]
        lines = [textwrap.wrap(c, wrap[i]) if (wrap and wrap[i]) else [c] for i, c in enumerate(cells)]
        n = max(len(l) or 1 for l in lines); h = rh * max(1, n) * (1 if n == 1 else 0.82) + (0 if n == 1 else rh * 0.18)
        fc = headfc if ri < head else ("#eceae6" if ri in bold_rows else ("#f8f7f5" if (ri - head) % 2 else "white"))
        fr.add_patch(Rectangle((x, yy - h), W, h, fc=fc, ec="#8f8f8f", lw=0.25))
        xx = x
        for ci, w in enumerate(widths):
            if ci: fr.plot([xx, xx], [yy - h, yy], color="#6a6e73" if (dark and ri < head) else "#b4b4b4", lw=0.25)
            al = (align[ci] if align else "l")
            tx = xx + 0.04 if al == "l" else (xx + w / 2 if al == "c" else xx + w - 0.04)
            for li, ln in enumerate(lines[ci] or [""]):
                t_ = fr.text(tx, yy - h / 2 + ((len(lines[ci]) - 1) / 2 - li) * rh * 0.82, ln, fontsize=fs, va="center",
                        ha={"l": "left", "c": "center", "r": "right"}[al], fontweight="semibold" if (ri < head or ri in bold_rows) else "normal",
                        color="white" if (dark and ri < head) else INK)
                t_._table = tid; reg[tid]["cells"].append((t_, xx, xx + w))
            xx += w
        yy -= h
    reg[tid]["y0"] = yy
    fr.add_patch(Rectangle((x, yy), W, y - yy, fill=False, ec=INK, lw=0.55))
    return yy

def hatch_earth(ax, x0, x1, z, d=0.35, fs=None):
    rect(ax, x0, z - d, x1, z, fc="none", ec="none", hatch="////", z=1)
    line(ax, [(x0, z), (x1, z)], lw=0.8)

def arrow(ax, p, q, lw=0.5, c="k", hw=0.12, z=9):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle=f"-|>,head_width={hw},head_length={hw*2.2}", lw=lw, color=c, shrinkA=0, shrinkB=0), zorder=z)

def leader(ax, p, q, t, fs=4.8, ha="left", z=10, c="k"):
    ax.annotate(t, xy=p, xytext=q, fontsize=fs, ha=ha, va="center", zorder=z, color=c,
                arrowprops=dict(arrowstyle="-", lw=0.3, color=c, shrinkA=1.5, shrinkB=0),
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.82))          # Rev. M: texto de guía con fondo para leerse sobre achurados
    ax.add_patch(Circle(p, 0.011 * getattr(ax, "_scale", 75) / 25, fc=c, ec=c, zorder=z))   # Rev. J: punto de guía más fino

def clip_all(ax):
    for t in ax.texts: t.set_clip_on(not getattr(t, "_noclip", False))
    for a in ax.patches: a.set_clip_on(True)
    for l in ax.lines: l.set_clip_on(True)

ISSUES = []
CHECK = {"on": False}

def check_fig(fig, code):
    r = fig.canvas.get_renderer(); dpi = fig.dpi
    boxes = []
    for ax in fig.axes:
        is_frame = (ax is fig.axes[0])
        axbb = ax.get_window_extent(r)
        for t in ax.texts:
            s = t.get_text()
            if not t.get_visible() or not s.strip(): continue
            from matplotlib.text import Text as _T, Annotation as _A
            bb = _T.get_window_extent(t, r) if isinstance(t, _A) else t.get_window_extent(r)   # Rev. J: sin la línea guía
            if t.get_clip_on() and not is_frame:
                cx, cy = (bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2
                if not (axbb.x0 <= cx <= axbb.x1 and axbb.y0 <= cy <= axbb.y1): continue
            x0, y0, x1, y1 = bb.x0 / dpi, bb.y0 / dpi, bb.x1 / dpi, bb.y1 / dpi
            if x0 < 0.36 or x1 > 16.64 or y1 > 10.69 or (not is_frame and y0 < 1.30): ISSUES.append((code, "fuera de marco", s[:40], round(x0, 2), round(y0, 2)))
            boxes.append((x0, y0, x1, y1, s, is_frame))
    n = 0
    for i in range(len(boxes)):
        a = boxes[i]
        for j in range(i + 1, len(boxes)):
            b = boxes[j]
            ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3], b[3]) - max(a[1], b[1])
            if ix > 0.02 and iy > 0.02:
                sm = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
                if ix * iy > 0.30 * sm:
                    n += 1
                    if n <= 12: ISSUES.append((code, "textos superpuestos", a[4][:28] + " | " + b[4][:28], round(a[0], 2), round(a[1], 2)))
    if n > 12: ISSUES.append((code, f"... {n} superposiciones en total", "", 0, 0))
    # celdas: el texto no debe salirse de su columna
    fr = fig.axes[0]
    def inch(bb): return bb.x0 / dpi, bb.y0 / dpi, bb.x1 / dpi, bb.y1 / dpi
    def to_in(ax, x, y):
        X, Y = ax.transData.transform((x, y)); return X / dpi, Y / dpi
    for T in getattr(fig, "_tables", []):
        for t_, cx0, cx1 in T["cells"]:
            if not t_.get_text().strip(): continue
            x0, y0, x1, y1 = inch(t_.get_window_extent(r))
            a0, _ = to_in(fr, cx0, 0); a1, _ = to_in(fr, cx1, 0)
            if x0 < a0 - 0.005 or x1 > a1 + 0.005: ISSUES.append((code, "texto excede su celda", t_.get_text()[:40], round(x0, 2), round(y0, 2)))
    # textos ajenos encima de una tabla
    for T in getattr(fig, "_tables", []):
        if T["y0"] is None: continue
        X0, Y1 = to_in(fr, T["x0"], T["y1"]); X1, Y0 = to_in(fr, T["x1"], T["y0"])
        for ax in fig.axes:
            for t in ax.texts:
                if getattr(t, "_table", None) is not None or not t.get_visible() or not t.get_text().strip(): continue
                x0, y0, x1, y1 = inch(t.get_window_extent(r))
                ix = min(x1, X1) - max(x0, X0); iy = min(y1, Y1) - max(y0, Y0)
                if ix > 0.01 and iy > 0.01: ISSUES.append((code, "texto sobre una tabla", t.get_text()[:40], round(x0, 2), round(y0, 2)))
    # superposición pequeña pero real entre textos (> 0.004 in²), además del criterio del 30 %
    m2 = 0
    for i in range(len(boxes)):
        a = boxes[i]
        for j in range(i + 1, len(boxes)):
            b = boxes[j]
            ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3], b[3]) - max(a[1], b[1])
            if ix > 0.03 and iy > 0.03 and ix * iy > 0.004:
                sm = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
                if ix * iy <= 0.30 * sm:
                    m2 += 1
                    if m2 <= 12: ISSUES.append((code, "textos rozan", a[4][:28] + " | " + b[4][:28], round(a[0], 2), round(a[1], 2)))

# ------------------------------------------------------------------ formato OPAMSS (Rev. H)
# Hoja de 22 × 40 in (0.56 × 1.02 m): el contenido tabloide se amplía ×2 en las 34 in de la izquierda y cada dibujo
# se lleva a la escala normalizada inmediata (1:75 → 1:50, 1:25 → 1:20, ...); la franja derecha lleva el cuadro de
# profesionales y el espacio de sellos de 0.25 (alto) × 0.15 m (ancho) en la esquina inferior derecha.
OPAMSS = {"on": False, "W": 40.0, "H": 22.0, "F": 2.0}
STD_SCALES = (1, 2, 5, 10, 20, 25, 50, 75, 100, 125, 200, 250, 500, 1000)
ROLES = [("DISEÑO ARQUITECTÓNICO", "Arquitecto"), ("DISEÑO ESTRUCTURAL", "Ingeniero civil"), ("DISEÑO HIDROSANITARIO", "Ingeniero civil"),
         ("DISEÑO ELÉCTRICO", "Ingeniero electricista"), ("DIRECCIÓN TÉCNICA DE OBRA", "Profesional responsable"), ("PROPIETARIO", "Luis Bonilla")]

def std_scale(n):
    return next(s_ for s_ in STD_SCALES if s_ >= n / OPAMSS["F"] - 1e-9)

def _scale_objs(ax, ft, fl):
    from matplotlib.text import Text, Annotation
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from matplotlib.collections import Collection
    seen = set()
    for o in ax.findobj(include_self=False):
        if id(o) in seen: continue
        seen.add(id(o))
        if isinstance(o, Text):
            o.set_fontsize(o.get_fontsize() * ft)
            if isinstance(o, Annotation) and getattr(o, "arrow_patch", None) is not None:
                ap = o.arrow_patch; seen.add(id(ap))
                ap.set_linewidth(ap.get_linewidth() * fl); ap.set_mutation_scale(ap.get_mutation_scale() * ft)
        elif isinstance(o, Line2D):
            o.set_linewidth(o.get_linewidth() * fl); o.set_markersize(o.get_markersize() * ft); o.set_markeredgewidth(o.get_markeredgewidth() * fl)
        elif isinstance(o, Patch):
            o.set_linewidth(o.get_linewidth() * fl)
        elif isinstance(o, Collection):
            o.set_linewidths([w * fl for w in o.get_linewidths()])

def _remap_scale_text(t):
    import re
    def rep(mo): return f"1:{std_scale(float(mo.group(1))):g}" if float(mo.group(1)) >= 5 else mo.group(0)
    return re.sub(r"1:(\d+(?:\.\d+)?)", rep, t)

def to_opamss(fig):
    F, W, H = OPAMSS["F"], OPAMSS["W"], OPAMSS["H"]
    old = [(ax, ax.get_position()) for ax in fig.axes]
    for (fr_, x_, y_, n0, l0, t0) in getattr(fig, "_tu", []):      # títulos bajo dibujo (title_under) ya completos
        art = fr_.patches[n0:n0 + 0] + fr_.lines[l0:l0 + 1] + fr_.texts[t0:t0 + 2]
        fig.__dict__.setdefault("_dtitles", []).append(dict(x=x_, y=y_ + 0.32, art=art))
    moves = []
    fig.set_size_inches(W, H)
    for ax, p in old:
        x, y, w, h = p.x0 * PW * F, p.y0 * PH * F, p.width * PW * F, p.height * PH * F
        if getattr(ax, "_frame", False):
            ax.set_position([0, 0, PW * F / W, 1]); _scale_objs(ax, F, F)
            for t in ax.texts:
                s_ = t.get_text()
                if getattr(t, "_fmt_txt", False): t.set_text("Formato 22 × 40 in (0.56 × 1.02 m),\nmódulo OPAMSS. Cotas en metros.")
                elif getattr(t, "_scale_txt", False) or "ESC." in s_: t.set_text(_remap_scale_text(s_))
            continue
        sh = getattr(ax, "_scale", None)
        if sh:
            sv = getattr(ax, "_scale_v", sh)
            fx = (sh / F) / std_scale(sh); fy = (sv / F) / std_scale(sv)
            nx, ny = x + w * (1 - fx) / 2, y + h * (1 - fy) / 2
            ax.set_position([nx / W, ny / H, w * fx / W, h * fy / H])
            _scale_objs(ax, F * min(fx, fy), 1.5 * min(fx, fy))
            moves.append((p.x0 * PW, p.y0 * PH, p.width * PW, (nx - x) / F, (ny - y) / F))
        else:
            ax.set_position([x / W, y / H, w / W, h / H]); _scale_objs(ax, F, F)
    # títulos de dibujo: se trasladan con el dibujo al que pertenecen (el más cercano bajo su esquina inferior izquierda)
    for g in getattr(fig, "_dtitles", []):
        best = None
        for (ax0, ay0, aw, ddx, ddy) in moves:
            if ay0 - 0.8 <= g["y"] <= ay0 + 0.35 and ax0 - 0.6 <= g["x"] <= ax0 + min(0.8, aw):
                d = abs(g["y"] - ay0) + abs(g["x"] - ax0)
                if best is None or d < best[0]: best = (d, ddx, ddy)
        if not best: continue
        _, ddx, ddy = best
        for a in g["art"]:
            if hasattr(a, "get_position") and hasattr(a, "set_position") and not isinstance(a, Circle):
                px, py = a.get_position(); a.set_position((px + ddx, py + ddy))
            elif isinstance(a, Circle):
                cx, cy = a.center; a.center = (cx + ddx, cy + ddy)
            elif hasattr(a, "get_xdata"):
                a.set_xdata([v + ddx for v in a.get_xdata()]); a.set_ydata([v + ddy for v in a.get_ydata()])
    # franja derecha: cuadro de profesionales y espacio de sellos
    x0 = (PW - 0.35) * F; x1 = W - 0.35 * F; yb, yt = 0.3 * F, H - 0.3 * F
    st = fig.add_axes([x0 / W, 0, (W - x0) / W, 1]); st.axis("off"); st.set_xlim(x0, W); st.set_ylim(0, H)
    st.add_patch(Rectangle((x0, yb), x1 - x0, yt - yb, fill=False, lw=2.4))
    sw, sh_ = 0.15 / 0.0254, 0.25 / 0.0254                  # 0.15 m de ancho × 0.25 m de alto
    st.add_patch(Rectangle((x1 - sw, yb), sw, sh_, fill=False, lw=1.6))
    st.text(x1 - sw / 2, yb + sh_ - 0.35, "ESPACIO PARA SELLOS", fontsize=13, ha="center", va="top", fontweight="bold")
    st.text(x1 - sw / 2, yb + sh_ - 0.75, "OPAMSS / alcaldía — 0.25 × 0.15 m", fontsize=10, ha="center", va="top", color="#555")
    ytop = yt - 0.15; st.text(x0 + 0.2, ytop - 0.25, "CUADRO DE PROFESIONALES", fontsize=14, fontweight="bold", va="top")
    st.text(x0 + 0.2, ytop - 0.68, "Nombre, número de registro, firma y sello de cada responsable", fontsize=9, va="top", color="#444")
    y = ytop - 1.05; hb = (y - (yb + sh_) - 0.25) / len(ROLES); bw = x1 - x0 - 0.3; sq = hb - 0.30
    for k, (role, prof) in enumerate(ROLES):
        yy = y - k * hb; xb = x0 + 0.15
        st.add_patch(Rectangle((xb, yy - hb + 0.08), bw, hb - 0.08, fill=False, lw=1.0))
        st.add_patch(Rectangle((xb + bw - sq - 0.12, yy - hb + 0.18), sq, sq - 0.02, fill=False, lw=0.6, ls=(0, (4, 2)), ec="#666"))
        st.text(xb + bw - sq / 2 - 0.12, yy - hb + 0.18 + sq / 2, "firma\ny sello", fontsize=8, ha="center", va="center", color="#999")
        st.text(xb + 0.15, yy - 0.15, role, fontsize=10, fontweight="bold", va="top")
        st.text(xb + 0.15, yy - 0.46, prof, fontsize=8.5, va="top", color="#555")
        for j, lab in enumerate(("Nombre:", "Registro No.:")):
            ly = yy - 0.98 - j * 0.40
            st.text(xb + 0.15, ly, lab, fontsize=8.5, va="bottom")
            st.plot([xb + 1.15, xb + bw - sq - 0.25], [ly - 0.03, ly - 0.03], color="k", lw=0.6)

def fix_underlines(fig):
    """Rev. J: el subrayado de cada título se ajusta al ancho real del texto (tipografía condensada)."""
    r = fig.canvas.get_renderer()
    for t, ln, x0, pad in getattr(fig, "_ul", []):
        w = t.get_window_extent(r).width / fig.dpi
        xd = list(ln.get_xdata()); ln.set_xdata([xd[0], x0 + w + pad])

def _is_none(c): return c is None or (len(c) == 4 and c[3] == 0)
def soften_hatches(fig):
    """Rev. M: achurados en gris suave (el contorno queda negro); terreno natural con tinte tierra; bloque en tono cálido."""
    from matplotlib.colors import to_hex
    for ax in fig.axes:
        for p in ax.patches:
            h = p.get_hatch()
            if not h: continue
            fc, ec = p.get_facecolor(), p.get_edgecolor()
            p.set_hatch_linewidth(0.22)
            if _is_none(fc) and (_is_none(ec) or p.get_linewidth() == 0) and "/" in h and to_hex(ec) in ("#000000",):
                p.set_facecolor("#f1eadc"); p.set_hatchcolor("#b3a288")                      # terreno natural
            elif not _is_none(ec) and to_hex(ec) == "#000000":
                hx = to_hex(fc) if not _is_none(fc) else None
                if hx == "#efefef" and "/" in h: p.set_facecolor("#f3eee5"); p.set_hatchcolor("#a89c8a")   # bloque
                elif hx in ("#d9d9d9",) and "." in h: p.set_facecolor("#dddcd8"); p.set_hatchcolor("#7c7c7c")   # concreto
                else: p.set_hatchcolor("#808080")

def save(pdf, fig):
    fix_underlines(fig); soften_hatches(fig)
    for ax in fig.axes:
        if getattr(ax, "_clip", False): clip_all(ax)
    if CHECK["on"]:
        code = getattr(fig, "_code", "?")
        check_fig(fig, code)
    if OPAMSS["on"]: to_opamss(fig)
    pdf.savefig(fig); plt.close(fig)
