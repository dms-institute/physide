# Centaur 28 · P1

A 440 mm shoulder spacing and fixed crossbeam carry two independent arms above the rolling base.

This engineering pilot occupies 1195.45 × 965.2 × 1278.0 mm in the reference pose. Its Franklin assembly has 33 groups and 28 joint coordinates. The neutral CAD check found zero positive-volume intersections over 0.001 mm³. It covers 493 shapes. Contact alone cannot establish fastening, bearing life or strength.

## Review sequence

1. Open the Franklin device archive and inspect the axes at zero. Compare geometry.csv with the STEP assembly. The STEP file uses millimetres. Forward is +X, left is +Y and up is +Z.
2. Resolve the purchase and custom items against drawings. Confirm shafts, mounts, cable exits, tool access, fasteners and retention on a supported dry fit. The CAD uses simplified drive cartridges.
3. Compare network.csv against the actual connector drawings, then check reach and cable motion through each joint.
4. Complete the stage tests in acceptance.json under a qualified review procedure. Run checks.py from the extracted docs folder to verify file consistency.

## Stage decision

Compare two-arm and asymmetric reactions. Verify tool separation, cable service loops and a clear line of sight from the stereo head.

Open items include asymmetric braking, torso torsion, bimanual control, wheel-bearing life and combined thermal duty.

## Cost and sourcing

The existing incremental plan assigns USD 1,465–2,645 to this stage. parts.csv lists full module allowances for this configuration. These include prototype actuator budgets. axes.csv provides an alternative commercial comparison at CNY 24,776 for priced reference motors alone. Do not add both actuator budgets. Obtain separate quotes for reductions, cooling, integration and any wheel modules.

The [RobStride selection table](https://github.com/RobStride/Product_Information#product-selection) supplies the RS02, RS03 and RS04 reference points. The lower RS04 figure of 35 N·m is used. Specified heat sinking is required. The figures apply at rated speed. Holding torque remains unmeasured. sources.json identifies the manufacturer STEP revisions and file hashes. The models supplied bounding dimensions only.

## Electrical allocation

Use separate 48 V nominal distribution and data branches for the groups in network.csv. Each row reserves a CAN address on its branch. Tap coordinates are joint centers. The length allowance adds 25% and 60 mm to the straight segment. These are routing estimates. Pinouts, flex life, fuse coordination, regeneration handling, branch current, wire size and cable routing remain open. Evaluate [PCAN-USB Pro FD](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-pro-fd/) as a bench interface. Confirm protocol versions and node capacity before selecting gateways.

## Travel and packaging

Of 146 single-axis samples, 30 showed solid overlap. Franklin uses the reduced review ranges in axes.csv. The original proposals remain in inspection.json. motion.json records the first contact pair at each rejected pose. The samples cover endpoints and interior points with all other axes at zero. Continuous motion, coordinated motion, floor contact and cable clearance remain unchecked.

Axes with reduced travel include rear_right_thigh, rear_right_shin, rear_left_thigh, rear_left_shin, front_right_thigh, front_right_shin, front_left_thigh, front_left_shin, right_yaw, right_pitch, left_yaw, left_pitch.

Motor envelope review by axis count. Within bounding spans — 24. Undersized — 0. Housing missing — 0. Supplier dimensions missing — 4. See axes.csv for diameter and length reserves. These allowances exclude connectors, secondary gearing, shaft interfaces, cooling and installation tolerances.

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

## Mass and gravity projection

The unloaded CAD estimate is 61.82 kg against a 47.20 kg planning allowance (+14.62 kg). The estimate combines modeled material volumes, reference motors and assumed module weights. mass.csv contains each term and its centroid. The power module assumes 150 Wh/kg plus 0.7 kg for packaging and electronics. The estimate excludes complete transmissions, brakes, cooling, fasteners and cabling.

With the surface descending 5 degrees toward the front, the projected gravity line has +215.3 mm of margin in the extended load case. The smallest sampled margin is +157.8 mm at 10 degrees (both). Negative values fall outside support. The 50 mm screening target is a design assumption. The slope calculation holds the reference pose fixed and ignores acceleration, traction and contact compliance.

The following table uses level support. The short offset moves only the assumed load center to 300 mm while the arm mass stays in the reference pose.

## Energy and support

Allow 480 Wh with a 20% reserve. The reference duty assumes 540 W average and 2000 W peak, including 95 W average and 400 W peak for each fitted arm. Estimated runtime is 42.7 minutes. At 40 V the peak envelope draws 50.0 A before losses. Evaluate the [Gemini 335](https://store.orbbec.com/products/gemini-335) for depth sensing after checking field of view and housing fit.

The model assumes rigid level support and symmetric loading. All masses and payloads require physical confirmation.

| Pose | Mass kg | COM X mm | Nearest edge mm |
|---|---:|---:|---:|
| empty | 61.8 | 31.3 | 418.7 |
| short_offset | 81.8 | 96.9 | 353.1 |
| extended | 81.8 | 178.1 | 271.9 |

Wheel centers are at X ±450 and Y ±437 mm. The offset provides clearance for the lower links and increases the roll moment at the hips. Check the actual width against the test route. Wheel reactions use front and rear moment balance. All load cases assume four planted contacts.

## Release boundary

No physical testing, supplier approval, compliance determination or manufacturing release is recorded. The system readiness report lists outstanding evidence. An empty or vacuous system check supplies no evidence. Keep all mechanisms de-energized and supported during design review.
