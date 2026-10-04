import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { SCENES, loadScene, trajectorySegments, type Asset, type SceneName } from './assets';
import { applyRotation, compose, PLANES, projectOrthographic, projectPerspective, rotation, sourceTimeSlice, type Plane, type Vec3, type Vec4 } from './math4d';
import { generateTesseract } from './tesseract';
import sourceVideoUrl from '../../examples/real/grundig/source.webm?url';
import { nearestFrameTime, sourceReferenceTiming, sourceTimeFromTau } from './source-reference';
import './style.css';

const app = document.querySelector<HTMLElement>('#app');
if (!app) throw new Error('Missing viewer mount');
app.innerHTML = `<section class="stage" aria-label="4D scene"><header><p>INTERACTIVE 4D VIEWER</p><h1>Video as Spacetime</h1><small class="viewer-credit">Sabrina Palis · 2026</small><span>Drag: orbit 3D camera · Scroll: zoom</span></header><div id="canvas"></div><footer>Blue: tesseract chamber &nbsp; · &nbsp; Amber: trajectories</footer><div id="status" role="status"></div></section><aside><p class="eyebrow">Controls</p><h2>Explore four dimensions</h2><p class="hint">4D angles transform the object before projection. Camera orbit only changes your 3D view.</p><label>Scene<select id="fixture"></select></label><label>4D projection<select id="projection"><option value="perspective">Perspective · d4 = 3</option><option value="orthographic">Orthographic · reference</option></select></label><section><h3>4D rotation</h3><p class="hint">Execution order: XY → XZ → YZ → XT → YT → ZT</p><div id="angles"></div></section><section><h3>Source-time slice</h3><p class="hint">Original normalized t, before rotation · |t − τ| ≤ δ</p><div class="row"><label for="tau">τ</label><input id="tau" type="range" min="-1" max="1" step="0.01" value="0"><output id="tau-value">0.00</output></div><div class="row"><label for="delta">δ</label><input id="delta" type="range" min="0" max="2" step="0.01" value="1"><output id="delta-value">1.00</output></div></section><div class="actions"><button id="reset">Reset view</button><span id="count"></span></div><details><summary>Validation state</summary><p id="validation"></p></details></aside>`;
const $ = <T extends HTMLElement>(id: string): T => {
  const element = document.getElementById(id);
  if (!element) throw new Error(`Missing ${id}`);
  return element as T;
};
const mount = $<HTMLDivElement>('canvas');
const referencePanel = document.createElement('section');
referencePanel.className = 'source-reference';
referencePanel.hidden = true;
referencePanel.setAttribute('aria-label', 'Grundig source reference');
referencePanel.innerHTML = `<h2>Source reference</h2><video preload="metadata" playsinline aria-label="Paused Grundig source video"></video><p>Selected decoded source-frame timestamp: <output>—</output></p><p class="source-error" role="status"></p><p class="source-credit">Maximilian Schönherr · <a href="https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm" target="_blank" rel="noopener noreferrer">Commons source</a>. Trimmed and re-encoded derivative; audio removed. <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>. The repository MIT license does not cover this media.</p>`;
mount.after(referencePanel);
const sourceVideo = referencePanel.querySelector('video')!;
const sourceTime = referencePanel.querySelector('output')!;
const sourceError = referencePanel.querySelector<HTMLElement>('.source-error')!;
let sourceTiming: ReturnType<typeof sourceReferenceTiming> | null = null;
let sceneRequest = 0;
function seekSourceReference(): void {
  if (!sourceTiming || state.fixture !== 'grundig') return;
  const target = sourceTimeFromTau(state.tau, sourceTiming.range);
  const selected = nearestFrameTime(sourceTiming.frames, target);
  sourceTime.value = `${selected.toFixed(3)} s`;
  if (sourceVideo.error) return;
  if (sourceVideo.readyState < HTMLMediaElement.HAVE_METADATA) return;
  try {
    sourceVideo.pause();
    sourceVideo.currentTime = selected;
    sourceError.textContent = '';
  } catch {
    sourceError.textContent = 'Could not seek the source video. The 4D view is still available.';
  }
}
sourceVideo.addEventListener('loadedmetadata', seekSourceReference);
sourceVideo.addEventListener('error', () => {
  if (state.fixture === 'grundig') sourceError.textContent = 'Could not load the source video. The 4D view is still available.';
});
sourceVideo.addEventListener('playing', () => sourceVideo.pause());
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setClearColor(0x101925);
mount.append(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(46, 1, 0.01, 100);
const defaultCamera = new THREE.Vector3(4.5, 3.6, 5.7);
camera.position.copy(defaultCamera);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
const tesseract = generateTesseract();
const chamberGeometry = new THREE.BufferGeometry();
const lineGeometry = new THREE.BufferGeometry();
const pointGeometry = new THREE.BufferGeometry();
scene.add(new THREE.LineSegments(chamberGeometry, new THREE.LineBasicMaterial({ color: 0xe0efff, transparent: true, opacity: 0.92 })),
  new THREE.LineSegments(lineGeometry, new THREE.LineBasicMaterial({ color: 0xffb66b })),
  new THREE.Points(pointGeometry, new THREE.PointsMaterial({ color: 0xffd6a5, size: 0.048 })));
const state: { fixture: SceneName; projection: 'perspective' | 'orthographic'; angles: Record<Plane, number>; tau: number; delta: number; asset: Asset | null } = {
  fixture: 'constant-velocity-x', projection: 'perspective', angles: { XY: 0, XZ: 0, YZ: 0, XT: 0, YT: 0, ZT: 0 }, tau: 0, delta: 1, asset: null,
};
const review = new URLSearchParams(location.search);
const reviewFixture = review.get('fixture');
if (reviewFixture && SCENES.includes(reviewFixture as SceneName)) state.fixture = reviewFixture as SceneName;
const fixtureSelect = $<HTMLSelectElement>('fixture');
for (const name of SCENES) fixtureSelect.add(new Option(name.replaceAll('-', ' '), name));
fixtureSelect.value = state.fixture;
for (const plane of PLANES) {
  const row = document.createElement('div');
  row.className = 'row';
  row.innerHTML = `<label for="angle-${plane}">${plane}</label><input id="angle-${plane}" type="range" min="-180" max="180" step="1" value="0"><output id="value-${plane}">0°</output><button id="clear-${plane}" aria-label="Reset ${plane} rotation">↺</button>`;
  $('angles').append(row);
  const slider = $<HTMLInputElement>(`angle-${plane}`);
  const update = () => { state.angles[plane] = Number(slider.value) * Math.PI / 180; $<HTMLOutputElement>(`value-${plane}`).value = `${slider.value}°`; updateGeometry(); };
  slider.addEventListener('input', update);
  $<HTMLButtonElement>(`clear-${plane}`).addEventListener('click', () => { slider.value = '0'; update(); });
}
// Optional review URL, e.g. ?plane=XT&angle=45, makes development screenshots reproducible.
const reviewPlane = review.get('plane');
const reviewAngle = Number(review.get('angle'));
if (reviewPlane && PLANES.includes(reviewPlane as Plane) && Number.isFinite(reviewAngle)) {
  const plane = reviewPlane as Plane;
  const degrees = Math.max(-180, Math.min(180, Math.round(reviewAngle)));
  state.angles[plane] = degrees * Math.PI / 180;
  $<HTMLInputElement>(`angle-${plane}`).value = String(degrees);
  $<HTMLOutputElement>(`value-${plane}`).value = `${degrees}°`;
}
if (review.get('projection') === 'orthographic') {
  state.projection = 'orthographic';
  $<HTMLSelectElement>('projection').value = 'orthographic';
}
function write(geometry: THREE.BufferGeometry, positions: number[]): void {
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.computeBoundingSphere();
}
function push(target: number[], p: Vec3): void { target.push(...p); }
function updateGeometry(): void {
  if (!state.asset) return;
  try {
    const samples = state.asset.samples;
    const mask = sourceTimeSlice(samples.map(s => s.position), state.tau, state.delta);
    const selected = samples.filter((_, i) => mask[i]);
    const matrix = compose(PLANES.map(plane => rotation(plane, state.angles[plane])));
    const canonical: Vec4[] = [...tesseract.vertices, ...selected.map(s => s.position)];
    const rotated = canonical.map(p => applyRotation(p, matrix));
    // Project all current geometry together, including every chamber vertex.
    const projected = state.projection === 'perspective' ? projectPerspective(rotated) : projectOrthographic(rotated);
    const chamber: number[] = [], line: number[] = [], points: number[] = [];
    for (const [a, b] of tesseract.edges) { push(chamber, projected[a]); push(chamber, projected[b]); }
    selected.forEach((_, i) => push(points, projected[16 + i]));
    for (const [previous, current] of trajectorySegments(selected)) {
      push(line, projected[16 + previous]); push(line, projected[16 + current]);
    }
    write(chamberGeometry, chamber); write(lineGeometry, line); write(pointGeometry, points);
    $('status').textContent = '';
    $('count').textContent = `${selected.length} / ${samples.length} samples`;
    $('validation').textContent = `Asset v1.0 · Math v1.0 · ${state.fixture} · ${state.projection} · 16 vertices / 32 edges · τ=${state.tau.toFixed(2)}, δ=${state.delta.toFixed(2)}`;
  } catch (error) {
    write(chamberGeometry, []); write(lineGeometry, []); write(pointGeometry, []);
    $('status').textContent = error instanceof Error ? error.message : String(error);
  }
}
async function selectFixture(name: SceneName): Promise<void> {
  const request = ++sceneRequest;
  state.fixture = name;
  state.asset = null;
  sourceTiming = null;
  referencePanel.hidden = name !== 'grundig';
  sourceTime.value = '—';
  sourceError.textContent = name === 'grundig' ? 'Loading source reference…' : '';
  try {
    sourceVideo.pause();
    if (name === 'grundig') sourceVideo.src = sourceVideoUrl;
    else sourceVideo.removeAttribute('src');
    sourceVideo.load();
  } catch {
    if (name === 'grundig') sourceError.textContent = 'Could not load the source video. The 4D view is still available.';
  }
  resize();
  $('status').textContent = `Loading ${name}…`;
  try {
    const asset = await loadScene(name);
    if (request !== sceneRequest) return;
    state.asset = asset;
    if (name === 'grundig') {
      try { sourceTiming = sourceReferenceTiming(asset); seekSourceReference(); }
      catch (error) { sourceError.textContent = `Source reference timing unavailable: ${error}`; }
    }
    updateGeometry();
  } catch (error) {
    if (request !== sceneRequest) return;
    state.asset = null;
    $('status').textContent = `Scene error: ${error}`;
    if (name === 'grundig') sourceError.textContent = 'Source reference timing unavailable because the scene did not load.';
  }
}
fixtureSelect.addEventListener('change', () => void selectFixture(fixtureSelect.value as SceneName));
$<HTMLSelectElement>('projection').addEventListener('change', event => { state.projection = (event.target as HTMLSelectElement).value as typeof state.projection; updateGeometry(); });
for (const key of ['tau', 'delta'] as const) {
  const slider = $<HTMLInputElement>(key);
  slider.addEventListener('input', () => { state[key] = Number(slider.value); $<HTMLOutputElement>(`${key}-value`).value = state[key].toFixed(2); updateGeometry(); if (key === 'tau') seekSourceReference(); });
}
$<HTMLButtonElement>('reset').addEventListener('click', () => {
  for (const plane of PLANES) { state.angles[plane] = 0; $<HTMLInputElement>(`angle-${plane}`).value = '0'; $<HTMLOutputElement>(`value-${plane}`).value = '0°'; }
  state.projection = 'perspective'; $<HTMLSelectElement>('projection').value = 'perspective';
  state.tau = 0; state.delta = 1;
  $<HTMLInputElement>('tau').value = '0'; $<HTMLInputElement>('delta').value = '1';
  $<HTMLOutputElement>('tau-value').value = '0.00'; $<HTMLOutputElement>('delta-value').value = '1.00';
  camera.position.copy(defaultCamera); controls.target.set(0, 0, 0); controls.update(); updateGeometry(); seekSourceReference();
});
function resize(): void { renderer.setSize(mount.clientWidth, mount.clientHeight, false); camera.aspect = mount.clientWidth / mount.clientHeight; camera.updateProjectionMatrix(); }
new ResizeObserver(resize).observe(mount);
function frame(): void { controls.update(); renderer.render(scene, camera); requestAnimationFrame(frame); }
resize(); frame(); void selectFixture(state.fixture);
