"""
app.py
------
This is the file you RUN. It starts a small local web server (Flask) that:

  1. Serves a webpage (templates/index.html) at http://127.0.0.1:5000
  2. Exposes /api/vulnerabilities  -> returns the last saved scan results (JSON)
  3. Exposes /api/refresh (POST)   -> runs scraper.py's run_scan() again,
                                       fetching fresh data from NVD + CISA KEV

Start it with:
    python app.py

Then open your browser at:
    http://127.0.0.1:5000
"""

import os
import json
from flask import Flask, jsonify, render_template

import config
import scraper

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/vulnerabilities", methods=["GET"])
def get_vulnerabilities():
    if not os.path.exists(config.OUTPUT_FILE):
        return jsonify({
            "generated_at": None,
            "total_results": 0,
            "vulnerabilities": [],
            "message": "No data yet. Click 'Run Scan' to fetch vulnerabilities."
        })

    with open(config.OUTPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data)


@app.route("/api/refresh", methods=["POST"])
def refresh():
    """
    Triggers a fresh scan. This can take 1-3 minutes depending on how many
    OEMs are configured and whether you have an NVD API key (see README).
    """
    try:
        data = scraper.run_scan()
        return jsonify(data)
    except Exception as exc:  # keep the app alive even if a scan fails
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    # debug=True auto-reloads the server when you edit code — great while learning.
    # Turn it off (debug=False) before you consider this "production ready".
    app.run(host="127.0.0.1", port=5000, debug=True)
