"""Exploratory Data Analysis (Milestone 5) answering all core business questions."""

from __future__ import annotations

from typing import Any

import pandas as pd

PARENT_EDU_ORDER = [
    "Primary",
    "Secondary",
    "Higher Secondary",
    "Graduate",
    "Postgraduate",
]


def _safe_corr(df: pd.DataFrame, col_a: str, col_b: str) -> float:
    """Compute Pearson correlation rounded to 4 decimals, returning 0.0 if undefined."""
    if col_a not in df.columns or col_b not in df.columns or len(df) < 2:
        return 0.0
    corr = df[col_a].corr(df[col_b])
    return 0.0 if pd.isna(corr) else round(float(corr), 4)


def _group_metric_table(
    df: pd.DataFrame, group_col: str, order: list[str] | None = None
) -> list[dict[str, Any]]:
    """Aggregate count and mean academic GPAs by a categorical column."""
    if group_col not in df.columns:
        return []
    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            student_count=("Student_ID", "count"),
            avg_hsc=("HSC_Result", "mean"),
            avg_ssc=("SSC_Result", "mean"),
            avg_previous_gpa=("Previous_GPA", "mean"),
        )
        .reset_index()
    )
    if order:
        rank = {name: idx for idx, name in enumerate(order)}
        grouped["_order"] = grouped[group_col].map(lambda x: rank.get(x, len(order)))
        grouped = grouped.sort_values("_order").drop(columns=["_order"])
    else:
        grouped = grouped.sort_values("avg_hsc", ascending=False)

    records: list[dict[str, Any]] = []
    for _, row in grouped.iterrows():
        records.append(
            {
                group_col: str(row[group_col]),
                "student_count": int(row["student_count"]),
                "avg_hsc": round(float(row["avg_hsc"]), 2),
                "avg_ssc": round(float(row["avg_ssc"]), 2),
                "avg_previous_gpa": round(float(row["avg_previous_gpa"]), 2),
            }
        )
    return records


def run_eda(df: pd.DataFrame) -> dict[str, Any]:
    """Compute all Milestone 5 exploratory data analysis answers and distributions."""
    total_students = int(len(df))
    avg_hsc = round(float(df["HSC_Result"].mean()), 2) if total_students else 0.0
    avg_ssc = round(float(df["SSC_Result"].mean()), 2) if total_students else 0.0
    avg_prev_gpa = round(float(df["Previous_GPA"].mean()), 2) if total_students else 0.0
    avg_study_hours = round(float(df["Study_Hours"].mean()), 2) if total_students else 0.0
    avg_attendance = round(float(df["Attendance"].mean()), 2) if total_students else 0.0
    avg_income = round(float(df["Family_Income"].mean()), 2) if total_students else 0.0

    district_stats = _group_metric_table(df, "District")
    top_district = district_stats[0] if district_stats else {"District": "N/A", "avg_hsc": 0.0}

    school_type_stats = _group_metric_table(df, "School_Type")
    parent_edu_stats = _group_metric_table(df, "Parent_Education", order=PARENT_EDU_ORDER)
    internet_stats = _group_metric_table(df, "Internet_Access")
    tuition_stats = _group_metric_table(df, "Private_Tuition")
    gender_counts = (
        df["Gender"].value_counts().to_dict() if "Gender" in df.columns else {}
    )
    study_intensity_stats = (
        _group_metric_table(df, "Study_Intensity", order=["Low", "Moderate", "High"])
        if "Study_Intensity" in df.columns
        else []
    )
    income_bracket_stats = (
        _group_metric_table(df, "Income_Bracket", order=["Low", "Middle", "High"])
        if "Income_Bracket" in df.columns
        else []
    )

    study_hsc_corr = _safe_corr(df, "Study_Hours", "HSC_Result")
    attendance_hsc_corr = _safe_corr(df, "Attendance", "HSC_Result")
    income_hsc_corr = _safe_corr(df, "Family_Income", "HSC_Result")
    prev_hsc_corr = _safe_corr(df, "Previous_GPA", "HSC_Result")
    ssc_hsc_corr = _safe_corr(df, "SSC_Result", "HSC_Result")
    prev_ssc_corr = _safe_corr(df, "Previous_GPA", "SSC_Result")

    return {
        "kpis": {
            "total_students": total_students,
            "avg_hsc_result": avg_hsc,
            "avg_ssc_result": avg_ssc,
            "avg_previous_gpa": avg_prev_gpa,
            "avg_study_hours": avg_study_hours,
            "avg_attendance": avg_attendance,
            "avg_family_income": avg_income,
            "top_district": top_district["District"],
            "top_district_avg_hsc": top_district["avg_hsc"],
        },
        "distributions": {
            "gender": {str(k): int(v) for k, v in gender_counts.items()},
            "districts": district_stats,
            "school_types": school_type_stats,
            "parent_education": parent_edu_stats,
            "internet_access": internet_stats,
            "private_tuition": tuition_stats,
            "study_intensity": study_intensity_stats,
            "income_brackets": income_bracket_stats,
        },
        "correlations": {
            "study_hours_vs_hsc": study_hsc_corr,
            "attendance_vs_hsc": attendance_hsc_corr,
            "family_income_vs_hsc": income_hsc_corr,
            "previous_gpa_vs_hsc": prev_hsc_corr,
            "ssc_vs_hsc": ssc_hsc_corr,
            "previous_gpa_vs_ssc": prev_ssc_corr,
        },
    }
