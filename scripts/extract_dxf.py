#!/usr/bin/env python3
"""Extrae geometría de las casas (rev. 4j) desde el DXF a data/model.json.

El DXF es un juego de planos 2D (varias copias de plantas). Se usa:
  - planta baja arquitectónica en el origen
  - planta alta desplazada (+40, 0)
  - azotea / pretiles desplazados (+80, +40)
  - losas estructurales desplazadas en Y −30
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import ezdxf
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT = Path(__file__).resolve().parents[1]
DXF = ROOT / "dxf" / "Planos_Casas_Minimas_rev4j.dxf"
OUT = ROOT / "data" / "model.json"
META = ROOT / "public" / "model" / "meta.json"

JOINTS = (9.00, 17.75)
SLAB_T = 0.15  # m, aproximado (el plano no acota el espesor de entrepiso)

REGIONS = {
    "PB": dict(xmin=-1.5, xmax=32.0, ymin=-2.0, ymax=16.0, dx=0.0, dy=0.0),
    "PA": dict(xmin=38.0, xmax=72.0, ymin=-2.0, ymax=16.0, dx=-40.0, dy=0.0),
    "AZ": dict(xmin=78.0, xmax=112.0, ymin=36.0, ymax=56.5, dx=-80.0, dy=-40.0),
}
SLAB_REGIONS = {
    "PA": dict(xmin=36.0, xmax=74.0, ymin=-32.0, ymax=-14.0, dx=-40.0, dy=30.0),
    "AZ": dict(xmin=76.0, xmax=114.0, ymin=-32.0, ymax=-14.0, dx=-80.0, dy=30.0),
}

AREA_RE = re.compile(r"^(\d+(?:[.,]\d+)?)\s*m(?:²|2)$", re.I)
STALL_RE = re.compile(r"1[.,]85\s*[×xX]\s*4[.,]70")
SKIP_NAME = re.compile(
    r"^(NPT|SUBE|BAJA|PASO|DUCTO|EJE|ACERA|RETIRO|CASA|LOTE|PARED|AVENIDA|CALLE|"
    r"JUNTA|MEDIANERA|PRETIL|BASE|TRAGALUZ|TERRAZA|CASETA|PATIO C\d|H=|D \(ARRIBA\))$",
    re.I,
)


def house_of(x: float) -> str:
    if x < JOINTS[0]:
        return "C1"
    if x < JOINTS[1]:
        return "C2"
    return "C3"


def ring_coords(poly: Polygon, tol=0.008):
    g = make_valid(poly)
    if g.geom_type == "MultiPolygon":
        g = max(g.geoms, key=lambda p: p.area)
    if g.geom_type != "Polygon" or g.area < 0.01:
        return None
    g = g.simplify(tol, preserve_topology=True)
    if not g.is_valid:
        g = make_valid(g)
    if g.geom_type != "Polygon":
        return None
    ext = [(round(x, 3), round(y, 3)) for x, y in g.exterior.coords]
    if len(ext) >= 2 and ext[0] == ext[-1]:
        ext = ext[:-1]
    if len(ext) < 3:
        return None
    holes = []
    for hole in g.interiors:
        h = [(round(x, 3), round(y, 3)) for x, y in hole.coords]
        if len(h) >= 2 and h[0] == h[-1]:
            h = h[:-1]
        if len(h) >= 3:
            holes.append(h)
    return {"outer": ext, "holes": holes}


def poly_from_entity(e, dx, dy):
    if e.dxftype() != "LWPOLYLINE":
        return None
    pts = [(p[0] + dx, p[1] + dy) for p in e.get_points("xy")]
    if len(pts) >= 2 and abs(pts[0][0] - pts[-1][0]) < 1e-9 and abs(pts[0][1] - pts[-1][1]) < 1e-9:
        pts = pts[:-1]
    if len(pts) < 3 or not e.closed:
        return None
    try:
        poly = Polygon(pts)
    except Exception:
        return None
    if not poly.is_valid:
        poly = make_valid(poly)
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda p: p.area)
    if poly.geom_type != "Polygon" or poly.is_empty:
        return None
    return poly


def thickness(poly: Polygon) -> float:
    per = poly.length
    if per <= 1e-6:
        return 0.0
    return 2.0 * poly.area / per


def in_region(cx, cy, reg) -> bool:
    return reg["xmin"] <= cx <= reg["xmax"] and reg["ymin"] <= cy <= reg["ymax"]


def entities(msp):
    return list(msp)


def collect_walls(msp, floor: str):
    reg = REGIONS[floor]
    walls = []
    for e in msp:
        if e.dxftype() != "LWPOLYLINE" or e.dxf.layer not in ("A-MUROS", "A-MUROS-MED"):
            continue
        raw = list(e.get_points("xy"))
        if not raw:
            continue
        xs = [p[0] for p in raw]
        ys = [p[1] for p in raw]
        if not in_region((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, reg):
            continue
        poly = poly_from_entity(e, reg["dx"], reg["dy"])
        if poly is None:
            continue
        th = thickness(poly)
        if poly.area < 0.012 or th < 0.035 or th > 0.40:
            continue
        if floor == "AZ" and poly.area > 8:
            # bandas de pretil largas sí entran; manchas grandes no
            if th > 0.22:
                continue
        walls.append(poly)
    return walls


def collect_segments(msp, layer, floor):
    reg = REGIONS[floor]
    segs = []
    for e in msp:
        if e.dxf.layer != layer or e.dxftype() != "LWPOLYLINE":
            continue
        pts = [(p[0], p[1]) for p in e.get_points("xy")]
        if len(pts) < 2:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if not in_region((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, reg):
            continue
        for a, b in zip(pts, pts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.02:
                continue
            segs.append(
                (
                    (a[0] + reg["dx"], a[1] + reg["dy"]),
                    (b[0] + reg["dx"], b[1] + reg["dy"]),
                )
            )
    return segs


def cluster_windows(segs, radius=0.28):
    n = len(segs)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in segs]
    # grid hash
    cell = radius
    buckets = defaultdict(list)
    for i, (x, y) in enumerate(mids):
        buckets[(int(x / cell), int(y / cell))].append(i)
    for i, (x, y) in enumerate(mids):
        ix, iy = int(x / cell), int(y / cell)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in buckets.get((ix + dx, iy + dy), []):
                    if j <= i:
                        continue
                    if math.hypot(mids[j][0] - x, mids[j][1] - y) <= radius:
                        union(i, j)
    groups = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    windows = []
    for idxs in groups.values():
        pts = []
        for i in idxs:
            pts.extend(segs[i])
        if len(pts) < 2:
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        # covariance
        sxx = syy = sxy = 0.0
        for x, y in pts:
            dx, dy = x - cx, y - cy
            sxx += dx * dx
            syy += dy * dy
            sxy += dx * dy
        # principal angle
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        ca, sa = math.cos(ang), math.sin(ang)
        proj = [(dx * ca + dy * sa, -dx * sa + dy * ca) for dx, dy in ((x - cx, y - cy) for x, y in pts)]
        us = [p[0] for p in proj]
        vs = [p[1] for p in proj]
        width = max(us) - min(us)
        thick = max(vs) - min(vs)
        if thick > width:
            width, thick = thick, width
            ang += math.pi / 2
        if width < 0.40 or width > 3.4 or thick > 0.55:
            continue
        windows.append(
            {
                "x": round(cx, 3),
                "y": round(cy, 3),
                "width": round(width, 3),
                "thick": round(thick, 3),
                "angle": round(ang, 4),
            }
        )
    return windows


def window_profile(w, floor):
    width = w["width"]
    y = w["y"]
    house = house_of(w["x"])
    # Ventana sur del estudio, acotada en el encargo: 1.20 × 1.50 (C1/C2, PA, hacia la calle).
    if floor == "PA" and house in ("C1", "C2") and y < 4.6 and 1.05 <= width <= 1.45:
        return {"sill": 0.90, "height": 1.50, "kind": "estudio", "approximate": False}
    if width < 0.80:
        return {"sill": 1.35, "height": 0.60, "kind": "alta", "approximate": True}
    if width >= 1.70:
        return {"sill": 0.20, "height": 2.00, "kind": "sala", "approximate": True}
    return {"sill": 0.95, "height": 1.20, "kind": "estandar", "approximate": True}


def collect_doors(msp, floor, wall_union):
    reg = REGIONS[floor]
    doors = []
    for e in msp:
        if e.dxf.layer != "A-PUERTAS" or e.dxftype() != "ARC":
            continue
        c = e.dxf.center
        if not in_region(c.x, c.y, reg):
            continue
        r = float(e.dxf.radius)
        if r < 0.45 or r > 1.20:
            continue
        a0 = math.radians(e.dxf.start_angle)
        a1 = math.radians(e.dxf.end_angle)
        hx, hy = c.x + reg["dx"], c.y + reg["dy"]
        ends = []
        for a in (a0, a1):
            ends.append((hx + r * math.cos(a), hy + r * math.sin(a)))

        def score(p):
            seg = LineString([(hx, hy), p])
            inter = seg.intersection(wall_union.buffer(0.06))
            return inter.length if not inter.is_empty else 0.0

        closed = max(ends, key=score)
        # Si ninguno cae en el muro, usar el extremo más alineado con X o Y (muro ortogonal).
        if score(closed) < 0.05:
            def axis_align(p):
                vx, vy = p[0] - hx, p[1] - hy
                return max(abs(vx), abs(vy)) / (math.hypot(vx, vy) + 1e-9)

            closed = max(ends, key=axis_align)
        doors.append(
            {
                "x1": round(hx, 3),
                "y1": round(hy, 3),
                "x2": round(closed[0], 3),
                "y2": round(closed[1], 3),
                "width": round(r, 3),
                "height": 2.10,
                "approximateHeight": True,
            }
        )
    return doors


def collect_texts(msp, floor):
    reg = REGIONS[floor]
    rows = []
    for e in msp:
        if e.dxftype() != "TEXT" or e.dxf.layer != "A-TEXTO":
            continue
        x, y = e.dxf.insert.x, e.dxf.insert.y
        if not in_region(x, y, reg):
            continue
        t = (e.dxf.text or "").replace("\\P", " ").strip()
        if not t:
            continue
        rows.append({"x": x + reg["dx"], "y": y + reg["dy"], "text": t})
    return rows


def is_room_name(text: str) -> bool:
    t = text.strip()
    if len(t) < 3:
        return False
    if AREA_RE.match(t):
        return False
    if STALL_RE.search(t):
        return False
    if re.fullmatch(r"[\d.,]+", t):
        return False
    if t.upper().startswith("NPT"):
        return False
    if SKIP_NAME.match(t.strip()):
        return False
    if re.fullmatch(r"[A-ZÁÉÍÓÚÑ]-?\d+", t, re.I):
        return False
    letters = sum(ch.isalpha() for ch in t)
    return letters >= 3


def pair_rooms(texts, floor):
    areas = []
    names = []
    for t in texts:
        m = AREA_RE.match(t["text"].replace(" ", ""))
        if m:
            areas.append({**t, "area": float(m.group(1).replace(",", "."))})
        elif is_room_name(t["text"]):
            names.append(t)
    rooms = []
    used = set()
    for a in areas:
        cands = []
        for i, n in enumerate(names):
            if i in used:
                continue
            dx = abs(n["x"] - a["x"])
            dy = n["y"] - a["y"]  # el nombre suele estar justo arriba del área
            if dx < 1.8 and 0.02 < dy < 0.85:
                cands.append((dx * dx + dy * dy, i, n))
        if not cands:
            continue
        _, i, n = min(cands)
        used.add(i)
        name = re.sub(r"\s+", " ", n["text"]).strip()
        room = {
            "house": house_of(a["x"]),
            "floor": floor,
            "name": name[:1].upper() + name[1:] if name.islower() else name,
            "area": a["area"],
            "x": round((n["x"] + a["x"]) / 2, 3),
            "y": round((n["y"] + a["y"]) / 2, 3),
        }
        if "ESTUDIO" in name.upper():
            room["note"] = "Paso al arranque de la escalera de azotea (corredor libre 0.90 m); no es dormitorio."
        rooms.append(room)
    return rooms


def collect_stalls(msp):
    reg = REGIONS["PB"]
    stalls = []
    for e in msp:
        if e.dxftype() != "TEXT" or e.dxf.layer != "A-TEXTO":
            continue
        t = (e.dxf.text or "").replace(" ", "")
        if not STALL_RE.search(t):
            continue
        x, y = e.dxf.insert.x + reg["dx"], e.dxf.insert.y + reg["dy"]
        if not in_region(e.dxf.insert.x, e.dxf.insert.y, reg):
            continue
        # 1.85 de ancho (X) × 4.70 de fondo (Y), rótulo cerca del centro.
        stalls.append(box(x - 0.925, y - 2.35, x + 0.925, y + 2.35))
    return stalls


def collect_columns(msp, wall_union):
    reg = REGIONS["PB"]
    cols = []
    for e in msp:
        if e.dxf.layer != "E-COLUMNAS" or e.dxftype() != "LWPOLYLINE":
            continue
        raw = list(e.get_points("xy"))
        if len(raw) < 4:
            continue
        xs = [p[0] for p in raw]
        ys = [p[1] for p in raw]
        if not in_region((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, reg):
            continue
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if w < 0.18 or h < 0.18 or w > 0.45 or h > 0.45:
            continue
        poly = poly_from_entity(e, reg["dx"], reg["dy"])
        if poly is None:
            continue
        if wall_union.contains(poly.centroid):
            continue
        minx, miny, maxx, maxy = poly.bounds
        cols.append(
            {
                "house": house_of(poly.centroid.x),
                "x0": round(minx, 3),
                "y0": round(miny, 3),
                "x1": round(maxx, 3),
                "y1": round(maxy, 3),
            }
        )
    return cols


def collect_slabs(msp):
    """Devuelve losas (área grande), huecos de escalera y bases de tanque, en coords locales."""
    slabs = {h: {"PA": [], "AZ": []} for h in ("C1", "C2", "C3")}
    holes = {h: [] for h in ("C1", "C2", "C3")}
    tanks = {h: None for h in ("C1", "C2", "C3")}
    for floor, reg in SLAB_REGIONS.items():
        for e in msp:
            if e.dxf.layer != "E-LOSA" or e.dxftype() != "LWPOLYLINE":
                continue
            raw = list(e.get_points("xy"))
            if len(raw) < 3:
                continue
            xs = [p[0] for p in raw]
            ys = [p[1] for p in raw]
            if not in_region((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, reg):
                continue
            poly = poly_from_entity(e, reg["dx"], reg["dy"])
            if poly is None:
                continue
            h = house_of(poly.centroid.x)
            if poly.area > 20:
                slabs[h][floor].append(poly)
            elif 3.5 < poly.area < 12 and floor == "PA":
                holes[h].append(poly)
            elif 0.9 <= poly.area <= 1.3 and floor == "AZ":
                minx, miny, maxx, maxy = poly.bounds
                tanks[h] = {
                    "x0": round(minx, 3),
                    "y0": round(miny, 3),
                    "x1": round(maxx, 3),
                    "y1": round(maxy, 3),
                }
    return slabs, holes, tanks


def classify_wall(poly: Polygon, slab_union, boundary) -> str:
    minx, miny, maxx, maxy = poly.bounds
    c = poly.centroid
    for jx in JOINTS:
        if minx - 0.02 <= jx <= maxx + 0.02 and (maxx - minx) < 0.55:
            return "bloque"
        if abs(c.x - jx) < 0.30 and (maxx - minx) < 0.70:
            return "bloque"
    if boundary is not None and c.distance(boundary) < 0.42:
        return "exterior"
    if slab_union is not None and not slab_union.buffer(0.3).contains(c):
        return "exterior"
    return "interior"


def lot_polygon():
    # Contorno del lote en la planta arquitectónica (A-LOTE).
    return [(2.949, 13.357), (0.0, 0.0), (26.105, 0.0), (28.076, 8.724)]


def stair_direction(msp, hole_poly: Polygon) -> int:
    """+1 si se sube hacia +Y (el peldaño 1 está al sur)."""
    minx, miny, maxx, maxy = hole_poly.bounds
    samples = []
    for e in msp:
        if e.dxftype() != "TEXT" or e.dxf.layer != "A-TEXTO":
            continue
        t = (e.dxf.text or "").strip()
        if not re.fullmatch(r"\d{1,2}", t):
            continue
        n = int(t)
        if not 1 <= n <= 17:
            continue
        x, y = e.dxf.insert.x, e.dxf.insert.y
        # textos de la planta baja (origen)
        if minx - 0.8 <= x <= maxx + 0.8 and miny - 0.8 <= y <= maxy + 0.8:
            samples.append((n, y))
    if len(samples) < 3:
        return 1
    # correlación número vs Y: si el 1 está a menor Y, se sube hacia +Y
    nums = [s[0] for s in samples]
    ys = [s[1] for s in samples]
    n = len(samples)
    mx = sum(nums) / n
    my = sum(ys) / n
    cov = sum((a - mx) * (b - my) for a, b in samples)
    return 1 if cov > 0 else -1


def dump_poly(poly: Polygon):
    rc = ring_coords(poly)
    return rc


def iter_polygons(geom):
    if geom is None or geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        yield geom
    elif geom.geom_type in ("MultiPolygon", "GeometryCollection"):
        for part in geom.geoms:
            yield from iter_polygons(part)


def entries_union(entries):
    polys = [Polygon(e["ring"]) for e in entries if len(e.get("ring", [])) >= 3]
    return unary_union(polys) if polys else Polygon()


def push_parts(entries, geom, kind, source, min_area=0.02):
    added = 0.0
    for part in iter_polygons(make_valid(geom)):
        if part.area < min_area or thickness(part) > 0.45:
            continue
        rc = ring_coords(part, tol=0.012)
        if not rc:
            continue
        entries.append({"kind": kind, "ring": rc["outer"], "source": source})
        added += Polygon(rc["outer"]).length / 2.0
    return added


def oriented_rect(cx, cy, length, thick, angle):
    rect = box(-length / 2.0, -thick / 2.0, length / 2.0, thick / 2.0)
    rect = affinity.rotate(rect, angle, origin=(0, 0), use_radians=True)
    return affinity.translate(rect, cx, cy)


def bridge_opening(entries, cx, cy, length, angle, kind_hint):
    """Rellena el hueco del vano. El dintel y el antepecho los recorta el glTF."""
    if length < 0.35:
        return 0.0
    walls = entries_union(entries)
    if Point(cx, cy).distance(walls) <= 0.1:
        return 0.0
    best = None
    best_score = -1e9
    for ang in (angle, angle + math.pi / 2.0):
        piece = oriented_rect(cx, cy, length + 0.22, 0.15, ang)
        overlap = piece.intersection(walls.buffer(0.06)).area if not walls.is_empty else 0.0
        # Preferir la orientación que se entrega a las jambas y deja el centro en el hueco.
        score = overlap * 4.0 + piece.difference(walls.buffer(0.02)).area
        if score > best_score:
            best_score = score
            best = piece
    filler = best.difference(walls.buffer(0.012))
    kind = kind_hint or "interior"
    return push_parts(entries, filler, kind, "vano")


def exterior_gaps(slab, walls):
    edge = slab.exterior
    if edge.length < 1:
        return []
    n = max(8, int(edge.length / 0.25))
    samples = []
    for i in range(n):
        p = edge.interpolate(edge.length * i / n)
        samples.append(p)
    gaps = []
    run = []
    for p in samples + [None]:
        far = p is not None and p.distance(walls) > 0.32
        if far:
            run.append(p)
        elif run:
            if len(run) >= 4:
                gaps.append(LineString([(pt.x, pt.y) for pt in run]))
            run = []
    return gaps


def portal_parts(line: LineString):
    """Separa el portón de cochera (frente sur, y < 1.70) del resto del borde."""
    above = []
    run = []
    for x, y in line.coords:
        if y >= 1.70:
            run.append((x, y))
        elif len(run) >= 2:
            above.append(LineString(run))
            run = []
        else:
            run = []
    if len(run) >= 2:
        above.append(LineString(run))
    return [part for part in above if part.length >= 0.7]


def fill_boundary(entries, slab, kind_default, source, keep_portal=False):
    walls = entries_union(entries)
    added = 0.0
    for line in exterior_gaps(slab, walls):
        pieces = portal_parts(line) if keep_portal else [line]
        for piece in pieces:
            if piece.length < 0.7:
                continue
            band = piece.buffer(0.075, cap_style=2, join_style=2)
            band = band.intersection(slab.buffer(0.08))
            band = band.difference(walls.buffer(0.015))
            added += push_parts(entries, band, kind_default, source)
            walls = entries_union(entries)
    return added


def ensure_party_walls(houses):
    """Dos muros de 15 cm, uno a cada lado de la junta de 10 cm."""
    added = {h: {"PB": 0.0, "PA": 0.0} for h in ("C1", "C2", "C3")}
    pairs = ((9.0, "C1", "C2"), (17.75, "C2", "C3"))
    for jx, left, right in pairs:
        for floor in ("PB", "PA"):
            def slab_of(name):
                data = houses[name]["slabs"].get(floor) or houses[name]["slabs"].get("PA")
                if not data:
                    return None
                return Polygon(data["outer"], data.get("holes") or [])

            sa, sb = slab_of(left), slab_of(right)
            if sa is None or sb is None:
                continue
            line = LineString([(jx, -2), (jx, 20)])
            ia = line.intersection(sa.buffer(0.35))
            ib = line.intersection(sb.buffer(0.35))
            if ia.is_empty or ib.is_empty:
                continue
            y0 = max(ia.bounds[1], ib.bounds[1])
            y1 = min(ia.bounds[3], ib.bounds[3])
            if y1 - y0 < 1.5:
                continue
            for name, side in ((left, -1), (right, 1)):
                cx = jx + side * 0.125  # 5 cm de junta + 7.5 cm al eje del muro de 15
                entries = houses[name]["walls"][floor]
                walls = entries_union(entries)
                missing = []
                run = None
                y = y0
                while y <= y1 + 1e-6:
                    covered = Point(cx, y).distance(walls) <= 0.09
                    if not covered and run is None:
                        run = y
                    if covered and run is not None:
                        missing.append((run, y))
                        run = None
                    y += 0.2
                if run is not None:
                    missing.append((run, y1))
                for a, b in missing:
                    if b - a < 0.55:
                        continue
                    piece = box(cx - 0.075, a, cx + 0.075, b)
                    piece = piece.difference(walls.buffer(0.01))
                    got = push_parts(entries, piece, "bloque", "junta")
                    added[name][floor] += got
                    walls = entries_union(entries)
    return added


def ensure_stair_walls(houses):
    added = {h: {"PB": 0.0, "PA": 0.0} for h in ("C1", "C2", "C3")}
    for name, house in houses.items():
        stair = house.get("stair")
        if not stair:
            continue
        well = box(stair["x0"], stair["y0"], stair["x1"], stair["y1"])
        coords = list(well.exterior.coords)
        for floor in ("PB", "PA"):
            entries = house["walls"][floor]
            openings = []
            for w in house["windows"]:
                if w["floor"] == floor:
                    openings.append(Point(w["x"], w["y"]))
            for d in house["doors"]:
                if d["floor"] == floor:
                    openings.append(Point((d["x1"] + d["x2"]) / 2, (d["y1"] + d["y2"]) / 2))
            for a, b in zip(coords, coords[1:]):
                seg = LineString([a, b])
                if seg.length < 0.45:
                    continue
                mid = seg.interpolate(0.5, normalized=True)
                if any(mid.distance(p) < 0.7 for p in openings):
                    continue
                walls = entries_union(entries)
                if mid.distance(walls) <= 0.22:
                    continue
                band = seg.buffer(0.12, cap_style=2)
                band = band.difference(well.buffer(-0.02))
                band = band.difference(walls.buffer(0.012))
                added[name][floor] += push_parts(entries, band, "interior", "escalera")
    return added


def ensure_parapets(houses):
    """Pretil de 1.00 m en todo el borde de azotea que el DXF no cerró."""
    added = {h: 0.0 for h in ("C1", "C2", "C3")}
    for name, house in houses.items():
        data = house["slabs"].get("AZ")
        if not data:
            continue
        slab = Polygon(data["outer"], data.get("holes") or [])
        existing = [Polygon(r) for r in house["parapet"] if len(r) >= 3]
        walls = unary_union(existing) if existing else Polygon()
        for line in exterior_gaps(slab, walls):
            if line.length < 0.8:
                continue
            band = line.buffer(0.06, cap_style=2, join_style=2)
            band = band.intersection(slab.buffer(0.02)).difference(slab.buffer(-0.14))
            band = band.difference(walls.buffer(0.02))
            for part in iter_polygons(make_valid(band)):
                if part.area < 0.03:
                    continue
                rc = ring_coords(part, tol=0.015)
                if not rc:
                    continue
                house["parapet"].append(rc["outer"])
                added[name] += Polygon(rc["outer"]).length / 2.0
                walls = unary_union([walls, part])
    return added


def uncovered_edges(slab, walls, min_len=1.15, keep_portal=False):
    """Longitud de borde exterior todavía sin muro. En PB no cuenta el portón sur."""
    total = 0.0
    for line in exterior_gaps(slab, walls):
        pieces = portal_parts(line) if keep_portal else [line]
        for piece in pieces:
            if piece.length >= min_len:
                total += piece.length
    return total


def complete_walls(houses, dxf_len):
    """Repone muros que el DXF deja como hueco entre polilíneas y audita longitudes."""
    synth = {fl: {h: 0.0 for h in ("C1", "C2", "C3")} for fl in ("PB", "PA", "AZ")}
    party = ensure_party_walls(houses)
    stairs = ensure_stair_walls(houses)
    for floor in ("PB", "PA"):
        for name, house in houses.items():
            data = house["slabs"].get(floor)
            if not data:
                continue
            slab = Polygon(data["outer"], data.get("holes") or [])
            entries = house["walls"][floor]
            boundary = slab.boundary
            for win in house["windows"]:
                if win["floor"] != floor:
                    continue
                if floor == "PB" and win["y"] < 1.55:
                    continue
                hint = "exterior" if Point(win["x"], win["y"]).distance(boundary) < 0.55 else "interior"
                got = bridge_opening(entries, win["x"], win["y"], win["width"], win["angle"], hint)
                synth[floor][name] += got
            for door in house["doors"]:
                if door["floor"] != floor:
                    continue
                dx, dy = door["x2"] - door["x1"], door["y2"] - door["y1"]
                length = math.hypot(dx, dy)
                ang = math.atan2(dy, dx) if length else 0.0
                mx, my = (door["x1"] + door["x2"]) / 2.0, (door["y1"] + door["y2"]) / 2.0
                if floor == "PB" and my < 1.55:
                    continue
                hint = "exterior" if Point(mx, my).distance(boundary) < 0.55 else "interior"
                synth[floor][name] += bridge_opening(entries, mx, my, length, ang, hint)
            synth[floor][name] += fill_boundary(
                entries, slab, "exterior", "fachada", keep_portal=(floor == "PB")
            )
            synth[floor][name] += party[name][floor] + stairs[name][floor]
    parapet_added = ensure_parapets(houses)
    for name, length in parapet_added.items():
        synth["AZ"][name] += length

    rows = []
    failures = []
    for floor in ("PB", "PA"):
        for name, house in houses.items():
            from_dxf = 0.0
            for wall in house["walls"][floor]:
                if wall.get("source") == "dxf":
                    from_dxf += Polygon(wall["ring"]).length / 2.0
            ref = dxf_len[floor][name]
            rows.append(
                {
                    "house": name,
                    "floor": floor,
                    "dxf": round(ref, 2),
                    "fromDxf": round(from_dxf, 2),
                    "synthesized": round(synth[floor][name], 2),
                }
            )
            if ref > 1 and from_dxf < ref * 0.97:
                failures.append(
                    f"{name} {floor}: se perdió muro del DXF ({from_dxf:.1f} m de {ref:.1f} m)"
                )
            data = house["slabs"].get(floor)
            if data:
                slab = Polygon(data["outer"], data.get("holes") or [])
                gap = uncovered_edges(
                    slab, entries_union(house["walls"][floor]), keep_portal=(floor == "PB")
                )
                if gap > 1.2:
                    failures.append(f"{name} {floor}: fachada sin muro, {gap:.1f} m de borde")
    for name, house in houses.items():
        ref = dxf_len["AZ"][name]
        got = sum(Polygon(r).length / 2.0 for r in house["parapet"] if len(r) >= 3)
        # El pretil repuesto alarga el total; lo conservado no puede ser menor que el DXF.
        from_dxf = min(got, ref)
        rows.append(
            {
                "house": name,
                "floor": "AZ",
                "dxf": round(ref, 2),
                "fromDxf": round(from_dxf, 2),
                "synthesized": round(max(0.0, got - ref), 2),
            }
        )
        if ref > 1 and from_dxf < ref * 0.97:
            failures.append(f"{name} AZ: se perdió pretil del DXF ({from_dxf:.1f} m de {ref:.1f} m)")
        data = house["slabs"].get("AZ")
        if data:
            slab = Polygon(data["outer"], data.get("holes") or [])
            walls = unary_union([Polygon(r) for r in house["parapet"] if len(r) >= 3])
            gap = uncovered_edges(slab, walls, min_len=1.4)
            if gap > 1.5:
                failures.append(f"{name} AZ: pretil incompleto, {gap:.1f} m de borde")
        if not house.get("celosia"):
            failures.append(f"{name} AZ: sin celosía al norte")
    return {"ok": not failures, "failures": failures, "rows": rows}


def main():
    doc = ezdxf.readfile(DXF)
    msp = doc.modelspace()

    lot = lot_polygon()
    lot_poly = Polygon(lot)
    print(f"lote {lot_poly.area:.2f} m² (rótulo 288.52)")

    wall_sets = {fl: collect_walls(msp, fl) for fl in ("PB", "PA", "AZ")}
    print("muros", {k: len(v) for k, v in wall_sets.items()})

    slabs_raw, holes_raw, tanks = collect_slabs(msp)
    for h in ("C1", "C2", "C3"):
        print(
            h,
            "losas PA",
            [round(p.area, 2) for p in slabs_raw[h]["PA"]],
            "AZ",
            [round(p.area, 2) for p in slabs_raw[h]["AZ"]],
            "huecos",
            [round(p.area, 2) for p in holes_raw[h]],
            "tanque",
            tanks[h],
        )

    # Unión de losa de entrepiso por casa (huella techada).
    slab_by_house = {}
    for h in ("C1", "C2", "C3"):
        parts = slabs_raw[h]["PA"] or slabs_raw[h]["AZ"]
        slab_by_house[h] = unary_union(parts) if parts else None

    all_slab = unary_union([p for p in slab_by_house.values() if p is not None])
    boundary = all_slab.boundary if all_slab is not None else None

    # Muros PB para clasificar puertas.
    pb_union = unary_union(wall_sets["PB"]) if wall_sets["PB"] else Polygon()
    pa_union = unary_union(wall_sets["PA"]) if wall_sets["PA"] else Polygon()

    houses = {}
    rooms = []
    for h in ("C1", "C2", "C3"):
        houses[h] = {
            "walls": {"PB": [], "PA": []},
            "parapet": [],
            "slabs": {},
            "windows": [],
            "doors": [],
            "columns": [],
            "stair": None,
            "parking": None,
            "tank": tanks[h],
            "caseta": None,
        }

    dxf_len = {fl: {h: 0.0 for h in ("C1", "C2", "C3")} for fl in ("PB", "PA", "AZ")}

    for floor in ("PB", "PA"):
        for poly in wall_sets[floor]:
            h = house_of(poly.centroid.x)
            kind = classify_wall(poly, slab_by_house.get(h), boundary)
            rc = ring_coords(poly, tol=0.01)
            if not rc:
                continue
            houses[h]["walls"][floor].append({"kind": kind, "ring": rc["outer"], "source": "dxf"})
            dxf_len[floor][h] += poly.length / 2.0
    for poly in wall_sets["AZ"]:
        h = house_of(poly.centroid.x)
        rc = ring_coords(poly, tol=0.01)
        if not rc:
            continue
        # Pretil: banda delgada alrededor de la azotea.
        if thickness(poly) > 0.22:
            continue
        houses[h]["parapet"].append(rc["outer"])
        dxf_len["AZ"][h] += poly.length / 2.0

    for floor in ("PB", "PA"):
        segs = collect_segments(msp, "A-VENTANAS", floor)
        wins = cluster_windows(segs)
        print(f"ventanas {floor}: {len(wins)} (de {len(segs)} segmentos)")
        for w in wins:
            # Muro ciego en el lindero poniente: sin vanos.
            if w["x"] < 0.55:
                continue
            prof = window_profile(w, floor)
            h = house_of(w["x"])
            houses[h]["windows"].append({"floor": floor, **w, **prof})

    for floor, union in (("PB", pb_union), ("PA", pa_union)):
        doors = collect_doors(msp, floor, union)
        print(f"puertas {floor}: {len(doors)}")
        for d in doors:
            h = house_of((d["x1"] + d["x2"]) / 2)
            houses[h]["doors"].append({"floor": floor, **d})

    for floor in ("PB", "PA"):
        rooms.extend(pair_rooms(collect_texts(msp, floor), floor))
    # Azotea: terraza, caseta (rótulos grandes).
    az_rooms = pair_rooms(collect_texts(msp, "AZ"), "AZ")
    rooms.extend(az_rooms)
    print(f"ambientes {len(rooms)}")
    for r in rooms:
        if r["floor"] != "AZ":
            print(f"  {r['house']} {r['floor']:2} {r['area']:6.2f}  {r['name']}")

    cols = collect_columns(msp, pb_union.buffer(0.02) if not pb_union.is_empty else pb_union)
    print(f"columnas libres {len(cols)}")
    for c in cols:
        houses[c["house"]]["columns"].append({k: c[k] for k in ("x0", "y0", "x1", "y1")})

    stalls = collect_stalls(msp)
    print(f"puestos 1.85×4.70: {len(stalls)}")
    if stalls:
        for h in ("C1", "C2", "C3"):
            mine = [s for s in stalls if house_of(s.centroid.x) == h]
            if not mine:
                continue
            u = unary_union(mine)
            minx, miny, maxx, maxy = u.bounds
            houses[h]["parking"] = {
                "x0": round(minx, 3),
                "y0": round(miny, 3),
                "x1": round(maxx, 3),
                "y1": round(maxy, 3),
                "polygon": u,
                "approximate": True,
                "note": "Dos puestos de 1.85×4.70 según rótulo; el área de cochera del cuadro es mayor (incluye circulación).",
            }

    for h in ("C1", "C2", "C3"):
        hole_parts = holes_raw[h]
        hole = unary_union(hole_parts) if hole_parts else None
        for fl in ("PA", "AZ"):
            parts = slabs_raw[h][fl]
            if not parts:
                continue
            slab = unary_union(parts)
            if hole is not None and slab.intersection(hole).area > 1.0:
                # Ojo de escalera en entrepiso y en azotea (la caseta lo cubre arriba).
                slab = slab.difference(hole.buffer(0.02))
            rc = ring_coords(slab, tol=0.015)
            if rc:
                houses[h]["slabs"][fl] = rc
        # Losa de piso PB: misma huella techada, sin perforar la escalera.
        if slabs_raw[h]["PA"]:
            ground = unary_union(slabs_raw[h]["PA"])
            rc = ring_coords(ground, tol=0.015)
            if rc:
                houses[h]["slabs"]["PB"] = rc
        if hole is not None and hole.geom_type == "Polygon":
            minx, miny, maxx, maxy = hole.bounds
            direction = stair_direction(msp, hole)
            houses[h]["stair"] = {
                "x0": round(minx, 3),
                "y0": round(miny, 3),
                "x1": round(maxx, 3),
                "y1": round(maxy, 3),
                "dir": direction,
                "risers": 17,
                "riser": 0.1765,
                "width": 1.0,
            }
            outer = hole.buffer(0.15, join_style=2)
            if outer.geom_type == "Polygon":
                minx, miny, maxx, maxy = outer.bounds
                houses[h]["caseta"] = {
                    "x0": round(minx, 3),
                    "y0": round(miny, 3),
                    "x1": round(maxx, 3),
                    "y1": round(maxy, 3),
                    "void": {
                        "x0": round(hole.bounds[0], 3),
                        "y0": round(hole.bounds[1], 3),
                        "x1": round(hole.bounds[2], 3),
                        "y1": round(hole.bounds[3], 3),
                    },
                    "approximate": True,
                    "note": "Huella derivada del ojo de escalera + 15 cm de muro. El plano marca N+8.20 [VAR]. La cubierta a dos aguas es una aproximación: el rótulo da un nivel, no un faldón.",
                }

    # Tragaluces: posición del rótulo (aproximada) y área rotulada.
    skylights = {
        "C1": [{"x": 4.90, "y": 11.20, "w": 0.60, "d": 1.00, "area": 0.60, "name": "Tragaluz núcleo"}],
        "C2": [{"x": 10.00, "y": 10.30, "w": 0.60, "d": 1.00, "area": 0.60, "name": "Tragaluz núcleo"}],
        "C3": [{"x": 21.20, "y": 7.90, "w": 1.00, "d": 1.00, "area": 1.00, "name": "Tragaluz sala"}],
    }
    for h, lights in skylights.items():
        houses[h]["skylights"] = lights
        az = houses[h]["slabs"].get("AZ")
        if not az:
            continue
        slab = Polygon(az["outer"], az.get("holes") or [])
        for sk in lights:
            hole = box(sk["x"] - sk["w"] / 2, sk["y"] - sk["d"] / 2, sk["x"] + sk["w"] / 2, sk["y"] + sk["d"] / 2)
            if slab.intersects(hole):
                slab = slab.difference(hole)
        rc = ring_coords(slab, tol=0.015)
        if rc:
            houses[h]["slabs"]["AZ"] = rc

    # Bordes norte de la losa de azotea (celosía).
    for h in ("C1", "C2", "C3"):
        az = houses[h]["slabs"].get("AZ")
        edges = []
        if az:
            outer = az["outer"] + [az["outer"][0]]
            poly = Polygon(az["outer"])
            c = poly.centroid
            for a, b in zip(outer, outer[1:]):
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                dx, dy = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dy)
                if length < 0.4:
                    continue
                # normal hacia afuera: perpendicular que se aleja del centroide
                nx, ny = -dy / length, dx / length
                if (mx + nx * 0.2 - c.x) ** 2 + (my + ny * 0.2 - c.y) ** 2 < (mx - nx * 0.2 - c.x) ** 2 + (
                    my - ny * 0.2 - c.y
                ) ** 2:
                    nx, ny = -nx, -ny
                # Norte del plano = +Y. La celosía mira al vecino del norte.
                if ny > 0.45:
                    edges.append([[round(a[0], 3), round(a[1], 3)], [round(b[0], 3), round(b[1], 3)]])
        houses[h]["celosia"] = edges

    for h in ("C1", "C2", "C3"):
        park = houses[h]["parking"]
        pb = houses[h]["slabs"].get("PB")
        if park and pb and park.get("polygon") is not None:
            slab = Polygon(pb["outer"], pb.get("holes") or [])
            piece = park["polygon"].intersection(slab)
            if not piece.is_empty and piece.area > 1:
                if piece.geom_type == "MultiPolygon":
                    piece = max(piece.geoms, key=lambda g: g.area)
                tile = slab.difference(piece.buffer(0.02))
                pr = ring_coords(piece, tol=0.02)
                tr = ring_coords(tile, tol=0.02)
                if pr:
                    park["ring"] = pr
                if tr:
                    houses[h]["floorTile"] = tr
            del park["polygon"]

    audit = complete_walls(houses, dxf_len)
    if not audit["ok"]:
        print("AUDITORÍA DE MUROS: falló", file=sys.stderr)
        for msg in audit["failures"]:
            print(" -", msg, file=sys.stderr)
        sys.exit(1)
    print("Auditoría de muros: OK")
    for row in audit["rows"]:
        print(
            f"  {row['house']} {row['floor']:2} DXF {row['dxf']:6.1f} m  "
            f"conservado {row['fromDxf']:6.1f}  repuesto {row['synthesized']:6.1f}"
        )

    model = {
        "project": "Casas mínimas rev. 4j",
        "place": "Pje. Quinta Amalia y Av. Santiago, Mejicanos, San Salvador",
        "units": "m",
        "north": "+Y",
        "lotAreaLabel": 288.52,
        "lotAreaComputed": round(lot_poly.area, 2),
        "levels": {
            "PB": 0.0,
            "PA": 3.0,
            "AZ": 6.0,
            "parapet": 7.0,
            "celosia": 7.8,
            "casetaWall": 8.05,
            "casetaRidge": 8.50,
            "casetaLabel": 8.20,
        },
        "slabThickness": SLAB_T,
        "joints": list(JOINTS),
        "jointWidth": 0.10,
        "lot": [[round(x, 3), round(y, 3)] for x, y in lot],
        "lotDividers": [
            [[9.0, 0.0], [9.0, 12.242]],
            [[17.75, 0.0], [17.75, 10.628]],
        ],
        "streets": {
            "south": "Calle local (frente sur 26.11 m)",
            "east": "Avenida Santiago",
        },
        "houses": houses,
        "rooms": rooms,
        "wallAudit": audit,
        "approximations": [
            "Espesor de losa 15 cm (no está acotado en el DXF; los cielos falsos C-1 a N+2.75 y C-2/C-3 a N+5.55 no se modelan).",
            "Altura de puertas 2.10 m y alturas de ventana, salvo la ventana sur del estudio de C1/C2 (1.20×1.50).",
            "Puestos de cochera 1.85×4.70 colocados en torno al rótulo; el área total de cochera del cuadro es mayor.",
            "NPT cochera −0.05 y patio-pozo −0.10 según rótulo; el patio no tiene losa propia modelada.",
            "Celosía norte de 1.80 m: el DXF no conservó el color (verde 1.00 / rojo 1.80). Se aplica a los bordes de losa cuyo normal mira al norte.",
            "Caseta: huella = ojo de escalera + 15 cm. Cubierta a dos aguas aproximada; el rótulo indica N+8.20 [VAR], no un faldón.",
            "Tragaluces ubicados en el punto del rótulo, con el área indicada.",
            "Tanque 750 L: base 1.20×0.90×0.12 y columna 20×20 hasta N+7.08 según plano; el cuerpo del tanque es esquemático.",
            "Barandales de escalera y portón de cochera son esquemáticos.",
            "Pendiente de azotea 1.5 % hacia la calle: no modelada (losa horizontal a N+6.00).",
            "Muro poniente ciego (sin vanos) según nota del plano.",
            "Repello interior/exterior asignado por muro (perímetro vs tabique), no por cara. Medianeras de la junta: bloque visto.",
        ],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
    meta = {
        "project": model["project"],
        "place": model["place"],
        "north": model["north"],
        "lot": model["lot"],
        "lotAreaLabel": model["lotAreaLabel"],
        "lotAreaComputed": model["lotAreaComputed"],
        "lotDividers": model["lotDividers"],
        "streets": model["streets"],
        "joints": model["joints"],
        "jointWidth": model["jointWidth"],
        "levels": model["levels"],
        "rooms": rooms,
        "approximations": model["approximations"],
        "latitude": 13.7,
    }
    META.parent.mkdir(parents=True, exist_ok=True)
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size/1024:.0f} KiB)")

    # Vista de control
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(12, 8), dpi=110)
        lx, ly = zip(*(lot + [lot[0]]))
        ax.plot(lx, ly, color="#888", lw=1)
        colors = {"exterior": "#8a5a44", "interior": "#222", "bloque": "#b5522a"}
        for h in houses.values():
            for floor, col in (("PB", None),):
                for w in h["walls"][floor]:
                    xs = [p[0] for p in w["ring"]] + [w["ring"][0][0]]
                    ys = [p[1] for p in w["ring"]] + [w["ring"][0][1]]
                    ax.fill(xs, ys, color=colors[w["kind"]], alpha=0.85, lw=0)
            for w in h["windows"]:
                if w["floor"] != "PB":
                    continue
                ax.plot(w["x"], w["y"], "o", color="#1d4e89", ms=3)
            if h["stair"]:
                s = h["stair"]
                ax.add_patch(
                    plt.Rectangle(
                        (s["x0"], s["y0"]),
                        s["x1"] - s["x0"],
                        s["y1"] - s["y0"],
                        fill=False,
                        ec="#0a0",
                        lw=1,
                    )
                )
            if h["parking"]:
                p = h["parking"]
                ax.add_patch(
                    plt.Rectangle(
                        (p["x0"], p["y0"]),
                        p["x1"] - p["x0"],
                        p["y1"] - p["y0"],
                        fill=False,
                        ec="#c80",
                        lw=1,
                    )
                )
        for r in rooms:
            if r["floor"] == "PB":
                ax.text(r["x"], r["y"], r["name"][:18], fontsize=5, ha="center", color="#033")
        ax.set_aspect("equal")
        ax.set_title("PB muros / ventanas / escalera / cochera")
        fig.tight_layout()
        fig.savefig("/tmp/plan-pb.png")
        print("plot /tmp/plan-pb.png")
    except Exception as exc:
        print("plot skipped", exc)


if __name__ == "__main__":
    main()
