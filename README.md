# PhysIDE

This repository contains the public PhysIDE website, its browser-based Drones
configurator, the Hardware Repository catalog, and the published robot roadmap designs,
including Small Drone v0.1. The other roadmap packages are concept drafts. [Franklin Studio](https://github.com/dmsinstitute/franklin) is the
separate local editor and verification system.

## Run a local copy

From this checkout:

```sh
python3 scripts/check-site.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

Open http://localhost:8080. The Drones workspace uses browser storage for designs
and creates STL and ZIP downloads in the browser. Use HTTPS for a public copy
so browser cryptography can hash exports.

## Make custom parts

The [Make shop](make/README.md) adds a 3D configurator, quote review, Stripe Checkout,
private order tracking and a Prusa MK4S workflow. Run its Python service for
the /make/ page. The static server above serves the rest of the site independently.

## Host your own site

Publish `public/` at the root of a static HTTPS site. The bundled `_headers`
file applies to hosts that support that convention. For a Caddy deployment,
run from the checkout and set your own DNS record to the machine running Caddy.

```sh
PHYSIDE_SITE_ADDRESS=hardware.example.org caddy run --config ./Caddyfile
```

The static catalog works without accounts or a backend. To
enable email quote drafts for your own operation, set `data-contact-email`
on the form in `public/build-quote/index.html`. The browser prepares an email
for the user to review and send.

The [Hardware Repository format](public/static/designs/hwr-spec.md) describes
how to add packages. A portable catalog starter is linked on the hardware
catalog page. Use `scripts/check-site.py` to recheck paths and archive integrity
after changing the catalog.

## Hardware release

[Small Drone v0.1](hardware/small-drone-v0.1/) includes a Franklin assembly,
editable STEP, DXF, STL, harness, and manufacturing files. The site serves the
original, SHA-256-addressed Franklin Device Package. The manifest records
`physical_validation: false`. CAD and software estimates describe a prototype
whose assembly, structural behavior, and flight characteristics require
physical validation.

## License

The site code and the included project-authored hardware release use
[Apache-2.0](LICENSE). Third-party fonts and model-viewer keep their own licenses
alongside the corresponding assets.

## Refresh the hardware catalog renders

The catalog uses lit renders of the published Franklin assemblies. Cosmetic
presentation details and posed joints are illustrative. The archived
assemblies, performance claims and validation statuses are independent.

Use a Python environment with Franklin and Pillow installed, and Blender on
the PATH. Run from this checkout:

```sh
render_work=$(mktemp -d)
python scripts/export-hwr-scenes.py "$render_work/scenes"
blender -b --python-exit-code 1 -P scripts/render-hwr.py -- "$render_work/scenes" "$render_work/renders"
python scripts/update-hwr-renders.py "$render_work/renders"
python scripts/check-site.py
```

## PhysIDE Flight

Open /drones/fly/ on a WebGL 2 phone in landscape. On HTTPS the simulator caches its own assets for offline use after installation. The left stick turns and changes height. The right stick moves horizontally. Use WASD and arrow keys on a keyboard, C to change view and R to retry. A standard gamepad uses A to start, X to switch camera, B to retry and Start to pause or resume. Hide sticks for display mirroring. The simulator uses a generic assisted-hover model. It has no aircraft connection and does not reproduce a specific airframe.

Run `node --test scripts/test-flight.mjs` to verify the course. With esbuild on PATH, `python scripts/flight-portable.py /tmp/PhysIDE-Flight.html` bundles a standalone copy. The local renderer is an esbuild ESM subset of Three.js 0.187.0, licensed under MIT in public/drones/fly/three-LICENSE.txt.
