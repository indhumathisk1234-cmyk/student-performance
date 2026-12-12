"""Flask application factory and entry point."""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from flask import Flask, render_template

from backend.config import CHARTS_DIR, PROCESSED_DATA_FILE, REPORTS_DIR, STATIC_DIR, TEMPLATE_DIR
from backend.modules import run_full_pipeline
from backend.routes.api import api_bp


def create_app(run_pipeline_on_startup: bool = True) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder=str(TEMPLATE_DIR),
        static_folder=str(STATIC_DIR),
    )
    app.config["CHARTS_DIR"] = CHARTS_DIR
    app.config["REPORTS_DIR"] = REPORTS_DIR
    app.config["PROCESSED_DATA_FILE"] = PROCESSED_DATA_FILE

    if run_pipeline_on_startup:
        app.config["PIPELINE_STATE"] = run_full_pipeline(
            processed_path=PROCESSED_DATA_FILE,
            charts_dir=CHARTS_DIR,
            reports_dir=REPORTS_DIR,
        )

    app.register_blueprint(api_bp)

    @app.get("/")
    def index():
        """Serve the main analytics dashboard."""
        return render_template("index.html")

    return app


if __name__ == "__main__":
    application = create_app(run_pipeline_on_startup=True)
    application.run(host="127.0.0.1", port=5000, debug=False)
