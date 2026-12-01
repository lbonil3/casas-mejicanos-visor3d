#!/usr/bin/env node
/**
 * Construye public/models/casas.glb a partir de data/model.json
 * y las texturas CC0 en textures/.
 *
 * Nodos con nombre C1_PB, C1_PA, C1_AZ, … para los interruptores del visor.
 */
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import * as THREE from 'three';
import { Brush, Evaluator, SUBTRACTION } from 'three-bvh-csg';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Document, NodeIO, Texture } from '@gltf-transform/core';
import {
  KHRMaterialsIOR,
  KHRMaterialsTransmission,
  KHRMaterialsVolume,
} from '@gltf-transform/extensions';
import sharp from 'sharp';

const ROOT = path.resolve(import.meta.dirname, '..');
const model = JSON.parse(await readFile(path.join(ROOT, 'data/model.json'), 'utf8'));
const manifest = JSON.parse(await readFile(path.join(ROOT, 'textures/manifest.json'), 'utf8'));

const T = model.slabThickness;
const Z = model.levels;
const SOFFIT_PB = Z.PA - T;
const SOFFIT_PA = Z.AZ - T;

const buckets = [];

function add(parent, name, matKey, geom) {
  if (!geom || geom.getAttribute('position')?.count < 3) return;
  buckets.push({ parent, name, matKey, geom });
}

function safeGeom(build) {
  try {
    const g = build();
    if (!g || !g.getAttribute('position') || g.getAttribute('position').count < 3) return null;
    const arr = g.getAttribute('position').array;
    for (let i = 0; i < arr.length; i += 30) {
      if (!Number.isFinite(arr[i])) return null;
    }
    return g;
  } catch (err) {
    console.warn('  geometría omitida:', err.message);
    return null;
  }
}

function extrudeRing(ring, holes, z0, z1) {
  if (!ring || ring.length < 3 || z1 <= z0) return null;
  return safeGeom(() => {
    const shape = new THREE.Shape();
    shape.moveTo(ring[0][0], ring[0][1]);
    for (let i = 1; i < ring.length; i++) shape.lineTo(ring[i][0], ring[i][1]);
    for (const hole of holes || []) {
      if (!hole || hole.length < 3) continue;
      const path = new THREE.Path();
      path.moveTo(hole[0][0], hole[0][1]);
      for (let i = 1; i < hole.length; i++) path.lineTo(hole[i][0], hole[i][1]);
      shape.holes.push(path);
    }
    const geom = new THREE.ExtrudeGeometry(shape, { depth: z1 - z0, bevelEnabled: false, curveSegments: 1 });
    geom.rotateX(-Math.PI / 2);
    geom.translate(0, z0, 0);
    geom.computeVertexNormals();
    return geom;
  });
}

function boxGeom(x0, y0, z0, x1, y1, z1) {
  const sx = Math.abs(x1 - x0);
  const sy = Math.abs(z1 - z0);
  const sz = Math.abs(y1 - y0);
  if (sx < 1e-4 || sy < 1e-4 || sz < 1e-4) return null;
  const g = new THREE.BoxGeometry(sx, sy, sz);
  g.translate((x0 + x1) / 2, (z0 + z1) / 2, -((y0 + y1) / 2));
  return g;
}

function orientedBox(length, height, depth, theta, x, y, z) {
  const g = new THREE.BoxGeometry(length, height, depth);
  g.rotateY(theta);
  g.translate(x, z, -y);
  return g;
}

function merge(list) {
  const clean = list.filter(Boolean).map((g) => {
    const src = g.index ? g.toNonIndexed() : g;
    if (!src.getAttribute('normal')) src.computeVertexNormals();
    for (const name of [...Object.keys(src.attributes)]) {
      if (name !== 'position' && name !== 'normal') src.deleteAttribute(name);
    }
    return src;
  });
  if (!clean.length) return null;
  if (clean.length === 1) return clean[0];
  return mergeGeometries(clean, false);
}

function bboxOverlaps(a, b, pad = 0.08) {
  a.computeBoundingBox();
  b.computeBoundingBox();
  const A = a.boundingBox;
  const B = b.boundingBox;
  return !(
    A.max.x < B.min.x - pad ||
    A.min.x > B.max.x + pad ||
    A.max.y < B.min.y - pad ||
    A.min.y > B.max.y + pad ||
    A.max.z < B.min.z - pad ||
    A.min.z > B.max.z + pad
  );
}

const evaluator = new Evaluator();
evaluator.useGroups = false;
evaluator.attributes = ['position', 'normal'];

function cutOpenings(geom, cuts) {
  let current = geom;
  let n = 0;
  for (const cut of cuts) {
    if (!bboxOverlaps(current, cut)) continue;
    try {
      const a = new Brush(current);
      const b = new Brush(cut);
      a.updateMatrixWorld(true);
      b.updateMatrixWorld(true);
      const result = evaluator.evaluate(a, b, SUBTRACTION);
      const next = result.geometry;
      if (!next?.getAttribute('position') || next.getAttribute('position').count < 6) continue;
      current = next;
      n++;
    } catch (err) {
      console.warn('  CSG:', err.message);
    }
  }
  return { geom: current, cuts: n };
}

function finalize(geom, tileMeters) {
  const g = geom.index ? geom.toNonIndexed() : geom.clone();
  g.computeVertexNormals();
  const pos = g.getAttribute('position');
  const nor = g.getAttribute('normal');
  const uvs = new Float32Array(pos.count * 2);
  const scale = tileMeters || 1;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const nx = Math.abs(nor.getX(i));
    const ny = Math.abs(nor.getY(i));
    const nz = Math.abs(nor.getZ(i));
    let u;
    let v;
    if (ny >= nx && ny >= nz) {
      u = x;
      v = -z;
    } else if (nx >= nz) {
      u = -z;
      v = y;
    } else {
      u = x;
      v = y;
    }
    uvs[i * 2] = u / scale;
    uvs[i * 2 + 1] = v / scale;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  return g;
}

function pointInRing(x, y, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const yi = ring[i][1];
    const yj = ring[j][1];
    if (yi > y !== yj > y) {
      const xi = ring[i][0];
      const xj = ring[j][0];
      const xCross = ((xj - xi) * (y - yi)) / (yj - yi || 1e-12) + xi;
      if (x < xCross) inside = !inside;
    }
  }
  return inside;
}

function distToSeg(px, py, ax, ay, bx, by) {
  const dx = bx - ax;
  const dy = by - ay;
  const len2 = dx * dx + dy * dy || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2));
  return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
}

function ringDistance(x, y, ring) {
  if (pointInRing(x, y, ring)) return 0;
  let best = Infinity;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i];
    const b = ring[(i + 1) % ring.length];
    best = Math.min(best, distToSeg(x, y, a[0], a[1], b[0], b[1]));
  }
  return best;
}

function openingCuts(house, floor, z0) {
  const cuts = [];
  for (const w of house.windows) {
    if (w.floor !== floor) continue;
    const zA = z0 + w.sill;
    const zB = zA + w.height;
    const geom = orientedBox(w.width + 0.02, w.height + 0.02, 0.28, w.angle, w.x, w.y, (zA + zB) / 2);
    cuts.push({ geom, x: w.x, y: w.y });
  }
  for (const d of house.doors) {
    if (d.floor !== floor) continue;
    const dx = d.x2 - d.x1;
    const dy = d.y2 - d.y1;
    const len = Math.hypot(dx, dy);
    if (len < 0.3) continue;
    const theta = Math.atan2(dy, dx);
    const mx = (d.x1 + d.x2) / 2;
    const my = (d.y1 + d.y2) / 2;
    // El corte sigue el vano; si la hoja abre perpendicular, se prueban ambos ejes.
    for (const ang of [theta, theta + Math.PI / 2]) {
      const geom = orientedBox(len + 0.02, d.height, 0.28, ang, mx, my, z0 + d.height / 2);
      cuts.push({ geom, x: mx, y: my });
    }
  }
  return cuts;
}

const KIND = { exterior: 'repello_ext', interior: 'repello_int', bloque: 'bloque' };

console.log('muros y vanos…');
for (const id of ['C1', 'C2', 'C3']) {
  const house = model.houses[id];
  for (const floor of ['PB', 'PA']) {
    const z0 = floor === 'PB' ? Z.PB : Z.PA;
    const z1 = floor === 'PB' ? SOFFIT_PB : SOFFIT_PA;
    const cuts = openingCuts(house, floor, z0);
    const groups = { exterior: [], interior: [], bloque: [] };
    for (const wall of house.walls[floor]) {
      const solid = extrudeRing(wall.ring, [], z0, z1);
      if (!solid) continue;
      const mine = cuts.filter((cut) => ringDistance(cut.x, cut.y, wall.ring) < 0.2).map((cut) => cut.geom);
      const { geom, cuts: n } = cutOpenings(solid, mine);
      if (n) process.stdout.write(`${id} ${floor} −${n} `);
      groups[wall.kind] ||= [];
      groups[wall.kind].push(geom);
    }
    for (const [kind, geoms] of Object.entries(groups)) {
      if (!geoms.length) continue;
      add(`${id}_${floor}`, `${id}_${floor}_muros_${kind}`, KIND[kind], merge(geoms, false));
    }
  }

  const parapet = [];
  for (const ring of house.parapet) {
    const g = extrudeRing(ring, [], Z.AZ, Z.parapet);
    if (g) parapet.push(g);
  }
  if (parapet.length) add(`${id}_AZ`, `${id}_AZ_pretil`, 'repello_ext', merge(parapet, false));

  // Losas estructurales y acabados.
  const slabPA = house.slabs.PA;
  if (slabPA) {
    add(`${id}_PA`, `${id}_PA_losa`, 'concreto', extrudeRing(slabPA.outer, slabPA.holes, SOFFIT_PB, Z.PA - 0.015));
    add(`${id}_PA`, `${id}_PA_piso`, 'ceramica', extrudeRing(slabPA.outer, slabPA.holes, Z.PA - 0.015, Z.PA));
  }
  const tile = house.floorTile || house.slabs.PB;
  if (tile) {
    add(`${id}_PB`, `${id}_PB_piso`, 'ceramica', extrudeRing(tile.outer, tile.holes, -0.015, 0));
  }
  if (house.parking?.ring) {
    const p = house.parking.ring;
    add(`${id}_PB`, `${id}_PB_cochera`, 'concreto_piso', extrudeRing(p.outer, p.holes, -0.07, -0.05));
    // Portón esquemático en el frente (y ≈ 1.08).
    const bars = [];
    const x0 = house.parking.x0;
    const x1 = house.parking.x1;
    const y = 1.08;
    for (let x = x0 + 0.06; x < x1; x += 0.14) {
      const g = boxGeom(x, y - 0.02, 0.02, x + 0.025, y + 0.02, 2.05);
      if (g) bars.push(g);
    }
    const rail1 = boxGeom(x0, y - 0.03, 2.02, x1, y + 0.03, 2.08);
    const rail2 = boxGeom(x0, y - 0.03, 1.0, x1, y + 0.03, 1.06);
    if (rail1) bars.push(rail1);
    if (rail2) bars.push(rail2);
    if (bars.length) add(`${id}_PB`, `${id}_PB_porton`, 'metal', merge(bars, false));
  }
  const slabAZ = house.slabs.AZ;
  if (slabAZ) {
    add(`${id}_AZ`, `${id}_AZ_losa`, 'concreto', extrudeRing(slabAZ.outer, slabAZ.holes, SOFFIT_PA, Z.AZ - 0.02));
    add(`${id}_AZ`, `${id}_AZ_membrana`, 'membrana', extrudeRing(slabAZ.outer, slabAZ.holes, Z.AZ - 0.02, Z.AZ));
  }

  // Columnas de la planta baja (las que no quedan dentro de un muro).
  const cols = [];
  for (const c of house.columns) {
    const g = boxGeom(c.x0, c.y0, -0.05, c.x1, c.y1, SOFFIT_PB);
    if (g) cols.push(g);
  }
  if (cols.length) add(`${id}_PB`, `${id}_PB_columnas`, 'concreto', merge(cols, false));

  // Puertas, vidrio y marcos.
  const doors = { PB: [], PA: [] };
  const glass = { PB: [], PA: [] };
  const frames = { PB: [], PA: [] };
  for (const d of house.doors) {
    const dx = d.x2 - d.x1;
    const dy = d.y2 - d.y1;
    const len = Math.hypot(dx, dy);
    if (len < 0.35) continue;
    const theta = Math.atan2(dy, dx);
    const z0 = d.floor === 'PB' ? Z.PB : Z.PA;
    doors[d.floor].push(orientedBox(Math.max(0.4, len - 0.03), d.height - 0.02, 0.04, theta, (d.x1 + d.x2) / 2, (d.y1 + d.y2) / 2, z0 + d.height / 2));
  }
  for (const w of house.windows) {
    const z0 = w.floor === 'PB' ? Z.PB : Z.PA;
    const zc = z0 + w.sill + w.height / 2;
    glass[w.floor].push(orientedBox(Math.max(0.2, w.width - 0.09), Math.max(0.2, w.height - 0.09), 0.012, w.angle, w.x, w.y, zc));
    const t = 0.05;
    const H = w.height;
    const Wd = w.width;
    const bars = [
      [Wd, t, 0, -H / 2 + t / 2],
      [Wd, t, 0, H / 2 - t / 2],
      [t, H, -Wd / 2 + t / 2, 0],
      [t, H, Wd / 2 - t / 2, 0],
    ];
    for (const [sx, sy, ox, oy] of bars) {
      const g = new THREE.BoxGeometry(sx, sy, 0.07);
      g.translate(ox, oy, 0);
      g.rotateY(w.angle);
      g.translate(w.x, zc, -w.y);
      frames[w.floor].push(g);
    }
  }
  for (const floor of ['PB', 'PA']) {
    if (doors[floor].length) add(`${id}_${floor}`, `${id}_${floor}_puertas`, 'madera', merge(doors[floor], false));
    if (glass[floor].length) add(`${id}_${floor}`, `${id}_${floor}_ventanas`, 'vidrio', merge(glass[floor], false));
    if (frames[floor].length) add(`${id}_${floor}`, `${id}_${floor}_marcos`, 'madera', merge(frames[floor], false));
  }

  // Escalera: dos tramos rectos de 17 contrapasos, apilados en el mismo ojo.
  if (house.stair) {
    for (const base of [0, Z.PA]) {
      const floor = base === 0 ? 'PB' : 'PA';
      const parts = stairGeometries(house.stair, base);
      if (parts.treads.length) add(`${id}_${floor}`, `${id}_${floor}_escalera`, 'concreto', merge(parts.treads, false));
      if (parts.rails.length) add(`${id}_${floor}`, `${id}_${floor}_baranda`, 'metal', merge(parts.rails, false));
    }
  }

  // Celosía al norte, por encima del pretil de 1.00 m hasta 1.80 m.
  const slats = [];
  for (const edge of house.celosia || []) {
    const [a, b] = edge;
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const len = Math.hypot(dx, dy);
    if (len < 0.35) continue;
    const theta = Math.atan2(dy, dx);
    const mx = (a[0] + b[0]) / 2;
    const my = (a[1] + b[1]) / 2 + 0.06;
    for (let z = Z.AZ + 0.12; z < Z.celosia - 0.02; z += 0.13) {
      slats.push(orientedBox(len, 0.018, 0.035, theta, mx, my, z));
    }
    const posts = Math.max(2, Math.round(len / 0.9));
    for (let i = 0; i <= posts; i++) {
      const t = i / posts;
      const px = a[0] + dx * t;
      const py = a[1] + dy * t + 0.06;
      slats.push(orientedBox(0.04, Z.celosia - Z.AZ, 0.04, theta, px, py, (Z.AZ + Z.celosia) / 2));
    }
  }
  if (slats.length) add(`${id}_AZ`, `${id}_AZ_celosia`, 'metal', merge(slats, false));

  // Caseta sobre el ojo de escalera. Cubierta a dos aguas: aproximada.
  if (house.caseta) {
    const c = house.caseta;
    const outer = [
      [c.x0, c.y0],
      [c.x1, c.y0],
      [c.x1, c.y1],
      [c.x0, c.y1],
    ];
    const v = c.void;
    const hole = [
      [v.x0, v.y0],
      [v.x0, v.y1],
      [v.x1, v.y1],
      [v.x1, v.y0],
    ];
    const walls = extrudeRing(outer, [hole], Z.AZ + 0.02, Z.casetaWall);
    if (walls) add(`${id}_AZ`, `${id}_AZ_caseta`, 'repello_ext', walls);
    const roof = casetaRoof(c);
    if (roof.tiles.length) add(`${id}_AZ`, `${id}_AZ_teja`, 'teja', merge(roof.tiles, false));
    if (roof.gables.length) add(`${id}_AZ`, `${id}_AZ_caseta_fronton`, 'repello_ext', merge(roof.gables, false));
  }

  if (house.tank) {
    const t = house.tank;
    const cx = (t.x0 + t.x1) / 2;
    const cy = (t.y0 + t.y1) / 2;
    const parts = [];
    const col = boxGeom(cx - 0.1, cy - 0.1, Z.AZ, cx + 0.1, cy + 0.1, 6.96);
    const base = boxGeom(t.x0, t.y0, 6.96, t.x1, t.y1, 7.08);
    if (col) parts.push(col);
    if (base) parts.push(base);
    if (parts.length) add(`${id}_AZ`, `${id}_AZ_tanque_base`, 'concreto', merge(parts, false));
    const body = new THREE.CylinderGeometry(0.42, 0.46, 1.05, 24);
    body.translate(cx, 7.08 + 0.525, -cy);
    add(`${id}_AZ`, `${id}_AZ_tanque`, 'tanque', body);
  }

  const lights = [];
  for (const sk of house.skylights || []) {
    const g = boxGeom(sk.x - sk.w / 2, sk.y - sk.d / 2, Z.AZ - 0.005, sk.x + sk.w / 2, sk.y + sk.d / 2, Z.AZ + 0.012);
    if (g) lights.push(g);
  }
  if (lights.length) add(`${id}_AZ`, `${id}_AZ_tragaluz`, 'vidrio', merge(lights, false));
}
console.log('\ncontexto…');

const lot = extrudeRing(model.lot, [], -0.16, -0.08);
if (lot) add('contexto', 'lote', 'terreno', lot);
// Calle local al sur y Avenida Santiago al oriente (ubicación según rótulos del plano).
add('contexto', 'calle_sur', 'calle', boxGeom(-2, -7.5, -0.2, 30, -0.4, -0.08));
add('contexto', 'acera_sur', 'acera', boxGeom(-1, -1.5, -0.14, 28, -0.15, -0.06));
add('contexto', 'calle_oriente', 'calle', boxGeom(29.2, -2, -0.2, 36, 12, -0.08));
add('contexto', 'acera_oriente', 'acera', boxGeom(28.3, -0.5, -0.14, 29.15, 10, -0.06));

// Flecha de norte (el +Y del plano es el norte).
const northParts = [];
const shaft = new THREE.CylinderGeometry(0.08, 0.08, 1.3, 10);
shaft.rotateX(Math.PI / 2);
shaft.translate(1.3, 0.35, -12.1);
const head = new THREE.ConeGeometry(0.28, 0.55, 12);
head.rotateX(-Math.PI / 2);
head.translate(1.3, 0.35, -12.95);
northParts.push(shaft, head);
add('contexto', 'norte', 'norte', merge(northParts, false));

function stairGeometries(stair, zBase) {
  const treads = [];
  const rails = [];
  const { x0, y0, x1, y1, dir, risers, riser, width } = stair;
  const nTreads = risers - 1;
  const cx = (x0 + x1) / 2;
  const run = Math.abs(y1 - y0);
  const going = run / nTreads;
  const xL = cx - width / 2;
  const xR = cx + width / 2;
  for (let i = 0; i < nTreads; i++) {
    const top = zBase + (i + 1) * riser;
    let ya;
    let yb;
    if (dir > 0) {
      ya = y0 + i * going;
      yb = ya + going;
    } else {
      yb = y1 - i * going;
      ya = yb - going;
    }
    const tread = boxGeom(xL, ya, top - 0.05, xR, yb, top);
    if (tread) treads.push(tread);
    if (i % 2 === 0) {
      const post = boxGeom(xR + 0.02, (ya + yb) / 2 - 0.02, top, xR + 0.06, (ya + yb) / 2 + 0.02, top + 0.9);
      if (post) rails.push(post);
    }
  }
  // Pasamanos: segmentos entre los extremos del tramo.
  const zA = zBase + riser + 0.9;
  const zB = zBase + nTreads * riser + 0.9;
  const yA = dir > 0 ? y0 + going * 0.5 : y1 - going * 0.5;
  const yB = dir > 0 ? y1 - going * 0.5 : y0 + going * 0.5;
  const steps = 8;
  for (let i = 0; i < steps; i++) {
    const t0 = i / steps;
    const t1 = (i + 1) / steps;
    const rail = boxGeom(
      xR + 0.015,
      yA + (yB - yA) * t0,
      zA + (zB - zA) * t0 - 0.015,
      xR + 0.055,
      yA + (yB - yA) * t1,
      zA + (zB - zA) * t1 + 0.015,
    );
    if (rail) rails.push(rail);
  }
  return { treads, rails };
}

function world(x, y, z) {
  return [x, z, -y];
}

function facet(points) {
  return safeGeom(() => {
    const pos = new Float32Array(points.length * 3);
    points.forEach((p, i) => {
      pos[i * 3] = p[0];
      pos[i * 3 + 1] = p[1];
      pos[i * 3 + 2] = p[2];
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.computeVertexNormals();
    return g;
  });
}

function casetaRoof(c) {
  const o = 0.1;
  const xL = c.x0 - o;
  const xR = c.x1 + o;
  const yS = c.y0 - o;
  const yN = c.y1 + o;
  const mid = (c.x0 + c.x1) / 2;
  const zE = Z.casetaWall;
  const zR = Z.casetaRidge;
  const west = facet([
    world(xL, yS, zE),
    world(mid, yS, zR),
    world(mid, yN, zR),
    world(xL, yS, zE),
    world(mid, yN, zR),
    world(xL, yN, zE),
  ]);
  const east = facet([
    world(xR, yS, zE),
    world(xR, yN, zE),
    world(mid, yN, zR),
    world(xR, yS, zE),
    world(mid, yN, zR),
    world(mid, yS, zR),
  ]);
  const gS = facet([
    world(c.x0, c.y0, zE),
    world(c.x1, c.y0, zE),
    world(mid, c.y0, zR),
  ]);
  const gN = facet([
    world(c.x0, c.y1, zE),
    world(mid, c.y1, zR),
    world(c.x1, c.y1, zE),
  ]);
  return { tiles: [west, east].filter(Boolean), gables: [gS, gN].filter(Boolean) };
}

console.log(`mallas ${buckets.length}`);

const tileOf = Object.fromEntries(manifest.map((m) => [m.key, m.tileMeters]));
const finalized = buckets.map((b) => {
  const tile = tileOf[b.matKey] || 2;
  return { ...b, geom: finalize(b.geom, tile) };
});

async function packMetallicRoughness(roughPath, metallic) {
  const { data, info } = await sharp(roughPath).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const ch = info.channels;
  const out = Buffer.alloc(info.width * info.height * 3);
  for (let i = 0; i < info.width * info.height; i++) {
    let sum = 0;
    for (let c = 0; c < ch; c++) sum += data[i * ch + c];
    out[i * 3] = 255;
    out[i * 3 + 1] = Math.round(sum / ch);
    out[i * 3 + 2] = metallic ? 255 : 0;
  }
  return sharp(out, { raw: { width: info.width, height: info.height, channels: 3 } }).jpeg({ quality: 78 }).toBuffer();
}

function texFrom(doc, name, bytes, mime = 'image/jpeg') {
  return doc.createTexture(name).setImage(bytes).setMimeType(mime);
}

const TINT = {
  bloque: [0.86, 0.85, 0.83, 1],
  repello_ext: [0.94, 0.91, 0.85, 1],
  repello_int: [0.97, 0.96, 0.93, 1],
  concreto: [0.90, 0.90, 0.88, 1],
  concreto_piso: [0.78, 0.77, 0.74, 1],
  ceramica: [1, 1, 1, 1],
  membrana: [0.78, 0.82, 0.78, 1],
  teja: [0.82, 0.48, 0.34, 1],
  madera: [0.86, 0.72, 0.52, 1],
  metal: [0.72, 0.74, 0.76, 1],
};

const SOLID = {
  terreno: { color: [0.42, 0.40, 0.32, 1], rough: 0.95, metal: 0 },
  calle: { color: [0.22, 0.22, 0.24, 1], rough: 0.85, metal: 0 },
  acera: { color: [0.62, 0.60, 0.56, 1], rough: 0.8, metal: 0 },
  tanque: { color: [0.78, 0.82, 0.84, 1], rough: 0.35, metal: 0 },
  norte: { color: [0.70, 0.18, 0.10, 1], rough: 0.5, metal: 0 },
};

console.log('materiales…');
const doc = new Document();
const buffer = doc.createBuffer();
const scene = doc.createScene('casas');
const transmissionExt = doc.createExtension(KHRMaterialsTransmission);
const volumeExt = doc.createExtension(KHRMaterialsVolume);
const iorExt = doc.createExtension(KHRMaterialsIOR);

const materials = {};
for (const entry of manifest) {
  const mat = doc.createMaterial(entry.key);
  mat.setDoubleSided(true);
  mat.setRoughnessFactor(1);
  mat.setMetallicFactor(entry.key === 'metal' ? 1 : 0);
  mat.setBaseColorFactor(TINT[entry.key] || [1, 1, 1, 1]);
  const basePath = path.join(ROOT, entry.maps.diff);
  mat.setBaseColorTexture(texFrom(doc, `${entry.key}_diff`, await readFile(basePath)));
  if (entry.maps.nor) {
    mat.setNormalTexture(texFrom(doc, `${entry.key}_nor`, await readFile(path.join(ROOT, entry.maps.nor))));
  }
  if (entry.maps.rough) {
    const packed = await packMetallicRoughness(path.join(ROOT, entry.maps.rough), entry.key === 'metal');
    mat.setMetallicRoughnessTexture(texFrom(doc, `${entry.key}_mr`, packed));
  }
  if (entry.maps.ao) {
    mat.setOcclusionTexture(texFrom(doc, `${entry.key}_ao`, await readFile(path.join(ROOT, entry.maps.ao))));
  }
  materials[entry.key] = mat;
}

for (const [key, spec] of Object.entries(SOLID)) {
  materials[key] = doc
    .createMaterial(key)
    .setDoubleSided(true)
    .setBaseColorFactor(spec.color)
    .setRoughnessFactor(spec.rough)
    .setMetallicFactor(spec.metal);
}

const glass = doc.createMaterial('vidrio');
glass.setDoubleSided(true);
glass.setMetallicFactor(0);
glass.setRoughnessFactor(0.04);
glass.setBaseColorFactor([0.90, 0.95, 0.96, 1]);
glass.setAlphaMode('OPAQUE');
glass.setExtension('KHR_materials_transmission', transmissionExt.createTransmission().setTransmissionFactor(0.92));
glass.setExtension('KHR_materials_volume', volumeExt.createVolume().setThicknessFactor(0.012));
glass.setExtension('KHR_materials_ior', iorExt.createIOR().setIOR(1.52));
materials.vidrio = glass;

function acc(type, array) {
  return doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
}

const houseNodes = {};
const floorNodes = {};
for (const id of ['C1', 'C2', 'C3']) {
  const node = doc.createNode(id);
  scene.addChild(node);
  houseNodes[id] = node;
  for (const floor of ['PB', 'PA', 'AZ']) {
    const f = doc.createNode(`${id}_${floor}`);
    node.addChild(f);
    floorNodes[`${id}_${floor}`] = f;
  }
}
const contextNode = doc.createNode('contexto');
scene.addChild(contextNode);
floorNodes.contexto = contextNode;

let tris = 0;
for (const item of finalized) {
  const parent = floorNodes[item.parent];
  if (!parent) {
    console.warn('sin padre', item.parent, item.name);
    continue;
  }
  const geom = item.geom;
  const pos = new Float32Array(geom.getAttribute('position').array);
  const nrm = new Float32Array(geom.getAttribute('normal').array);
  const uv = new Float32Array(geom.getAttribute('uv').array);
  let index = geom.index ? new Uint32Array(geom.index.array) : null;
  if (!index) {
    index = new Uint32Array(pos.length / 3);
    for (let i = 0; i < index.length; i++) index[i] = i;
  }
  tris += index.length / 3;
  const prim = doc
    .createPrimitive()
    .setAttribute('POSITION', acc('VEC3', pos))
    .setAttribute('NORMAL', acc('VEC3', nrm))
    .setAttribute('TEXCOORD_0', acc('VEC2', uv))
    .setIndices(acc('SCALAR', index))
    .setMaterial(materials[item.matKey]);
  const mesh = doc.createMesh(item.name).addPrimitive(prim);
  parent.addChild(doc.createNode(item.name).setMesh(mesh));
}

const outDir = path.join(ROOT, 'public/models');
await mkdir(outDir, { recursive: true });
const outFile = path.join(outDir, 'casas.glb');
const io = new NodeIO().registerExtensions([KHRMaterialsIOR, KHRMaterialsTransmission, KHRMaterialsVolume]);
await io.write(outFile, doc);
const { size } = await import('node:fs/promises').then((fs) => fs.stat(outFile));
console.log(`casas.glb ${(size / 1024 / 1024).toFixed(2)} MB · ${Math.round(tris)} triángulos · ${finalized.length} mallas`);
