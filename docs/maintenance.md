# PhysIDE Maintenance

Maintenance is a PhysIDE module for servicing physical devices. The same workflow applies to drones, robots, and vehicles. PhysIDE owns the user workflow. Franklin provides engineering models and verification that PhysIDE can use to evaluate candidate parts.

## Device projects

Assign each physical unit a private project with an opaque random ID. Units of the same make and model each have their own history. Store actual service records, identifiers such as VINs and serial numbers, and raw measurements in the access-controlled project store. The ID is a reference. The store must enforce authorization independently.

Reference Franklin device packages, designs, and parts by revision. Maintain the history of the individual unit when a design revision changes.

## Replacement workflow

1. Record the symptom, installed configuration, and baseline measurements.
2. Record the original and candidate part numbers, compatibility requirements, and supporting evidence.
3. Record installation and the resulting configuration.
4. Repeat the baseline test under comparable conditions. Record the procedure, measurements, expected result, and outcome.
5. Record whether the replacement was accepted, needs another test, or was reverted. Preserve the original record and prior test results.

## Service-life comparison

The browser calculator compares operating hours remaining against a documented service interval. Comparisons assume compatible parts and equivalent duty. The calculator uses the entered hours in the current tab.

A future Franklin integration can screen candidates for fit and operating loads, rank compatible choices by comparable service-life evidence, and incorporate measured service history. Keep the source, revision, duty cycle, and evidence status with each estimate. A service interval is a maintenance threshold.

## First integrated workflow

Use one car repair in Franklin Auto to exercise a private device project, an installed part, a replacement candidate, a service event, and a repeatable before-and-after test. The current calculator and Auto workspace are the first user-facing tools. Persistent device records and automatic candidate selection are future implementation work.
