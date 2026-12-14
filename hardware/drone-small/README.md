# Drone Small | Prepurchase engineering review

**Hold the full order.** Read the [build guide](../../public/static/designs/drone-small-build.md) before using the [archived drawings](../small-drone-v0.1/). Hardware validation is open. The old starter file reverses the Quad X directions. Never apply it.

**Current prototype** · Start with the [open-deck order review](order/README.md) and updated build guide. The enclosed baseline, original tilt and no-GPS settings below are retained for regression comparisons.

## What ran

| Test | Result | Interpretation |
|---|---|---|
| ArduCopter 4.7.3 SITL, simulated 4S pack, no GPS or compass | 1,213.4 s above 0.5 m, 39% indicated after landing | AltHold and landing worked in this model. Maximum lateral displacement 74.73 m without pilot correction. |
| Optional Loiter simulation | 1,213.3 s above 0.5 m, 35% after landing. Max displacement 0.14 m in calm and 0.15 m during short 4 m/s test. | Simulated GPS and compass with +15 g at center, +25 mA assumed. No real sensor error bound. |
| Land switch, injected voltage drop, simulated radio failure | All entered Land and disarmed | Battery and radio events recorded. Receiver, ESCs and physical pack remain untested. |
| 4 m/s simulated wind | Landed, 15.97 m maximum displacement in a short run | No position hold. Flight paths require pilot corrections. |
| Franklin 6-DOF, seven 120 s scenarios | Stock 1/7, experimental 7/7 | Six gust cases missed the 0.65 m steady position RMSE gate in stock Franklin. With changed simulation gains, maximum RMSE was 0.176 m. |
| Command replay at about 10 Hz | Front 15.1k and rear 16.6k RPM for assumed CT 0.12 | At assumed CT 0.08–0.16 the range spans 13.1–20.3k RPM. No tachometer data. |
| CAD | Hashes matched 20 STL, 14 STEP and 2 DXF files. A manual tilt option cleared 91 tested poses. | Check the real camera and mounting hardware. The manual mount is a separate option. The simulated mass and center are for the original configuration. |

Flight results are separate from the Franklin position controller. Do not transfer controller.patch to aircraft parameters. SITL uses a simplified fluid and battery model. Its motor forces are derived from voltage and command, with separate motor positions, an inferred longitudinal center 11.8 mm aft of CAD origin, assumed resistance 65 mΩ and approximate drag. The camera is represented in the reference load and mass, with no video emulation. Battery percentage is simulated coulomb counting. The 39% indication does not establish physical reserve.

The separate steady power calculation gives 22.84 min with 43.2 Wh × 90% × 80% usable at 81.727 W. At 80% energy availability before reserve and 10% more power it gives 18.45 min. The three alternative pack sizes are hypothetical mass sensitivities. None reached 25 min nominal. The original X mixer stays in place. RPM replay estimates static thrust from the four PWM-equivalent commands and voltage, then uses T = CT ρ n² D⁴ with n in rev/s, a KV ceiling and assumed 75 ms response. It omits inflow, motor heating, blade flex and ESC losses. See [motor source](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/SITL/SIM_Motor.cpp) and [Quad X mixer](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_Motors/AP_MotorsMatrix.cpp).

## Repeat locally

Use Linux x86-64 with Python 3.12, Git and a clean virtual environment. Run from this directory. The script checks SITL and defaults hashes before launch. Run on an isolated computer without flight hardware or a ground station connected. SITL opens TCP ports. The board APJ is used only for offline inspection.

```bash
set -eu
python3 -m venv .venv
. .venv/bin/activate
git clone https://git.dmsinstitute.org/DMSI/franklin.git franklin
git -C franklin checkout --detach a79185ee303da21c6748b7c738eaa95004d9039c
python -m pip install pydantic PyYAML numpy scipy mujoco==4.1.0 pymavlink==2.4.50 cadquery==2.7.0
fw=https://firmware.ardupilot.org/Copter/stable-4.7.3
curl -fLsS "$fw/SITL_x86_64_linux_gnu/arducopter" -o arducopter
curl -fLsS "$fw/JHEMCUF405PRO/arducopter.apj" -o arducopter.apj
curl -fLsS https://raw.githubusercontent.com/ArduPilot/ardupilot/d9c5097c3d8333435712ffed86bca8ce00c4bb46/Tools/autotest/default_params/copter.parm -o copter.parm
chmod +x arducopter
PYTHONPATH=franklin/src python screen.py
git -C franklin worktree add --detach ../franklin-experiment HEAD
git -C franklin-experiment apply ../controller.patch
PYTHONPATH=franklin-experiment/src python screen.py --experiment
python tilt.py
python sitl.py ./arducopter ./copter.parm
python rotors.py
python verify.py arducopter.apj
```

Run in a disposable copy. Output files replace local run results. SITL timing and trace hashes vary. The generated assembly.next.json is an intermediate. Use drone-small.design.json for the corrected propeller labels and new requirement. Inherited geometry identifiers remain for traceability. This is engineering input, not a regenerated or signed device release. Verification checks file integrity, parameter readback, scenario outcomes and target identity. It deliberately leaves physical validation and purchase readiness false. A passing script does not clear the failed stock controller cases.

## Generate the assembly video

Use [Franklin PR 3](https://git.dmsinstitute.org/DMSI/franklin/pulls/3) and the checkout above. Install FFmpeg with libx264, DejaVu Sans and EGL. In local Studio use Build guide → Generate assembly video for the loaded design. For the reviewed chapters and propeller deferral use the following from this directory with the virtual environment active.

```bash
python -m pip install -r franklin/requirements-video.txt
PYTHONPATH=franklin/src python -m physical_agent build-guide ../../public/static/designs/fd6a51d330d8732c427e0b237209441d11fe3c6affbb40ee1cba30ce4b8660d6.fdev.zip --annotations guide-video.json --video artifacts/Drone-Small.mp4
python tilt_preview.py
```

The 13 chapters use the original eight traveler steps. The harness has no mesh. The video shows the original fixed mount and a separate tilt preview shows the optional manual hinge. Treat the animated placements as exploded views. Recheck access and installation direction by hand.

## Remaining work

- Franklin PR 3 restores the aerial catalogue and corrects integrated board mass. All 37 focused tests passed. The 13 unresolved device checks in report.json still need verified component records. The unrelated Bio and Nano modules are missing from the checkout, blocking full suite collection. The independent replay uses the archived 421.57 g estimate and 323 gf per motor peak. Confirm the motor, prop and battery on a guarded test stand.
- Check the actual [board layout](https://ardupilot.org/copter/docs/common-jhemcuf405pro.html), 5 V current margin, UART, ESC protocol, buzzer and [ELRS options](https://ardupilot.org/copter/docs/common-tbs-rc.html). The APJ identity and driver markers passed inspection. Board-specific parameters are excluded from simulation. Set the ELRS bit without overwriting other options. Verify the exact [camera revision](https://betafpv.com/products/h02-aio-camera-5-8g-25mw-vtx) and confirm supply.
- Review packaging, tilt fasteners, antenna clearance, structural loads and current-sensor accuracy. The fork and saddle replace the original camera mount only after fit testing. No servo is included. No purchase, deployment, flash or flight is implied.
