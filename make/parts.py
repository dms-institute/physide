"""All dimensions in mm. A model and its quote always travel together."""

import base64
import math

import numpy as np
import trimesh
from manifold3d import Manifold

LIMIT = (240, 200, 210)
MATERIAL = {"PLA": (1.24, 25), "PETG": (1.27, 30)}  # g/cm³, USD/kg


def number(value, low, high, label):
    try:
        n = float(value)
    except (TypeError, ValueError, OverflowError):
        n = math.nan
    if not low <= n <= high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return n


def model(data):
    kind = data.get("kind")
    if kind not in ("tray", "organizer", "spacer"):
        raise ValueError("Choose a part.")
    x = number(data.get("x"), 10, LIMIT[0], "Width or diameter")
    z = number(data.get("z"), 2 if kind == "spacer" else 6, LIMIT[2], "Height")
    spec = {"kind": kind, "x": x, "z": z}
    if kind == "spacer":
        bore = number(data.get("y"), 2, x - 4, "Hole diameter")
        spec.update(y=bore)
        solid = Manifold.cylinder(z, x / 2, quality=96) - Manifold.cylinder(
            z + 2, bore / 2, quality=96
        ).translate((0, 0, -1))
    else:
        y = number(data.get("y"), 10, LIMIT[1], "Depth")
        count = 1 if kind == "tray" else number(data.get("cells"), 2, 8, "Compartments")
        width = (x - 2 * (count + 1)) / count
        if int(count) != count or width < 6:
            raise ValueError("Use whole compartments with at least 6 mm inside each.")
        spec.update(y=y, cells=int(count))
        solid = Manifold.cube((x, y, z))
        for i in range(int(count)):
            solid -= Manifold.cube((width, y - 4, z)).translate(
                (2 + i * (width + 2), 2, 2)
            )
    raw = solid.to_mesh()
    return spec, trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts)


def inspect(mesh):
    if (
        not isinstance(mesh, trimesh.Trimesh)
        or mesh.is_empty
        or len(mesh.faces) > 150000
        or not np.isfinite(mesh.vertices).all()
    ):
        raise ValueError("Use a finite STL with at most 150,000 faces.")
    if not mesh.is_volume or mesh.body_count != 1:
        raise ValueError("Expected one closed, consistently oriented solid.")
    if np.any(mesh.extents > np.array(LIMIT) + 1e-5) or min(mesh.extents) < 1.99:
        raise ValueError(
            "Part must fit 240 × 200 × 210 mm with each dimension at least 2 mm."
        )
    mesh.apply_translation(-mesh.bounds[0])
    return mesh


def preview(mesh):
    view = mesh.copy()
    view.apply_transform(
        trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])
    )
    view.apply_scale(0.001)
    view.visual.face_colors = [63, 116, 205, 255]
    return base64.b64encode(view.export(file_type="glb")).decode()


def quote(mesh, material, option, grams=None, minutes=None):
    if material not in MATERIAL or option not in ("file", "print"):
        raise ValueError("Select a material and delivery method.")
    density, price = MATERIAL[material]
    # Solid-equivalent screening estimate. Replace with slicer figures on review.
    if grams is None:
        grams = math.ceil(mesh.volume * density / 1000 * 1.1)
        minutes = math.ceil(mesh.volume / 5 / 60 + 10)
    cost = round(grams * price / 10)
    machine = math.ceil(minutes * 150 / 60)
    return {
        "size": [round(v, 2) for v in mesh.extents.tolist()],
        "grams": grams,
        "minutes": minutes,
        "filament": cost,
        "machine": machine,
        "shipping": 600 if option == "print" else 0,
        "cents": 100 if option == "file" else 600 + cost + machine + 600,
        "material": material,
        "option": option,
    }
