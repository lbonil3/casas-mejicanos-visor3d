"""Rev. J: entorno gráfico técnico para secciones y fachadas (terreno, personas, árboles y autos en línea gris)."""
from matplotlib.patches import Polygon as MplPolygon
import math, random
from dr import *
from shapely.geometry import Point
from shapely.ops import unary_union

GREY, LGREY = "#8d8d8d", "#b9b9b9"

def earth(ax, s0, s1, z=0.0, d=0.45, heavy=1.8):
    """Terreno natural en corte: banda clara con achurado y línea de terreno gruesa."""
    rect(ax, s0, z - d, s1, z, fc="#f1ede6", ec="none", z=0)
    rect(ax, s0, z - d, s1, z, fc="none", ec="#b5a994", lw=0.0, hatch="///", z=0.1)
    line(ax, [(s0, z), (s1, z)], lw=heavy, z=6.5)

def earth_profile(ax, pts, d=0.45, heavy=1.8, top_line=True, zo=0.0):
    """Rev. K: terreno con perfil variable (pendiente): pts = [(s, z), ...]."""
    poly = list(pts) + [(pts[-1][0], min(z for _, z in pts) - d), (pts[0][0], min(z for _, z in pts) - d)]
    ax.add_patch(MplPolygon(poly, closed=True, fc="#f1ede6", ec="none", zorder=zo))
    ax.add_patch(MplPolygon(poly, closed=True, fc="none", ec="#b5a994", lw=0.0, hatch="///", zorder=zo + 0.1))
    if top_line: line(ax, pts, lw=heavy, z=max(6.5, zo + 0.2))

def person(ax, x, z0, h=1.70, kind=0, c=GREY, z=7.2):
    """Rev. K: silueta de escala con proporciones reales (fig2d). kind 0 de pie, 1 caminando, 2 niño, 3+ variantes."""
    import fig2d
    kk = {0: 0, 1: 1, 2: 3}.get(kind, kind)
    fig2d.person2d(ax, x, z0, h=h, kind=kk, c=c, z=z, sign=1 if int(x * 10) % 2 else -1)

def tree(ax, x, z0, h=6.0, r=1.9, seed=3, c=GREY, z=1.5, fill="white"):
    """Árbol en línea: tronco y copa como nube de círculos fusionados (solo contorno)."""
    rnd = random.Random(seed)
    line(ax, [(x - 0.09, z0), (x - 0.06, z0 + h * 0.55)], c=c, lw=0.45, z=z)
    line(ax, [(x + 0.09, z0), (x + 0.06, z0 + h * 0.55)], c=c, lw=0.45, z=z)
    cz = z0 + h - r
    circles = [Point(x, cz).buffer(r * 0.72)]
    for k in range(11):
        a = 2 * math.pi * k / 11 + rnd.uniform(-0.2, 0.2)
        d = r * rnd.uniform(0.45, 0.62)
        circles.append(Point(x + d * math.cos(a), cz + d * math.sin(a) * 0.9).buffer(r * rnd.uniform(0.36, 0.48)))
    g = unary_union(circles)
    shp(ax, g, fc=fill, ec=c, lw=0.45, z=z)
    for k in range(5):                                       # ramas
        a = math.radians(rnd.uniform(35, 145))
        p = (x, z0 + h * rnd.uniform(0.40, 0.55)); q = (x + r * 0.55 * math.cos(a), cz + r * 0.45 * math.sin(a))
        line(ax, [p, q], c=LGREY, lw=0.3, z=z + 0.01)

def car_rear(ax, x, z0, c=GREY, z=6.8):
    """Rev. K: auto visto desde atrás (fig2d)."""
    import fig2d; fig2d.car_rear2d(ax, x, z0, c=c, z=z)

def car_side(ax, s, z0, L=4.30, face=1, c=GREY, z=6.8):
    """Rev. K: auto de perfil (fig2d)."""
    import fig2d; fig2d.car_side2d(ax, s, z0, L=L, face=face, c=c, z=z)
