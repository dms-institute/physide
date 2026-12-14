"""Estimate unloaded-airflow rotor speed from simulator outputs. No tachometer data."""

import math, json, csv, statistics, hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
run = json.loads((root / "land.json").read_text())
model = json.loads((root / "model.json").read_text())
data = run["motors"]
if not run["passed"] or len(data) < 100:
    raise ValueError("Repeat land scenario with motor logging")
summary = {}
for ct in (0.08, 0.12, 0.16):
    speeds = [0.0] * 4
    hover = []
    rows = []
    prev = data[0][0]
    for t, *pwm in data:
        volt = min(run["battery"], key=lambda x: abs(x[0] - t))[1]
        for i, p in enumerate(pwm):
            u = max(0, min(1, (p - 1150) / 800))
            thrust = (
                model["mass"]
                * 9.80665
                / (4 * model["hoverThrOut"])
                * (volt / model["maxVoltage"]) ** 2
                * (0.35 * u + 0.65 * u * u)
            )
            target = min(2300 * volt, 60 * math.sqrt(thrust / (1.225 * ct * 0.1016**4)))
            speeds[i] += (target - speeds[i]) * (1 - math.exp(-(t - prev) / 0.075))
        prev = t
        rows.append([t, *pwm, volt, *map(round, speeds)])
        if 8 < t - run["arm_s"] < 14:
            hover.append(speeds.copy())
    summary[str(ct)] = [round(statistics.mean(m)) for m in zip(*hover)]
    if ct == 0.12:
        with (root / "estimated-rpm.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "time_s",
                    "pwm1",
                    "pwm2",
                    "pwm3",
                    "pwm4",
                    "V",
                    "rpm1",
                    "rpm2",
                    "rpm3",
                    "rpm4",
                ]
            )
            w.writerows(rows)
assert len(hover) > 30 and all(0 < v < 38000 for row in summary.values() for v in row)
out = dict(
    estimated_hover_rpm_by_assumed_CT=summary,
    physical_validation=False,
    source_sha256=hashlib.sha256((root / "land.json").read_bytes()).hexdigest(),
    limits="10 Hz command replay. Assumed static thrust coefficients, 75 ms lag, 1.225 kg/m3, no inflow. Not calibrated or coupled to flight control.",
)
print(out)
(root / "rpm.json").write_text(json.dumps(out, indent=2) + "\n")
