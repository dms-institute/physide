# Dynamometer 01 · P1

A replaceable cartridge station, inline torque cell and absorption brake share a shaft at 204 mm.

This engineering pilot occupies 760.0 × 400.0 × 316.0 mm in the reference pose. Its Franklin assembly has 7 groups and 1 joint coordinates. The neutral CAD check found zero positive-volume intersections over 0.001 mm³. It covers 39 shapes. Contact alone cannot establish fastening, bearing life or strength.

## Review sequence

1. Open the Franklin device archive and inspect the axes at zero. Compare geometry.csv with the STEP assembly. The STEP file uses millimetres. Forward is +X, left is +Y and up is +Z.
2. Resolve the purchase and custom items against drawings. Confirm shafts, mounts, cable exits, tool access, fasteners and retention on a supported dry fit. The CAD uses simplified drive cartridges.
3. Compare network.csv against the actual connector drawings, then check reach and cable motion through each joint.
4. Complete the stage tests in acceptance.json under a qualified review procedure. Run checks.py from the extracted docs folder to verify file consistency.

## Stage decision

Verify the instrument chain with a traceable reference. Record parasitic drag and zero return.

Open items include load cell range, couplings, guard containment, anchoring and thermal trip qualification.

## Cost and sourcing

The existing incremental plan assigns USD 495–880 to this stage. parts.csv lists full module allowances for this configuration. These include prototype actuator budgets. axes.csv provides an alternative commercial comparison at CNY 1,199 for priced reference motors alone. Do not add both actuator budgets. Obtain separate quotes for reductions, cooling, integration and any wheel modules.

The [RobStride selection table](https://github.com/RobStride/Product_Information#product-selection) supplies the RS02, RS03 and RS04 reference points. The lower RS04 figure of 35 N·m is used. Specified heat sinking is required. The figures apply at rated speed. Holding torque remains unmeasured. sources.json identifies the manufacturer STEP revisions and file hashes. The models supplied bounding dimensions only.

## Electrical allocation

Use separate 48 V nominal distribution and data branches for the groups in network.csv. Each row reserves a CAN address on its branch. Tap coordinates are joint centers. The length allowance adds 25% and 60 mm to the straight segment. These are routing estimates. Pinouts, flex life, fuse coordination, regeneration handling, branch current, wire size and cable routing remain open. Evaluate [PCAN-USB Pro FD](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-pro-fd/) as a bench interface. Confirm protocol versions and node capacity before selecting gateways.

## Travel and packaging

Of 4 single-axis samples, 0 showed solid overlap. Franklin uses the reduced review ranges in axes.csv. The original proposals remain in inspection.json. motion.json records the first contact pair at each rejected pose. The samples cover endpoints and interior points with all other axes at zero. Continuous motion, coordinated motion, floor contact and cable clearance remain unchecked.

All proposed endpoints cleared the sampled geometry.

Motor envelope review by axis count. Within bounding spans — 1. Undersized — 0. Housing missing — 0. Supplier dimensions missing — 0. See axes.csv for diameter and length reserves. These allowances exclude connectors, secondary gearing, shaft interfaces, cooling and installation tolerances.

## Load station

The shaft center sits 204 mm above the mounting datum. Cartridge, torque cell, absorber and tail centers lie at X = −265, −70, 145 and 272 mm. The external rail centers are 224 mm apart. Evaluate the [HBK T40B family](https://www.hbkworld.com/en/products/transducers/torque/rotating/t40b) against the required range and flange geometry. The absorber target is 350 W continuous. Peak torque, overspeed, braking energy and fault containment need independent ratings. The clear panels show access boundaries only.

## Release boundary

No physical testing, supplier approval, compliance determination or manufacturing release is recorded. The system readiness report lists outstanding evidence. An empty or vacuous system check supplies no evidence. Keep all mechanisms de-energized and supported during design review.
