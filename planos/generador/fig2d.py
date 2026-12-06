"""Rev. K: personas y autos 2D de presentación (siluetas suaves a partir de un esqueleto).

person2d(ax, x, z0, h, kind, ...) dibuja una figura de frente/perfil 3/4 con proporciones reales:
kind 0 hombre de pie · 1 hombre caminando · 2 mujer con vestido y bolso · 3 niño · 4 mujer caminando · 5 persona con mochila.
Modo línea (gris, para secciones técnicas) o modo color (fachadas de presentación: piel, ropa y pelo).
"""
import math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from matplotlib.patches import Polygon as MPoly, Circle

SKINS = ["#c79a7a", "#8d5b3e", "#e0b896", "#a8724f"]
SHIRTS = ["#3f6fae", "#b5523b", "#4f7d6a", "#e0b84a", "#eeeeea", "#7a5c8e"]
PANTS = ["#2f3e57", "#8c7a5b", "#3a3a3a", "#5d6b7a"]
HAIRS = ["#2a211c", "#5b3a24", "#3b2f2a", "#8a6a4a"]


def _cap(a, b, r0, r1=None):
    """Segmento con extremos redondeados y grosor variable (r0 → r1)."""
    r1 = r0 if r1 is None else r1
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1e-6
    ux, uy = (x1 - x0) / L, (y1 - y0) / L; px, py = -uy, ux
    quad = Polygon([(x0 + px * r0, y0 + py * r0), (x1 + px * r1, y1 + py * r1), (x1 - px * r1, y1 - py * r1), (x0 - px * r0, y0 - py * r0)])
    return unary_union([quad, Point(a).buffer(r0, 12), Point(b).buffer(r1, 12)])


def _patch(ax, g, fc, z, ec="none", lw=0.0):
    for p in (getattr(g, "geoms", None) or [g]):
        if p.is_empty: continue
        ax.add_patch(MPoly(list(p.exterior.coords), closed=True, fc=fc, ec=ec, lw=lw, zorder=z, joinstyle="round"))


def person2d(ax, x, z0, h=1.70, kind=0, color=None, c="#8d8d8d", z=7.2, sign=1, seed=0):
    """color=None → silueta gris única (secciones); color=True → ropa y piel de presentación."""
    if kind == 3: h = min(h, 1.15)
    k = h / 1.70; sg = sign
    P = lambda u, v: (x + sg * u * k, z0 + v * k)
    walk = kind in (1, 4)
    dress = kind in (2, 4)
    # ---- esqueleto
    hip, neck, head = P(0.0, 0.92), P(0.01, 1.44), P(0.02, 1.585)
    lsh, rsh = P(-0.16, 1.40), P(0.17, 1.40)
    if walk:
        lk, lf = P(-0.06, 0.48), P(-0.17, 0.04); rk, rf = P(0.10, 0.50), P(0.20, 0.05)
        le, lh = P(-0.21, 1.14), P(-0.13, 0.86); re_, rh = P(0.24, 1.13), P(0.31, 0.88)
    else:
        lk, lf = P(-0.08, 0.48), P(-0.09, 0.04); rk, rf = P(0.08, 0.48), P(0.10, 0.04)
        le, lh = P(-0.21, 1.12), P(-0.22, 0.84); re_, rh = P(0.22, 1.12), P(0.23, 0.84)
    R = lambda r: r * k
    legs = unary_union([_cap(P(-0.075, 0.90), lk, R(0.075), R(0.055)), _cap(lk, lf, R(0.055), R(0.042)),
                        _cap(P(0.075, 0.90), rk, R(0.075), R(0.055)), _cap(rk, rf, R(0.055), R(0.042))])
    shoes = unary_union([_cap(lf, (lf[0] + sg * R(0.10), lf[1]), R(0.040)), _cap(rf, (rf[0] + sg * R(0.10), rf[1]), R(0.040))])
    torso = unary_union([Polygon([P(-0.17, 1.42), P(0.18, 1.42), P(0.15, 0.95), P(-0.14, 0.95)]).buffer(R(0.04), 8),
                         _cap(lsh, rsh, R(0.06))])
    if dress:
        skirt = Polygon([P(-0.15, 1.00), P(0.16, 1.00), P(0.25, 0.48), P(-0.23, 0.48)]).buffer(R(0.02), 6)
    arms = unary_union([_cap(lsh, le, R(0.050), R(0.042)), _cap(le, lh, R(0.042), R(0.034)),
                        _cap(rsh, re_, R(0.050), R(0.042)), _cap(re_, rh, R(0.042), R(0.034))])
    hands = unary_union([Point(lh).buffer(R(0.040), 8), Point(rh).buffer(R(0.040), 8)])
    neckg = _cap(P(0.01, 1.38), neck, R(0.045))
    headg = Point(head).buffer(R(0.105), 16)
    hair = Point(P(0.0, 1.615)).buffer(R(0.11), 16).difference(Polygon([P(-0.3, 1.40), P(0.3, 1.40), P(0.3, 1.575), P(-0.3, 1.575)]))
    if dress: hair = unary_union([hair, Polygon([P(-0.12, 1.62), P(0.10, 1.62), P(0.11, 1.44), P(-0.13, 1.44)]).buffer(R(0.03), 6)])
    extra = None
    if kind == 2:                                                                     # bolso
        extra = Polygon([P(-0.30, 0.98), P(-0.17, 0.98), P(-0.16, 0.80), P(-0.31, 0.80)]).buffer(R(0.015), 4)
    if kind == 5:                                                                     # mochila
        extra = Polygon([P(-0.27, 1.38), P(-0.15, 1.38), P(-0.15, 1.02), P(-0.29, 1.02)]).buffer(R(0.03), 6)
    if color is None:
        parts = [legs, shoes, torso, arms, hands, neckg, headg, hair] + ([skirt] if dress else []) + ([extra] if extra is not None else [])
        _patch(ax, unary_union(parts), c, z)
        return
    i = seed
    skin, shirt, pant, hc = SKINS[i % 4], SHIRTS[(i * 2 + kind) % 6], PANTS[(i + kind) % 4], HAIRS[(i * 3) % 4]
    _patch(ax, legs, skin if dress else pant, z)
    _patch(ax, shoes, "#2b2b2b", z + 0.01)
    if dress: _patch(ax, skirt, shirt, z + 0.02)
    _patch(ax, unary_union([neckg, headg, hands]), skin, z + 0.03)
    _patch(ax, torso, shirt, z + 0.04)
    _patch(ax, arms, skin if dress else shirt, z + 0.05)
    _patch(ax, hands, skin, z + 0.06)
    _patch(ax, hair, hc, z + 0.07)
    if extra is not None: _patch(ax, extra, "#6b4a34" if kind == 2 else "#30404f", z + 0.08)
    # sombra en el piso
    from matplotlib.patches import Ellipse
    ax.add_patch(Ellipse((x + sg * 0.12 * k, z0 + 0.005), 0.55 * k, 0.05, fc="#000000", alpha=0.12, ec="none", zorder=z - 0.1))


# ------------------------------------------------------------------ autos en elevación
def car_side2d(ax, s, z0, L=4.30, face=1, c="#8d8d8d", z=6.8, color=None):
    """Auto de perfil con capó, parabrisas inclinado, techo curvo, puertas, retrovisor, faros y ruedas con aro."""
    def P(u, v): return (s + face * u, z0 + v)
    hl = L / 2
    body = [P(-hl, 0.38), P(-hl + 0.02, 0.78), P(-hl + 0.20, 0.92), P(-hl + 0.85, 0.96), P(-hl + 1.25, 1.36), P(-hl + 1.55, 1.44),
            P(hl - 1.60, 1.44), P(hl - 1.30, 1.40), P(hl - 0.95, 1.00), P(hl - 0.25, 0.92), P(hl - 0.04, 0.80), P(hl, 0.55), P(hl - 0.02, 0.38)]
    g = Polygon(body).buffer(0.04, 8).buffer(-0.04, 8)
    for u in (-hl + 0.80, hl - 0.80):                                               # pasos de rueda
        g = g.difference(Point(P(u, 0.31)).buffer(0.38, 16))
    fc = color or "white"
    _patch(ax, g, fc, z, ec=c if color is None else "#3a3a3a", lw=0.45)
    win = Polygon([P(-hl + 0.98, 1.00), P(-hl + 1.32, 1.33), P(-hl + 1.58, 1.38), P(hl - 1.62, 1.38), P(hl - 1.35, 1.34), P(hl - 1.05, 1.00)])
    _patch(ax, win, "#d7e2ea" if color else "#eeeeee", z + 0.05, ec=c if color is None else "#3a3a3a", lw=0.3)
    mid = (-hl + 0.98 + hl - 1.05) / 2 + 0.05
    ax.plot(*zip(P(mid, 0.45), P(mid, 1.38)), color=c if color is None else "#3a3a3a", lw=0.35, zorder=z + 0.06)          # parante B
    ax.plot(*zip(P(hl - 1.05, 0.48), P(hl - 1.05, 1.00)), color=c if color is None else "#555", lw=0.25, zorder=z + 0.06)   # puertas
    ax.plot(*zip(P(-hl + 0.98, 0.48), P(-hl + 0.98, 1.00)), color=c if color is None else "#555", lw=0.25, zorder=z + 0.06)
    for u in (mid - 0.35, hl - 1.40):
        ax.plot(*zip(P(u, 0.86), P(u + 0.14, 0.86)), color=c if color is None else "#333", lw=0.6, zorder=z + 0.06)        # manijas
    ax.plot(*zip(P(-hl + 0.1, 0.62), P(hl - 0.1, 0.62)), color=c if color is None else "#555", lw=0.2, zorder=z + 0.05)     # moldura
    _patch(ax, Polygon([P(hl - 1.08, 1.02), P(hl - 0.95, 1.08), P(hl - 0.92, 0.98), P(hl - 1.04, 0.95)]), color or "white", z + 0.07, ec=c if color is None else "#333", lw=0.3)
    _patch(ax, Polygon([P(hl - 0.18, 0.80), P(hl - 0.03, 0.78), P(hl - 0.03, 0.68), P(hl - 0.20, 0.70)]), "#fff4cf" if color else "white", z + 0.07, ec=c if color is None else "#333", lw=0.3)
    _patch(ax, Polygon([P(-hl + 0.02, 0.80), P(-hl + 0.16, 0.82), P(-hl + 0.16, 0.70), P(-hl + 0.02, 0.70)]), "#c0392b" if color else "white", z + 0.07, ec=c if color is None else "#333", lw=0.3)
    for u in (-hl + 0.80, hl - 0.80):
        ax.add_patch(Circle(P(u, 0.31), 0.31, fc="#2b2b2b" if color else "white", ec=c if color is None else "#1a1a1a", lw=0.5, zorder=z + 0.1))
        ax.add_patch(Circle(P(u, 0.31), 0.19, fc="#c9ccd0" if color else "white", ec=c if color is None else "#777", lw=0.35, zorder=z + 0.2))
        for a in range(5):
            t = math.radians(a * 72 + 18)
            q = P(u + 0.17 * math.cos(t) * face, 0.31 + 0.17 * math.sin(t))
            ax.plot(*zip(P(u, 0.31), q), color=c if color is None else "#777", lw=0.3, zorder=z + 0.25)
        ax.add_patch(Circle(P(u, 0.31), 0.04, fc=c if color is None else "#555", ec="none", zorder=z + 0.3))
    if color:
        from matplotlib.patches import Ellipse
        ax.add_patch(Ellipse((s, z0 + 0.01), L * 1.02, 0.07, fc="#000", alpha=0.15, ec="none", zorder=z - 0.1))


def car_rear2d(ax, x, z0, c="#8d8d8d", z=6.8, color=None):
    """Auto visto desde atrás: carrocería, luneta, calaveras, placa, defensa y llantas."""
    fc = color or "white"; ec = c if color is None else "#333"
    body = Polygon([(x - 0.90, z0 + 0.30), (x - 0.92, z0 + 0.82), (x - 0.80, z0 + 0.96), (x - 0.62, z0 + 1.38), (x - 0.48, z0 + 1.45),
                    (x + 0.48, z0 + 1.45), (x + 0.62, z0 + 1.38), (x + 0.80, z0 + 0.96), (x + 0.92, z0 + 0.82), (x + 0.90, z0 + 0.30)]).buffer(0.03, 6)
    for dx in (-0.66, 0.66):
        _patch(ax, Polygon([(x + dx - 0.14, z0), (x + dx + 0.14, z0), (x + dx + 0.14, z0 + 0.36), (x + dx - 0.14, z0 + 0.36)]).buffer(0.03, 6), "#2b2b2b" if color else c, z - 0.01)
    _patch(ax, body, fc, z, ec=ec, lw=0.45)
    _patch(ax, Polygon([(x - 0.64, z0 + 1.00), (x + 0.64, z0 + 1.00), (x + 0.50, z0 + 1.36), (x - 0.50, z0 + 1.36)]).buffer(0.02, 4), "#d7e2ea" if color else "#eeeeee", z + 0.05, ec=ec, lw=0.3)
    for sgn in (-1, 1):
        _patch(ax, Polygon([(x + sgn * 0.88, z0 + 0.66), (x + sgn * 0.88, z0 + 0.86), (x + sgn * 0.62, z0 + 0.86), (x + sgn * 0.62, z0 + 0.72)]), "#c0392b" if color else "white", z + 0.06, ec=ec, lw=0.3)
        _patch(ax, Polygon([(x + sgn * 0.84, z0 + 0.98), (x + sgn * 1.00, z0 + 1.02), (x + sgn * 1.00, z0 + 0.92), (x + sgn * 0.86, z0 + 0.90)]), fc, z + 0.06, ec=ec, lw=0.3)
    _patch(ax, Polygon([(x - 0.22, z0 + 0.52), (x + 0.22, z0 + 0.52), (x + 0.22, z0 + 0.64), (x - 0.22, z0 + 0.64)]), "white", z + 0.06, ec=ec, lw=0.3)
    _patch(ax, Polygon([(x - 0.90, z0 + 0.30), (x + 0.90, z0 + 0.30), (x + 0.88, z0 + 0.44), (x - 0.88, z0 + 0.44)]).buffer(0.02, 4), "#3a3a3a" if color else "white", z + 0.05, ec=ec, lw=0.3)
