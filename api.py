"""Flask REST API routes for Bangladesh Student Performance Analysis."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, current_app, jsonify, request, send_from_directory

from backend.config import CHARTS_DIR, PROCESSED_DATA_FILE, REPORTS_DIR
from backend.modules import run_full_pipeline

api_bp = Blueprint("api", __name__)


def get_pipeline_state() -> dict[str, Any]:
    """Return cached pipeline results, computing on first request if needed."""
    state = current_app.config.get("PIPELINE_STATE")
    if state is None:
        state = run_full_pipeline(
            processed_path=current_app.config.get("PROCESSED_DATA_FILE", PROCESSED_DATA_FILE),
            charts_dir=current_app.config.get("CHARTS_DIR", CHARTS_DIR),
            reports_dir=current_app.config.get("REPORTS_DIR", REPORTS_DIR),
        )
        current_app.config["PIPELINE_STATE"] = state
    return state


@api_bp.get("/api/health")
def health_check():
    """Return service health status."""
    return jsonify({"status": "ok", "service": "Bangladesh Student Performance Analysis"})


@api_bp.get("/api/summary")
def get_summary():
    """Return KPIs and data quality/cleaning/transformation/validation summaries."""
    state = get_pipeline_state()
    return jsonify(
        {
            "kpis": state["eda"]["kpis"],
            "understanding": {
                "shape": state["understanding"]["shape"],
                "columns": state["understanding"]["columns"],
                "dtypes": state["understanding"]["dtypes"],
                "column_groups": state["understanding"]["column_groups"],
            },
            "cleaning_report": state["cleaning_report"],
            "transformation_log": state["transformation_log"],
            "validation_report": state["validation_report"],
        }
    )


@api_bp.get("/api/eda")
def get_eda():
    """Return full exploratory data analysis distributions and correlations."""
    state = get_pipeline_state()
    return jsonify(
        {
            "eda": state["eda"],
            "analysis": state["analysis"],
        }
    )


@api_bp.get("/api/charts")
def get_charts():
    """Return list of generated visualization metadata and URLs."""
    state = get_pipeline_state()
    charts = [
        {**chart, "url": f"/outputs/charts/{chart['filename']}"}
        for chart in state["charts"]
    ]
    return jsonify({"count": len(charts), "charts": charts})


@api_bp.get("/api/insights")
def get_insights():
    """Return answers to all 12 Milestone 5 EDA questions and segment insights."""
    state = get_pipeline_state()
    return jsonify(
        {
            "insights": state["insights"],
            "segments": state["analysis"]["segments"],
        }
    )


@api_bp.get("/api/data")
def get_records():
    """Return cleaned and transformed student records with optional query filtering."""
    state = get_pipeline_state()
    records = state["records"]

    district = request.args.get("district", "").strip().lower()
    school_type = request.args.get("school_type", "").strip().lower()
    gender = request.args.get("gender", "").strip().lower()

    if district:
        records = [r for r in records if str(r.get("District", "")).lower() == district]
    if school_type:
        records = [r for r in records if str(r.get("School_Type", "")).lower() == school_type]
    if gender:
        records = [r for r in records if str(r.get("Gender", "")).lower() == gender]

    return jsonify({"count": len(records), "records": records})


@api_bp.post("/api/pipeline/run")
def trigger_pipeline():
    """Re-run the analytics pipeline and refresh cached state."""
    state = run_full_pipeline(
        processed_path=current_app.config.get("PROCESSED_DATA_FILE", PROCESSED_DATA_FILE),
        charts_dir=current_app.config.get("CHARTS_DIR", CHARTS_DIR),
        reports_dir=current_app.config.get("REPORTS_DIR", REPORTS_DIR),
    )
    current_app.config["PIPELINE_STATE"] = state
    return jsonify(
        {
            "status": "completed",
            "kpis": state["eda"]["kpis"],
            "charts_generated": len(state["charts"]),
            "validation_passed": state["validation_report"]["passed"],
        }
    )


@api_bp.get("/outputs/charts/<path:filename>")
def serve_chart(filename: str):
    """Serve generated chart images from outputs/charts/."""
    charts_dir = current_app.config.get("CHARTS_DIR", CHARTS_DIR)
    return send_from_directory(charts_dir, filename)
