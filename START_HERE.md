# Start here: PhysIDE

This repository is the public PhysIDE website: the in-browser Drones configurator, the Hardware Repository catalog, and the published robot roadmap designs, including the open Small Drone v0.1 hardware release. It is a static site with no accounts or server-side AI. The editor and verification system it builds on is [Franklin](https://git.dmsinstitute.org/DMSI/franklin).

## Setup

```sh
python3 scripts/check-site.py                                  # check paths and archive integrity
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

Open http://localhost:8080. To self-host, publish `public/` on any static HTTPS host, or run `PHYSIDE_SITE_ADDRESS=hardware.example.org caddy run --config ./Caddyfile`.

## Read in

- [README.md](README.md): running, hosting, hardware release and render refresh.
- [public/static/designs/hwr-spec.md](public/static/designs/hwr-spec.md): the Hardware Repository package format.
- [hardware/small-drone-v0.1/](hardware/small-drone-v0.1/): Franklin assembly, STEP, DXF, STL, harness and manufacturing files.
- `scripts/`: `check-site.py` plus the render scripts (`render-hwr.py`, `update-hwr-renders.py`, `export-hwr-scenes.py`), which need a Franklin environment.

Settled: Small Drone v0.1 is a published prototype with `physical_validation: false`. Open: the other roadmap packages in this repository are v0.1 concept drafts, and nothing here has been flight-validated. The live [Hardware Repository](https://physide.org/designs) carries later revisions, including the Small Drone v0.3 flight design.

## Good first tasks

1. Build or partly build Small Drone v0.1 and report what matched the files and what did not (fit, mass, BOM gaps). Physical feedback is the most valuable contribution.
2. Add a new package to the catalog following `hwr-spec.md`, then rerun `scripts/check-site.py`.
3. Improve the Drones configurator on phones and small screens.
4. Accessibility pass on the site pages (labels, contrast, keyboard navigation).
5. Extend `scripts/check-site.py` to catch a class of broken link or catalog error it misses today.

## How to contribute

1. Create a branch from `main` (for example `fix/short-description`).
2. Keep each change small and focused on one thing.
3. Run the checks listed above before you push.
4. Open a pull request against `main` on [DMSI Git](https://git.dmsinstitute.org/DMSI) and describe what changed and how you checked it.
5. Run `python3 scripts/check-site.py` before every pull request. For hardware changes, keep the SHA-256-addressed packages consistent and do not claim validation you have not measured.

## Who to ask

David (DMSI). Open an issue on DMSI Git for questions, or mention it in your pull request.
