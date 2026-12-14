# Small Drone — next prototype requirements

Owner decision: 2026-12-13. Applies to the next Wren-4 / Small Drone revision.
The published v0.1 device package is an immutable historical baseline; this document supersedes its 600-second endurance target for future development, not its recorded evidence.

## Hard requirements

- REQ-ENDURANCE-001: At least 1,200 seconds (20 minutes) of actual powered flight, with the camera operating, normal flight electronics installed, and a safe battery landing reserve.
- REQ-CAMERA-001: Include an operational camera.
- Cost objective: minimize total reproducible aircraft cost while meeting the endurance and camera requirements.

## Design guidance (not hard acceptance requirements)

- Aim for 25–30 minutes modeled endurance to allow margin between estimates and actual flights.
- Aim for aircraft parts cost below USD 200 if practical; report shipping, taxes and ground equipment separately.
- Compare the current battery with compatible alternatives, accounting for actual mass, usable energy, loaded voltage, current ratings, fit, balance, cost and measured propulsion efficiency. Do not assume that capacity scales endurance linearly.
- Favor practical in-house manufacturing and replaceable components, without compromising structural or electrical safety.

## Acceptance and evidence

- Verify mechanical fit, structural integrity, electrical compatibility and safe bench operation before flight tests.
- Conduct controlled, lawful flight tests with a qualified operator, a safe test area and appropriate emergency procedures.
- Record installed configuration, measured takeoff mass, battery model and condition, environmental conditions, flight duration, camera operation, landing battery state and any interruptions.
- Define and record a conservative landing reserve appropriate to the selected battery before the test. Stop safely if the reserve or any other safety limit is reached; such a run does not pass if it ends before 1,200 seconds.
- Require repeatable successful flight results before declaring endurance validated.
- Keep estimates and physical measurements distinct. A simulation pass alone cannot satisfy REQ-ENDURANCE-001.

## Published baseline and open work

The [v0.1 flight screen](small-drone-v0.1/evidence/reports/flight-screen.json) contains the old 600-second target and an estimated 1,377-second endurance for the 3,000 mAh configuration. The [cost report](small-drone-v0.1/evidence/reports/bom_cost_breakdown.json) estimates USD 166.91 before exclusions. Neither establishes a 20-minute physical flight.

Status: **open; not physically validated**.

Update the source Franklin requirement and regenerate the flight analysis, requirements report and hashed release artifacts for the next revision. Do not manually edit historical generated reports or mark them as passed.
