# Drone Small | Prototype build guide

**Engineering review · Hold the full order.** The target is 20 minutes airborne with a working camera and a documented landing reserve. No aircraft has been built or flown. This guide revises Franklin’s eight assembly steps for a safer build sequence. The archived v0.1 motor directions and 10-minute target are superseded. Keep the propellers off through step 8.

## 1. Resolve these items before ordering

- Obtain the exact AIO revision, front and rear pad drawings and dimensioned outline. Match the JHEMCUF405PRO target, 25.5 mm square stack, M2 hardware, IMU orientation, DPS310, current sensor, regulator rating and motor outputs. ArduPilot documents ICM42605. The candidate listing specifies ICM42688P. The driver recognizes both families, but the pin mapping and orientation still need confirmation.
- Confirm the motor drawing against **9 mm bolt circle**, four M2 holes spaced 6.364 mm in a square. A 9 mm square pattern would not fit. Check 1.5 mm T-mount, hub screw spacing and shaft. Request matching motor and propeller thrust, current and RPM measurements across the pack voltage range.
- Confirm camera stock and version before printing. The H02 listing showed sold out during review. Verify continuous video without an external OSD, wire order, antenna clearance and RF authorization. The analog feed needs a separate receiver. To record footage, use a receiver with a recorder.
- Confirm the 4S pack dimensions, polarity, lead exit, continuous current and safe reserve from its supplier. Check battery and camera mock-ups on the frame with straps and shell. Reweigh and rerun analysis after any change. The nominal estimate leaves less than three minutes of margin.
- Resolve the open evidence and packaging checks in the fabrication report. Franklin’s generic catalogue lacks several components and its automated fastener schedule is empty. Screw counts below come from the actual assembly instances. Obtain a joint-by-joint fastener and torque review before final assembly.

## 2. Lay out the kit

| Group | Required for one aircraft |
|---|---|
| Propulsion | 4 DarwinFPV 1504 2300KV motors total, 1 matched Gemfan Hurricane 4023-3 set with two of each direction |
| Electronics | 1 verified 40 A FC/ESC AIO, 1 BetaFPV ELRS Nano 2.4 GHz receiver with T antenna, 1 active 5 V buzzer, 1 H02 camera with integrated video transmitter |
| Power | 1 ready-made Flywoo P30B 4S1P 3000 mAh XT30 pack, 1 mating airframe XT30, 470 µF 25 V low-ESR polarized capacitor, suitable silicone wire, insulation and strain relief |
| Structure | 2 cut carbon plates, 5 M2 × 26 mm standoffs, 4 stack spacers 4 mm high, 2 battery straps, nonslip battery pad, printed parts |
| Original screws | M2 × 4 mm × 16 motors, × 5 mm × 7 camera damper and rear mounts, × 6 mm × 22 props, standoffs, skids and camera, × 8 mm × 2 top plate, × 12 mm × 4 stack, four M2 nuts |
| Manual tilt option | Replace original damper and cradle. Omit four damper M2 × 5 and two mount M2 × 6 screws. Trial fit four M2 × 10 through-bolts, two low-profile M2 × 10 pivot bolts, locking nuts, washers, two 1 mm friction shims and narrow cable ties. Verify engagement and clearances before use. |

The old $166.91 estimate excludes delivery, tax and ground equipment. It is not a current quote. Have a compatible 2.4 GHz ELRS transmitter, 5.8 GHz analog receiver, balance charger approved for this pack, digital scale, calipers, hex drivers, solder station, ventilation, eye protection, heat shrink, multimeter, current limiter, USB data cable and a computer with Mission Planner available.

## 3. Manufacture and dry-fit

1. Open the Franklin device archive and inspect the structural STEP assembly. Use millimetres. Have a carbon specialist cut the 2.5 mm unibody and 1.5 mm top plate from the two geometry/dxf profiles. Check scale against the 142 × 194 mm unibody envelope and the stack pattern. The plate, spacer and standoff STL files are reference shapes. Use the specified structural materials.
2. Print the two skids, aft carrier, antenna mount and both cable clips from geometry/print. The design calls for PETG-CF. On a Prusa MK4S use a suitable wear-resistant nozzle and the filament maker’s profile. Print the PETG canopy rim down with supports, four perimeters and a 0.4 mm nozzle. Check hole fit with a coupon. Remove supports and verify no delamination, interference or sharp edges.
3. Face the nose with its four small camera holes forward. Fit the skids, aft carrier and five standoffs. The lower standoff bolts are M2 × 6. Top positions 1, 2 and 5 take M2 × 6, positions 3 and 4 take M2 × 8 with their clips. Leave the top open. Test battery straps and USB access now.
4. Fit four motors with four M2 × 4 screws each, measuring protrusion through the plate first. Reject screws that touch windings or give inadequate engagement. Check free rotation. Use manufacturer torque specifications for each joint. The legacy blanket torque is unverified.
5. Trial-fit the four stack screws, spacers, insulated controller and nuts. Keep the board arrow forward or document the actual rotation for setup. Keep metal and exposed pads clear of conductive carbon. Remove electronics before soldering.

## 4. Choose a camera mount

**Recommended prototype option — manual tilt.** Adjust on the ground with the battery disconnected. This hinge has no stabilization or in-flight motion. The legacy 20° upward cradle cannot point down.

1. Generate the tilt folder with tilt.py or use the included STL files. Print one PETG fork with its broad mounting face on the bed and one saddle with its flat floor down. Start with 0.2 mm layers and four walls. Check the 2.3 mm holes and two pivot axes with a coupon. Inspect for layer splitting before loading.
2. Mount the fork under the nose, arms forward. Its mounting holes are 7 × 20 mm on center. Use washers and locking nuts, verifying no electronic contact. The original four 5 mm screws are too short for this through-bolted stack.
3. Put the saddle between the ears, with one 1 mm shim per side. Insert a separate low-profile bolt from inside each cheek outward. Keep heads below the available 2.6 mm side gap and the center free. Tighten only enough to resist slipping. Verify full locking engagement. Change bolt length if necessary.
4. Place the camera on a thin insulating pad. Secure it through the slots without crushing the PCB or covering the lens or antenna. Ensure the ties clear components. Route a flexible service loop with strain relief, clear of the pivot and props. Check forward, 45° down and vertical views against a grid. Mark positions. Verify the camera holds its angle when gently shaken.
5. The CAD sweep used a 47 × 14.8 × 12.5 mm box. Minimum nominal clearance to level ground was 7.2 mm. Verify the real antenna, lens, bolt heads, cable, canopy and skid flex at all angles. Reject any contact. Recheck balance with the camera forward and down.

For the original fixed build, use the PETG-CF damper and TPU cradle instead. For in-flight tilt, budget for a servo, linkage, power and a compatible signal output. That option still needs an electrical and mechanical redesign.

## 5. Wire with all power disconnected

Use the exact revision’s pad diagram. Stop if a pad or voltage is uncertain. The Franklin harness table groups several conductors in one row. Measure each route with slack before cutting. Avoid extending motor leads unnecessarily.

| Connection | Check before power |
|---|---|
| XT30 to battery pads | Positive to BAT+, return to GND. Independently meter the pack and connector. Place the polarized capacitor across these pads with its marked negative lead to GND. Insulate and secure it. |
| Motors | Three phase leads per motor to its assigned ESC group. Trace the physical pads to the logical outputs in step 8. Never join phases. |
| ELRS Nano | Verified supply and common ground, receiver TX to FC RX1 and receiver RX to FC TX1. Secure the antenna away from carbon, props and power wiring. |
| H02 | Verified regulated 5 V and ground. Verify the exact revision’s video path and pin sequence. Wire colors changed between versions. Keep antenna attached, provide airflow and never apply pack voltage. |
| Buzzer | Use the board’s specified buzzer supply and switched return for the correct active buzzer. Verify the driver rating. |

Route power separately from sensitive signals. Secure every lead, isolate solder joints and inspect both board faces for bridges. Meter for a persistent short across the battery input and for unintended continuity to carbon. Do not connect a pack until polarity and isolation pass.

## 6. Firmware and radio

1. With the props off and pack disconnected, connect USB. Identify the board, back up existing firmware settings and record the revision. Check the [board documentation](https://ardupilot.org/copter/docs/common-jhemcuf405pro.html). If it lacks an ArduPilot bootloader, follow the official [first installation procedure](https://ardupilot.org/copter/docs/common-loading-firmware-onto-chibios-only-boards.html) for the confirmed target. An APJ is for a compatible bootloader. Never select firmware by processor alone.
2. The reviewed release is ArduCopter 4.7.3, JHEMCUF405PRO, board ID 1412. Check the installed version, save defaults, and compare review.param line by line. Do not import the archived starter file. Reboot after frame or serial changes and read back every setting. Resolve all unknown parameters. Keep all arming checks enabled.
3. Select Quad X. Verify attitude display on a level surface and tilt the frame in each direction. Calibrate accelerometers per Mission Planner. This design has no GPS or compass. If pre-arm fails, diagnose the message. Never bypass it.
4. Bind the radio using matching ELRS versions and region. Use CRSF on UART1, enable the ELRS 420 kbaud option while preserving other RC options, and calibrate sticks. Verify throttle minimum, centers, directions and switch positions. Confirm channel 5 selects AltHold, Stabilize and Land in the intended order. Configure an accessible safe disarm control and confirm its behavior with props off.
5. Use Land for radio loss and low battery. No return-to-home is available. Review battery thresholds against supplier limits and measured sag. The simulated capacity triggers at 750 and 600 mAh remaining assume an accurate current sensor. Plan to land before triggering either one.

## 7. First power and closure

Use a current-limited first battery connection on a clear nonconductive surface. Disconnect immediately for unexpected current, heat, odor, smoke, resets or rail voltage. Verify battery and regulated rails first. Add peripherals one at a time with power removed between changes. Confirm live video, link telemetry and buzzer. Compare reported voltage and current with reference instruments under a safe known load. Calibrate before relying on reported capacity. Use the limiter only as appropriate for initial electronics checks.

Fit the top plate, clips and canopy without pinching wires. Leave the barometer vent clear. Secure the pack with both straps, check its separation from screw ends, and verify balance against the modeled center approximately 11.8 mm aft of the CAD origin. Record actual all-up mass including any required compliance equipment. Charge only with the correct balance profile under supervision, following pack and charger instructions.

## 8. Motor and failsafe checks with props removed

View from above with the nose forward. The [ArduPilot Quad X diagram](https://ardupilot.org/copter/docs/connect-escs-and-motors.html) and the actual motor test take precedence over legacy blade graphics. Test letters follow perimeter order.

| Test | Motor | Position | Rotation viewed from above |
|---|---|---|---|
| A | 1 | Front right | Counterclockwise |
| B | 4 | Rear right | Clockwise |
| C | 2 | Rear left | Counterclockwise |
| D | 3 | Front left | Clockwise |

Verify ESC protocol support before motor testing. Test each motor briefly at low output with the aircraft secured. If position or direction differs, disconnect power, resolve mapping or ESC settings and repeat all four. Verify the radio-loss indication and configured action following the [radio failsafe procedure](https://ardupilot.org/copter/docs/radio-failsafe.html). A stationary vehicle may disarm. Test battery indication with a safe controlled source, never by deliberately exhausting a flight pack. Check for resets with camera and radio operating. Save the parameter backup, logs and photos.

## 9. Release to controlled flight tests

Proceed only after an experienced operator reviews the build, clearances, reserve, flight area and [pre-arm checks](https://ardupilot.org/copter/docs/common-prearm-safety-checks.html). At roughly 422 g in the original model, check [FAA registration](https://www.faa.gov/uas/getting_started/register_drone), [Remote ID](https://www.faa.gov/uas/getting_started/remote_id), airspace, pilot and local radio requirements in the US. Include any additional hardware in mass and energy estimates.

With power disconnected, install matched propellers per the verified rotation table and manufacturer instructions. Check hub engagement, all tips and clearances. Start with short, low, line-of-sight hovers in calm conditions at a suitable open site. AltHold requires active lateral control. Land immediately for drift beyond control, oscillation, power warnings or abnormal behavior. Inspect logs, vibration, temperature, fasteners and battery after each step. Progress to longer flights only after consistent results. Do not test radio loss by switching off the transmitter in flight.

## 10. Acceptance record

Record build revision, pilot, date, site, wind, pack ID and condition, measured mass, camera angle, firmware and parameter hash, takeoff and landing times, minimum voltage, consumed mAh, landing reserve, video continuity, anomalies and log filename. Count only actual powered airborne time. Require repeat flights of at least 1,200 seconds each with camera operating and the predetermined reserve remaining. A landing below reserve or an interrupted feed fails the test. Keep physical validation open until the records are reviewed.
