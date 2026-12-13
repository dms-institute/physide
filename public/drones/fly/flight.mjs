// Assisted hover with damped velocity commands, in metres and seconds.
// Course runs toward -Z. An aperture is scored only on a forward crossing.
export const gates = [
  [0, 4, -16],
  [0, 4, -36],
  [5, 6, -56],
  [12, 7, -76],
  [12, 5, -96],
  [4, 4, -116],
  [-5, 6, -136],
  [-8, 8, -156],
  [0, 5, -176],
  [0, 4, -196],
];
export const radius = 3.2;
export const initial = () => ({
  x: 0,
  y: 4,
  z: 0,
  vx: 0,
  vy: 0,
  vz: 0,
  yaw: 0,
  bank: 0,
  pitch: 0,
  next: 0,
  time: 0,
  finished: false,
});
export const clamp = (n, max = 1) => Math.max(-max, Math.min(max, n));
export function step(s, [turn, lift, side, forward], dt) {
  if (s.finished || dt <= 0) return;
  const t = 1 - Math.exp(-4 * dt);
  s.time += dt;
  s.yaw += turn * 1.65 * dt;
  const c = Math.cos(s.yaw),
    b = Math.sin(s.yaw);
  const scale = 10 / Math.max(1, Math.hypot(side, forward));
  s.vx += ((c * side + b * forward) * scale - s.vx) * t;
  s.vz += ((b * side - c * forward) * scale - s.vz) * t;
  s.vy += (lift * 4.5 - s.vy) * t;
  s.bank += (-side * 0.28 - s.bank) * t;
  s.pitch += (-forward * 0.14 - s.pitch) * t;
  const { x, y, z } = s;
  s.x = clamp(x + s.vx * dt, 38);
  s.y = Math.min(24, Math.max(0.45, y + s.vy * dt));
  s.z = Math.max(-217, Math.min(20, z + s.vz * dt));
  if (Math.abs(s.x) >= 38) s.vx = 0;
  if (s.y <= 0.45 || s.y >= 24) s.vy = 0;
  if (s.z === -217 || s.z === 20) s.vz = 0;
  const [gx, gy, gz] = gates[s.next];
  if (z > gz && s.z <= gz) {
    const a = (z - gz) / (z - s.z);
    if (
      Math.hypot(x + (s.x - x) * a - gx, y + (s.y - y) * a - gy) <
      radius - 0.35
    ) {
      s.next++;
      s.finished = s.next === gates.length;
    }
  }
}
export function retry(s) {
  const [x, y, z] = gates[s.next];
  Object.assign(s, initial(), {
    x,
    y,
    z: z + 12,
    next: s.next,
    time: s.time + 3,
  });
}
