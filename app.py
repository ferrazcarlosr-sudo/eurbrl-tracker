import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify
from modules.data_fetcher import get_data
from modules.analyzer import detect_significant_monthly_events
from modules.forecaster import fit_and_forecast
from modules.claude_explainer import explain_all_events

app = Flask(__name__)


def build_chart_payload(force_refresh: bool = False) -> dict:
    df = get_data(force_refresh=force_refresh)

    historical = {
        "dates": [d.strftime("%Y-%m-%d") for d in df.index],
        "rates": [round(float(r), 4) for r in df["rate"]],
    }

    events   = explain_all_events(detect_significant_monthly_events(df))
    forecast = fit_and_forecast(df)

    return {
        "historical":  historical,
        "events":      events,
        "forecast":    forecast,
        "latest_rate": historical["rates"][-1],
        "latest_date": historical["dates"][-1],
    }


@app.route("/")
def index():
    payload = build_chart_payload()
    return render_template("index.html", data=payload)


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    try:
        return jsonify({"status": "ok", "data": build_chart_payload(force_refresh=True)})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/chart-data", methods=["GET"])
def api_chart_data():
    return jsonify(build_chart_payload())


if __name__ == "__main__":
    os.makedirs("data/cache",      exist_ok=True)
    os.makedirs("data/historical", exist_ok=True)
    app.run(debug=True, port=5001)
