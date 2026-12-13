"""PhysIDE Make. Public API and local-only shop commands."""

import hashlib
import io
import json
import os
import re
import secrets
import sqlite3
import time
import zipfile
from pathlib import Path

import click
import stripe
import trimesh
from flask import Flask, abort, g, jsonify, request, send_file
from PIL import Image, ImageOps
from werkzeug.exceptions import HTTPException

from parts import MATERIAL, inspect, model, number, preview, quote

app = Flask(__name__, static_folder=None)
app.config.update(
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,
    DB=Path(
        os.getenv(
            "MAKE_DB", str(Path.home() / ".local/share/physide-make/orders.sqlite3")
        )
    ),
    ORIGIN=os.getenv("MAKE_ORIGIN", "").rstrip("/"),
    KEY=os.getenv("STRIPE_SECRET_KEY", ""),
    HOOK=os.getenv("STRIPE_WEBHOOK_SECRET", ""),
)
API = "/api/make"
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs(
 id INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT UNIQUE, created TEXT DEFAULT CURRENT_TIMESTAMP,
 email TEXT, brief TEXT, photo BLOB, spec TEXT, pricing TEXT, stl BLOB,
 state TEXT DEFAULT 'review', note TEXT DEFAULT '', session TEXT UNIQUE, attempt INTEGER DEFAULT 0,
 feedback TEXT DEFAULT '', log TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS limits(bucket TEXT PRIMARY KEY, expires INTEGER, hits INTEGER);
"""


def db():
    if "db" not in g:
        path = Path(app.config["DB"]).resolve()
        if path.is_relative_to(Path(__file__).resolve().parents[1] / "public"):
            raise RuntimeError("Use a private database path")
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600, exist_ok=True)
        g.db = sqlite3.connect(path, timeout=10)
        g.db.row_factory = sqlite3.Row
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()


@app.errorhandler(HTTPException)
def error(e):
    return jsonify(error=e.description), e.code


@app.errorhandler(ValueError)
def invalid(e):
    return jsonify(error=str(e)), 400


@app.errorhandler(stripe.StripeError)
def payment_error(e):
    return jsonify(error="Payment service unavailable. Please try again."), 502


@app.after_request
def private(response):
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.before_request
def throttle():
    if request.endpoint == "webhook":
        return
    if request.method == "POST" and request.headers.get("X-Make") != "1":
        abort(403)
    now = int(time.time())
    span, limit = (3600, 10) if request.endpoint in ("create", "assist") else (60, 90)
    ip = request.headers.get("X-Real-IP", request.remote_addr)
    key = hashlib.sha256(f"{ip}:{request.endpoint}:{now // span}".encode()).hexdigest()
    with db() as conn:
        conn.execute("DELETE FROM limits WHERE expires<=?", (now,))
        hits = conn.execute(
            "INSERT INTO limits VALUES(?,?,1) ON CONFLICT(bucket) DO UPDATE SET hits=hits+1 RETURNING hits",
            (key, now + span),
        ).fetchone()[0]
    if hits > limit:
        abort(429)


def photo():
    upload = request.files.get("photo")
    if not upload:
        return None
    try:
        with Image.open(upload.stream, formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 20000000:
                raise ValueError()
            image.thumbnail((1600, 1600))
            out = io.BytesIO()
            clean = ImageOps.exif_transpose(image).convert("RGB")
            clean.info.clear()
            clean.save(out, "JPEG", quality=88)
            return out.getvalue()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise ValueError("Use a JPEG, PNG or WebP image under 20 megapixels.")


def design(form):
    material, option = form.get("material"), form.get("option")
    if form.get("kind") == "custom":
        if material not in MATERIAL or option not in ("file", "print"):
            abort(400)
        return {"kind": "custom"}, {"material": material, "option": option}, None
    spec, mesh = model(form)
    inspect(mesh)
    return spec, quote(mesh, material, option), mesh


@app.post(API + "/preview")
def estimate():
    spec, pricing, mesh = design(request.form)
    return jsonify(
        spec=spec, pricing=pricing, model=preview(mesh) if mesh is not None else None
    )


@app.post(API + "/orders")
def create():
    f = request.form
    email = f.get("email", "").strip()
    brief = f.get("brief", "").strip()
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a contact email.")
    if len(brief) > 2000 or (f.get("kind") == "custom" and len(brief) < 10):
        raise ValueError("Describe your part in 10–2,000 characters.")
    spec, pricing, mesh = design(f)
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute(
            "INSERT INTO jobs(token,email,brief,photo,spec,pricing,stl) VALUES(?,?,?,?,?,?,?)",
            (
                hashlib.sha256(token.encode()).hexdigest(),
                email,
                brief,
                photo(),
                json.dumps(spec),
                json.dumps(pricing),
                mesh.export(file_type="stl") if mesh is not None else None,
            ),
        )
    return jsonify(token=token), 201


def job():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    row = (
        db()
        .execute(
            "SELECT * FROM jobs WHERE token=?",
            (hashlib.sha256(token.encode()).hexdigest(),),
        )
        .fetchone()
    )
    if not row:
        abort(404)
    return row


def read_mesh(data):
    return inspect(trimesh.load(io.BytesIO(data), file_type="stl"))


def enabled():
    return bool(
        app.config["KEY"]
        and app.config["HOOK"]
        and app.config["ORIGIN"].startswith("https://")
    )


@app.get(API + "/order")
def status():
    row = job()
    return jsonify(
        id=row["id"],
        state=row["state"],
        pricing=json.loads(row["pricing"]),
        spec=json.loads(row["spec"]),
        note=row["note"],
        feedback=row["feedback"],
        checkout=enabled(),
        model=preview(read_mesh(row["stl"])) if row["stl"] else None,
    )


@app.post(API + "/feedback")
def feedback():
    row = job()
    if row["state"] not in ("shipped", "delivered"):
        abort(409)
    message = request.form.get("feedback", "").strip()
    if not 1 <= len(message) <= 2000:
        abort(400)
    with db() as conn:
        conn.execute("UPDATE jobs SET feedback=? WHERE id=?", (message, row["id"]))
    return jsonify(saved=True)


@app.get(API + "/download")
def download():
    row = job()
    if row["state"] not in ("paid", "printing", "shipped", "delivered"):
        abort(403)
    package = io.BytesIO()
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("part-mm.stl", row["stl"])
        archive.writestr("spec.json", row["spec"])
        archive.writestr("quote.json", row["pricing"])
        archive.writestr(
            "README.txt",
            "Units: millimeters. Checked for closed volume and MK4S envelope. Review fit, orientation and slicing before printing. No physical testing implied.",
        )
    package.seek(0)
    return send_file(package, download_name=f"make-{row['id']}.zip", as_attachment=True)


def reconcile(session):
    with db() as conn:
        row = conn.execute(
            "SELECT * FROM jobs WHERE session=? AND state='approved'", (session["id"],)
        ).fetchone()
        if not row:
            return
        pricing = json.loads(row["pricing"])
        if session["status"] == "expired":
            conn.execute(
                "UPDATE jobs SET session=NULL,attempt=attempt+1 WHERE id=? AND session=?",
                (row["id"], session["id"]),
            )
        elif (
            session["payment_status"] == "paid"
            and session["status"] == "complete"
            and session["amount_total"] == pricing["cents"]
            and session["currency"] == "usd"
            and session["client_reference_id"] == str(row["id"])
        ):
            state = "paid" if pricing["option"] == "print" else "delivered"
            conn.execute(
                "UPDATE jobs SET state=? WHERE id=? AND state='approved' AND session=?",
                (state, row["id"], session["id"]),
            )


@app.post(API + "/checkout")
def checkout():
    if not enabled():
        abort(503, "Checkout is offline.")
    row = job()
    if row["state"] != "approved":
        abort(409)
    key = app.config["KEY"]
    if row["session"]:
        session = stripe.checkout.Session.retrieve(row["session"], api_key=key)
        if session.status == "open":
            return jsonify(url=session.url)
        reconcile(session)
        return jsonify(refresh=True)
    pricing = json.loads(row["pricing"])
    physical = pricing["option"] == "print"
    base = app.config["ORIGIN"] + "/make/"
    session = stripe.checkout.Session.create(
        api_key=key,
        idempotency_key=f"make-{row['token']}-{row['attempt']}",
        mode="payment",
        payment_method_types=["card"],
        client_reference_id=str(row["id"]),
        customer_email=row["email"],
        success_url=base + "?return=1",
        cancel_url=base + "?return=1",
        **(
            {"shipping_address_collection": {"allowed_countries": ["US"]}}
            if physical
            else {}
        ),
        line_items=[
            {
                "quantity": 1,
                "price_data": {
                    "currency": "usd",
                    "unit_amount": pricing["cents"],
                    "product_data": {
                        "name": f"PhysIDE #{row['id']} · "
                        + (
                            "Printed part and US shipping"
                            if physical
                            else "STL package"
                        )
                    },
                },
            }
        ],
    )
    with db() as conn:
        if not conn.execute(
            "UPDATE jobs SET session=? WHERE id=? AND state='approved' AND attempt=? AND (session IS NULL OR session=?)",
            (session.id, row["id"], row["attempt"], session.id),
        ).rowcount:
            abort(409)
    return jsonify(url=session.url)


@app.post(API + "/webhook")
def webhook():
    if not enabled():
        abort(503)
    try:
        event = stripe.Webhook.construct_event(
            request.get_data(),
            request.headers.get("Stripe-Signature", ""),
            app.config["HOOK"],
        )
    except (ValueError, stripe.SignatureVerificationError):
        abort(400)
    if event["type"] in ("checkout.session.completed", "checkout.session.expired"):
        reconcile(event["data"]["object"])
    return "", 204


@app.cli.command("queue")
def queue():
    """List requests without exposing contact information."""
    for row in db().execute(
        "SELECT id,created,state,spec,pricing,feedback FROM jobs ORDER BY id DESC"
    ):
        click.echo(
            f"{row['id']:5} {row['created']} {row['state']:10} {json.loads(row['spec'])['kind']} {json.loads(row['pricing'])['option']} {'feedback' if row['feedback'] else ''}"
        )


@app.cli.command("shop")
@click.argument("order", type=int)
@click.argument(
    "action",
    type=click.Choice(
        [
            "show",
            "export",
            "approve",
            "decline",
            "sync",
            "print",
            "retry",
            "ship",
            "record",
            "purge",
        ]
    ),
)
@click.option("--stl", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--grams", type=float)
@click.option("--minutes", type=float)
@click.option("--cents", type=click.IntRange(50, 1000000))
@click.option("--note", default="")
def shop(order, action, stl, grams, minutes, cents, note):
    """Review and fulfill one job locally. Notes on approve, decline and ship are public to the buyer."""
    conn = db()
    row = conn.execute("SELECT * FROM jobs WHERE id=?", (order,)).fetchone()
    if not row:
        raise click.ClickException("Unknown request")
    pricing = json.loads(row["pricing"])
    state = row["state"]
    if action == "show":
        click.echo(
            json.dumps(
                {
                    k: row[k]
                    for k in dict(row)
                    if k not in ("token", "photo", "stl", "attempt")
                },
                indent=2,
            )
        )
        return
    if action == "export":
        target = Path(f"job-{order}")
        if target.resolve().is_relative_to(
            Path(__file__).resolve().parents[1] / "public"
        ):
            raise click.ClickException("Use a private working directory.")
        target.mkdir(mode=0o700)
        for field, name in [("photo", "reference.jpg"), ("stl", "part-mm.stl")]:
            if row[field]:
                (target / name).write_bytes(row[field])
        (target / "spec.json").write_text(row["spec"])
        click.echo(str(target.resolve()))
        return
    if action == "sync":
        if not row["session"]:
            raise click.ClickException("No checkout yet")
        reconcile(
            stripe.checkout.Session.retrieve(row["session"], api_key=app.config["KEY"])
        )
        return
    allowed = {
        "approve": ["review"],
        "decline": ["review"],
        "print": ["paid"],
        "retry": ["printing"],
        "ship": ["printing"],
        "record": ["paid", "printing", "shipped", "delivered"],
        "purge": ["declined", "review", "shipped", "delivered"],
    }
    if state not in allowed[action]:
        raise click.ClickException(f"Cannot {action} from {state}")
    if action in ("decline", "ship", "record", "retry") and not note.strip():
        raise click.ClickException(
            "Supply --note with the reason, tracking details or measurements"
        )
    if action == "purge":
        click.confirm(
            "Permanently remove this request and disable its downloads?", abort=True
        )
        with conn:
            conn.execute("DELETE FROM jobs WHERE id=? AND state=?", (order, state))
        return
    data = row["stl"]
    if action == "approve":
        try:
            if stl:
                if (
                    json.loads(row["spec"])["kind"] != "custom"
                    or stl.stat().st_size > 10000000
                ):
                    raise ValueError(
                        "Only custom requests take a shop STL up to 10 MB."
                    )
                data = read_mesh(stl.read_bytes()).export(file_type="stl")
            if not data:
                raise ValueError("Supply the finished design with --stl.")
            mesh = read_mesh(data)
            if pricing["option"] == "print":
                grams = number(grams, 0.01, 5000, "PrusaSlicer --grams")
                minutes = number(minutes, 1, 10000, "PrusaSlicer --minutes")
            else:
                grams = minutes = None
            pricing = quote(
                mesh, pricing["material"], pricing["option"], grams, minutes
            )
            if cents:
                pricing["cents"] = cents
            click.echo(json.dumps(pricing))
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
    target = {
        "approve": "approved",
        "decline": "declined",
        "print": "printing",
        "retry": "paid",
        "ship": "shipped",
        "record": state,
    }[action]
    log = json.dumps([int(time.time()), action, note]) + "\n"
    with conn:
        if not conn.execute(
            "UPDATE jobs SET state=?,pricing=?,stl=?,note=?,log=log||? WHERE id=? AND state=?",
            (
                target,
                json.dumps(pricing),
                data,
                note if action in ("approve", "decline", "ship") else row["note"],
                log,
                order,
                state,
            ),
        ).rowcount:
            raise click.ClickException("State changed. Reload this job.")
    click.echo(target)


@app.cli.command("slice")
@click.argument("order", type=int)
@click.argument("profile", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--executable", default="prusa-slicer")
@click.option("--stl", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def slice_job(order, profile, executable, stl):
    """Estimate a print using a trusted local MK4S profile in a private directory."""
    from subprocess import SubprocessError

    from slicing import slice_part

    row = (
        db()
        .execute("SELECT * FROM jobs WHERE id=? AND state='review'", (order,))
        .fetchone()
    )
    if not row or json.loads(row["pricing"])["option"] != "print":
        raise click.ClickException("Choose a physical request waiting for review.")
    folder = (
        Path.home()
        / ".local/share/physide-make"
        / f"job-{order}-{secrets.token_hex(4)}"
    )
    folder.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        data = row["stl"]
        if stl and not data and stl.stat().st_size <= 10000000:
            data = read_mesh(stl.read_bytes()).export(file_type="stl")
        elif stl or not data:
            raise ValueError("Supply --stl only for a custom part, up to 10 MB.")
        click.echo(f"Review files in {folder}")
        grams, minutes = slice_part(
            data, json.loads(row["pricing"])["material"], profile, folder, executable
        )
        click.echo(
            f"Review layers and fit before approval. Estimates: --grams {grams} --minutes {minutes}"
        )
    except (OSError, SubprocessError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc


@app.get(API + "/features")
def features():
    return jsonify(assist=bool(os.getenv("MAKE_VISION_MODEL")))


@app.post(API + "/assist")
def assist():
    from assist import extract

    name = os.getenv("MAKE_VISION_MODEL")
    if not name:
        abort(404)
    brief = request.form.get("brief", "").strip()
    image = photo()
    if len(brief) > 2000 or (not brief and not image):
        raise ValueError("Add a description or a dimensioned sketch.")
    return jsonify(extract(name, brief, image))
