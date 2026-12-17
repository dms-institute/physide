# PhysIDE Maintenance

Maintenance is a PhysIDE module for servicing physical devices. The same workflow applies to drones, robots, and vehicles. PhysIDE owns the user workflow. Franklin provides engineering models and verification that PhysIDE can use to evaluate candidate parts.

## Device projects

Maintenance uses a local-only browser store. Each device gets a random project ID and its own configuration, parts and service history. Open the same PhysIDE origin in the same browser profile to reopen it. Access depends on the security of that browser profile. Clearing site data removes the records. Hosted private project storage is pending.

From Franklin Auto, open Maintenance for a vehicle. Copy the vehicle configuration JSON into the project and save it. To restore the configuration in Auto, reopen the project and copy its saved JSON back to Auto. The link carries only the device type.

## Replacement workflow

1. Record the installed part and add usage or service events to the project.
2. Propose replacements in the same slot and service unit. Enter the fit and load evidence and verify the applicable constraints to include a candidate in the ranking.
3. Record a test with its conditions, measurements and outcome.
4. Confirm installation explicitly. The most recent test must pass and the compatibility verification must be recorded. The removed part and test history remain attached to the project.

## Service-life comparison

The workspace ranks candidates in each slot by documented service interval less recorded usage in the same unit. Each estimate displays the interval basis, its source and recorded usage. The separate calculator supports quick hours-only comparisons.

## Acoustic maintenance records

Attach microphone captures or imported audio to any local device project.
Audio blobs and recording metadata use IndexedDB in the current browser profile.
Compare baseline and post-repair spectrograms with matched speed, temperature,
load and microphone position. The plots use a common digital level scale.
Microphone response and recording gain affect the comparison. Fault
classification requires labeled recordings and physical validation.

Log compressor, hose, or fitting leak checks with an external directional
ultrasonic meter. Record the suspected location, receiver, units, pressure,
distance, settings, and before/after readings.

The optional DMSI USB probe is a prototype candidate. Start with one ultrasonic
receiver, a directional housing, and a host-side level meter or audible
playback. Bench-test known leak and no-leak cases against a commercial detector.
Record detection range, false positives, and parts cost before deciding on a
production run. Reference: [DOE compressed-air sourcebook](https://www1.eere.energy.gov/manufacturing/tech_assistance/pdfs/compressed_air_sourcebook.pdf#page=32).
