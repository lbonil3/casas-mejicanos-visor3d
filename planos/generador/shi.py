"""H-09 Isométricos de agua potable (Rev. I): apartamentos A y B (típico N1 y N2) y montante con equipo de bombeo."""
import math
import m, mep
from dr import *

AFC, ACC = "#1f5fa8", "#c0392b"
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
ZC = 2.38                          # Rev. J: eje bajo vigas (pasillos y baños, cielo +2.30); en cocinas y pasillo común +2.70 (plenum)
from shapely.geometry import Point as _Pt
_RT = None
def zone_z(x, y):
    """Altura del eje de la tubería según el ambiente (coordinación G-05)."""
    global _RT
    if _RT is None: _RT = m.room_polys("N1")
    P = _Pt(x, y)
    r = min(_RT, key=lambda r: r["poly"].distance(P))           # ambiente que contiene el punto o el más cercano (ductos, muros)
    rel = m.CEIL_REL.get(r["code"])
    return m.Z_PIPE_PLENUM if (rel is not None and rel > 2.40) else m.Z_PIPE_LOW

def route3d(pl, dz=0.0):
    """Polilínea en planta → 3D con saltos verticales en los cambios de ambiente."""
    out = []
    for i, (x, y) in enumerate(pl):
        z = zone_z(x, y) + dz
        if i:
            (xa, ya), za = pl[i - 1], out[-1][2]
            if abs(z - za) > 1e-6:
                lo, hi = 0.0, 1.0                          # punto de cambio por bisección
                for _ in range(18):
                    t = (lo + hi) / 2
                    if abs(zone_z(xa + (x - xa) * t, ya + (y - ya) * t) + dz - za) < 1e-6: lo = t
                    else: hi = t
                xb, yb = xa + (x - xa) * hi, ya + (y - ya) * hi
                out += [(xb, yb, za), (xb, yb, z)]
        out.append((x, y, z))
    return out
FIXH = {"lav": 0.55, "wc": 0.20, "shower": 1.10, "sink": 0.55, "washer": 0.90, "stack": 1.10, "heater": 1.50}
FIXN = {"lav": "LAV", "wc": "INO", "shower": "DUCHA", "sink": "FREG.", "washer": "LAV. ROPA", "stack": "LAV./SEC. (C.S.)", "heater": "CALENT. INST. 18 kW"}

CMP = None                          # (x0, x1, f): tramo de pasillo comprimido (isométrico sin escala)
def iso(p):
    x, y, z = p
    if CMP:
        a, b, f = CMP
        x = x if x <= a else (a + (x - a) * f if x <= b else a + (b - a) * f + (x - b))
    return ((x - y) * C30, (x + y) * S30 + z)

PLACED = []
def place_label(ax, p, t, fs=4.6, c="#222", side=1):
    """Rótulo con línea guía, evitando choques con los ya colocados (en unidades del dibujo)."""
    w = 0.075 * fs / 4.6 * max(len(l) for l in t.split("\n")) * 0.62; h = 0.16 * fs / 4.6 * (t.count("\n") + 1)
    x = p[0] + 0.35 * side; y = p[1] - 0.25
    for _ in range(40):
        bx = (x - (w if side < 0 else 0), y - h, x + (w if side > 0 else 0), y)
        if all(bx[2] < q[0] or bx[0] > q[2] or bx[3] < q[1] or bx[1] > q[3] for q in PLACED): break
        y -= 0.12
    PLACED.append(bx)
    ax.plot([p[0], x], [p[1], y - h / 2], color="#777", lw=0.35, zorder=11)
    ax.text(x, y, t, fontsize=fs, ha=("left" if side > 0 else "right"), va="top", zorder=13, color=c, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.9))

def fixtures():
    out = []
    for f in m.FURN["T"]:
        t = f["t"]
        if t not in FIXH: continue
        a = f["a"]
        if len(a) == 2: c = a
        elif len(a) == 4: c = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)
        else: continue
        out.append((t, c, a))
    return out

def near_fixture(p, fx, tol=0.9):
    best = None
    for t, c, a in fx:
        if len(a) == 4 and a[0] - 0.05 <= p[0] <= a[2] + 0.05 and a[1] - 0.05 <= p[1] <= a[3] + 0.05: d = 0.0
        else: d = math.hypot(p[0] - c[0], p[1] - c[1])
        if d < tol and (best is None or d < best[0]): best = (d, t)
    return best[1] if best else None

def diam_af(pl, k, xa):
    """Diámetro por tramo: principal del apto. (primer polilínea) y ramales."""
    if k == 0 and xa < 12: return '3/4"'
    if xa >= 12 and k == 0: return '1"'
    return '1/2"'

def valve(ax, p, ang=0.0, c=AFC, s=0.12):
    x, y = p; ca, sa = math.cos(ang), math.sin(ang)
    P = [(x - s * ca - s * 0.6 * sa, y - s * sa + s * 0.6 * ca), (x + s * ca - s * 0.6 * sa, y + s * sa + s * 0.6 * ca),
         (x + s * ca + s * 0.6 * sa, y + s * sa - s * 0.6 * ca), (x - s * ca + s * 0.6 * sa, y - s * sa - s * 0.6 * ca)]
    ax.add_patch(MPoly(P, closed=True, fc="white", ec=c, lw=0.8, zorder=12))
    ax.add_patch(MPoly([P[0], P[2], P[1], P[3]], closed=True, fc=c, ec=c, lw=0.3, zorder=12.5))

def apt_iso(ax, xmin, xmax, hot=True):
    fx = [f for f in fixtures() if xmin <= f[1][0] <= xmax]
    drops = []
    for k, pl in enumerate([p for p in mep.AF["T"] if xmin <= p[-1][0] <= xmax]):
        if len(pl) < 2 or pl[0] == pl[-1]: continue
        own = [q for q in pl]
        P3 = route3d(own)
        for (a, b) in zip(P3[:-1], P3[1:]):
            A_, B_ = iso(a), iso(b)
            ax.plot([A_[0], B_[0]], [A_[1], B_[1]], color=AFC, lw=1.4, solid_capstyle="round", zorder=8)
        d = diam_af(pl, k, (xmin + xmax) / 2)
        seglen = max(math.hypot(own[j + 1][0] - own[j][0], own[j + 1][1] - own[j][1]) for j in range(len(own) - 1))
        if len(own) > 1 and (k == 0 or seglen > 1.0):
            i = max(range(len(own) - 1), key=lambda j: math.hypot(own[j + 1][0] - own[j][0], own[j + 1][1] - own[j][1]))
            mx, my = (own[i][0] + own[i + 1][0]) / 2, (own[i][1] + own[i + 1][1]) / 2
            zz = zone_z(mx, my)
            q = iso((mx, my, zz)); ang = math.degrees(math.atan2(iso(own[i + 1] + (zz,))[1] - iso(own[i] + (zz,))[1], iso(own[i + 1] + (zz,))[0] - iso(own[i] + (zz,))[0]))
            if ang > 90: ang -= 180
            if ang < -90: ang += 180
            ax.text(q[0], q[1] + 0.13, f"Ø {d} PVC", fontsize=4.6, color=AFC, ha="center", va="bottom", rotation=ang, rotation_mode="anchor", zorder=13,
                    bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.8))
        if k > 0: valve(ax, iso((own[0][0], own[0][1], zone_z(*own[0]))), c=AFC)
        drops.append(own[-1])
        if k == 0:
            for t, c, a in fx:
                if t == "sink": drops.append((c[0], 6.25))
    if hot:
        for pl in mep.AC["T"]:
            if not (xmin <= pl[-1][0] <= xmax or xmin <= pl[0][0] <= xmax): continue
            P3 = route3d(pl, dz=-0.10)
            for (a, b) in zip(P3[:-1], P3[1:]):
                A_, B_ = iso(a), iso(b)
                ax.plot([A_[0], B_[0]], [A_[1], B_[1]], color=ACC, lw=1.1, ls=(0, (4, 1.6)), zorder=7.5)
            drops.append(("AC",) + tuple(pl[-1]))
    seen = set()
    for dpt in drops:
        hotd = dpt[0] == "AC"; p = dpt[1:] if hotd else dpt
        t = near_fixture(p, fx)
        if not t: continue
        key = (round(p[0], 1), round(p[1], 1), hotd)
        if key in seen: continue
        seen.add(key)
        z0 = zone_z(p[0], p[1]) - (0.10 if hotd else 0.0); zf = FIXH[t]
        A_, B_ = iso((p[0], p[1], z0)), iso((p[0], p[1], zf))
        ax.plot([A_[0], B_[0]], [A_[1], B_[1]], color=ACC if hotd else AFC, lw=1.1 if hotd else 1.3, ls=((0, (4, 1.6)) if hotd else "-"), zorder=8)
        ax.add_patch(Circle(B_, 0.07, fc="white", ec=ACC if hotd else AFC, lw=0.8, zorder=12))
        if not hotd:
            place_label(ax, B_, f"{FIXN[t]} h {zf:.2f}", side=(1 if p[0] < xmin + 0.8 else (-1 if (p[0] < (xmin + xmax) / 2 - 2 or p[0] > xmax - 1.6) else 1)))
    return fx

def montante(ax):
    """Montante general: cisterna → bombas → hidroneumático → principal Ø 1¼" → ducto DH → submedidores por nivel."""
    def L(pts, c=AFC, lw=1.6, ls="-"):
        P = [iso(p) for p in pts]; ax.plot([p[0] for p in P], [p[1] for p in P], color=c, lw=lw, ls=ls, zorder=8, solid_capstyle="round")
    # cisterna (caja)
    x0, y0, x1, y1 = next(f["a"] for f in m.FURN["PB"] if f["t"] == "cistern"); zb = -2.6          # Rev. L: cisterna bajo el jardín poniente
    for z in (zb, 0.0):
        P = [iso((x0, y0, z)), iso((x1, y0, z)), iso((x1, y1, z)), iso((x0, y1, z)), iso((x0, y0, z))]
        ax.plot([p[0] for p in P], [p[1] for p in P], color="#666", lw=0.6, zorder=5)
    for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        P = [iso((x, y, zb)), iso((x, y, 0.0))]; ax.plot([P[0][0], P[1][0]], [P[0][1], P[1][1]], color="#666", lw=0.6, zorder=5)
    c = iso((x1, y0, -1.6)); ax.text(c[0] + 0.25, c[1], "CISTERNA\n6.5 m³ útiles", fontsize=5.6, ha="center", color="#444", zorder=9)
    # acometida y llenado
    gx, gy = mep.MG
    L([(gx, gy, 0.30), (8.45, 0.85, 0.30), (8.45, 6.95, 0.30), (9.10, 7.45, 0.30), (9.10, 8.05, 0.30), (9.10, 8.05, -0.2)], lw=1.2)
    valve(ax, iso((8.45, 1.60, 0.30)))
    q = iso((gx, gy, 0.30)); ax.text(q[0] + 0.2, q[1] - 0.25, "MEDIDOR ANDA Ø 3/4\"\nllenado Ø 1\" con flotador", fontsize=4.8, va="top", zorder=13)
    # succión, bombas y tanque
    L([(9.30, 8.95, -2.3), (9.30, 8.95, 0.4), (7.58, 8.95, 0.4), (6.98, 8.95, 0.4)], lw=1.4); L([(7.28, 8.95, 0.4), (7.28, 10.40, 0.4)], lw=1.4)
    for xb in (6.98, 7.58):
        b = iso((xb, 8.95, 0.4)); ax.add_patch(Circle(b, 0.16, fc="#dfe9f3", ec=AFC, lw=0.8, zorder=11))
    t = iso((7.28, 10.40, 0.4)); ax.add_patch(Rectangle((t[0] - 0.22, t[1]), 0.44, 1.0, fc="#dfe9f3", ec=AFC, lw=0.8, zorder=11))
    ax.text(t[0] - 0.35, t[1] + 1.05, "TANQUE HIDRONEUMÁTICO\n80 gal · 2 bombas 2 HP\nalternadas", fontsize=4.8, ha="right", zorder=13)
    ax.plot([t[0] - 3.3], [t[1] + 1.0], marker=".", ms=0.01, alpha=0.0)          # margen para el rótulo (queda dentro del marco)
    # principal por cielo de estacionamiento
    zp = m.Z_PIPE_LOW
    main = [(7.28, 10.40, 1.4), (7.62, 10.40, zp), (7.62, 6.30, zp), (12.20, 6.30, zp), (12.20, 2.90, zp), (11.91, 2.90, zp)]
    L([(7.28, 10.40, 1.4), (7.28, 10.40, zp)] + main[1:], lw=1.8)
    q = iso((9.9, 6.30, zp)); ax.text(q[0] + 0.1, q[1] + 0.35, "principal Ø 1¼\" PVC SDR-17\nbajo vigas de estacionamiento (+2.38)", fontsize=4.8, color=AFC, ha="left", va="bottom", zorder=13,
                                         bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.85))
    # montante en ducto DH y submedidores por nivel
    zq = m.Z_PIPE_PLENUM
    L([(11.91, 2.90, zp), (11.76, 2.90, zp), (11.76, 2.90, 6.0 + zq)], lw=1.8)
    for zl, nv in ((3.0, "N1"), (6.0, "N2")):
        for dy, tag, xe in ((0.15, "SM-A", 10.6), (-0.15, "SM-B", 12.9)):
            L([(11.76, 2.90, zl + zq), (11.76, 2.90 + dy, zl + zq), (xe, 2.90 + dy, zl + zq)], lw=1.2)
            mpt = iso(((11.76 + xe) / 2, 2.90 + dy, zl + zq))
            ax.add_patch(Rectangle((mpt[0] - 0.12, mpt[1] - 0.08), 0.24, 0.16, fc="white", ec=AFC, lw=0.8, zorder=12))
            valve(ax, iso((xe, 2.90 + dy, zl + zq)))
            q = iso((xe, 2.90 + dy, zl + zq))
            ax.text(q[0] + (0.25 if xe > 12 else -0.25), q[1] + 0.05, f"{tag} ({nv})", fontsize=4.4, ha=("left" if xe > 12 else "right"), va="center",
                    color=AFC, zorder=13, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.9))
    L([(11.76, 2.90, zp), (11.76, 3.12, zp), (14.6, 3.12, zp)], lw=1.2)                              # Rev. L: ramal del apto. C (PB)
    mpt = iso((13.1, 3.12, zp)); ax.add_patch(Rectangle((mpt[0] - 0.12, mpt[1] - 0.08), 0.24, 0.16, fc="white", ec=AFC, lw=0.8, zorder=12)); valve(ax, iso((14.6, 3.12, zp)))
    q = iso((14.6, 3.12, zp)); ax.text(q[0] + 0.25, q[1] + 0.05, "SM-C (PB) → apto. C Ø 3/4\"", fontsize=4.4, ha="left", va="center", color=AFC, zorder=13, bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.9))
    for z, t in ((0.0, "PB ±0.00"), (3.0, "N1 +3.00"), (6.0, "N2 +6.00")):
        a, b = iso((5.5, 1.2, z)), iso((17.5, 1.2, z)); ax.plot([a[0], b[0]], [a[1], b[1]], color="#aaa", lw=0.4, ls=(0, (6, 3)), zorder=2)
        ax.text(b[0] + 0.2, b[1], t, fontsize=5.2, va="center", color="#555")

def H09(pdf):
    global CMP
    fig, fr = page("H-09", "Isométricos de agua potable", "Sin escala")
    for i, (xa, xb, x0, cmp_, t) in enumerate(((0, 11.9, 0.55, (4.3, 11.2, 0.30), "APARTAMENTO A — TÍPICO N1 Y N2"),
                                               (14.1, 27.0, 8.65, (12.3, 20.8, 0.30), "APARTAMENTO B — TÍPICO N1 Y N2"))):
        CMP = cmp_; PLACED.clear()
        ax = fig.add_axes([x0 / PW, 6.3 / PH, 7.8 / PW, 4.2 / PH]); ax.axis("off"); ax.set_aspect("equal", adjustable="datalim")
        apt_iso(ax, xa, xb)
        ax.autoscale_view()
        dtitle(fr, x0, 6.05, i + 1, t, "sin escala", "pasillo acortado; AF continua, AC en trazos; ramales Ø 1/2\" salvo indicación", fs=7.2)
    CMP = None; PLACED.clear()
    ax = fig.add_axes([0.55 / PW, 1.95 / PH, 7.4 / PW, 3.75 / PH]); ax.axis("off"); ax.set_aspect("equal", adjustable="datalim")
    montante(ax); ax.autoscale_view()
    dtitle(fr, 0.55, 1.72, 3, "MONTANTE GENERAL Y EQUIPO DE BOMBEO", "sin escala", "cisterna → hidroneumático → ducto DH", fs=7.2)
    CMP = None
    # simbología y notas
    y = 5.55; x = 8.65
    fr.text(x, y, "SIMBOLOGÍA", fontsize=6.4, fontweight="bold"); y -= 0.22
    fr.plot([x, x + 0.4], [y, y], color=AFC, lw=1.4); fr.text(x + 0.5, y, "Agua fría PVC SDR-13.5 (Ø ≤ 1\") / SDR-17 (Ø ≥ 1¼\")", fontsize=5.3, va="center"); y -= 0.2
    fr.plot([x, x + 0.4], [y, y], color=ACC, lw=1.1, ls=(0, (4, 1.6))); fr.text(x + 0.5, y, "Agua caliente CPVC Ø 1/2\" desde calentador instantáneo (CI)", fontsize=5.3, va="center"); y -= 0.2
    valve(fr, (x + 0.2, y), s=0.07); fr.text(x + 0.5, y, "Llave de paso (por apartamento y por baño)", fontsize=5.3, va="center"); y -= 0.2
    fr.add_patch(Circle((x + 0.2, y), 0.045, fc="white", ec=AFC, lw=0.8)); fr.text(x + 0.5, y, "Salida a artefacto con altura sobre piso terminado", fontsize=5.3, va="center"); y -= 0.2
    fr.add_patch(Rectangle((x + 0.13, y - 0.05), 0.14, 0.10, fc="white", ec=AFC, lw=0.8)); fr.text(x + 0.5, y, "Submedidor por apartamento (SM)", fontsize=5.3, va="center")
    rows = [["Artefacto", "Salida AF", "Salida AC", "Altura (m)", "UH"], ["Lavamanos", "Ø 1/2\"", "Ø 1/2\"", "0.55", "1"], ["Inodoro (tanque)", "Ø 1/2\"", "—", "0.20", "3"],
            ["Ducha", "Ø 1/2\"", "Ø 1/2\"", "1.10", "2"], ["Fregadero", "Ø 1/2\"", "Ø 1/2\"", "0.55", "2"], ["Lavadora", "Ø 1/2\"", "—", "0.90", "2"], ["Calentador instantáneo", "Ø 1/2\"", "salida 1/2\"", "1.50", "—"]]
    table(fr, 12.75, 5.55, [1.25, 0.6, 0.65, 0.65, 0.4], rows, fs=5.1, rh=0.16, align=["l", "c", "c", "c", "c"])
    fr.text(12.75, 5.66, "SALIDAS POR ARTEFACTO", fontsize=6.2, fontweight="bold")
    notes(fr, 8.65, 3.75, ["NOTAS", "1. Isométricos esquemáticos a partir de las plantas H-02 y H-03; longitudes y cotas rigen en planta.",
                          "2. Rev. J (G-05): eje a +2.70 sobre piso en cocinas y pasillo común (plenum, cruces de vigas por camisas Ø 2\"); a +2.38 en pasillos y baños, bajo las vigas (cielo +2.30). Bajadas empotradas en muro a cada artefacto.",
                          "3. Prueba hidrostática a 150 psi durante 2 h antes de cerrar cielos y repellar; reparar y repetir si hay caída de presión.",
                          "4. Uniones con cemento solvente; abrazaderas @ 1.20 m en horizontal; camisas en vigas solo las de G-05, dejadas antes del colado (no perforar nudos ni zonas de 2h).",
                          "5. Rev. L: el apto. C (planta baja) se alimenta con Ø 3/4\" desde su submedidor SM-C y sus ramales son de Ø 1/2\" (planta en H-02)."],
          fs=5.2, width=150)
    save(pdf, fig)
