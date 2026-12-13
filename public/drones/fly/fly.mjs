import * as T from "./three.mjs";
import { gates, initial, step, retry, radius, clamp } from "./flight.mjs";
const $ = (id) => document.getElementById(id);
const canvas = document.querySelector("canvas");
const context = canvas.getContext("webgl2", { antialias: true, alpha: false });
if (!context) {
  $("title").textContent = "WebGL 2 required";
  $("description").textContent =
    "Open this simulator in a browser with hardware acceleration enabled.";
  $("go").hidden = true;
  throw Error("WebGL 2 unavailable");
}
const renderer = new T.WebGLRenderer({ canvas, context });
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(72, 1, 0.05, 380);
scene.background = new T.Color(0xa1d8ec);
scene.fog = new T.Fog(0xb6deeb, 48, 225);
scene.add(new T.HemisphereLight(0xfff7ea, 0xa4c2bf, 1.9));
const sun = new T.DirectionalLight(0xffedbd, 2.1);
sun.position.set(60, 90, -40);
scene.add(sun);
const cube = new T.BoxGeometry(),
  solid = (color) => new T.MeshLambertMaterial({ color, flatShading: true });
function add(parent, geometry, mat, x, y, z, w = 1, h = 1, d = 1) {
  const item = new T.Mesh(geometry, mat);
  item.position.set(x, y, z);
  item.scale.set(w, h, d);
  parent.add(item);
  return item;
}
add(scene, cube, solid(0x82ad73), 0, -0.2, -98, 800, 0.4, 800);
add(scene, cube, solid(0x4c9cb0), -26, 0.015, -98, 9, 0.02, 530);
let seed = 573;
function random() {
  seed = (seed * 16807) % 2147483647;
  return seed / 2147483647;
}
function batch(geometry, color, points) {
  const mesh = new T.InstancedMesh(geometry, solid(color), points.length),
    o = new T.Object3D();
  points.forEach(([x, y, z, w, h, d], i) => {
    o.position.set(x, y, z);
    o.scale.set(w, h, d);
    o.updateMatrix();
    mesh.setMatrixAt(i, o.matrix);
  });
  scene.add(mesh);
}
const mountains = [],
  snow = [],
  lower = [],
  upper = [],
  trunks = [],
  grass = [],
  clouds = [];
for (let i = 0; i < 90; i++) {
  const x = (random() < 0.5 ? -1 : 1) * (75 + random() * 95),
    z = -370 + random() * 540,
    h = 28 + random() * 77,
    w = 28 + random() * 46;
  mountains.push([x, h / 2 - 3, z, w, h, w]);
  snow.push([x, h * 0.875 - 2.8, z, w * 0.256, h * 0.25, w * 0.256]);
}
for (let i = 0; i < 480; i++) {
  const x = (random() < 0.5 ? -1 : 1) * (42 + random() * 38),
    z = -270 + random() * 340,
    h = 3 + random() * 12;
  trunks.push([x, h * 0.15, z, 0.45, h * 0.3, 0.45]);
  lower.push([x, h * 0.46, z, h * 0.24, h * 0.65, h * 0.24]);
  upper.push([x, h * 0.75, z, h * 0.18, h * 0.55, h * 0.18]);
}
for (let i = 0; i < 1700; i++) {
  const x = random() * 78 - 39,
    z = random() * 253 - 223;
  if (x < -20 && x > -32) continue;
  grass.push([x, 0.04, z, 0.18 + random() * 0.4, 0.08, 0.25 + random() * 0.9]);
}
for (let i = 0; i < 32; i++)
  clouds.push([
    random() * 170 - 85,
    35 + random() * 23,
    random() * 410 - 330,
    8 + random() * 13,
    3,
    6,
  ]);
const cone = new T.ConeGeometry(1, 1, 7);
batch(cone, 0x5d8790, mountains);
batch(cone, 0xf4fbfd, snow);
batch(cube, 0x674e3c, trunks);
batch(cone, 0x1f6151, lower);
batch(cone, 0x3c8161, upper);
batch(cube, 0x669761, grass);
batch(new T.SphereGeometry(1, 7, 4), 0xf5ffff, clouds);
const gold = new T.MeshBasicMaterial({ color: 0xffb21a }),
  white = solid(0xf6ffff),
  dark = solid(0x163645);
const ringGeo = new T.TorusGeometry(radius, 0.18, 8, 48);
const rings = gates.map(([x, y, z]) => {
  const ring = add(scene, ringGeo, white, x, y, z);
  add(scene, cube, dark, x, (y - radius) / 2, z, 0.15, y - radius, 0.15);
  return ring;
});
const craft = new T.Group();
scene.add(craft);
add(craft, cube, dark, 0, 0, 0, 0.28, 0.13, 0.46);
add(craft, cube, gold, 0, 0.085, 0, 0.23, 0.05, 0.36);
const prop = new T.CylinderGeometry(0.195, 0.195, 0.014, 24),
  spin = new T.MeshBasicMaterial({
    color: 0x122433,
    transparent: true,
    opacity: 0.42,
  });
for (const sign of [-1, 1]) {
  add(craft, cube, dark, 0, 0, 0, 0.85, 0.05, 0.06).rotation.y =
    (sign * Math.PI) / 4;
  for (const end of [-1, 1]) {
    add(craft, prop, spin, sign * 0.29, 0.085, end * 0.29);
    add(
      craft,
      cube,
      end === 1 ? gold : white,
      sign * 0.29,
      0.03,
      end * 0.29,
      0.09,
      0.09,
      0.09,
    );
  }
}
const shadow = add(
  scene,
  new T.CylinderGeometry(0.46, 0.46, 0.01, 14),
  new T.MeshBasicMaterial({
    color: 0x132c32,
    transparent: true,
    opacity: 0.25,
  }),
  0,
  0.055,
  0,
);
const s = initial(),
  touch = [0, 0, 0, 0],
  keys = new Set(),
  sticks = [];
let running = false,
  chase = false,
  previous = 0,
  held = [],
  connected = false;
function resize() {
  renderer.setPixelRatio(
    Math.min(
      1.6,
      devicePixelRatio,
      Math.sqrt(2400000 / (innerWidth * innerHeight)),
    ),
  );
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.fov = camera.aspect < 1 ? 86 : 68;
  camera.updateProjectionMatrix();
  draw();
}
function draw() {
  craft.visible = chase;
  craft.position.set(s.x, s.y, s.z);
  craft.rotation.set(s.pitch, -s.yaw, s.bank, "YXZ");
  shadow.position.set(s.x, 0.06, s.z);
  camera.position.set(
    s.x - (chase ? Math.sin(s.yaw) * 3.2 : 0),
    s.y + (chase ? 1.15 : 0),
    s.z + (chase ? Math.cos(s.yaw) * 3.2 : 0),
  );
  camera.rotation.set(
    chase ? -0.25 : s.pitch * 0.4,
    -s.yaw,
    chase ? 0 : s.bank * 0.5,
    "YXZ",
  );
  rings.forEach((ring, i) => {
    ring.visible = i >= s.next;
    ring.material = i === s.next ? gold : white;
  });
  $("score").textContent = s.next + " / " + gates.length;
  $("time").textContent = s.time.toFixed(1) + " s";
  $("alt").textContent = s.y.toFixed(1) + " m ALT";
  $("speed").textContent = Math.hypot(s.vx, s.vy, s.vz).toFixed(1) + " m/s";
  const gate = gates[s.next];
  if (gate) {
    const dx = gate[0] - s.x,
      dy = gate[1] - s.y,
      dz = gate[2] - s.z;
    const lateral = dx * Math.cos(s.yaw) + dz * Math.sin(s.yaw);
    const bearing = Math.atan2(
      lateral,
      dx * Math.sin(s.yaw) - dz * Math.cos(s.yaw),
    );
    $("target").textContent =
      dz >= 0
        ? "Missed · Retry"
        : (bearing < -0.12 ? "← " : bearing > 0.12 ? "→ " : "") +
          Math.round(Math.hypot(dx, dy, dz)) +
          " m" +
          (dy > 1 ? " ↑" : dy < -1 ? " ↓" : "");
  } else $("target").textContent = "Finish";
  renderer.render(scene, camera);
}
for (const [index, id] of ["left", "right"].entries()) {
  const pad = $(id),
    stick = pad.querySelector("i");
  let pointer = null;
  function clear() {
    pointer = null;
    touch[index * 2] = touch[index * 2 + 1] = 0;
    stick.style.transform = "";
  }
  sticks.push(clear);
  function move(e) {
    if (pointer !== e.pointerId) return;
    const r = pad.getBoundingClientRect(),
      limit = r.width * 0.32;
    const x = e.clientX - r.left - r.width / 2,
      y = e.clientY - r.top - r.height / 2,
      n = Math.max(limit, Math.hypot(x, y));
    touch[index * 2] = x / n;
    touch[index * 2 + 1] = -y / n;
    stick.style.transform =
      "translate(" + (x / n) * limit + "px," + (y / n) * limit + "px)";
  }
  pad.onpointerdown = (e) => {
    if (pointer !== null || !running) return;
    pad.setPointerCapture(e.pointerId);
    pointer = e.pointerId;
    move(e);
  };
  pad.onpointermove = move;
  pad.onpointerup =
    pad.onpointercancel =
    pad.onlostpointercapture =
      (e) => {
        if (e.pointerId === pointer) clear();
      };
}
function pause() {
  running = false;
  keys.clear();
  sticks.forEach((clear) => clear());
  $("menu").hidden = false;
  $("title").textContent = s.finished ? "Course complete" : "Paused";
  $("description").textContent = s.finished
    ? "Ten gates in " + s.time.toFixed(1) + " seconds."
    : "Release the sticks to hover. Press C to switch view or R to retry a missed gate.";
  $("go").textContent = s.finished ? "Fly again" : "Resume";
  $("reset").hidden = s.finished;
}
function start(reset = false) {
  if (reset || s.finished) Object.assign(s, initial());
  $("menu").hidden = true;
  running = true;
  previous = performance.now();
}
$("pause").onclick = pause;
$("go").onclick = () => start();
$("reset").onclick = () => start(true);
$("view").onclick = () => {
  chase = !chase;
  $("view").textContent = chase ? "FPV" : "Chase";
  draw();
};
$("retry").onclick = () => {
  if (running) retry(s);
};
$("clean").onclick = () => {
  $("clean").textContent = document.body.classList.toggle("clean")
    ? "Show sticks"
    : "Hide sticks";
};
$("screen").hidden = !document.fullscreenEnabled;
$("screen").onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    $("screen").textContent = "Unavailable";
  }
};
document.onfullscreenchange = () => {
  $("screen").textContent = document.fullscreenElement ? "Exit" : "Full screen";
};
window.addEventListener("keydown", (e) => {
  if (e.metaKey || e.altKey || e.ctrlKey) return;
  if (e.code.startsWith("Arrow")) e.preventDefault();
  if (e.repeat) return;
  keys.add(e.code);
  if (e.code === "Escape" && running) pause();
  if (e.code === "Enter" && !running && e.target === document.body) start();
  if (running && e.code === "KeyC") $("view").click();
  if (running && e.code === "KeyR") retry(s);
});
window.addEventListener("keyup", (e) => keys.delete(e.code));
window.addEventListener("blur", () => {
  if (running) pause();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden && running) pause();
});
function axis(n) {
  return Math.abs(n) < 0.12 ? 0 : (Math.sign(n) * (Math.abs(n) - 0.12)) / 0.88;
}
function frame(now) {
  requestAnimationFrame(frame);
  const pad = Array.from(navigator.getGamepads?.() || []).find(
    (p) => p?.mapping === "standard",
  );
  if (!pad && connected && running) pause();
  connected = !!pad;
  const press = (i) => pad?.buttons[i]?.pressed && !held[i];
  if (press(9)) running ? pause() : start();
  else if (press(0) && !running) start();
  else if (running && press(2)) $("view").click();
  else if (running && press(1)) retry(s);
  held = pad ? pad.buttons.map((b) => b.pressed) : [];
  if (!running) return;
  const key = (k) => Number(keys.has(k));
  const keyboard = [
    key("KeyD") - key("KeyA"),
    key("KeyW") - key("KeyS"),
    key("ArrowRight") - key("ArrowLeft"),
    key("ArrowUp") - key("ArrowDown"),
  ];
  const controls = keyboard.map((v, i) =>
    clamp(v + touch[i] + axis(pad?.axes[i] || 0) * (i % 2 ? -1 : 1)),
  );
  let dt = Math.min(0.08, (now - previous) / 1000);
  previous = now;
  while (dt > 0) {
    const slice = Math.min(dt, 1 / 90);
    step(s, controls, slice);
    dt -= slice;
  }
  draw();
  if (s.finished) pause();
}
window.addEventListener("resize", resize);
resize();
requestAnimationFrame(frame);
if (location.protocol !== "file:" && "serviceWorker" in navigator)
  navigator.serviceWorker.register("./sw.js").catch(() => {});
