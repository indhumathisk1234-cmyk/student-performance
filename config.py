"""Configuration paths and domain constants for Bangladesh Student Performance Analysis."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
TEMPLATE_DIR = FRONTEND_DIR / "templates"
STATIC_DIR = FRONTEND_DIR / "static"

RAW_DATA_DIR = BACKEND_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BACKEND_DIR / "data" / "processed"
RAW_DATA_FILE = RAW_DATA_DIR / "bangladesh_student_performance.csv"
PROCESSED_DATA_FILE = PROCESSED_DATA_DIR / "cleaned_student_performance.csv"

OUTPUTS_DIR = BASE_DIR / "outputs"
CHARTS_DIR = OUTPUTS_DIR / "charts"
REPORTS_DIR = OUTPUTS_DIR / "reports"
DOCUMENTATION_DIR = BASE_DIR / "documentation"

EXPECTED_COLUMNS = [
    "Student_ID",
    "Age",
    "Gender",
    "District",
    "School_Type",
    "Study_Hours",
    "Attendance",
    "Parent_Education",
    "Family_Income",
    "Internet_Access",
    "Private_Tuition",
    "Previous_GPA",
    "SSC_Result",
    "HSC_Result",
]

NUMERIC_BOUNDS = {
    "Age": (14, 25),
    "Study_Hours": (0.0, 16.0),
    "Attendance": (0.0, 100.0),
    "Family_Income": (0.0, 1_000_000.0),
    "Previous_GPA": (0.0, 5.0),
    "SSC_Result": (0.0, 5.0),
    "HSC_Result": (0.0, 5.0),
}
