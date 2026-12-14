"""Reproduce the pre-order sensitivity and ArduCopter run summary."""

import csv
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
import hashlib


def simulate(path, delta, hover, scale):
    # Derive disposable, version-locked test harnesses. Preserve archived runs.
    path.mkdir(exist_ok=True)
    raw = (base / "sitl.py").read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "9dc45af671d9088d1ef15f130fb49f863ef9d3fc12490d2bcdbc3323791275d3"
    ):
        raise ValueError("Revalidate simulation overlays against changed harness")
    script = raw.decode().replace("0.015", delta).replace("+ 0.025", "+ 0.20")
    script = script.replace("0.3263,", hover + ",").replace("ratio**1.5", scale)
    (path / "sitl.py").write_text(script)
    (path / "review.param").write_bytes((base / "review.param").read_bytes())
    (path / "model.json").write_text(
        (base / "model.json").read_text().replace("0.032429", "0.0328139")
    )
    subprocess.run(
        [sys.executable, str(path / "sitl.py"), *sys.argv[1:], "hold", "hold-wind"],
        check=True,
    )


if len(sys.argv) == 3:
    simulate(here, "0.023431", "0.3444", "ratio**1.5")
    simulate(here / "open", "(-0.016569)", "0.3135", "(ratio**1.5 * 1.10)")
rows = list(csv.DictReader((here / "cart.csv").open()))
assert len(rows) == 9 and all(
    round(float(r["unit_usd"]) * int(r["qty"]), 2) == float(r["line_usd"]) for r in rows
)
result = dict(
    order_ready=False,
    physical_validation=False,
    subtotal_usd=round(sum(float(r["line_usd"]) for r in rows), 2),
)
for path, mass in [(here, 445), (here / "open", 405)]:
    out = result[str(mass)] = {}
    for case in ("hold", "hold-wind"):
        run = json.loads((path / f"{case}.json").read_text())
        assert (
            run["passed"]
            and run["disarmed"]
            and math.isclose(run["model"]["mass"], mass / 1000)
        )
        air = [r[0] for r in run["trace"] if r[3] > 0.5]
        out[case] = dict(
            air_s=round(max(air) - min(air), 2),
            drift_m=run["max_drift_m"],
            remaining_percent=run["battery"][-1][-1],
        )
        if case == "hold":
            assert max(air) - min(air) > 1200
            samples = [r for r in run["battery"] if 10 < r[0] - run["arm_s"] < 1200]
            out["sitl_propulsion_load_factor"] = 1.1 if mass == 405 else 1
            out["sitl_mean_W"] = round(statistics.mean(r[1] * r[2] for r in samples), 2)
    power = 81.727 * (mass / 421.569) ** 1.5 + 3.2
    out["power_W"] = round(power, 2)
    out["limit_W"] = round(43.2 * 0.9 * 0.8 * 3, 3)
    out["minutes"] = {
        f"{fraction} availability, {factor} load": round(
            60 * 43.2 * fraction * 0.8 / (power * factor), 2
        )
        for fraction in (0.9, 0.8)
        for factor in (1, 1.1)
    }
    # Front pair and rear pair carry different shares to balance pitch moment.
    out["grams_per_motor"] = [round(mass * arm / (2 * 124), 2) for arm in (56.2, 67.8)]
    out["static_rpm_CT_012"] = [
        round(60 * math.sqrt(g * 0.00980665 / (0.12 * 1.225 * 0.1022**4)))
        for g in out["grams_per_motor"]
    ]
print(result)
(here / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
