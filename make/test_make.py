import base64
import hashlib
import hmac
import io
import json
import time
import zipfile
from types import SimpleNamespace

import pytest
import stripe
from PIL import Image

from app import app, db, read_mesh
from parts import model

BASE = "/api/make/"
PART = {
    "kind": "organizer",
    "x": "150",
    "y": "90",
    "z": "30",
    "cells": "3",
    "material": "PLA",
    "option": "print",
    "email": "test@example.org",
}


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "DB", tmp_path / "private" / "test.sqlite3")
    app.config.update(
        TESTING=True,
        KEY="sk_test_example",
        HOOK="whsec_test",
        ORIGIN="https://example.org",
    )
    return app.test_client()


def post(client, path, data=None, token=""):
    return client.post(
        BASE + path,
        data=data,
        headers={"X-Make": "1", "Authorization": "Bearer " + token},
    )


def create(client, **kwargs):
    response = post(client, "orders", PART | kwargs)
    assert response.status_code == 201, response.data
    return response.json["token"]


def get(client, token, path="order"):
    return client.get(BASE + path, headers={"Authorization": "Bearer " + token})


def shop(*args, success=True):
    result = app.test_cli_runner().invoke(args=["shop", "1", *args])
    assert (result.exit_code == 0) == success, (result.output, result.exception)
    return result.output


@pytest.mark.parametrize("kind", ["tray", "organizer", "spacer"])
def test_geometry(client, kind):
    values = PART | {"kind": kind}
    result = post(client, "preview", values).json
    assert base64.b64decode(result["model"])[:4] == b"glTF"
    _spec, mesh = model(values)
    assert mesh.is_volume
    if kind == "tray":
        assert mesh.volume == pytest.approx(150 * 90 * 30 - 146 * 86 * 28)
    assert read_mesh(mesh.export(file_type="stl")).is_volume
    assert result["pricing"]["cents"] > 1200


@pytest.mark.parametrize(
    "bad",
    [
        {"x": "nan"},
        {"z": "-1"},
        {"x": "241"},
        {"cells": "1.2"},
        {"kind": "spacer", "y": "149"},
        {"kind": "spacer", "x": "210"},
        {"material": "other"},
        {"option": "gift"},
        {"kind": "custom", "brief": ""},
    ],
)
def test_invalid(client, bad):
    assert post(client, "orders", PART | bad).status_code == 400


def test_private(client):
    assert client.post(BASE + "orders", data=PART).status_code == 403
    token = create(client)
    other = create(client, x="100")
    assert get(client, other).json["id"] != get(client, token).json["id"]
    assert get(client, token + "x").status_code == 404
    assert get(client, token, "download").status_code == 403
    assert post(client, "checkout", token=token).status_code == 409
    assert post(client, "feedback", {"feedback": "x"}, token).status_code == 409
    assert "email" not in get(client, token).json
    shop("approve", success=False)
    shop("decline", "--note", "Outside shop limits")
    assert get(client, token).json["state"] == "declined"
    shop("approve", success=False)


def test_custom(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert (
        post(
            client, "orders", PART | {"photo": (io.BytesIO(b"fake"), "bad.png")}
        ).status_code
        == 400
    )
    image = io.BytesIO()
    Image.new("RGB", (80, 80)).save(image, "JPEG", exif=b"Exif\x00\x00secret")
    image.seek(0)
    token = create(
        client, kind="custom", brief="A small open box", photo=(image, "../abc.jpg")
    )
    assert get(client, token).json["model"] is None
    shop("export")
    assert b"secret" not in (tmp_path / "job-1/reference.jpg").read_bytes()
    shop("approve", "--grams", "10", "--minutes", "30", success=False)
    model(PART)[1].export("test.stl")
    shop(
        "approve",
        "--grams",
        "10",
        "--minutes",
        "30",
        "--stl",
        "test.stl",
        "--cents",
        "1800",
    )
    status = get(client, token).json
    assert status["model"] and status["pricing"]["cents"] == 1800


def event(client, details, valid=True):
    body = json.dumps(
        {
            "object": "event",
            "type": "checkout.session.completed",
            "data": {"object": details},
        }
    )
    stamp = int(time.time())
    sig = hmac.new(
        b"whsec_test", f"{stamp}.{body}".encode(), hashlib.sha256
    ).hexdigest()
    return client.post(
        BASE + "webhook",
        data=body,
        headers={"Stripe-Signature": f"t={stamp},v1={sig}" if valid else "fake"},
    )


@pytest.mark.parametrize("option", ["file", "print"])
def test_fulfillment(client, monkeypatch, option):
    token = create(client, option=option, cents="1")
    shop("approve", "--grams", "25", "--minutes", "80")
    shop("print", success=False)
    mock = SimpleNamespace(
        id="cs_test", url="https://checkout.stripe.com/example", status="open"
    )
    calls = []

    def checkout(**kwargs):
        calls.append(kwargs)
        return mock

    monkeypatch.setattr(stripe.checkout.Session, "create", checkout)
    monkeypatch.setattr(stripe.checkout.Session, "retrieve", lambda *a, **kw: mock)
    for _ in range(2):
        assert post(client, "checkout", token=token).json["url"] == mock.url
    assert len(calls) == 1
    assert ("shipping_address_collection" in calls[0]) == (option == "print")
    total = calls[0]["line_items"][0]["price_data"]["unit_amount"]
    assert total == (100 if option == "file" else 1462)
    details = {
        "id": mock.id,
        "status": "complete",
        "payment_status": "paid",
        "amount_total": total,
        "currency": "usd",
        "client_reference_id": "1",
    }
    assert event(client, details, False).status_code == 400
    for bad in [
        {"payment_status": "unpaid"},
        {"amount_total": 1},
        {"id": "other"},
        {"currency": "eur"},
        {"client_reference_id": "2"},
    ]:
        assert event(client, details | bad).status_code == 204
        assert get(client, token, "download").status_code == 403
    assert event(client, details).status_code == 204
    if option == "print":
        shop("print")
        shop("retry", "--note", "First layer failed")
        shop("print")
        shop("record", "--note", "Measured 150.2 mm")
        shop("ship", "--note", "Tracking 123")
    assert event(client, details).status_code == 204
    assert get(client, token).json["state"] == (
        "delivered" if option == "file" else "shipped"
    )
    with zipfile.ZipFile(io.BytesIO(get(client, token, "download").data)) as package:
        assert read_mesh(package.read("part-mm.stl")).is_volume
    assert post(client, "feedback", {"feedback": "Fits"}, token).status_code == 200
    with app.app_context():
        assert db().execute("SELECT feedback FROM jobs").fetchone()[0] == "Fits"


def test_local_site(client):
    # The local routes are registered on a fresh app by the development entrypoint.
    import subprocess
    import sys

    subprocess.run(
        [
            sys.executable,
            "-c",
            "from local import app; c=app.test_client(); assert all(c.get(p).status_code==200 for p in ['/', '/make/', '/make/make.js', '/make/make.css'])",
        ],
        check=True,
    )


def test_limits_and_disabled_checkout(client):
    app.config["KEY"] = ""
    token = create(client)
    shop("approve", "--grams", "12", "--minutes", "50")
    assert post(client, "checkout", token=token).status_code == 503
    for _ in range(9):
        create(client)
    assert post(client, "orders", PART).status_code == 429


def test_slice(tmp_path, monkeypatch):
    from slicing import slice_part, stats

    config = tmp_path / "custom.ini"
    config.write_text("printer_model = MK4S\nfilament_type = PLA\nbinary_gcode = 0\n")
    folder = tmp_path / "work"

    def run(args, check, timeout):
        assert "--export-gcode" in args and check and timeout
        (folder / "review.gcode").write_text(
            "; filament used [g] = 24.35\n; estimated printing time (normal mode) = 1h 18m 8s\n"
        )

    monkeypatch.setattr("subprocess.run", run)
    with pytest.raises(ValueError):
        slice_part(b"mesh", "PETG", config, folder, "prusa-slicer")
    with pytest.raises(ValueError):
        stats("; missing results")
    assert slice_part(b"mesh", "PLA", config, folder, "prusa-slicer") == (24.35, 79)
    assert (folder / "part-mm.stl").read_bytes() == b"mesh"


def test_assist(client, monkeypatch):
    monkeypatch.delenv("MAKE_VISION_MODEL", raising=False)
    assert post(client, "assist").status_code == 404
    monkeypatch.setenv("MAKE_VISION_MODEL", "fixture")
    fields = {"kind": "tray", "x": 100, "y": 80, "z": 20, "price": 1}

    def local(url, **kwargs):
        assert url.startswith("http://127.0.0.1:")
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": json.dumps(fields)}}]},
        )

    monkeypatch.setattr("requests.post", local)
    response = post(client, "assist", {"brief": "a tray 100x80x20 mm"})
    assert response.json["x"] == 100 and "price" not in response.json
    fields["x"] = 500
    assert post(client, "assist", {"brief": "oversize"}).status_code == 400
