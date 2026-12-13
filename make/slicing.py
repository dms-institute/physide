"""Local, operator-initiated PrusaSlicer handoff. Never uploads or starts prints."""

import math
import re
import subprocess
from pathlib import Path


def stats(gcode):
    grams = re.search(
        r"^; (?:total )?filament used \[g\]\s*=\s*([0-9.]+)\s*$", gcode, re.MULTILINE
    )
    duration = re.search(
        r"^; estimated printing time \(normal mode\)\s*=\s*(.+)$", gcode, re.MULTILINE
    )
    if not grams or not duration:
        raise ValueError("Read the estimates in PrusaSlicer and enter them manually.")
    seconds = sum(
        int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[unit]
        for n, unit in re.findall(r"(\d+)\s*([dhms])", duration[1])
    )
    if seconds <= 0 or float(grams[1]) <= 0:
        raise ValueError("Missing print time or weight.")
    return float(grams[1]), math.ceil(seconds / 60)


def slice_part(data, material, profile, folder, executable):
    config = Path(profile).read_text()

    def setting(key):
        match = re.search(rf"^{key}[ \t]*=[ \t]*(.*)$", config, re.MULTILINE)
        return match[1].strip().strip('"') if match else ""

    if setting("printer_model") != "MK4S" or setting("filament_type") != material:
        raise ValueError(
            f"Export a single MK4S {material} configuration from PrusaSlicer."
        )
    if setting("post_process") or setting("binary_gcode") == "1":
        raise ValueError(
            "Disable post-processing scripts and binary G-code for the estimate."
        )
    folder.mkdir(mode=0o700)
    source = folder / "part-mm.stl"
    output = folder / "review.gcode"
    source.write_bytes(data)
    subprocess.run(
        [
            executable,
            "--load",
            str(profile.resolve()),
            "--export-gcode",
            "--output",
            str(output.resolve()),
            str(source.resolve()),
        ],
        check=True,
        timeout=300,
    )
    with output.open("rb") as stream:
        stream.seek(max(0, output.stat().st_size - 1024 * 1024))
        return stats(stream.read().decode("utf8", errors="replace"))
