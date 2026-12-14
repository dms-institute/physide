"""Create a corrected design input and validate local evidence. Never approves flight."""

import json, hashlib, base64, zlib, math, sys
from pathlib import Path

root = Path(__file__).resolve().parent
base = root.parent / "small-drone-v0.1"


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def write(name, data):
    (root / name).write_text(
        json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )


a = read(root / "report.json")
b = read(root / "experiment.json")
require(
    a["source_sha256"]
    == b["source_sha256"]
    == digest(base / "shop-package/assembly.json"),
    "source",
)
require(
    a["derived_sha256"] == b["derived_sha256"] == digest(root / "assembly.next.json"),
    "input",
)
doc = read(root / "assembly.next.json")
require(
    doc["parameter_records"]["aerial"]["requirement"]["endurance_s"] == 1200, "target"
)
parts = {i["instance_id"]: i["part"] for i in doc["instances"]}
ports = {i["id"]: i["transform"]["position_m"] for i in parts["unibody_frame"]["ports"]}
model = read(root / "model.json")
mapping = []
for i, spin in enumerate(["CCW", "CCW", "CW", "CW"], 1):
    x, y, _ = ports[f"motor_seat_{i}"]
    require(
        math.dist([x + 0.0118, -y, 0], model[f"motor{i}_position"]) < 0.00001,
        "location",
    )
    p = parts[f"propeller_{i}"]["parameters"]
    p["display_handedness"] = spin
    p["order_as"] = f"Gemfan 4023-3 {spin}, supplied in one matched four-prop set"
    mapping.append([i, x, y, spin])
for part in parts.values():
    part["name"] = part["name"].replace("Wren-4", "Drone Small")
doc["parameter_records"]["flight_review"] = {
    "physical_validation": False,
    "rotors_top_view": mapping,
    "geometry": "Legacy swept envelope only. Blade surfaces do not set rotation.",
}
write("drone-small.design.json", doc)
checks = {}
for folder, filename in [
    ("print", "stl_manifest"),
    ("dxf", "dxf_manifest"),
    ("step", "step_manifest"),
]:
    path = base / "geometry" / folder
    entries = read(path / (filename + ".json"))["parts"]
    for entry in entries:
        file = path / Path(entry["file"]).name
        require(digest(file) == entry["sha256"], str(file))
    checks[folder] = len(entries)
apj = Path(sys.argv[1])
require(
    digest(apj) == "8e86b2bf2499067d51609209cf19c5d3cdac9bca3991443db2d4eadec14b2eb1",
    "APJ SHA",
)
firm = read(apj)
raw = zlib.decompress(base64.b64decode(firm["image"]))
require(
    firm["summary"] == "JHEMCUF405PRO"
    and firm["board_id"] == 1412
    and len(raw) == firm["image_size"]
    and firm["git_identity"] == "d9c5097c",
    "firmware",
)
require(all(k in raw for k in [b"CRSF", b"SKIPCHK", b"icm42605"]), "firmware markers")
print("CAD", checks, "Board", firm["summary"])
if "--design-only" in sys.argv:
    sys.exit()
runs = {}
for case in ["land", "low", "radio", "endurance", "wind", "hold", "hold-wind"]:
    r = read(root / (case + ".json"))
    require(
        r["case"] == case and r["passed"] and r["readback"]["ARMING_SKIPCHK"] == 0, case
    )
    if case.startswith("hold"):
        require(
            r["max_drift_m"] < 5
            and r["readback"]["GPS1_TYPE"] == 1
            and r["readback"]["COMPASS_ENABLE"] == 1,
            "position",
        )
    samples = [x for x in r["trace"] if x[2] and x[3] > 0.5]
    duration = round(samples[-1][0] - samples[0][0], 2)
    if case in ("endurance", "hold"):
        require(duration >= 1200 and r["battery"][-1][-1] >= 20, "duration")
    runs[case] = {
        k: r[k]
        for k in ["peak_m", "max_drift_m", "disarmed", "events", "passed", "readback"]
    }
    runs[case].update(
        seconds_above_half_m=duration,
        final_battery=r["battery"][-1],
        trace_file_sha256=digest(root / (case + ".json")),
    )
require(len(a["franklin_120s"]) == len(b["franklin_120s"]) == 7, "runs")
require(all(c["passed"] for c in b["franklin_120s"]), "experiment")
write(
    "verification.json",
    dict(
        product="Drone Small",
        physical_validation=False,
        purchase_ready=False,
        firmware_sha256=digest(apj),
        cad_hash_checks=checks,
        rotors=mapping,
        sitl=runs,
        hashes={
            p: digest(root / p)
            for p in [
                "model.json",
                "review.param",
                "screen.py",
                "sitl.py",
                "verify.py",
                "drone-small.design.json",
                "controller.patch",
                "report.json",
                "experiment.json",
            ]
        },
    ),
)
