"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = os.environ.get(
    "NAMA_KELOMPOK",
    "Kelompok FoodGo (Davin, Nazriel, Gevin, Yoga)",
)


@app.route("/")
def index():
    now = datetime.datetime.now(datetime.timezone.utc).astimezone()
    return (
        f"<h1>FoodGo PaaS Demo</h1>"
        f"<p><strong>Kelompok:</strong> {NAMA_KELOMPOK}</p>"
        f"<p><strong>Waktu Server:</strong> {now.strftime('%Y-%m-%d %H:%M:%S %Z')}</p>"
        f"<p>Cek status layanan di <a href='/health'>/health</a></p>"
    )


@app.route("/health")
def health():
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return jsonify({
        "status": "ok",
        "service": "foodgo-paas-app",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": now,
    })


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
