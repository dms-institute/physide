"""Derive a revision from the Franklin source, preserving v0.1 evidence."""

import hashlib
import json
from pathlib import Path

from physical_agent.hardware.aerial import AerialSizingReport, evaluate_aerial_selection
from physical_agent.harness_gate import get_and_acknowledge
from physical_agent.sim.aerial import FlightScenario, simulate_multirotor_6dof

get_and_acknowledge(echo=False)
root = Path(__file__).resolve().parent
base = root.parent / "small-drone-v0.1"


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, d):
    p.write_text(json.dumps(d, indent=2, sort_keys=True, allow_nan=False) + "\n")


src = base / "shop-package/assembly.json"
doc = read(src)
spec = doc["parameter_records"]["aerial"]
spec["requirement"]["endurance_s"] = 1200
spec["requirement"]["target_altitude_m"] = 1.0
doc["name"] = "Drone Small"
doc["description"] = (
    "Drone Small | 4-inch camera quadcopter, 1200 s goal. Engineering input only."
)
doc["id"] = "drone_small"
doc["parameter_records"].pop("assembly_traveler", None)
doc["parameter_records"]["camera_acceptance"] = (
    "Operational throughout 1200 s flight with measured landing reserve"
)
save(root / "assembly.next.json", doc)
fp = base / "evidence/reports/flight-screen.json"
old = read(fp)
a = AerialSizingReport.model_validate(old["input_sizing"])
req = a.requirement.model_validate(
    spec["requirement"] | {"frame_mass_kg": a.mass.frame_kg}
)
generic = evaluate_aerial_selection(
    req,
    a.selection,
    assumptions=a.assumptions.model_copy(
        update={"avionics_mass_kg": a.mass.avionics_and_wiring_kg}
    ),
)
if abs(generic.mass.takeoff_mass_kg - a.mass.takeoff_mass_kg) > 1e-7:
    raise ValueError("Use Franklin with integrated board accounting")
# Preserve measured-vs-estimated status. Match the recorded avionics allowance.
# Use the published integrated assembly mass and peak envelope for dynamics only.
context = {
    "source": sha(fp),
    "req": req.model_dump(mode="json"),
    "mass": a.mass.takeoff_mass_kg,
}
a = a.model_copy(
    update={
        "requirement": req,
        "artifact_sha256": hashlib.sha256(
            json.dumps(context, sort_keys=True).encode()
        ).hexdigest(),
    }
)
cases = []
for wind, gust in [(0, 0), (2, 0.4), (4, 0.8)]:
    for seed in [42] if not gust else [17, 42, 83]:
        sc = FlightScenario(
            duration_s=120,
            time_step_s=0.01,
            mean_wind_m_s=(wind, 0, 0),
            gust_standard_deviation_m_s=gust,
            seed=seed,
            target_altitude_m=1,
            trace_interval_s=0.5,
        )
        r = simulate_multirotor_6dof(a, scenario=sc)
        cases.append(
            dict(
                wind=wind,
                gust=gust,
                seed=seed,
                metrics=r.metrics.model_dump(mode="json"),
                passed=r.passed,
                failed=[f.code for f in r.findings if not f.passed],
                trace_sha256=r.trace_sha256,
            )
        )
        print(wind, seed, r.passed, r.metrics.mean_electrical_power_w, flush=True)
ep = old["endurance_projection"]
p = ep["maximum_steady_power_across_cases_w"]
rows = []
for wh, grams in [(43.2, 196.5), (50.4, 230), (57.6, 270), (64.8, 300)]:
    mass = a.mass.takeoff_mass_kg * 1000 + grams - 196.5
    power = 3.5 + (p - 3.5) * (mass / (a.mass.takeoff_mass_kg * 1000)) ** 1.5
    for derate, load in [(0.9, 1), (0.9, 1.1), (0.8, 1.1), (0.8, 1.2)]:
        usable = wh * 0.8 * derate
        seconds = 3600 * usable / (power * load)
        rows.append(
            dict(
                hypothetical=grams != 196.5,
                Wh=wh,
                pack_g=grams,
                mass_g=round(mass, 2),
                derate=derate,
                load=load,
                minutes=round(seconds / 60, 2),
                meets_time_estimate=seconds >= req.endurance_s,
                thrust_weight_at_16V=round(4 * 323 / mass, 2),
            )
        )
out = dict(
    product="Drone Small",
    source_sha256=sha(src),
    derived_sha256=sha(root / "assembly.next.json"),
    inputs=context,
    physical_validation=False,
    order_ready=False,
    franklin_120s=cases,
    steady_power_sensitivity=rows,
    generic_sizing=dict(
        passed=generic.passed,
        mass_kg=generic.mass.takeoff_mass_kg,
        unresolved=[f.code for f in generic.findings if not f.passed],
    ),
    limits=[
        "Generic inventory checks remain open. Dynamics conditional on legacy integrated mass and thrust.",
        "Franklin uses position control and idealized geometry. No GPS on aircraft.",
        "Hypothetical packs are sensitivities only. No voltage sag or pack fit qualification.",
    ],
)
out["simulator_sha256"] = sha(
    Path(__import__("physical_agent.sim.aerial", fromlist=["x"]).__file__)
)
save(
    root
    / (
        "experiment.json"
        if __import__("sys").argv[1:] == ["--experiment"]
        else "report.json"
    ),
    out,
)
