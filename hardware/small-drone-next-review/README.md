# Wren-4 next revision: endurance review (2026-12-13)

**Status: engineering review only. No flight-ready or fabrication-ready release.**
The historical v0.1 package is unchanged. The current requirement is at least
1,200 seconds actual flight with working camera and safe landing reserve.
The modeled objective is 1,500–1,800 seconds.

## Trade decision

The generated flight screen compares nine commercial 4S packs at a common
14.4 V conservative nominal-energy basis. It uses the historical
421.57 g takeoff mass, 196.5 g pack and 77.79 W propulsion estimate, retaining
3.5 W avionics, 20% reserve and 90% energy derate. Replacement-pack rows
include a provisional 5 g / $3 allowance for retention and connector changes.
No candidate passes every acceptance gate. These are analytical projections,
not a new dynamics simulation.

* Auline S70 4,500 mAh XT30: 25.71 min nominal, 19.05 min adverse,
  2.5035 peak thrust/weight, $191.92 historical other parts plus new pack.
  Treat as a **fit/bench review candidate only**: manufacturer mass tolerance
  (±5 g), sag and unmeasured installation mass can erase the thrust margin.
  Do not treat the advertised cell/pack current as the XT30 current limit.
* Flywoo BAK P45D 4,500 mAh XT60: 25.15 min, $173.91, but 2.4653
  peak thrust/weight. Not a drop-in solution; catalog URL still contains
  P45B although the actual listing identifies BAK P45D.
* CNHL BAK 50D 5,000 mAh XT60: 28.06 min nominal, 20.78 min adverse,
  $203.91, but 2.4724 peak thrust/weight. Pack current rating, fit,
  connector and thrust margins are unresolved.
* Keep the 3,000 mAh baseline as the comparison control. Do not select
  low-current 3,500/5,000 mAh packs solely on estimated endurance.
  The 6,000 mAh pack adds too much mass.

## Next design gates

Preserve the existing frame and camera reference until the original editable
assembly and component data are recovered. No automatic reduction of the
historical 2.5 peak thrust-to-weight constraint. Establish actual battery
envelope, retention, connector fit, loaded voltage, current and thermal
limits; verify center of gravity and installed mass. Compare the Prusa MK4S
printed noncritical carriers, shell and mounts against the existing package;
do not substitute an unvalidated printed flight-critical frame. Retain the
existing carbon-fiber structural reference until physical material, fatigue,
stiffness and vibration evidence supports a replacement.

The historical report documents a failed 120-second simulation. Resolve
and retest this separately; energy projections cannot clear that failure.
All physical flight and camera-operation acceptance evidence remains missing.
No hardware is ordered or approved for flight.

## Reproduction

Generator: Franklin commit d767092edcffdf36e71a3cedf135d6a012919146,
`designs/wren4_endurance.py`. From that checkout:

```sh
python3 tests/unit/test_wren4_endurance_trade.py
python3 designs/wren4_endurance.py /path/to/physide/hardware/small-drone-v0.1 /path/to/new-empty-review
cd /path/to/new-empty-review
sha256sum -c SHA256SUMS
```

Reports here are a provisional engineering review, not a complete hashed
device release. Prices are vendor snapshots plus historical component cost;
shipping, taxes, ground gear, tools and future redesign costs are excluded.
