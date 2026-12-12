"""End-to-end unit and API tests for Bangladesh Student Performance Analysis."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import create_app
from backend.config import CHARTS_DIR, PROCESSED_DATA_FILE, RAW_DATA_FILE, REPORTS_DIR
from backend.modules import run_full_pipeline
from backend.modules.data_cleaning import clean_dataset
from backend.modules.data_loader import inspect_dataset, load_csv
from backend.modules.data_transformation import transform_dataset
from backend.modules.data_validation import validate_cleaned_data


class TestBangladeshStudentPipeline(unittest.TestCase):
    """Verify data loading, cleaning, transformation, EDA, visualization, and Flask API."""

    def test_raw_csv_has_10_records_and_14_columns(self):
        df = load_csv(RAW_DATA_FILE)
        self.assertEqual(df.shape, (10, 14))
        info = inspect_dataset(df)
        self.assertEqual(info["shape"]["rows"], 10)
        self.assertEqual(info["shape"]["columns"], 14)

    def test_cleaning_handles_duplicates_outliers_and_nulls(self):
        df = load_csv(RAW_DATA_FILE)
        # Inject duplicate row, duplicate Student_ID, and out-of-range attendance
        extra = df.iloc[[0]].copy()
        dup_id_row = df.iloc[[1]].copy()
        dup_id_row["Attendance"] = 140.0
        dirty_df = pd.concat([df, extra, dup_id_row], ignore_index=True)

        cleaned, report = clean_dataset(dirty_df)
        self.assertEqual(report["duplicate_records_before"], 1)
        self.assertGreaterEqual(report["duplicate_student_ids_before"]["count"], 1)
        self.assertEqual(len(cleaned), 10)
        self.assertEqual(sum(report["nulls_after"].values()), 0)

    def test_transformation_and_validation(self):
        raw_df = load_csv(RAW_DATA_FILE)
        cleaned_df, _ = clean_dataset(raw_df)
        transformed_df, log = transform_dataset(cleaned_df)
        validation = validate_cleaned_data(transformed_df)

        self.assertTrue(validation["passed"], msg=validation["errors"])
        self.assertIn("GPA_Improvement", transformed_df.columns)
        self.assertIn("Performance_Tier", transformed_df.columns)
        self.assertEqual(set(transformed_df["Gender"].unique()), {"Male", "Female"})
        self.assertEqual(set(transformed_df["School_Type"].unique()), {"Public", "Private"})
        self.assertGreater(len(log["derived_columns"]), 0)

    def test_full_pipeline_generates_14_charts_and_reports(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            payload = run_full_pipeline(
                csv_path=RAW_DATA_FILE,
                processed_path=tmp_path / "cleaned.csv",
                charts_dir=tmp_path / "charts",
                reports_dir=tmp_path / "reports",
            )
            self.assertEqual(payload["eda"]["kpis"]["total_students"], 10)
            self.assertEqual(len(payload["insights"]), 12)
            self.assertEqual(len(payload["charts"]), 14)
            for chart in payload["charts"]:
                self.assertTrue((tmp_path / "charts" / chart["filename"]).is_file())
            self.assertTrue(Path(payload["reports"]["markdown_report"]).is_file())
            self.assertTrue(Path(payload["reports"]["json_report"]).is_file())

    def test_flask_api_endpoints(self):
        app = create_app(run_pipeline_on_startup=True)
        client = app.test_client()

        health = client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

        summary = client.get("/api/summary")
        self.assertEqual(summary.status_code, 200)
        summary_json = summary.get_json()
        self.assertEqual(summary_json["kpis"]["total_students"], 10)
        self.assertTrue(summary_json["validation_report"]["passed"])

        charts = client.get("/api/charts")
        self.assertEqual(charts.status_code, 200)
        charts_json = charts.get_json()
        self.assertEqual(charts_json["count"], 14)

        first_chart_url = charts_json["charts"][0]["url"]
        chart_img = client.get(first_chart_url)
        self.assertEqual(chart_img.status_code, 200)
        self.assertEqual(chart_img.mimetype, "image/png")
        chart_img.close()

        insights = client.get("/api/insights")
        self.assertEqual(insights.status_code, 200)
        self.assertEqual(len(insights.get_json()["insights"]), 12)

        filtered = client.get("/api/data?school_type=Private")
        self.assertEqual(filtered.status_code, 200)
        self.assertTrue(all(r["School_Type"] == "Private" for r in filtered.get_json()["records"]))

        dashboard = client.get("/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Total Students", dashboard.data)

        self.assertTrue(PROCESSED_DATA_FILE.is_file())
        self.assertEqual(len(list(CHARTS_DIR.glob("*.png"))), 14)
        self.assertTrue((REPORTS_DIR / "student_performance_report.md").is_file())


if __name__ == "__main__":
    unittest.main()
