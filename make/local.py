"""Single-process development site. Production uses Caddy and Gunicorn."""

from pathlib import Path

from flask import send_from_directory

from app import app

PUBLIC = Path(__file__).resolve().parents[1] / "public"


@app.get("/")
@app.get("/<path:path>")
def website(path=""):
    return send_from_directory(
        PUBLIC, path + "index.html" if not path or path.endswith("/") else path
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8070)
