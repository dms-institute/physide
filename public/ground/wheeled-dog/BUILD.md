# Rover 16 · P1

Four rolling pods, each with a lateral hip, pitch hip, knee and wheel axis. The central sled lifts out between the rails.

This engineering pilot occupies 1058.89 × 965.2 × 529.0 mm in the reference pose. Its Franklin assembly has 17 groups and 16 joint coordinates. The neutral CAD check found zero positive-volume intersections over 0.001 mm³. It covers 281 shapes. Contact alone cannot establish fastening, bearing life or strength.

## Review sequence

1. Open the Franklin device archive and inspect the axes at zero. Compare geometry.csv with the STEP assembly. The STEP file uses millimetres. Forward is +X, left is +Y and up is +Z.
2. Resolve the purchase and custom items against drawings. Confirm shafts, mounts, cable exits, tool access, fasteners and retention on a supported dry fit. The CAD uses simplified drive cartridges.
3. Compare network.csv against the actual connector drawings, then check reach and cable motion through each joint.
4. Complete the stage tests in acceptance.json under a qualified review procedure. Run checks.py from the extracted docs folder to verify file consistency.

## Stage decision

Measure wheel loads and scrub on a level restraint rig. Compare the rolling chassis against the articulated configuration.

Open items include drive-to-wheel couplings, lateral joint packaging, braking distance, traction, suspension travel and stair clearance.

## Cost and sourcing

The existing incremental plan assigns USD 2,750–4,710 to this stage. parts.csv lists full module allowances for this configuration. These include prototype actuator budgets. axes.csv provides an alternative commercial comparison at CNY 13,588 for priced reference motors alone. Do not add both actuator budgets. Obtain separate quotes for reductions, cooling, integration and any wheel modules.

The [RobStride selection table](https://github.com/RobStride/Product_Information#product-selection) supplies the RS02, RS03 and RS04 reference points. The lower RS04 figure of 35 N·m is used. Specified heat sinking is required. The figures apply at rated speed. Holding torque remains unmeasured. sources.json identifies the manufacturer STEP revisions and file hashes. The models supplied bounding dimensions only.

## Electrical allocation

Use separate 48 V nominal distribution and data branches for the groups in network.csv. Each row reserves a CAN address on its branch. Tap coordinates are joint centers. The length allowance adds 25% and 60 mm to the straight segment. These are routing estimates. Pinouts, flex life, fuse coordination, regeneration handling, branch current, wire size and cable routing remain open. Evaluate [PCAN-USB Pro FD](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-pro-fd/) as a bench interface. Confirm protocol versions and node capacity before selecting gateways.

## Travel and packaging

Of 88 single-axis samples, 20 showed solid overlap. Franklin uses the reduced review ranges in axes.csv. The original proposals remain in inspection.json. motion.json records the first contact pair at each rejected pose. The samples cover endpoints and interior points with all other axes at zero. Continuous motion, coordinated motion, floor contact and cable clearance remain unchecked.

Axes with reduced travel include rear_right_thigh, rear_right_shin, rear_left_thigh, rear_left_shin, front_right_thigh, front_right_shin, front_left_thigh, front_left_shin.

Motor envelope review by axis count. Within bounding spans — 12. Undersized — 0. Housing missing — 0. Supplier dimensions missing — 4. See axes.csv for diameter and length reserves. These allowances exclude connectors, secondary gearing, shaft interfaces, cooling and installation tolerances.

## Mass and gravity projection

The unloaded CAD estimate is 39.16 kg against a 24.00 kg planning allowance (+15.16 kg). The estimate combines modeled material volumes, reference motors and assumed module weights. mass.csv contains each term and its centroid. The power module assumes 150 Wh/kg plus 0.7 kg for packaging and electronics. The estimate excludes complete transmissions, brakes, cooling, fasteners and cabling.

With the surface descending 5 degrees toward the front, the projected gravity line has +437.0 mm of margin under the empty load case. The smallest sampled margin is +386.4 mm at -10 degrees (empty). Negative values fall outside support. The 50 mm screening target is a design assumption. The slope calculation holds the reference pose fixed and ignores acceleration, traction and contact compliance.

The level-support cases all use the same unloaded chassis.

## Energy and support

Allow 480 Wh with a 20% reserve. The reference duty assumes 350 W average and 1200 W peak, including 95 W average and 400 W peak for each fitted arm. Estimated runtime is 65.8 minutes. At 40 V the peak envelope draws 30.0 A before losses. Evaluate the [Gemini 335](https://store.orbbec.com/products/gemini-335) for depth sensing after checking field of view and housing fit.

The model assumes rigid level support and symmetric loading. All masses and payloads require physical confirmation.

| Pose | Mass kg | COM X mm | Nearest edge mm |
|---|---:|---:|---:|
| empty | 39.2 | -13.7 | 436.3 |
| short_offset | 39.2 | -13.7 | 436.3 |
| extended | 39.2 | -13.7 | 436.3 |

Wheel centers are at X ±450 and Y ±437 mm. The offset provides clearance for the lower links and increases the roll moment at the hips. Check the actual width against the test route. Wheel reactions use front and rear moment balance. All load cases assume four planted contacts.

## Release boundary

No physical testing, supplier approval, compliance determination or manufacturing release is recorded. The system readiness report lists outstanding evidence. An empty or vacuous system check supplies no evidence. Keep all mechanisms de-energized and supported during design review.
