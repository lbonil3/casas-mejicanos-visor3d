import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const base = import.meta.env.BASE_URL;
const viewport = document.getElementById('viewport');
const loading = document.getElementById('loading');

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.localClippingEnabled = true;
viewport.appendChild(renderer.domElement);

const labelRenderer = new CSS2DRenderer();
labelRenderer.setSize(window.innerWidth, window.innerHeight);
labelRenderer.domElement.style.position = 'fixed';
labelRenderer.domElement.style.inset = '0';
labelRenderer.domElement.style.pointerEvents = 'none';
labelRenderer.domElement.style.zIndex = '1';
document.body.appendChild(labelRenderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#c5d4de');

const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.08, 400);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(13, 2.2, -6);
controls.maxDistance = 90;
controls.minDistance = 1.2;
controls.maxPolarAngle = Math.PI / 2 - 0.04;

const sky = new Sky();
sky.scale.setScalar(450000);
scene.add(sky);
const sunUniforms = sky.material.uniforms;
sunUniforms.turbidity.value = 3.4;
sunUniforms.rayleigh.value = 1.15;
sunUniforms.mieCoefficient.value = 0.004;
sunUniforms.mieDirectionalG.value = 0.82;

const hemi = new THREE.HemisphereLight('#d7e6f2', '#8a7a64', 0.45);
scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff4e0', 2.4);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 90;
sun.shadow.camera.left = -30;
sun.shadow.camera.right = 30;
sun.shadow.camera.top = 30;
sun.shadow.camera.bottom = -30;
sun.shadow.bias = -0.00025;
scene.add(sun);
scene.add(sun.target);

const cutNS = new THREE.Plane(new THREE.Vector3(0, 0, 1), 40);
const cutH = new THREE.Plane(new THREE.Vector3(0, -1, 0), 40);
renderer.clippingPlanes = [cutNS, cutH];

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.05).texture;

const state = {
  houses: { C1: true, C2: true, C3: true },
  floors: { PB: true, PA: true, AZ: true },
  hideSlabs: false,
  labels: true,
  view: 'conjunto',
  hovered: null,
  root: null,
  meta: null,
  labelObjs: [],
};

const VIEWS = {
  conjunto: { pos: [36, 16, 20], target: [13, 2.2, -6] },
  calle: { pos: [13, 7, 28], target: [13, 2.4, -6] },
  pb: { pos: [8, 8, 4], target: [8, 0.4, -7], floors: { PB: true, PA: false, AZ: false } },
  pa: { pos: [10, 11, 2], target: [10, 3.2, -7], floors: { PB: true, PA: true, AZ: false } },
  azotea: { pos: [20, 18, 2], target: [13, 6, -7], floors: { PB: true, PA: true, AZ: true } },
};

function applyView(name) {
  const v = VIEWS[name];
  state.view = name;
  state.hovered = null;
  camera.position.set(...v.pos);
  controls.target.set(...v.target);
  if (v.floors) {
    state.floors = { ...v.floors };
    for (const input of document.querySelectorAll('#floors input')) {
      input.checked = state.floors[input.dataset.floor];
    }
    applyVisibility();
  }
  for (const btn of document.querySelectorAll('#views button')) {
    btn.classList.toggle('active', btn.dataset.view === name);
  }
}

function sunDirection(hour, monthIndex) {
  const lat = (13.7 * Math.PI) / 180;
  const day = [15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349][monthIndex];
  const decl = ((23.44 * Math.PI) / 180) * Math.sin((2 * Math.PI * (284 + day)) / 365);
  const H = (hour - 12) * ((15 * Math.PI) / 180);
  const sinAlt = Math.sin(lat) * Math.sin(decl) + Math.cos(lat) * Math.cos(decl) * Math.cos(H);
  const alt = Math.asin(Math.min(1, Math.max(-1, sinAlt)));
  const cosAz =
    (Math.sin(decl) * Math.cos(lat) - Math.cos(decl) * Math.sin(lat) * Math.cos(H)) /
    (Math.cos(alt) * Math.cos(lat) + 1e-6);
  let az = Math.acos(Math.min(1, Math.max(-1, cosAz)));
  if (H > 0) az = Math.PI * 2 - az;
  const east = Math.cos(alt) * Math.sin(az);
  const north = Math.cos(alt) * Math.cos(az);
  return { alt, az, dir: new THREE.Vector3(east, Math.sin(alt), -north) };
}

function updateSun() {
  const hour = Number(document.getElementById('sun-hour-input').value);
  const month = Number(document.getElementById('sun-month').value);
  const hh = Math.floor(hour);
  const mm = Math.round((hour - hh) * 60);
  document.getElementById('sun-hour').textContent = `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`;
  const { alt, az, dir } = sunDirection(hour, month);
  const focus = controls.target;
  sun.position.copy(focus).add(dir.clone().multiplyScalar(42));
  sun.target.position.copy(focus);
  sun.target.updateMatrixWorld();
  sun.intensity = alt > 0.02 ? 1.1 + 2.6 * Math.sin(alt) : 0.05;
  hemi.intensity = alt > 0 ? 0.28 + 0.2 * Math.sin(alt) : 0.12;
  sunUniforms.sunPosition.value.copy(dir).multiplyScalar(40);
  const altDeg = Math.round((alt * 180) / Math.PI);
  const azDeg = Math.round((az * 180) / Math.PI);
  const cardinal = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'][Math.round(azDeg / 45) % 8];
  document.getElementById('sun-readout').textContent =
    alt > 0
      ? `Sol a ${altDeg}° de altura, azimut ${azDeg}° (${cardinal}). Lat. 13.7° N, ecuación simplificada.`
      : 'Sol bajo el horizonte. Lat. 13.7° N, ecuación simplificada.';
}

function applyClip() {
  const yCut = (Number(document.getElementById('cut-ns').value) / 100) * 16;
  cutNS.constant = yCut;
  const h = (Number(document.getElementById('cut-h').value) / 100) * 9.4;
  cutH.constant = Math.max(0.2, h);
}

function applyVisibility() {
  if (!state.root) return;
  for (const id of ['C1', 'C2', 'C3']) {
    const house = state.root.getObjectByName(id);
    if (house) house.visible = state.houses[id];
    for (const floor of ['PB', 'PA', 'AZ']) {
      const node = state.root.getObjectByName(`${id}_${floor}`);
      if (node) node.visible = state.floors[floor];
    }
  }
  state.root.traverse((obj) => {
    if (!obj.userData.isSlab) return;
    const parentVisible = obj.parent ? obj.parent.visible : true;
    obj.visible = parentVisible && !state.hideSlabs;
  });
}

const ROOF_NAME = /tragaluz|tanque|caseta/i;
const textMeasure = document.createElement('canvas').getContext('2d');
textMeasure.font = '650 12px "Avenir Next", "Segoe UI", Helvetica, Arial, sans-serif';

function labelAnchor(room) {
  const name = room.name.toLowerCase();
  let y = 1.45;
  if (room.floor === 'PA') y = 4.35;
  if (room.floor === 'AZ') {
    if (name.includes('caseta')) y = 8.85;
    else if (name.includes('tanque')) y = 8.6;
    else if (name.includes('tragaluz')) y = 7.45;
    else y = 6.45;
  }
  return new THREE.Vector3(room.x, y, -room.y);
}

function addRoomLabels(meta) {
  for (const room of meta.rooms) {
    const el = document.createElement('div');
    el.className = 'tag';
    if (room.note) el.title = room.note;
    el.innerHTML = `<b></b><span></span>`;
    el.querySelector('b').textContent = room.name;
    el.querySelector('span').textContent = `${room.area.toFixed(2)} m²`;
    const obj = new CSS2DObject(el);
    obj.position.copy(labelAnchor(room));
    const kind = ROOF_NAME.test(room.name) ? 'roof' : 'room';
    obj.userData = {
      house: room.house,
      floor: room.floor,
      kind,
      name: room.name,
      area: room.area,
      hoverRadius: kind === 'roof' && room.name.toLowerCase().includes('caseta') ? 1.6 : 0.85,
    };
    obj.visible = false;
    scene.add(obj);
    state.labelObjs.push(obj);
  }
}

const labelRay = new THREE.Raycaster();
const labelVec = new THREE.Vector3();
const camForward = new THREE.Vector3();

function pointClipped(p) {
  return cutNS.distanceToPoint(p) < -0.02 || cutH.distanceToPoint(p) < -0.02;
}

function meshShown(obj) {
  for (let node = obj; node; node = node.parent) {
    if (!node.visible) return false;
  }
  return true;
}

function labelPriority(label, hovered, distance) {
  if (hovered) return 1e9;
  const room = label.userData.kind === 'room' ? 1e6 : 0;
  const focus = { pb: 'PB', pa: 'PA', azotea: 'AZ' }[state.view];
  const floorBoost = focus && label.userData.floor === focus ? 5e4 : 0;
  return room + floorBoost + (label.userData.area || 0) * 25 - distance;
}

function labelSize(name) {
  const width = Math.ceil(textMeasure.measureText(name).width) + 10;
  return { w: Math.max(68, width), h: 36 };
}

function layoutLabels() {
  const labels = state.labelObjs;
  if (!labels.length) return;
  camera.updateMatrixWorld();
  camera.getWorldDirection(camForward);
  const width = window.innerWidth;
  const height = window.innerHeight;
  const pickables = [];
  if (state.root) {
    state.root.traverse((obj) => {
      if (obj.isMesh && meshShown(obj)) pickables.push(obj);
    });
  }
  const roofView = state.view === 'azotea';
  const candidates = [];

  for (const label of labels) {
    label.visible = false;
    label.element.classList.remove('tag-hover');
    const data = label.userData;
    const hovered = label === state.hovered;
    if (!state.labels && !hovered) continue;
    if (!state.houses[data.house] || !state.floors[data.floor]) continue;
    if (data.kind === 'roof' && !roofView && !hovered) continue;
    if (pointClipped(label.position)) continue;

    const toPoint = labelVec.copy(label.position).sub(camera.position);
    const distance = toPoint.length();
    if (distance < 0.25) continue;
    toPoint.multiplyScalar(1 / distance);
    if (toPoint.dot(camForward) < 0.02) continue;

    if (!hovered && pickables.length) {
      labelRay.set(camera.position, toPoint);
      labelRay.near = 0;
      labelRay.far = Math.max(0, distance - 0.4);
      const hits = labelRay.intersectObjects(pickables, false);
      const blocked = hits.some((hit) => hit.distance < distance - 0.4 && !pointClipped(hit.point));
      if (blocked) continue;
    }

    const ndc = labelVec.copy(label.position).project(camera);
    if (ndc.z < -1 || ndc.z > 1) continue;
    const sx = (ndc.x * 0.5 + 0.5) * width;
    const sy = (-ndc.y * 0.5 + 0.5) * height;
    candidates.push({
      label,
      sx,
      sy,
      size: labelSize(data.name),
      priority: labelPriority(label, hovered, distance),
      hovered,
    });
  }

  candidates.sort((a, b) => b.priority - a.priority);
  const panel = document.getElementById('panel').getBoundingClientRect();
  const compass = document.getElementById('compass').getBoundingClientRect();
  const navBox = document.getElementById('nav').getBoundingClientRect();
  const taken = [
    { l: panel.left - 6, t: panel.top - 6, r: panel.right + 6, b: panel.bottom + 6 },
    { l: compass.left - 6, t: compass.top - 6, r: compass.right + 6, b: compass.bottom + 6 },
    { l: navBox.left - 6, t: navBox.top - 6, r: navBox.right + 6, b: navBox.bottom + 6 },
  ];

  for (const item of candidates) {
    const rect = {
      l: item.sx - item.size.w / 2 - 5,
      t: item.sy - item.size.h / 2 - 4,
      r: item.sx + item.size.w / 2 + 5,
      b: item.sy + item.size.h / 2 + 4,
    };
    if (rect.r < 0 || rect.b < 0 || rect.l > width || rect.t > height) continue;
    if (!item.hovered && taken.some((box) => rect.l < box.r && rect.r > box.l && rect.t < box.b && rect.b > box.t)) {
      continue;
    }
    taken.push(rect);
    item.label.visible = true;
    item.label.element.classList.toggle('tag-hover', item.hovered);
  }
}

function updateCompass() {
  const dir = new THREE.Vector3();
  camera.getWorldDirection(dir);
  dir.y = 0;
  if (dir.lengthSq() < 1e-6) return;
  dir.normalize();
  const north = new THREE.Vector3(0, 0, -1);
  const cross = dir.x * north.z - dir.z * north.x;
  const dot = dir.dot(north);
  const ang = Math.atan2(cross, dot);
  document.querySelector('#compass i').style.transform = `rotate(${ang}rad)`;
}

const measure = {
  on: false,
  points: [],
  markers: [],
  line: null,
  label: null,
};

function clearMeasure() {
  for (const m of measure.markers) scene.remove(m);
  measure.markers = [];
  if (measure.line) scene.remove(measure.line);
  measure.line = null;
  if (measure.label) {
    scene.remove(measure.label);
    measure.label.element.remove();
    measure.label = null;
  }
  measure.points = [];
  document.getElementById('measure-readout').textContent = measure.on
    ? 'Clic en dos puntos del modelo.'
    : 'Medición apagada.';
}

function setMeasurePoint(point) {
  measure.points.push(point.clone());
  if (measure.points.length > 2) {
    clearMeasure();
    measure.on = true;
    measure.points.push(point.clone());
  }
  const marker = new THREE.Mesh(
    new THREE.SphereGeometry(0.08, 12, 12),
    new THREE.MeshBasicMaterial({ color: '#9c4221' }),
  );
  marker.position.copy(point);
  scene.add(marker);
  measure.markers.push(marker);
  if (measure.points.length === 2) {
    const [a, b] = measure.points;
    const geom = new THREE.BufferGeometry().setFromPoints([a, b]);
    measure.line = new THREE.Line(geom, new THREE.LineBasicMaterial({ color: '#9c4221' }));
    scene.add(measure.line);
    const dist = a.distanceTo(b);
    const el = document.createElement('div');
    el.className = 'measure-label';
    el.textContent = `${dist.toFixed(2)} m`;
    measure.label = new CSS2DObject(el);
    measure.label.position.copy(a).add(b).multiplyScalar(0.5);
    scene.add(measure.label);
    document.getElementById('measure-readout').textContent = `Distancia: ${dist.toFixed(2)} m`;
  }
}

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let down = null;

renderer.domElement.addEventListener('pointermove', (ev) => {
  if (!state.root || !state.labelObjs.length) return;
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
  labelRay.setFromCamera(pointer, camera);
  const pickables = [];
  state.root.traverse((obj) => {
    if (obj.isMesh && meshShown(obj)) pickables.push(obj);
  });
  const hits = labelRay.intersectObjects(pickables, false);
  const hit = hits.find((item) => !pointClipped(item.point));
  let next = null;
  if (hit) {
    let best = Infinity;
    for (const label of state.labelObjs) {
      if (label.userData.kind !== 'roof') continue;
      if (!state.houses[label.userData.house] || !state.floors[label.userData.floor]) continue;
      const dx = label.position.x - hit.point.x;
      const dz = label.position.z - hit.point.z;
      const horiz = Math.hypot(dx, dz);
      if (horiz < label.userData.hoverRadius && horiz < best) {
        best = horiz;
        next = label;
      }
    }
  }
  state.hovered = next;
  renderer.domElement.style.cursor = next ? 'pointer' : '';
});
renderer.domElement.addEventListener('pointerdown', (ev) => {
  down = { x: ev.clientX, y: ev.clientY };
});
renderer.domElement.addEventListener('pointerup', (ev) => {
  if (walk.on || !measure.on || !down || !state.root) return;
  if (Math.hypot(ev.clientX - down.x, ev.clientY - down.y) > 5) return;
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObject(state.root, true);
  const hit = hits.find((h) => h.object.visible);
  if (hit) setMeasurePoint(hit.point);
});

document.getElementById('measure-btn').addEventListener('click', (ev) => {
  measure.on = !measure.on;
  ev.currentTarget.setAttribute('aria-pressed', String(measure.on));
  ev.currentTarget.classList.toggle('active', measure.on);
  if (!measure.on) clearMeasure();
  else document.getElementById('measure-readout').textContent = 'Clic en dos puntos del modelo.';
});
document.getElementById('measure-clear').addEventListener('click', () => clearMeasure());

for (const input of document.querySelectorAll('#houses input')) {
  input.addEventListener('change', () => {
    state.houses[input.dataset.house] = input.checked;
    applyVisibility();
  });
}
for (const input of document.querySelectorAll('#floors input')) {
  input.addEventListener('change', () => {
    state.floors[input.dataset.floor] = input.checked;
    applyVisibility();
  });
}
document.getElementById('hide-slabs').addEventListener('change', (ev) => {
  state.hideSlabs = ev.target.checked;
  applyVisibility();
});
document.getElementById('show-labels').addEventListener('change', (ev) => {
  state.labels = ev.target.checked;
  applyVisibility();
});
document.getElementById('cut-ns').addEventListener('input', applyClip);
document.getElementById('cut-h').addEventListener('input', applyClip);
document.getElementById('sun-hour-input').addEventListener('input', () => updateSun());
document.getElementById('sun-month').addEventListener('change', () => updateSun());
for (const btn of document.querySelectorAll('#views button')) {
  btn.addEventListener('click', () => applyView(btn.dataset.view));
}

const CAMERAS = {
  frente: { pos: [13, 5.5, 24], target: [13, 2, -6] },
  atras: { pos: [13, 6.5, -20], target: [13, 2.2, -6] },
  izquierda: { pos: [-10, 6, -6], target: [13, 2, -6] },
  derecha: { pos: [38, 6, -6], target: [13, 2, -6] },
  arriba: { pos: [13, 28, -5.4], target: [13, 0, -6] },
  iso: { pos: [36, 16, 20], target: [13, 2.2, -6] },
};

const walk = {
  on: false,
  keys: {},
  yaw: 0,
  pitch: 0,
  joyX: 0,
  joyY: 0,
};
const clock = new THREE.Clock();
const moveRay = new THREE.Raycaster();
const navRight = new THREE.Vector3();
const navForward = new THREE.Vector3();

function exitWalk() {
  if (!walk.on) return;
  walk.on = false;
  walk.joyX = 0;
  walk.joyY = 0;
  controls.enabled = true;
  document.body.classList.remove('walking');
  document.getElementById('joy').hidden = true;
  document.getElementById('walk-floor').hidden = true;
  document.getElementById('walk-btn').classList.remove('active');
  if (document.pointerLockElement) document.exitPointerLock();
}

function surfaceUnder(x, z, currentFloor) {
  if (!state.root) return currentFloor;
  const origin = new THREE.Vector3(x, (currentFloor ?? 0) + 1.15, z);
  moveRay.set(origin, new THREE.Vector3(0, -1, 0));
  moveRay.near = 0;
  moveRay.far = 2.4;
  const hits = moveRay.intersectObject(state.root, true);
  let best = null;
  for (const hit of hits) {
    if (!meshShown(hit.object)) continue;
    if (!/piso|cochera|membrana|escalera/.test(hit.object.name)) continue;
    const level = hit.point.y;
    if (currentFloor == null) {
      if (best == null || level < best) best = level;
      continue;
    }
    if (level > currentFloor + 0.48 || level < currentFloor - 1.05) continue;
    if (best == null || level > best) best = level;
  }
  return best == null ? (currentFloor ?? 0) : best;
}

function floorLabel(level) {
  if (level > 4.6) return 'Azotea';
  if (level > 1.35) return 'Planta alta';
  return 'Planta baja';
}

function enterWalk() {
  walk.on = true;
  controls.enabled = false;
  measure.on = false;
  document.getElementById('measure-btn').classList.remove('active');
  document.body.classList.add('walking');
  document.getElementById('joy').hidden = false;
  document.getElementById('walk-floor').hidden = false;
  document.getElementById('walk-btn').classList.add('active');
  const x = controls.target.x;
  const z = controls.target.z;
  const level = surfaceUnder(x, z, null);
  camera.position.set(x, level + 1.6, z);
  const look = controls.target.clone().sub(camera.position);
  walk.yaw = Math.atan2(look.x, -look.z);
  walk.pitch = 0;
}

function walkBlocked(from, to) {
  const dir = new THREE.Vector3(to.x - from.x, 0, to.z - from.z);
  const dist = dir.length();
  if (dist < 1e-4 || !state.root) return false;
  dir.multiplyScalar(1 / dist);
  const origin = from.clone();
  origin.y -= 0.35;
  moveRay.set(origin, dir);
  moveRay.near = 0;
  moveRay.far = dist + 0.28;
  const hits = moveRay.intersectObject(state.root, true);
  return hits.some(
    (hit) => meshShown(hit.object) && /muros|pretil|caseta|column/.test(hit.object.name) && hit.distance < dist + 0.22,
  );
}

function updateWalk(dt) {
  let mx = walk.joyX;
  let mz = walk.joyY;
  if (walk.keys.KeyW || walk.keys.ArrowUp) mz += 1;
  if (walk.keys.KeyS || walk.keys.ArrowDown) mz -= 1;
  if (walk.keys.KeyA || walk.keys.ArrowLeft) mx -= 1;
  if (walk.keys.KeyD || walk.keys.ArrowRight) mx += 1;
  const speed = walk.keys.ShiftLeft || walk.keys.ShiftRight ? 3.2 : 1.55;
  navForward.set(Math.sin(walk.yaw), 0, -Math.cos(walk.yaw));
  navRight.set(Math.cos(walk.yaw), 0, Math.sin(walk.yaw));
  const step = new THREE.Vector3()
    .addScaledVector(navForward, mz)
    .addScaledVector(navRight, mx);
  if (step.lengthSq() > 1) step.normalize();
  step.multiplyScalar(speed * dt);
  const next = camera.position.clone().add(step);
  if (!walkBlocked(camera.position, next)) {
    camera.position.x = next.x;
    camera.position.z = next.z;
  }
  const level = surfaceUnder(camera.position.x, camera.position.z, camera.position.y - 1.6);
  const eye = level + 1.6;
  camera.position.y += (eye - camera.position.y) * Math.min(1, dt * 10);
  const look = Math.cos(walk.pitch);
  camera.lookAt(
    camera.position.x + Math.sin(walk.yaw) * look,
    camera.position.y + Math.sin(walk.pitch),
    camera.position.z - Math.cos(walk.yaw) * look,
  );
  controls.target.set(
    camera.position.x + Math.sin(walk.yaw),
    camera.position.y,
    camera.position.z - Math.cos(walk.yaw),
  );
  document.getElementById('walk-floor').textContent = `${floorLabel(level)} · ojos a 1.60 m`;
}

function panOrbit(east, north) {
  camera.getWorldDirection(navForward);
  navForward.y = 0;
  if (navForward.lengthSq() < 1e-6) navForward.set(0, 0, -1);
  navForward.normalize();
  navRight.crossVectors(navForward, new THREE.Vector3(0, 1, 0)).normalize();
  const move = new THREE.Vector3().addScaledVector(navRight, east).addScaledVector(navForward, north);
  camera.position.add(move);
  controls.target.add(move);
}

function zoomOrbit(scale) {
  const offset = camera.position.clone().sub(controls.target);
  const dist = THREE.MathUtils.clamp(offset.length() * scale, controls.minDistance, controls.maxDistance);
  offset.setLength(dist);
  camera.position.copy(controls.target).add(offset);
}

function rotateOrbit(delta) {
  const offset = camera.position.clone().sub(controls.target);
  const sph = new THREE.Spherical().setFromVector3(offset);
  sph.theta += delta;
  sph.phi = THREE.MathUtils.clamp(sph.phi, 0.12, Math.PI / 2 - 0.05);
  offset.setFromSpherical(sph);
  camera.position.copy(controls.target).add(offset);
}

function setCamera(name) {
  exitWalk();
  state.view = 'nav';
  state.hovered = null;
  const shot = CAMERAS[name];
  camera.position.set(...shot.pos);
  controls.target.set(...shot.target);
  for (const btn of document.querySelectorAll('#views button')) btn.classList.remove('active');
  for (const btn of document.querySelectorAll('#nav [data-cam]')) {
    btn.classList.toggle('active', btn.dataset.cam === name);
  }
}

document.getElementById('nav').addEventListener('click', (ev) => {
  const btn = ev.target.closest('button');
  if (!btn) return;
  if (btn.dataset.cam) {
    setCamera(btn.dataset.cam);
    return;
  }
  const action = btn.dataset.nav;
  if (action === 'help') {
    document.getElementById('ayuda').showModal();
    return;
  }
  if (action === 'reset') {
    applyView('conjunto');
    for (const item of document.querySelectorAll('#nav [data-cam]')) item.classList.remove('active');
    return;
  }
  if (action === 'walk') {
    if (walk.on) exitWalk();
    else enterWalk();
    return;
  }
  if (walk.on) {
    if (action === 'rot-l') walk.yaw += 0.35;
    if (action === 'rot-r') walk.yaw -= 0.35;
    return;
  }
  if (action === 'zoom-in') zoomOrbit(0.82);
  if (action === 'zoom-out') zoomOrbit(1.22);
  if (action === 'rot-l') rotateOrbit(0.28);
  if (action === 'rot-r') rotateOrbit(-0.28);
  if (action === 'pan-n') panOrbit(0, 1.6);
  if (action === 'pan-s') panOrbit(0, -1.6);
  if (action === 'pan-e') panOrbit(1.6, 0);
  if (action === 'pan-w') panOrbit(-1.6, 0);
});

document.getElementById('ayuda-cerrar').addEventListener('click', () => {
  document.getElementById('ayuda').close();
  sessionStorage.setItem('casas-ayuda', '1');
});

window.addEventListener('keydown', (ev) => {
  walk.keys[ev.code] = true;
  if (ev.code === 'Escape' && walk.on) exitWalk();
  if (walk.on && ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(ev.code)) {
    ev.preventDefault();
  }
});
window.addEventListener('keyup', (ev) => {
  walk.keys[ev.code] = false;
});

renderer.domElement.addEventListener('click', () => {
  if (walk.on && document.pointerLockElement !== renderer.domElement) {
    renderer.domElement.requestPointerLock();
  }
});
document.addEventListener('mousemove', (ev) => {
  if (!walk.on || document.pointerLockElement !== renderer.domElement) return;
  walk.yaw -= ev.movementX * 0.0022;
  walk.pitch = Math.max(-1.05, Math.min(1.05, walk.pitch - ev.movementY * 0.0022));
});

const joy = document.getElementById('joy');
const joyKnob = document.getElementById('joy-knob');
function joyAt(clientX, clientY) {
  const rect = joy.getBoundingClientRect();
  const cx = rect.left + rect.width / 2;
  const cy = rect.top + rect.height / 2;
  let x = (clientX - cx) / (rect.width / 2);
  let y = (clientY - cy) / (rect.height / 2);
  const len = Math.hypot(x, y) || 1;
  if (len > 1) {
    x /= len;
    y /= len;
  }
  walk.joyX = x;
  walk.joyY = -y;
  joyKnob.style.left = `${36 + x * 32}px`;
  joyKnob.style.top = `${36 + y * 32}px`;
}
function joyReset() {
  walk.joyX = 0;
  walk.joyY = 0;
  joyKnob.style.left = '36px';
  joyKnob.style.top = '36px';
}
joy.addEventListener('pointerdown', (ev) => {
  joy.setPointerCapture(ev.pointerId);
  joyAt(ev.clientX, ev.clientY);
});
joy.addEventListener('pointermove', (ev) => {
  if (!joy.hasPointerCapture(ev.pointerId)) return;
  joyAt(ev.clientX, ev.clientY);
});
joy.addEventListener('pointerup', joyReset);
joy.addEventListener('pointercancel', joyReset);

let lookTouch = null;
renderer.domElement.addEventListener('pointerdown', (ev) => {
  if (!walk.on || ev.pointerType === 'mouse') return;
  lookTouch = { x: ev.clientX, y: ev.clientY, id: ev.pointerId };
});
renderer.domElement.addEventListener('pointermove', (ev) => {
  if (!lookTouch || ev.pointerId !== lookTouch.id) return;
  walk.yaw -= (ev.clientX - lookTouch.x) * 0.005;
  walk.pitch = Math.max(-1.05, Math.min(1.05, walk.pitch - (ev.clientY - lookTouch.y) * 0.005));
  lookTouch.x = ev.clientX;
  lookTouch.y = ev.clientY;
});
renderer.domElement.addEventListener('pointerup', (ev) => {
  if (lookTouch && ev.pointerId === lookTouch.id) lookTouch = null;
});

if (!sessionStorage.getItem('casas-ayuda')) {
  document.getElementById('ayuda').showModal();
}

function onResize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  labelRenderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', onResize);

applyView('conjunto');
applyClip();
updateSun();

const loader = new GLTFLoader();
Promise.all([
  new Promise((resolve, reject) => {
    loader.load(`${base}models/casas.glb`, resolve, undefined, reject);
  }),
  fetch(`${base}model/meta.json`).then((r) => {
    if (!r.ok) throw new Error(`meta ${r.status}`);
    return r.json();
  }),
])
  .then(([gltf, meta]) => {
    state.root = gltf.scene;
    state.meta = meta;
    state.root.traverse((obj) => {
      if (obj.isMesh) {
        obj.castShadow = !obj.name.includes('ventanas') && !obj.name.includes('tragaluz');
        obj.receiveShadow = true;
        obj.userData.isSlab = /_(losa|membrana|teja)(\b|_)/.test(obj.name);
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        for (const mat of mats) {
          if (!mat) continue;
          mat.clippingPlanes = [cutNS, cutH];
          mat.clipShadows = true;
          if (mat.transmission > 0) {
            mat.thickness = 0.012;
            mat.envMapIntensity = 1;
          }
        }
      }
    });
    scene.add(state.root);
    addRoomLabels(meta);
    const lot = document.getElementById('lot-line');
    lot.textContent = `Lote ${meta.lotAreaLabel.toFixed(2)} m² · juntas sísmicas en ${meta.joints.map((n) => n.toFixed(2)).join(' y ')} m`;
    const list = document.getElementById('approx');
    for (const item of meta.approximations) {
      const li = document.createElement('li');
      li.textContent = item;
      list.appendChild(li);
    }
    applyVisibility();
    loading.classList.add('hidden');
  })
  .catch((err) => {
    console.error(err);
    loading.textContent = 'No se pudo cargar el modelo.';
  });

renderer.setAnimationLoop(() => {
  const dt = Math.min(0.05, clock.getDelta());
  if (walk.on) updateWalk(dt);
  else controls.update();
  updateCompass();
  layoutLabels();
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
});
