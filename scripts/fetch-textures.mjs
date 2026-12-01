#!/usr/bin/env node
/**
 * Descarga texturas CC0 1K (JPG) de Poly Haven.
 * https://polyhaven.com — licencia CC0.
 */
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import sharp from 'sharp';

const ROOT = path.resolve(import.meta.dirname, '..');
const OUT = path.join(ROOT, 'textures');

const ASSETS = [
  { id: 'concrete_block_wall', key: 'bloque', use: 'Muros de bloque en las medianeras (junta sísmica)' },
  { id: 'white_stucco_02', key: 'repello_ext', use: 'Repello exterior de fachadas y pretiles' },
  { id: 'white_plaster_02', key: 'repello_int', use: 'Repello interior de tabiques' },
  { id: 'concrete_floor_02', key: 'concreto', use: 'Losas, columnas y base de tanque, concreto expuesto' },
  { id: 'smooth_concrete_floor', key: 'concreto_piso', use: 'Piso de cochera' },
  { id: 'floor_tiles_08', key: 'ceramica', use: 'Piso cerámico de las áreas habitables' },
  { id: 'concrete_floor_painted', key: 'membrana', use: 'Acabado transitable de azotea (aproximación visual del impermeabilizante)' },
  { id: 'clay_roof_tiles', key: 'teja', use: 'Teja de barro, solo en la cubierta inclinada aproximada de la caseta' },
  { id: 'fine_grained_wood', key: 'madera', use: 'Puertas y marcos de ventana' },
  { id: 'metal_plate', key: 'metal', use: 'Celosía, barandales y portón' },
];

const MAPS = [
  ['Diffuse', 'diff'],
  ['nor_gl', 'nor'],
  ['Rough', 'rough'],
  ['AO', 'ao'],
];

async function getJson(url) {
  const res = await fetch(url, { headers: { 'User-Agent': 'casas-mejicanos-visor3d' } });
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  return res.json();
}

await mkdir(OUT, { recursive: true });
const catalog = await getJson('https://api.polyhaven.com/assets?t=textures');
const manifest = [];

for (const asset of ASSETS) {
  const info = catalog[asset.id];
  if (!info) throw new Error(`No existe el asset ${asset.id}`);
  const files = await getJson(`https://api.polyhaven.com/files/${asset.id}`);
  const entry = {
    key: asset.key,
    id: asset.id,
    name: info.name,
    authors: info.authors,
    use: asset.use,
    license: 'CC0',
    source: `https://polyhaven.com/a/${asset.id}`,
    dimensions_mm: info.dimensions,
    tileMeters: (info.dimensions?.[0] || 1000) / 1000,
    maps: {},
  };
  for (const [apiName, suffix] of MAPS) {
    const url = files?.[apiName]?.['1k']?.jpg?.url;
    if (!url) {
      console.log(`  sin ${apiName} en ${asset.id}`);
      continue;
    }
    const dest = path.join(OUT, `${asset.key}_${suffix}.jpg`);
    process.stdout.write(`  ${asset.id} ${suffix} … `);
    const res = await fetch(url, { headers: { 'User-Agent': 'casas-mejicanos-visor3d' } });
    if (!res.ok) throw new Error(`${res.status} ${url}`);
    const raw = Buffer.from(await res.arrayBuffer());
    const buf = await sharp(raw).resize(1024, 1024, { fit: 'fill' }).jpeg({ quality: 74, mozjpeg: true }).toBuffer();
    await writeFile(dest, buf);
    entry.maps[suffix] = `textures/${asset.key}_${suffix}.jpg`;
    console.log(`${(buf.length / 1024).toFixed(0)} KiB`);
  }
  manifest.push(entry);
  console.log(`ok ${asset.id}  baldosa ${entry.tileMeters} m`);
}

await writeFile(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2));
console.log(`manifest ${manifest.length} materiales`);
