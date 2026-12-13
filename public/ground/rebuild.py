"""Regenerate a neutral review STEP from the included parametric source."""

from argparse import ArgumentParser
from pathlib import Path
import cadquery as cq
from geometry import make
from check_geometry import interference
from connectivity import contacts


def rebuild(stage, output):
    if output.exists():
        raise FileExistsError(output)
    design = make(stage)
    if any(not shape.isValid() or shape.Volume() <= 0 for _, _, shape, *_ in design.items):
        raise ValueError("Invalid solid")
    collisions = list(interference(design))
    if collisions:
        raise ValueError(collisions)
    if len(contacts(design)) != 1:
        raise ValueError("Disconnected neutral geometry")
    model = cq.Assembly(name=stage)
    for i, (group, label, shape, color, *_) in enumerate(design.items):
        rgb = [int(color[j : j + 2], 16) / 255 for j in (1, 3, 5)]
        model.add(shape, name=f"{group}_{label}_{i:03}", color=cq.Color(*rgb))
    model.export(str(output), exportType="STEP")
    expected = sum(len(v[2].Solids()) for v in design.items)
    if len(cq.importers.importStep(str(output)).val().Solids()) != expected:
        raise ValueError("STEP solid count changed")
    print(stage, expected, "solids in the reference pose. Engineering review only.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage",
        choices=[
            "actuator-bench",
            "shared-arm",
            "wheeled-dog",
            "dog-with-arm",
            "centaur",
            "humanoid",
        ],
    )
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rebuild(args.stage, args.output)
