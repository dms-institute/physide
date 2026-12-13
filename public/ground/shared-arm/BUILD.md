# Reach 06 · P1

Six revolute axes on a table plinth. A removable pin connects a dedicated fixture eye at a 632 mm radius. The 600 mm working pose raises the arm.

This engineering pilot occupies 866.0 × 320.0 × 412.0 mm in the reference pose. Its Franklin assembly has 8 groups and 6 joint coordinates. The neutral CAD check found zero positive-volume intersections over 0.001 mm³. It covers 94 shapes. Contact alone cannot establish fastening, bearing life or strength.

## Review sequence

1. Open the Franklin device archive and inspect the axes at zero. Compare geometry.csv with the STEP assembly. The STEP file uses millimetres. Forward is +X, left is +Y and up is +Z.
2. Resolve the purchase and custom items against drawings. Confirm shafts, mounts, cable exits, tool access, fasteners and retention on a supported dry fit. The CAD uses simplified drive cartridges.
3. Compare network.csv against the actual connector drawings, then check reach and cable motion through each joint.
4. Complete the stage tests in acceptance.json under a qualified review procedure. Run checks.py from the extracted docs folder to verify file consistency.

## Stage decision

Measure joint play, link flexure and the load center on a supported fixture. Check retention independently.

Open items include output bearings and gearing, brake holding, latch proof, actuator heat rejection and fixture retention.

## Cost and sourcing

The existing incremental plan assigns USD 1,065–1,875 to this stage. parts.csv lists full module allowances for this configuration. These include prototype actuator budgets. axes.csv provides an alternative commercial comparison at CNY 5,594 for priced reference motors alone. Do not add both actuator budgets. Obtain separate quotes for reductions, cooling, integration and any wheel modules.

The [RobStride selection table](https://github.com/RobStride/Product_Information#product-selection) supplies the RS02, RS03 and RS04 reference points. The lower RS04 figure of 35 N·m is used. Specified heat sinking is required. The figures apply at rated speed. Holding torque remains unmeasured. sources.json identifies the manufacturer STEP revisions and file hashes. The models supplied bounding dimensions only.

## Electrical allocation

Use separate 48 V nominal distribution and data branches for the groups in network.csv. Each row reserves a CAN address on its branch. Tap coordinates are joint centers. The length allowance adds 25% and 60 mm to the straight segment. These are routing estimates. Pinouts, flex life, fuse coordination, regeneration handling, branch current, wire size and cable routing remain open. Evaluate [PCAN-USB Pro FD](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-pro-fd/) as a bench interface. Confirm protocol versions and node capacity before selecting gateways.

## Travel and packaging

Of 27 single-axis samples, 3 showed solid overlap. Franklin uses the reduced review ranges in axes.csv. The original proposals remain in inspection.json. motion.json records the first contact pair at each rejected pose. The samples cover endpoints and interior points with all other axes at zero. Continuous motion, coordinated motion, floor contact and cable clearance remain unchecked.

Axes with reduced travel include arm_pitch.

Motor envelope review by axis count. Within bounding spans — 6. Undersized — 0. Housing missing — 0. Supplier dimensions missing — 0. See axes.csv for diameter and length reserves. These allowances exclude connectors, secondary gearing, shaft interfaces, cooling and installation tolerances.

## Arm transfer

The 140 mm square dock has four Ø9 holes on a 100 mm square. The model includes nominal M8 × 32 fasteners, washers, 18 mm insert engagement and two Ø6 locating pins. The mating plate has a round bore and a longitudinal slot. A Ø10 × 50 straight driver gauge clears the bolt positions. Bolt grade, preload, joint separation and insert pullout remain open.

The fork accepts the eye-gauge.step fixture between two bushed cheeks. The Ø10 cross-pin uses a modeled washer and locking nut. This is a manually attached test interface for an externally supported load. Automatic pickup, tool release and door operation need separate tooling. The eye is a fit gauge only. Thread profiles and real locking performance are unresolved.

The shoulder, elbow and wrist centers lie at 0, 270 and 500 mm. The pin center is 632 mm from the shoulder at full extension. Raising the arm by 18.31 degrees puts it 600 mm forward and 198.6 mm above the shoulder. The eight intermediate and endpoint samples in arm-interface.json check a rigid fixture. They exclude swinging loads and continuous travel.

At 10 kg including the fixture and a 1.75 load factor, the centered simply supported pin model predicts 42.8 MPa bending, 1.09 MPa average double shear and 0.034 mm deflection over 98 mm at an assumed 200 GPa modulus. The simplified dock moment couple adds 663 N per tension-side bolt. No strength, fatigue or retention rating follows from these estimates.

| Pitch axis | Static N·m | Target N·m | Secondary ratio | Conditional output N·m |
|---|---:|---:|---:|---:|
| shoulder_pitch | 75.74 | 132.55 | 4.5:1 | 141.75 |
| elbow_pitch | 39.62 | 69.34 | 4:1 | 75.60 |
| wrist_pitch | 13.76 | 24.08 | 4:1 | 25.20 |

Each pitch estimate takes the larger of the CAD mass moment and the planning allowance, both at 632 mm. The screen uses gravity moments × 1.75 and 90% secondary efficiency. The first listed ratio that clears the target is a sizing candidate. Detailed transmissions remain open. The modeled arm and dock weigh an estimated 6.89 kg. That leaves 0.71 kg of the original allocation for missing hardware, including reductions, brakes, cooling and wiring. Recompute moments after weighing those parts.

## Release boundary

No physical testing, supplier approval, compliance determination or manufacturing release is recorded. The system readiness report lists outstanding evidence. An empty or vacuous system check supplies no evidence. Keep all mechanisms de-energized and supported during design review.
