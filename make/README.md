# PhysIDE Make

One part per request. Customers can size an organizer, tray or spacer, inspect its 3D model, and choose a ZIP download or a US print order. Custom briefs and photos go to the shop for a manually prepared STL. The shop reviews every request before payment.

## Try it locally

From this directory with Python 3.12 and uv installed, run

```sh
uv venv --python 3.12
uv pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python local.py
```

Open http://127.0.0.1:8070/make/ and try “Organizer 150 x 90 x 30 mm with 3 compartments”. Click the dimensions button. The parser accepts width × depth × height in mm, cm or inches, all in the same unit. A spacer uses outside diameter × bore × height. Confirm the fields, submit and bookmark the resulting private URL. In a second terminal run the shop commands below. Checkout stays offline until Stripe is configured.

For optional image assistance set MAKE_VISION_MODEL to an installed vision model served at http://127.0.0.1:11434/v1/chat/completions with JSON output. Restart the API. The extra button sends the description and a resized image to that service. Model output is restricted to supported shape fields. Always compare the dimensions with the drawing. Unusual shapes, photographs without dimensions and custom specifications need a human designer.

## Process an order

Run these examples in this directory as the service user with the same MAKE_DB. Replace 1 with the actual request number.

```sh
source .venv/bin/activate
flask --app app queue
flask --app app shop 1 show
flask --app app shop 1 export
```

Export creates a new private job-1 directory containing available measurements, reference JPEG and part-mm.stl. Keep it outside the public web root. Review intended use, measurements, clearances, orientation, support, strength, finish, shipping cost and color with the buyer. Decline unsuitable requests with `flask --app app shop 1 decline --note "Reason"`. The customer sees approval, decline and shipment notes. Use the contact email for follow-up. The app sends no email. Customers refresh their bookmarked page for updates.

Open the STL in PrusaSlicer with the actual MK4S nozzle, sheet, material and print settings. Inspect the sliced layers and read the filament weight and total time. Alternatively export a trusted single configuration INI from PrusaSlicer with text G-code enabled and post-processing disabled. Run the optional local helper on the machine with PrusaSlicer installed.

```sh
flask --app app slice 1 /private/mk4s-pla.ini
flask --app app shop 1 approve --grams 42.5 --minutes 106 --note "Blue PLA, ships in five business days."
```

The helper writes review files under ~/.local/share/physide-make. It never connects to the printer. For custom designs supply the same reviewed millimeter STL via `--stl /private/custom.stl` to both slice and approve. Use `--executable /path/to/prusa-slicer` for a nonstandard installation. For digital orders omit grams and minutes. Use `--cents 1850` on approval to set the entire final USD charge including shipping. Verify the amount before approving. Approved quotes are locked.

Customers pay on Stripe Checkout. Check the paid session in Stripe for shipping details and any refund or dispute before starting production. A physical purchase includes the files. The print command records a state change. You start the reviewed job on your MK4S separately.

```sh
flask --app app shop 1 sync
flask --app app shop 1 print
flask --app app shop 1 record --note "Measured width 150.1 mm, 43 g, 109 min"
flask --app app shop 1 ship --note "USPS tracking …"
```

If a print fails, use `retry --note "failure and correction"` instead of ship, then use print again. Use show to read the internal log and buyer feedback. Handle labels, refunds, replacements and support manually. Purge removes a review, declined, shipped or delivered request and disables its private link. Remove exported files and backups according to your retention policy.

## Pricing and geometry

Default USD estimates in parts.py assume $6 handling, $6 US shipping, $1.50 per machine hour, PLA at $25/kg or PETG at $30/kg. Preview uses solid volume, 10% filament allowance and a nominal 5 mm³/s plus 10 minutes. Approval uses slicer figures. The default digital package costs $1. These are starting assumptions. Calibrate against real jobs, labor, postage, failures, payment costs and taxes. The 3D preview exposes mesh geometry to the browser. The payment gate protects the packaged STL and records, not exclusive access to the shape.

The shop reserves space inside the MK4S envelope by limiting extents to 240 × 200 × 210 mm. Generated boxes use 2 mm walls and floors. Mesh checks cover one closed volume, size and consistent orientation. Slicing, tolerance checks, test prints and material suitability still require operator review.

## Host the service

Keep the database on persistent private storage outside public/. Default is ~/.local/share/physide-make/orders.sqlite3. Set MAKE_DB to an absolute path to override. Run the service behind the repository Caddyfile, with Caddy as the trusted edge and no direct public access to Gunicorn. Use a dedicated unprivileged account. Keep private links, uploaded files, database backups, customer content and authorization headers out of logs and source control.

```sh
umask 077
.venv/bin/gunicorn --workers 2 --timeout 60 --bind 127.0.0.1:8071 app:app
```

Run Caddy from the repository root with PHYSIDE_SITE_ADDRESS set to your hostname. For payments set MAKE_ORIGIN to your public HTTPS origin without a path. Inject STRIPE_SECRET_KEY and STRIPE_WEBHOOK_SECRET into the backend through your secret manager. Register /api/make/webhook for checkout.session.completed and checkout.session.expired. Use a separate database and Stripe test keys first. Verify both fulfillment paths, cancellation, expiration and webhook delivery before using live keys. Sync retrieves a checkout if notification delivery failed. Card checkout collects US shipping addresses for physical parts. The operator can see the Checkout session ID with show.

Before launch, set shop terms, refund and privacy policies, tax handling, shipment coverage and real prices. Automatic tax calculation and shipping label purchase are outside this pilot. Monitor disk use and request rates. The app limits requests and AI extractions to ten each per IP per hour and accepts a maximum body of 5 MiB. Restrict access to the optional inference service and bound compute at the proxy. Back up SQLite with its online backup facility and test restoration.
