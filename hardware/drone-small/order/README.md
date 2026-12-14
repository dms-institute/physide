# Drone Small • order review

**14 December 2026 · Hold the full order and carbon cuts.** The preferred prototype uses the open deck, C03 camera, manual hinge, separate analog transmitter and GPS with compass. This revision supersedes the enclosed camera and navigation instructions in the baseline guide. The old animation still shows the original assembly. No powered gimbal or onboard recording is included.

## Order of work

1. **Free checks first.** Confirm the controller revision, continuous pack rating and propulsion test data using the questions below. The [cart](cart.csv) records exact listed variants and USD prices. All nine showed available when checked. Inventory, destination restrictions and shipping may change.
2. **Mock up before committing to carbon.** Print the motor coupon, fork, C03 saddle and GPS tray. Test the printable bracket with a 15 mm dummy cube. Make a nonflight template of the deck at 100% scale. Check the 25.5 mm hole spacing with calipers. Use a dummy pack and fit both straps. Never fly a printed replacement for either carbon plate.
3. **Smallest informative purchase if data are unavailable.** One 2300KV motor ($6.99) and one set of four props ($3.99) cost $10.98 before freight. These count toward the full quantities. This only makes sense with access to a guarded test service or calibrated stand and a compatible ESC. Confirm mounting, screw length, thrust, RPM and input watts before ordering the other three. Never hand-hold a running motor.
4. Release the remaining parts only after the checks below pass and costs are acceptable. Confirm custom cuts last. Hardware acceptance and first flight are separate decisions.

## Cost and sourcing

The [nine priced lines](cart.csv) total **$237.88**. That excludes carbon, printing, small hardware, power accessories, tools, ground equipment, compliance equipment, tax and freight. The C03, OVX300 and antenna total $45.97. No servo is needed. The [single-pack listing](https://flywoo.net/products/flywoo-explorer-molicell-p30b-18650-4s1p-3000mah-lionpack-battery/) showed $39.99 versus $57.99 for the variant in the cart. If available for delivery and confirmed identical, substitute one pack for a $219.88 subtotal. Do not buy both.

Obtain quotes for one T300 3K 2.5 mm unibody and one 1.5 mm top plate, cut from the supplied DXFs. Ask for finished dimensions, deburring, tolerances and total delivered cost. Specify millimetres, no scaling, and the 142 × 194 mm lower envelope. Do not authorize production from the quote alone.

## Questions for suppliers

- **Controller** — Please send front and rear photos of the stocked GHF405 AIO-ICM Pro 40 A, board revision, MCU, IMU, barometer, board arrow, ESC pin map, damper dimensions and location of accessible SDA and SCL pads. Does this exact unit support ArduPilot JHEMCUF405PRO, including DPS310 and the specified 5 V rail? The [listing](https://speedyfpv.com/products/jhemcu-ghf405aio-icm-pro-40a-25-5x25-5mm-f405-flight-controller-blhelis-40a-4in1-esc-3-6s) says ICM42688P and IIC. The [target documentation](https://ardupilot.org/copter/docs/common-jhemcuf405pro.html) lists another IMU. The seller diagram does not label the compass pads. Neither USB recognition nor a compiled driver proves the PCB matches. Reject the selection if the pads or target cannot be confirmed.
- **Propulsion** — Can you supply a 4S thrust, current and RPM sweep for the [1504 2300KV](https://darwinfpv.com/products/darwinfpv-1504-motor) and Gemfan 4023-3 1.5 mm, including 90–125 gf, full load and temperature limits? Confirm permitted screw engagement on both sides, shaft and T-mount dimensions. The motor photo marks opposite holes 9 mm apart. The shown 2300KV table uses 24 V and 3520 props. The archived 323 gf and 6.5 A at 16 V remain unverified.
- **Battery** — Confirm finished dimensions with wrap, balance connector and pin count, lead exit, allowable sustained current and peak duration for the complete 4S1P pack and XT30UP. Provide discharge energy and sag around 6 A and connector limits. The [pack listing](https://flywoo.net/products/flywoo-explorer-molicell-p30b-18650-4s1p-3000mah-lionpack-battery/) gives 196.5 g. Confirm charger compatibility separately. A 35 A peak claim cannot establish continuous capability.
- **Electronics** — Confirm peak and startup current of the GPS, receiver, buzzer and OVX300 at the intended lawful setting. Budget 0.10 A for the C03 at 5 V. Check the actual board's internal 5 V load. For a confirmed 2.5 A supply use 2 A total as a planning ceiling with 20% headroom. Verify wiring, heat and voltage stability before release. The simulator’s extra 3.2 W is an assumption.

## Fit and acceptance

- Front motors at (56, ±88) and rear at (−68, ±64) mm give a minimum center distance of 126.30 mm. A 102.2 mm disc leaves 24.10 mm between adjacent discs without flex. The coupon uses a 5.2 mm bore and four 2.2 mm holes on a 9 mm circle. Check all four holes without forcing. A 6 mm screw through a full 5.5 mm hub leaves only 0.5 mm before allowing for recesses. Measure actual bearing depth and thread limits. Hold prop screws until confirmed.
- Remove the 42.75 g shell and original camera damper and cradle. Use a nonslip insulated pad plus two independent straps. Verify that the pack cannot slip, contact fasteners or enter a prop arc. Recheck top bolt engagement after removing the shell. The closed-shell comparison assumed a 1 mm pad and pack centered at x = −24 mm. The 67 × 38 × 38 mm box cleared by 1.81 mm, 69 × 40 × 40 by only 0.04 mm, and 71 × 42 × 42 collided. Straps and wires were excluded.
- Center the tray at x = 31, y = 0 mm on top, with cable exit forward. Its entire 22 × 22 mm base contacts the deck in CAD. Use insulated retention and secondary restraint. Keep the ceramic patch skyward, clear of the pack and wiring. Check reception and compass interference with loads operating. Relocate and recheck balance if needed. The tray proves contact area only.
- The fork, shorter saddle and tray total 8.76 g in solid PETG. The 15 mm camera box cleared the fork and lower plate over 91 poses with at least 18.88 mm nominal ground clearance. Validate actual lens field, pivot heads, cable loop, tie retention and ground clearance under flex. Check that the deck does not obscure the wide-angle lens at any setting.
- Retain the inferred center 11.8 mm aft of origin only for simulation. Weigh and balance the complete build. The 405 g and 445 g cases are budgets. Neither uses measured inertia. At 405 g, predicted per-motor hover thrust is 91.8 gf front and 110.7 gf rear. Static estimates at assumed CT 0.12 are 14.2k and 15.6k RPM. Measure both points across the usable voltage range. Include electronics, wiring and conversion losses. Check peak load against all continuous and transient limits.

## Endurance evidence

| Case | Calm simulation above 0.5 m | Indicated after landing | Nominal estimate | 10% higher load | 80% availability and 10% higher load |
|---|---:|---:|---:|---:|---:|
| Open 405 g | 1,213.5 s | 34% | 23.28 min | 21.17 min | 18.81 min |
| Enclosed 445 g | 1,213.0 s | 30% | 20.32 min | 18.47 min | 16.42 min |

ArduCopter 4.7.3 ran both with ideal navigation and an extra 0.20 A at the 16 V reference. Only the lighter simulation included the extra 10% propulsion load. Mean simulated electrical power was 87.32 W open and 91.29 W enclosed. Separate short 4 m/s cases landed with at most 0.15 m displacement. These are not 20-minute wind tests. Camera video, magnetic interference and actual receiver behavior are untested.

The duration columns use a separate estimate of 81.727 W scaled by mass to the 1.5 power plus 3.2 W, with 43.2 Wh × 90% available × 80% spent. This limits **whole-aircraft average power to 93.31 W** over 20 minutes, including takeoff and landing. At 80% availability the limit falls to 82.94 W. Require measured usable energy and current logs before claiming endurance. Keep the 20% reserve.

## Reproduce

In a disposable checkout use the [pinned setup](../README.md) from the parent directory. Run the commands below there. The first two generate the CAD and perform the fit checks. The final command launches four simulator cases on an isolated machine with no aircraft connected. Compare order/summary.json and order/fit.json. The included traces can also be summarized offline with python order/check.py.

```bash
python tilt.py
python order/fit.py
python order/check.py ./arducopter ./copter.parm
```
