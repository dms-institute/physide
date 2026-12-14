# Drone Small | Prototype build guide

**Engineering review · Hold the full order.** The target is 20 minutes airborne with a working camera and a documented landing reserve. No aircraft has been built or flown. This guide revises Franklin’s eight assembly steps for a safer build sequence. The archived v0.1 motor directions and 10-minute target are superseded. Keep the propellers off through step 8. See the [order review](../../../hardware/drone-small/order/README.md) for the open-deck simulation, exact parts and unresolved supplier checks.

## 1. Resolve these items before ordering

- Obtain the exact AIO revision, front and rear pad drawings and dimensioned outline. Match the JHEMCUF405PRO target, 25.5 mm square stack, M2 hardware, IMU orientation, DPS310, current sensor, regulator rating and motor outputs. ArduPilot documents ICM42605. The candidate listing specifies ICM42688P. The driver recognizes both families, but the pin mapping and orientation still need confirmation.
- Confirm the motor drawing against **9 mm bolt circle**, four M2 holes spaced 6.364 mm in a square. A 9 mm square pattern would not fit. Check 1.5 mm T-mount, hub screw spacing and shaft. Request matching motor and propeller thrust, current and RPM measurements across the pack voltage range.
- Check the C03 camera, separate OVX300 video transmitter and U.FL dipole, including video pinout, radio authorization and receiver compatibility. This is a live analog feed. Recording requires a separate recorder.
- Confirm the complete 4S pack, connector, lead exit, continuous current and safe reserve. Mock up both straps. Weigh the finished build with any required compliance equipment and check against the 405 g planning budget.
- Resolve the open evidence and packaging checks in the fabrication report. Franklin’s generic catalogue lacks several components and its automated fastener schedule is empty. Screw counts below come from the actual assembly instances. Obtain a joint-by-joint fastener and torque review before final assembly.

## 2. Lay out the kit

| Group | Required for one aircraft |
|---|---|
| Propulsion | 4 DarwinFPV 1504 2300KV motors total, 1 matched Gemfan Hurricane 4023-3 set with two of each direction |
| Electronics | 1 verified 40 A FC/ESC AIO, 1 BetaFPV ELRS Nano 2.4 GHz receiver with T antenna, 1 active 5 V buzzer, 1 C03 camera, OVX300, 5.8 GHz U.FL dipole, GM10 Mini V3 with compass, six-wire GPS harness and matching C03 pigtail |
| Power | 1 ready-made Flywoo P30B 4S1P 3000 mAh XT30 pack, 1 mating airframe XT30, 470 µF 25 V low-ESR polarized capacitor, suitable silicone wire, insulation and strain relief |
| Structure | 2 cut carbon plates, 5 M2 × 26 mm standoffs, 4 stack spacers 4 mm high, 2 battery straps, nonslip battery pad, printed parts |
| Open deck fasteners | M2 × 4 mm × 16 motors, × 5 mm × 3 rear mounts, × 6 mm × 12 standoffs and skids, × 8 mm × 2 top with clips, × 12 mm × 4 stack, four M2 nuts. Separately size eight T-mount screws by actual hub recess and motor limits. Verify all lengths before ordering. |
| Camera and GPS | Four trial M2 × 10 through-bolts, two low-profile M2 × 10 pivot bolts, six locking nuts, washers, two friction shims to fit 0.9 mm gaps, narrow ties, insulating foam and secondary tray restraint. Omit damper, cradle and canopy. |

Allow for unpriced items and shipping beyond the $237.88 component subtotal. Have a compatible 2.4 GHz ELRS transmitter, 5.8 GHz analog receiver, balance charger approved for this pack, digital scale, calipers, hex drivers, solder station, ventilation, eye protection, heat shrink, multimeter, current limiter, USB data cable and a computer with Mission Planner available.

## 3. Manufacture and dry-fit

1. Open the Franklin device archive and inspect the structural STEP assembly. Use millimetres. Have a carbon specialist cut the 2.5 mm unibody and 1.5 mm top plate from the two geometry/dxf profiles. Check scale against the 142 × 194 mm unibody envelope and the stack pattern. The plate, spacer and standoff STL files are reference shapes. Use the specified structural materials.
2. Print the two skids, aft carrier, antenna mount and both cable clips from geometry/print. The design calls for PETG-CF. On a Prusa MK4S use a suitable wear-resistant nozzle and the filament maker’s profile. Leave off the canopy. Print the GPS tray and motor coupon from the order mockups in PETG. Use the coupon only for measuring fit.
3. Face the nose with its four small camera holes forward. Fit the skids, aft carrier and five standoffs. The lower standoff bolts are M2 × 6. Top positions 1, 2 and 5 take M2 × 6, positions 3 and 4 trial-fit M2 × 8 with their clips. Measure protrusion with the canopy omitted. Shorten if needed. Leave the top open. Test battery straps and USB access now.
4. Fit four motors with four M2 × 4 screws each, measuring protrusion through the plate first. Reject screws that touch windings or give inadequate engagement. Check free rotation. Use manufacturer torque specifications for each joint. The legacy blanket torque is unverified.
5. Trial-fit the four stack screws, spacers, insulated controller and nuts. Keep the board arrow forward or document the actual rotation for setup. Keep metal and exposed pads clear of conductive carbon. Remove electronics before soldering.

## 4. Fit the downward camera and GPS

**Recommended prototype option — manual tilt.** Adjust on the ground with the battery disconnected. This hinge has no stabilization or in-flight motion. The legacy 20° upward cradle cannot point down.

1. Use order/mockups from the pack or generate with tilt.py followed by order/fit.py. Print one PETG fork with its broad mounting face on the bed and one C03 saddle with its flat floor down. Start with 0.2 mm layers and four walls. Check the 2.3 mm holes and two pivot axes with a coupon. Inspect for layer splitting before loading.
2. Mount the fork under the nose, arms forward. Its mounting holes are 7 × 20 mm on center. Use washers and locking nuts, verifying no electronic contact. The original four 5 mm screws are too short for this through-bolted stack.
3. Put the saddle between the ears, with a fitted shim in the nominal 0.9 mm gap per side. Insert a separate low-profile bolt from inside each cheek outward. Keep heads below the available 3 mm side gap and the center free. Tighten only enough to resist slipping. Verify full locking engagement. Change bolt length if necessary.
4. Place the camera on a thin insulating pad. Secure it through the slots without crushing the PCB or covering the lens or antenna. Ensure the ties clear components. Route a flexible service loop with strain relief, clear of the pivot and props. Check forward, 45° down and vertical views against a grid. Mark positions. Verify the camera holds its angle when gently shaken.
5. The 15 mm cube cleared the lower plate and fork over 0–90° with at least 18.88 mm nominal ground clearance. Check ground, field of view, live video, retention and cable movement at each position. Recheck balance.

6. Dry-fit the GPS tray centered 31 mm forward of the drawing origin on the top plate, opening toward the nose. Insulate and retain the tray and sensor independently. Keep the patch up. Verify compass orientation and current-dependent interference before trusting position hold. Place the VTX in a ventilated, electrically isolated space, clear of the compass, moving parts and carbon. Leave airflow around it and secure its antenna.

## 5. Wire with all power disconnected

Use the exact revision’s pad diagram. Stop if a pad or voltage is uncertain. The Franklin harness table groups several conductors in one row. Measure each route with slack before cutting. Avoid extending motor leads unnecessarily.

| Connection | Check before power |
|---|---|
| XT30 to battery pads | Positive to BAT+, return to GND. Independently meter the pack and connector. Place the polarized capacitor across these pads with its marked negative lead to GND. Insulate and secure it. |
| Motors | Three phase leads per motor to its assigned ESC group. Trace the physical pads to the logical outputs in step 8. Never join phases. |
| ELRS Nano | Verified supply and common ground, receiver TX to FC RX1 and receiver RX to FC TX1. Secure the antenna away from carbon, props and power wiring. |
| C03 and OVX300 | Each takes verified regulated 5 V and common ground. Match the camera JST-0.8 pin sequence to a pigtail. Route composite video directly to the transmitter video input for the first test. No overlay. Fit the 5.8 GHz U.FL dipole before powering. Check legal channel, power and confirmed control method. No battery voltage on either unit. |
| GM10 Mini V3 compass version | GPS TX → RX3, GPS RX → TX3, regulated 5 V, common ground, SCL → SCL, SDA → SDA. Confirm physical pads, logic levels, six-pin order and harness before connecting. Stop if the board has no accessible compass bus. |
| Buzzer | Use the board’s specified buzzer supply and switched return for the correct active buzzer. Verify the driver rating. |

Route power separately from sensitive signals. Secure every lead, isolate solder joints and inspect both board faces for bridges. Meter for a persistent short across the battery input and for unintended continuity to carbon. Do not connect a pack until polarity and isolation pass.

## 6. Firmware and radio

1. With the props off and pack disconnected, connect USB. Identify the board, back up existing firmware settings and record the revision. Check the [board documentation](https://ardupilot.org/copter/docs/common-jhemcuf405pro.html). If it lacks an ArduPilot bootloader, follow the official [first installation procedure](https://ardupilot.org/copter/docs/common-loading-firmware-onto-chibios-only-boards.html) for the confirmed target. An APJ is for a compatible bootloader. Never select firmware by processor alone.
2. The reviewed release is ArduCopter 4.7.3, JHEMCUF405PRO, board ID 1412. Check the installed version, save defaults, and use review.param only as a no-GPS simulation reference. Apply the navigation differences below after verifying the hardware. Do not import the archived starter file. Reboot after frame or serial changes and read back every setting. Resolve all unknown parameters. Keep all arming checks enabled.
3. Select Quad X (FRAME_CLASS 1, FRAME_TYPE 1). The target defaults to Betaflight motor order. For the seller diagram with M1 rear right, M2 front right, M3 rear left and M4 front left, the proposed SERVO1–4_FUNCTION values are **36, 33, 34, 35** respectively. These differ from review.param. Trace every output first. Set board orientation from the actual arrow relative to the nose, accounting for square versus diamond mounting. Verify all attitude and heading axes. Calibrate accelerometers and compass. Keep arming checks enabled.
    - Use SERIAL3_PROTOCOL 5, SERIAL3_BAUD 115 for the 115200 baud receiver, GPS1_TYPE 1 and COMPASS_ENABLE 1. Read back after reboot. Confirm GPS lock, correct location, compass detection, heading and navigation health outdoors. A serial GPS lock alone does not prove compass operation.
    - Use FLTMODE1–6 values 5, 5, 2, 2, 9, 9 for Loiter, AltHold and Land. Verify every switch position with props removed. Use Loiter only with healthy position and heading. The simulations exercised logical controls and ideal sensors. No hardware serial or output mapping was tested.
4. Bind the radio using matching ELRS versions and region. Use CRSF on UART1, enable the ELRS 420 kbaud option while preserving other RC options, and calibrate sticks. Verify throttle minimum, centers, directions and switch positions. Confirm channel 5 selects Loiter, AltHold and Land in the intended order. Configure an accessible safe disarm control and confirm its behavior with props off.
5. Use Land for radio loss and low battery. Return-to-home is outside this tested profile. Review battery thresholds against supplier limits and measured sag. The simulated capacity triggers at 750 and 600 mAh remaining assume an accurate current sensor. Plan to land before triggering either one.

## 7. First power and closure

Use a current-limited first battery connection on a clear nonconductive surface. Disconnect immediately for unexpected current, heat, odor, smoke, resets or rail voltage. Verify battery and regulated rails first. Add peripherals one at a time with power removed between changes. Confirm live video, link telemetry and buzzer. Compare reported voltage and current with reference instruments under a safe known load. Calibrate before relying on reported capacity. Use the limiter only as appropriate for initial electronics checks.

Fit the top plate, clips and GPS tray without pinching wires. Leave the barometer vent clear. Secure the pack with both straps, check its separation from screw ends, and verify balance against the modeled center approximately 11.8 mm aft of the CAD origin. Record actual all-up mass including any required compliance equipment. Charge only with the correct balance profile under supervision, following pack and charger instructions.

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

Proceed only after an experienced operator reviews the build, clearances, reserve, flight area and [pre-arm checks](https://ardupilot.org/copter/docs/common-prearm-safety-checks.html). At roughly 405 g in this estimate, check [FAA registration](https://www.faa.gov/uas/getting_started/register_drone), [Remote ID](https://www.faa.gov/uas/getting_started/remote_id), airspace, pilot and local radio requirements in the US. Include any additional hardware in mass and energy estimates.

With power disconnected, install matched propellers per the verified rotation table and manufacturer instructions. Check hub engagement, all tips and clearances. Start with short, low, line-of-sight hovers in calm conditions at a suitable open site. AltHold requires active lateral control. Land immediately for drift beyond control, oscillation, power warnings or abnormal behavior. Inspect logs, vibration, temperature, fasteners and battery after each step. Progress to longer flights only after consistent results. Do not test radio loss by switching off the transmitter in flight.

## 10. Acceptance record

Record build revision, pilot, date, site, wind, pack ID and condition, measured mass, camera angle, firmware and parameter hash, takeoff and landing times, minimum voltage, consumed mAh, landing reserve, video continuity, anomalies and log filename. Count only actual powered airborne time. Require repeat flights of at least 1,200 seconds each with camera operating and the predetermined reserve remaining. A landing below reserve or an interrupted feed fails the test. Keep physical validation open until the records are reviewed.
