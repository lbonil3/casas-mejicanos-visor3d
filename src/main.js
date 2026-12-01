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
  const top = state.floors.AZ ? 'AZ' : state.floors.PA ? 'PA' : state.floors.PB ? 'PB' : null;
  for (const label of state.labelObjs) {
    label.visible =
      state.labels &&
      top &&
      label.userData.floor === top &&
      state.houses[label.userData.house] &&
      state.floors[label.userData.floor];
  }
}

function floorHeight(floor) {
  if (floor === 'PA') return 3.05;
  if (floor === 'AZ') return 6.08;
  return 0.08;
}

function addRoomLabels(meta) {
  for (const room of meta.rooms) {
    const el = document.createElement('div');
    el.className = 'tag';
    const note = room.note ? ` title="${room.note}"` : '';
    el.innerHTML = `<b${note}>${room.name}</b><span>${room.area.toFixed(2)} m²</span>`;
    const obj = new CSS2DObject(el);
    obj.position.set(room.x, floorHeight(room.floor), -room.y);
    obj.userData.house = room.house;
    obj.userData.floor = room.floor;
    scene.add(obj);
    state.labelObjs.push(obj);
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

renderer.domElement.addEventListener('pointerdown', (ev) => {
  down = { x: ev.clientX, y: ev.clientY };
});
renderer.domElement.addEventListener('pointerup', (ev) => {
  if (!measure.on || !down || !state.root) return;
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
  controls.update();
  updateCompass();
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
});
