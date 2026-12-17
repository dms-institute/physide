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

## Worked example (planned): longer flight time for a $15 toy drone

This example shows what Maintenance is for: taking a device someone already owns, modelling it, and producing a verified upgrade with a build guide.

The device is a foldable Wi-Fi camera mini drone sold for about $15. It is flown from the RC FPV app (`com.cooingdv.rcfpv`), and its control connector lives in [DMSI/hardware-control](https://github.com/dms-institute/hardware-control).

1. **Record the device.** Create a Drone project and weigh the drone with and without its battery. Record the motors, props, battery (cell count, mAh, connector, size, weight) and a baseline hover time. Battery voltage logged through `hwctl` can be added once the drone reports it.
2. **Model it in Franklin Classical.** Enter mass, prop size and motor data. Calibrate the hover-power model against the measured flight time.
3. **Compare replacement batteries in the battery slot.** Candidates must fit the bay and connector, match the cell count, and stay within the discharge rating, the motors' current and the drone's thrust margin. Rank them by predicted flight time. Extra capacity adds weight, so the best candidate is usually a modest step up rather than the largest pack that fits.
4. **Test and install.** Run a tethered or low hover test with the new battery and record its flight time against the prediction. Then confirm the installation in the replacement workflow.
5. **Publish the build guide.** Include the parts list with links and prices, the wiring or connector changes, fit photos, the measured before/after flight time, and safety notes on LiPo handling, charging and connector polarity.

Box specifications: 1S 3.7 V 600 mAh Li-ion (2.2 Wh), about 6 minutes of flight, charged over Micro USB at up to 5 V/1 A, 720p camera, 2.4 GHz Wi-Fi.

First estimate, using an assumed 100 g drone and a 16 g battery (both still to be weighed): average draw is about 4–5 A, which is roughly 8C for a 600 mAh cell. An 800–1000 mAh 1S pack of the same high-discharge type could give about 7.5–9 minutes. Packs much larger than that probably add more weight than the motors can carry well.

Status: waiting for the drone's weights, the battery's size and connector, and a measured hover time.
