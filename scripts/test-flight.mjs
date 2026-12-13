import test from "node:test";
import assert from "node:assert/strict";
import {
  gates,
  initial,
  step,
  retry,
  clamp,
} from "../public/drones/fly/flight.mjs";
function fly(s, axes, seconds) {
  for (let i = 0; i < seconds * 120; i++) step(s, axes, 1 / 120);
}
test("course can be completed continuously with two sticks", () => {
  const s = initial();
  for (let i = 0; i < 120 * 60 && !s.finished; i++) {
    const [x, y] = gates[s.next];
    step(
      s,
      [0, clamp((y - s.y) * 0.45), clamp((x - s.x) * 0.2), 0.63],
      1 / 120,
    );
  }
  assert.equal(s.next, 10);
  assert.ok(s.finished);
  const snapshot = { ...s };
  fly(s, [0, 1, 1, 1], 2);
  assert.deepEqual(s, snapshot);
});
test("missed gates block progress and retry preserves elapsed time", () => {
  const s = initial();
  fly(s, [0, 0, 0, 1], 7);
  assert.equal(s.next, 2);
  const t = s.time;
  retry(s);
  assert.equal(s.time, t + 3);
  fly(s, [0, 0, 0, 1], 2);
  assert.equal(s.next, 3);
});
test("neutral inputs settle into hover and limits hold", () => {
  const s = initial();
  fly(s, [0, -1, 1, 0], 10);
  assert.equal(s.y, 0.45);
  assert.equal(s.x, 38);
  fly(s, [0, 1, 0, 1], 1);
  fly(s, [0, 0, 0, 0], 4);
  assert.ok(Math.hypot(s.vx, s.vy, s.vz) < 0.0001);
  assert.ok(s.y > 4);
});
test("no credit for reverse traversal", () => {
  const s = { ...initial(), z: -20 };
  fly(s, [0, 0, 0, -1], 1);
  assert.equal(s.next, 0);
});
