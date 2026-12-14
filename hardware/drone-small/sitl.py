"""Linux local ArduCopter regression. Runs a private simulator with no hardware endpoint."""

import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pymavlink import mavutil

here = Path(__file__).resolve().parent
binary, defaults = [Path(p).resolve() for p in sys.argv[1:3]]


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(str(path))


check(binary, "37e8502e9dd7ed19f4e825c37e2992f4128d41f1cc92837c1dc07a172b62cb1e")
check(defaults, "5e01345b45d1c6190b28bece5638bbdd4cf1cce35e05bbbf480ab24d2b51aa0e")


def run(tmp, case):
    params = dict(
        line.strip().split(",")
        for line in (here / "review.param").read_text().splitlines()
        if line and not line.startswith("#")
    )
    sim = {
        k: v
        for k, v in params.items()
        if not k.startswith(
            ("SERIAL", "RC_PROTOCOLS", "NTF", "OSD", "MOT_PWM", "BATT_MONITOR")
        )
    }
    sim.update(
        SIM_BATT_VOLTAGE=16.5,
        SIM_BATT_CAP_AH=3,
        MOT_BAT_VOLT_MIN=13.2,
        MOT_BAT_VOLT_MAX=16.8,
        MOT_THST_HOVER=0.3263,
        RC7_OPTION=0,
    )
    hold = case in ("hold", "hold-wind")
    long_run = case in ("endurance", "hold")
    if hold:
        sim.update(GPS1_TYPE=1, COMPASS_ENABLE=1, FLTMODE1=5, FLTMODE2=5)
    if case in ("wind", "hold-wind"):
        sim.update(SIM_WIND_SPD=4, SIM_WIND_DIR=90)
    model = json.loads((here / "model.json").read_text())
    if hold:
        ratio = (model["mass"] + 0.015) / model["mass"]
        model["mass"] += 0.015
        model["hoverThrOut"] *= ratio
        model["refCurrent"] = model["refCurrent"] * ratio**1.5 + 0.025
    (Path(tmp) / "model.json").write_text(json.dumps(model))
    overlay = Path(tmp) / "sitl.parm"
    overlay.write_text("".join(f"{k} {v}\n" for k, v in sim.items()))
    proc = subprocess.Popen(
        [
            binary,
            "-I",
            "5",
            "-w",
            "-s",
            "15" if long_run else "6",
            "--model",
            "x:model.json",
            "--defaults",
            f"{defaults},{overlay}",
            "--serial0=tcp:5811:wait",
        ],
        cwd=tmp,
        stdout=open(Path(tmp) / "out", "w"),
        stderr=subprocess.STDOUT,
    )
    try:
        time.sleep(0.6)
        if proc.poll() is not None:
            raise RuntimeError("SITL startup")
        m = mavutil.mavlink_connection("tcp:127.0.0.1:5811", source_system=255)
        if not m.wait_heartbeat(timeout=10):
            raise TimeoutError("No SITL heartbeat")
        actual = {}
        for key in sim:
            m.mav.param_request_read_send(1, 1, key.encode(), -1)
            resp = m.recv_match(
                type="PARAM_VALUE",
                condition=f"PARAM_VALUE.param_id=={key!r}",
                blocking=True,
                timeout=2,
            )
            if resp and resp.param_id == key:
                actual[key] = resp.param_value
        mismatched = [
            key
            for key in sim
            if key not in actual or abs(actual[key] - float(sim[key])) > 0.001
        ]
        print("Mismatches:", mismatched, flush=True)
        if mismatched:
            raise ValueError(mismatched)
        m.mav.request_data_stream_send(1, 1, 0, 10, 1)
        t = 0
        alt = 0
        peak = 0
        mode = ""
        armed = False
        start = None
        last = -1
        trace = []
        landed = False
        origin = None
        drift = 0
        motors = []
        events = []
        battery = []
        deadline = time.monotonic() + (360 if long_run else 65)
        while time.monotonic() < deadline and t < (1310 if long_run else 125):
            msg = m.recv_match(blocking=True, timeout=1)
            if not msg:
                continue
            typ = msg.get_type()
            if typ == "SIMSTATE":
                if origin is None:
                    origin = (msg.lat, msg.lng)
                drift = max(
                    drift,
                    0.011132
                    * (
                        (msg.lat - origin[0]) ** 2
                        + (0.815 * (msg.lng - origin[1])) ** 2
                    )
                    ** 0.5,
                )
            if typ == "SERVO_OUTPUT_RAW" and msg.port == 0:
                motors.append(
                    [
                        msg.time_usec / 1e6,
                        *[getattr(msg, f"servo{i}_raw") for i in range(1, 5)],
                    ]
                )
            if typ == "SYS_STATUS" and (not battery or t - battery[-1][0] >= 1):
                battery.append(
                    [
                        round(t, 2),
                        msg.voltage_battery / 1000,
                        msg.current_battery / 100,
                        msg.battery_remaining,
                    ]
                )
            if typ == "STATUSTEXT":
                events.append([round(t, 2), msg.text])
                print(round(t, 1), msg.text, flush=True)
            if typ == "HEARTBEAT":
                mode = m.flightmode
                armed = bool(m.motors_armed())
                if armed and start is None:
                    start = t
                if start is not None and not armed:
                    landed = True
                    break
            if typ != "GLOBAL_POSITION_INT":
                continue
            t = msg.time_boot_ms * 0.001
            alt = msg.relative_alt * 0.001
            if t - last < 0.095:
                continue
            last = t
            age = t - start if start is not None else 0
            if start is not None:
                peak = max(peak, alt)
            throttle = 1000 if start is None else (1750 if age < 6 else 1500)
            if case != "radio" or age <= 15:
                m.mav.rc_channels_override_send(
                    1,
                    1,
                    1500,
                    1500,
                    throttle,
                    1500,
                    1800
                    if (case in ("land", "wind", "hold-wind") and age > 15)
                    or (long_run and age > 1210)
                    else 1100,
                    1500,
                    1500,
                    1500,
                )
            if int(t * 10) % 10 == 0:
                m.mav.heartbeat_send(6, 8, 0, 0, 0)
                if start is None and t > 28:
                    m.arducopter_arm()
            if case == "radio" and age > 15 and mode != "LAND":
                m.mav.param_set_send(1, 1, b"SIM_RC_FAIL", 1, 9)
            if case == "low" and age > 15 and mode != "LAND":
                m.mav.param_set_send(1, 1, b"SIM_BATT_VOLTAGE", 12.5, 9)
            trace.append([round(t, 3), mode, armed, round(alt, 3)])
        print(case, start, peak, landed, trace[-1:])
        ok = (
            any("battery failsafe" in e[1].lower() for e in events)
            if case == "low"
            else any("radio failsafe" in e[1].lower() for e in events)
            if case == "radio"
            else True
        )
        if long_run:
            ok = bool(
                battery
                and 20 <= battery[-1][3] <= 100
                and len([row for row in trace if row[3] > 0.5]) > 10000
                and start
                and t - start >= 1210
                and all(
                    row[3] > 0.5 and row[1] == ("LOITER" if hold else "ALT_HOLD")
                    for row in trace
                    if 8 < row[0] - start < 1208
                )
            )
        return dict(
            model=model,
            max_drift_m=round(drift, 2) if origin else None,
            motors=motors,
            readback=actual,
            events=events,
            battery=battery,
            case=case,
            peak_m=peak,
            arm_s=start,
            disarmed=landed,
            passed=ok
            and (
                not hold
                or (
                    origin is not None
                    and drift < 5
                    and any(r[1] == "LOITER" and r[2] for r in trace)
                )
            )
            and landed
            and peak > 1
            and abs(alt) < 0.6
            and any(r[1] == "LAND" and r[2] for r in trace),
            trace=trace,
        )
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        print((Path(tmp) / "out").read_text(errors="ignore")[:550])


cases = ["land", "low", "radio", "wind", "endurance", "hold", "hold-wind"]
for case in sys.argv[3:] or cases:
    if case not in cases:
        raise ValueError(case)
    with tempfile.TemporaryDirectory() as tmp:
        r = run(tmp, case)
        (here / f"{case}.json").write_text(json.dumps(r))
        if not r["passed"]:
            sys.exit(1)
