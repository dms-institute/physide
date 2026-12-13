# PhysIDE ground robotics P1

Start with the six assembly sheets and the two interface sheets in ground-p1.pdf. Each stage includes an individual layout, static GLB, preview, design guide, parts allowances, joint table, sampled motion report and Franklin device archive. Use the device archive for moving joints. The GLB shows the reference pose.

## Review the evidence

1. Open the stage's .fdev.zip in Franklin, or extract it to inspect geometry/step/reference.step and docs/.
2. From the extracted folder run `python docs/checks.py`. The script checks the STEP digest, parts count, motion ranges and consistency of the recorded estimates.
3. Compare docs/inspection.json with docs/motion.json. The former records the original angle proposals. The latter records rejected poses and the narrower review ranges Franklin uses. Samples move one axis at a time. They give no guarantee between samples or for coordinated movements.
4. Compare docs/parts.csv with docs/axes.csv before quoting hardware. The parts budget assumes prototype actuators. The motor table gives a separate commercial comparison. Neither includes verified purchase offers or complete manufacturing costs.

## Shared arm

The pinned fork uses a matching fixture eye. The supplied eye-gauge.step is a clearance model. The cross-pin and locking nut require manual attachment with the load externally supported. This tool cannot perform autonomous pickup. The 10 kg calculation includes the entire suspended fixture. See arm-hardware.csv for quantities, arm-mass.csv for the mass ledger and arm-interface.json for the eight sampled pitch poses per arm.

## Edit the geometry

The Python source uses CadQuery 2.8.0. In an isolated Python environment with CadQuery installed, run `python rebuild.py shared-arm revised.step`. Replace shared-arm with any stage folder name. The script checks neutral intersections and contact connectivity and reopens the STEP to verify its solid count. It refuses to overwrite existing files.

geometry.py defines the shared modules in millimetres. Forward is +X, left is +Y and up is +Z. Changing a module invalidates the corresponding archived calculations, sample results, mesh models and drawings. Rebuild those separately in Franklin before relying on the revisions.

## Unresolved engineering

Keep the assemblies de-energized and supported for review. The drawings show space reservations. A contact between solids can be a tangent or a point. Every load path needs mechanical detailing, fastening, tolerance and fatigue analysis. The wiring tables allocate logical branches and addresses. Pinouts, conductor selection and protection need engineering review. No motor controller settings or fabrication approval are included.

The hip yaw and foot roll mounts contain centered reference motor models. Cable exits, fastening and actual supplier interfaces remain unverified. The humanoid fails single-foot support and some slope cases. The mobile platforms exceed their planning masses even before adding all transmission hardware. See mass.csv for the individual assumptions and screen.json for slope sensitivity. The acceptance sheets are blank.

The included source and original design files use the Apache 2.0 license. Supplier CAD remains with its respective owners and is excluded.
