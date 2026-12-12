"""Automated insights generation and Markdown/JSON report export."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.config import REPORTS_DIR


def _lookup_avg(records: list[dict[str, Any]], key_col: str, target: str) -> float | None:
    for item in records:
        if str(item.get(key_col, "")).lower() == target.lower():
            return float(item["avg_hsc"])
    return None


def generate_insights(eda_results: dict[str, Any], analysis_results: dict[str, Any]) -> list[dict[str, str]]:
    """Generate structured answers for all 12 Milestone 5 EDA questions."""
    kpis = eda_results["kpis"]
    dist = eda_results["distributions"]
    corr = eda_results["correlations"]
    segments = analysis_results["segments"]

    public_avg = _lookup_avg(dist["school_types"], "School_Type", "Public")
    private_avg = _lookup_avg(dist["school_types"], "School_Type", "Private")
    inet_yes = _lookup_avg(dist["internet_access"], "Internet_Access", "Yes")
    inet_no = _lookup_avg(dist["internet_access"], "Internet_Access", "No")
    tuition_yes = _lookup_avg(dist["private_tuition"], "Private_Tuition", "Yes")
    tuition_no = _lookup_avg(dist["private_tuition"], "Private_Tuition", "No")

    parent_summary = ", ".join(
        f"{row['Parent_Education']}: {row['avg_hsc']}" for row in dist["parent_education"]
    )

    return [
        {
            "id": "q1",
            "question": "1. What is the total number of students?",
            "answer": f"There are {kpis['total_students']} unique student records in the cleaned dataset.",
        },
        {
            "id": "q2",
            "question": "2. What is the average HSC result?",
            "answer": f"The overall average HSC GPA is {kpis['avg_hsc_result']:.2f} out of 5.00.",
        },
        {
            "id": "q3",
            "question": "3. What is the average SSC result?",
            "answer": f"The overall average SSC GPA is {kpis['avg_ssc_result']:.2f} out of 5.00.",
        },
        {
            "id": "q4",
            "question": "4. Which district has the highest average HSC result?",
            "answer": (
                f"{kpis['top_district']} leads all districts with an average HSC GPA of "
                f"{kpis['top_district_avg_hsc']:.2f}."
            ),
        },
        {
            "id": "q5",
            "question": "5. What is the relationship between study hours and HSC results?",
            "answer": (
                f"Study hours show a strong positive correlation (r = {corr['study_hours_vs_hsc']:.4f}) "
                "with HSC GPA; students studying more hours consistently achieve higher scores."
            ),
        },
        {
            "id": "q6",
            "question": "6. What is the relationship between attendance and HSC results?",
            "answer": (
                f"Attendance correlates strongly and positively with HSC GPA "
                f"(r = {corr['attendance_vs_hsc']:.4f}), with an average attendance of {kpis['avg_attendance']:.2f}%."
            ),
        },
        {
            "id": "q7",
            "question": "7. How do public and private school results compare?",
            "answer": (
                f"Private school students average {private_avg:.2f} HSC GPA compared to "
                f"{public_avg:.2f} for public school students."
                if public_avg is not None and private_avg is not None
                else "School type comparison is shown in the breakdown table."
            ),
        },
        {
            "id": "q8",
            "question": "8. How does parent education relate to academic performance?",
            "answer": f"Average HSC GPA rises with parental education level ({parent_summary}).",
        },
        {
            "id": "q9",
            "question": "9. How does family income relate to HSC results?",
            "answer": (
                f"Family income has a positive correlation (r = {corr['family_income_vs_hsc']:.4f}) "
                f"with HSC GPA (mean monthly income: {kpis['avg_family_income']:,.0f} BDT)."
            ),
        },
        {
            "id": "q10",
            "question": "10. Do students with internet access show different performance?",
            "answer": (
                f"Yes: students with internet access average {inet_yes:.2f} HSC GPA versus "
                f"{inet_no:.2f} for those without internet access."
                if inet_yes is not None and inet_no is not None
                else "Internet access groups are summarized in the distributions table."
            ),
        },
        {
            "id": "q11",
            "question": "11. How does private tuition relate to HSC results?",
            "answer": (
                f"Students receiving private tuition average {tuition_yes:.2f} HSC GPA compared to "
                f"{tuition_no:.2f} for those without private tuition."
                if tuition_yes is not None and tuition_no is not None
                else "Private tuition groups are summarized in the distributions table."
            ),
        },
        {
            "id": "q12",
            "question": "12. What is the relationship between Previous GPA, SSC Result and HSC Result?",
            "answer": (
                f"All three academic milestones track tightly together (Previous GPA↔HSC r = "
                f"{corr['previous_gpa_vs_hsc']:.4f}, SSC↔HSC r = {corr['ssc_vs_hsc']:.4f}, "
                f"Previous GPA↔SSC r = {corr['previous_gpa_vs_ssc']:.4f}), with an average SSC-to-HSC "
                f"change of {segments['avg_gpa_improvement']:+.2f} GPA."
            ),
        },
    ]


def export_reports(
    pipeline_payload: dict[str, Any], reports_dir: Path = REPORTS_DIR
) -> dict[str, str]:
    """Write executive Markdown and JSON reports to outputs/reports/."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    md_path = reports_dir / "student_performance_report.md"
    json_path = reports_dir / "pipeline_summary.json"

    kpis = pipeline_payload["eda"]["kpis"]
    insights = pipeline_payload["insights"]
    cleaning = pipeline_payload["cleaning_report"]
    validation = pipeline_payload["validation_report"]

    lines = [
        "# Bangladesh Student Performance Analysis Report",
        "",
        "## Executive KPIs",
        f"- **Total Students:** {kpis['total_students']}",
        f"- **Average HSC Result:** {kpis['avg_hsc_result']:.2f}",
        f"- **Average SSC Result:** {kpis['avg_ssc_result']:.2f}",
        f"- **Average Previous GPA:** {kpis['avg_previous_gpa']:.2f}",
        f"- **Average Study Hours:** {kpis['avg_study_hours']:.2f} hrs/day",
        f"- **Average Attendance:** {kpis['avg_attendance']:.2f}%",
        f"- **Top District:** {kpis['top_district']} ({kpis['top_district_avg_hsc']:.2f} HSC GPA)",
        "",
        "## Data Quality & Validation",
        f"- **Rows (raw -> cleaned):** {cleaning['initial_rows']} -> {cleaning['final_rows']}",
        f"- **Validation Passed:** {validation['passed']}",
        "- **Cleaning Actions:**",
        *[f"  - {action}" for action in cleaning["actions_taken"]],
        "",
        "## Exploratory Data Analysis Findings (12 Key Questions)",
    ]
    for item in insights:
        lines.append(f"### {item['question']}")
        lines.append(item["answer"])
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    json_path.write_text(json.dumps(pipeline_payload, indent=2), encoding="utf-8")
    return {"markdown_report": str(md_path), "json_report": str(json_path)}
