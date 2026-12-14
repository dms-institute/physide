"""Drone Small manual camera tilt engineering prototype, mm. Requires CadQuery."""

from pathlib import Path
import cadquery as cq, json

root = Path(__file__).resolve().parent
out = root / "tilt"
out.mkdir(exist_ok=True)


def box(x, y, z, l, w, h):
    return cq.Solid.makeBox(l, w, h, (x - l / 2, y - w / 2, z - h / 2))


def hole(x, y, z, dy=False):
    return cq.Solid.makeCylinder(
        1.15,
        40,
        (x, y - 20, z) if dy else (x, y, z - 20),
        (0, 1, 0) if dy else (0, 0, 1),
    )


# Plate under the four original holes. Fork sides clear camera and straps.
fork = box(58, 0, -4, 16, 34, 3)
for x in (54, 61):
    for y in (-10, 10):
        fork = fork.cut(hole(x, y, -4))
for sign in (-1, 1):
    fork = fork.fuse(
        box(81, 15.5 * sign, -6, 38, 3, 7), box(94, 15.5 * sign, -14, 12, 3, 16)
    )
fork = fork.cut(hole(94, 0, -16, True)).clean()
saddle = box(94, 0, -23.75, 26, 26, 2.5)
for sign in (-1, 1):
    saddle = saddle.fuse(box(94, 11.5 * sign, -17, 14, 3, 13))
# two tie slots each side, keep the hinge axis clear
for x in (84, 104):
    for y in (-9, 9):
        saddle = saddle.cut(box(x, y, -24, 3, 1.6, 6))
saddle = saddle.cut(hole(94, 0, -16, True)).clean()
camera = box(94, 0, -16, 47, 14.8, 12.5)
axis = ((94, 0, -16), (94, 1, -16))
plate = (
    cq.importers.importStep(
        str(root.parent / "small-drone-v0.1/geometry/step/unibody_frame.step")
    )
    .val()
    .translate((0, 0, 0))
)


def intersect(a, b):
    return a.intersect(b).Volume() > 1e-5


for name, shape in [("fork", fork), ("saddle", saddle)]:
    assert shape.isValid() and len(shape.Solids()) == 1
    for ext in ["step", "stl"]:
        cq.exporters.export(shape, str(out / (name + "." + ext)))
assert not intersect(saddle, camera)
clearance = 99
for angle in range(91):
    for body in (saddle, camera):
        s = body.rotate(*axis, angle)
        assert not intersect(s, fork) and not intersect(s, plate), angle
        clearance = min(clearance, s.BoundingBox().zmin + 47.5)
    if angle in (0, 45, 90):
        cq.exporters.export(
            cq.Compound.makeCompound(
                [fork, saddle.rotate(*axis, angle), camera.rotate(*axis, angle)]
            ),
            str(out / f"preview-{angle}.step"),
        )
g = (fork.Volume() + saddle.Volume()) * 0.00127
print(g, clearance)
result = dict(
    angles_degrees=[0, 90],
    samples=91,
    solid_petg_g=g,
    nominal_ground_clearance_mm=clearance,
    collision_pairs_checked=[
        "camera/fork",
        "saddle/fork",
        "camera/frame",
        "saddle/frame",
    ],
    physical_validation=False,
    limitations="Box camera only. Check antenna, pivot hardware, fasteners, flex, focus, wiring, shell and straps on a mock-up. No powered servo modeled.",
)
(out / "results.json").write_text(json.dumps(result, indent=2))
