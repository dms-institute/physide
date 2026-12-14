# Drone XS — procurement and validation review

14 December 2026. Status: **engineering review; do not release the full order**.

The prior XS source package (CAD, firmware, simulator, test logs and release archive) is not present in the accessible PhysIDE branches. The earlier reported simulation results have not been independently reproduced. This review is not a flight-ready design, a firmware release, or a replacement for the missing source package.

## Procurement decisions

- The original SpeedyBee F405 AIO 40A (SB-F4-40A-AIO) is discontinued on the manufacturer's page; the similarly named V2 is not assumed to have the same ArduPilot target. [Original product](https://www.speedybee.com/speedybee-f405-aio-40a-bluejay-25-5x25-5-3-6s-flight-controller/).
- Candidate replacement: MicoAir743v2-AIO-35A, Bluejay variant. [Manufacturer documentation](https://micoair.com/en/docs/flight-controller/micoair743-aio-series/micoair743v2-aio-35a-manual) confirms its 10 g board mass and MicoAir743v2 firmware target. [RoboFusion listing](https://robofusion.net/products/micoair-h743-v2-aio-35a-flight-controller) shows $63.99 and an add-to-cart option; actual destination availability is not verified.
- Keep the explicitly identified [MG-A01 GNSS module](https://robofusion.net/products/mg-a01-gps-module) rather than an unspecified M10 module. The listing shows $15.90.
- The original [88 g GNB battery](https://pyrodrone.com/products/gaoneng-gnb-1100mah-4s-15-2v-60c-120c-lipo-battery-xt30) is listed as sold out. [Manufacturer shop](https://www.gaoneng.shop/products/gaoneng-gnb-lihv-4s-15.2v-1100mah-60c-xt30-lipo-battery-longrange) shows $35.40 for a two-pack with an add-to-cart option; battery shipping eligibility must be checked at checkout. Only one battery is included in aircraft mass.
- The [ToolkitRC C4](https://www.toolkitrc.com/c4/) documentation supports LiHV chemistry; price is an allowance. Verify the exact charger and adapter before use. Follow manufacturer charging instructions and never charge unattended.
- [Motor listing](https://darwinfpv.com/products/darwinfpv-1504-motor) does not constitute a validated propulsion test for the actual battery, propeller and motor combination. Camera module variants also require compatibility testing.

## Budget and evidence

See [review.json](review.json). The 238 g mass budget includes 10 g provisional integration allowance. The 12 g difference to 250 g is not a measured spare payload allowance. Guards, independent control equipment, required compliance equipment and other safety equipment may exceed this budget. Estimated $232.33 includes a spare battery, charger, adapter, $15 shipping and 7% estimated tax; not a delivered quote and excludes unpriced safety items.

The arithmetic energy screen uses nominal energy and explicitly assumed available fraction and reserve. It is not a physical or flight-dynamics simulation and does not certify endurance. Prior reported flight times and thrust figures must not be transferred to changed hardware without a new model and evidence.

## Release gates

1. Recover the original XS source archive and logs; establish commit provenance and reproducibility.
2. Inspect the exact electronics variant, CAD fit, mass and structural evidence. No reliance on unverified printed structural parts or omitted guards.
3. Verify firmware and camera compatibility, emergency control and loss-of-link behavior with propellers removed. Validate the actual power system, frame and propulsion through appropriate controlled tests.
4. Rerun the actual simulator against the final configuration. Record version, inputs, results and failures separately from analytical budget checks. Obtain qualified physical validation before flight.
5. Confirm regulatory category and airspace before outdoor operation. The [FAA registration exemption](https://www.faa.gov/uas/getting_started/register_drone) applies only to qualifying recreational operations; institutional or product-development testing may be non-recreational even at less than 250 g. See [FAA recreational rules](https://www.faa.gov/uas/recreational_flyers). Remote ID and registration are not automatically waived by the weight budget.

No purchases, firmware flashing, public flight tests or deployment are authorized by this review.
