"""CadQuery prototype fit checks, in mm. Run inside the PhysIDE tree."""

import json
from pathlib import Path
import cadquery as cq

root = Path(__file__).resolve().parent
source = root.parents[1] / "small-drone-v0.1/geometry/step"
out = root / "mockups"
out.mkdir(exist_ok=True)


def part(name):
    return cq.importers.importStep(str(source / (name + ".step"))).val()


def box(x, y, z, l, w, h):
    return cq.Solid.makeBox(l, w, h, (x - l / 2, y - w / 2, z - h / 2))


def export(name, shape):
    assert shape.isValid() and len(shape.Solids()) == 1
    for ext in ["step", "stl"]:
        cq.exporters.export(shape, str(out / f"{name}.{ext}"))


fork = cq.importers.importStep(str(root.parent / "tilt/fork.step")).val()
frame = part("unibody_frame")
# Lens points along X. Strap slots flank the camera, clear of hinge ears.
seat = box(94, 0, -25.25, 14, 26, 2.5)
for sign in (-1, 1):
    seat = seat.fuse(box(94, sign * 11.8, -18, 14, 2.6, 15))
    seat = seat.cut(box(94, sign * 9.1, -25, 4, 1.6, 6))
seat = seat.cut(cq.Solid.makeCylinder(1.15, 40, (94, -20, -16), (0, 1, 0))).clean()
camera = box(94, 0, -16, 15, 15, 15)
assert seat.distance(camera) > 0.49
export("c03-saddle", seat)
export("fork", fork)
clear = 99
for angle in range(91):
    parts = [s.rotate((94, 0, -16), (94, 1, -16), angle) for s in (camera, seat)]
    for s in parts:
        assert s.distance(fork) > 0 and s.distance(frame) > 0
        clear = min(clear, s.BoundingBox().zmin + 47.5)
    if angle in (0, 45, 90):
        cq.exporters.export(
            cq.Compound.makeCompound([fork, *parts]), str(out / f"view-{angle}.step")
        )
# Tape-on GPS tray, open cable exit at front.
tray = box(0, 0, 0.8, 22, 22, 1.6)
for side in (-1, 1):
    tray = tray.fuse(box(0, side * 10.2, 3.1, 22, 1.6, 3))
tray = tray.fuse(box(-10.2, 0, 3.1, 1.6, 19, 3)).clean()
export("gps-tray", tray)
shell = part("canopy")
# Sample contact of tray base on planar roof.
roof = max(
    (
        f
        for f in shell.Faces()
        if f.geomType() == "PLANE" and abs(f.Center().z - 47) < 0.01
    ),
    key=lambda f: f.Area(),
)
contact = roof.intersect(tray.translate((-24, 0, 47))).Area()
fits = []
for l, w, h in [(67, 38, 38), (69, 40, 40), (71, 42, 42)]:
    battery = box(-24, 0, 1 + h / 2, l, w, h)
    fits.append(
        dict(
            mm=[l, w, h],
            gap_mm=battery.distance(shell),
            overlap_mm3=battery.intersect(shell).Volume(),
        )
    )
# Test a scrap coupon before carbon. Opposing holes 9 mm apart.
coupon = box(0, 0, 1.25, 24, 24, 2.5)
for x, y, r in [(0, 0, 2.6)] + [
    (a * 4.5 / 2**0.5, b * 4.5 / 2**0.5, 1.1) for a in (-1, 1) for b in (-1, 1)
]:
    coupon = coupon.cut(cq.Solid.makeCylinder(r, 4, (x, y, -1)))
export("motor-coupon", coupon)
result = dict(
    samples=91,
    clearance_mm=clear,
    gps_contact_mm2=contact,
    base_mm2=484,
    battery=fits,
    solid_petg_g=(seat.Volume() + fork.Volume() + tray.Volume()) * 0.00127,
    physical_validation=False,
)
# Open-top alternative, at x=31 on the carbon deck, cable toward nose.
deck = part("top_plate")
foot = tray.translate((31, 0, 1.5))
contact = sum(
    f.intersect(foot).Area() for f in deck.Faces() if abs(f.Center().z - 1.5) < 0.01
)
assert contact > 480, contact
print("Open deck contact in mm2", contact)
result["open_deck_contact_mm2"] = contact
(root / "fit.json").write_text(json.dumps(result, indent=2) + "\n")
