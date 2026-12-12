"""Statistical analysis, correlation matrix, and student segmentation."""

from __future__ import annotations

from typing import Any

import pandas as pd

NUMERIC_ANALYSIS_COLS = [
    "Age",
    "Study_Hours",
    "Attendance",
    "Family_Income",
    "Previous_GPA",
    "SSC_Result",
    "HSC_Result",
]


def compute_correlation_matrix(df: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Compute Pearson correlation matrix across core numerical columns."""
    cols = [c for c in NUMERIC_ANALYSIS_COLS if c in df.columns]
    if not cols:
        return {}
    corr_df = df[cols].corr().round(4).fillna(0.0)
    return {
        str(row_name): {str(col_name): float(val) for col_name, val in row.items()}
        for row_name, row in corr_df.iterrows()
    }


def analyze_performance_segments(df: pd.DataFrame) -> dict[str, Any]:
    """Identify top performers, students needing support, and GPA progression trends."""
    if df.empty:
        return {
            "top_performers": [],
            "support_needed": [],
            "tier_breakdown": {},
            "avg_gpa_improvement": 0.0,
        }

    cols_preview = ["Student_ID", "District", "School_Type", "SSC_Result", "HSC_Result"]
    top_df = df.sort_values("HSC_Result", ascending=False).head(3)[cols_preview]
    low_df = df[df["HSC_Result"] < 4.0].sort_values("HSC_Result", ascending=True)[cols_preview]

    tier_counts = (
        df["Performance_Tier"].value_counts().to_dict()
        if "Performance_Tier" in df.columns
        else {}
    )
    avg_improvement = (
        round(float(df["GPA_Improvement"].mean()), 4)
        if "GPA_Improvement" in df.columns
        else round(float((df["HSC_Result"] - df["SSC_Result"]).mean()), 4)
    )

    return {
        "top_performers": top_df.to_dict(orient="records"),
        "support_needed": low_df.to_dict(orient="records"),
        "tier_breakdown": {str(k): int(v) for k, v in tier_counts.items()},
        "avg_gpa_improvement": avg_improvement,
    }


def run_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Run statistical correlation and performance segmentation analysis."""
    return {
        "correlation_matrix": compute_correlation_matrix(df),
        "segments": analyze_performance_segments(df),
    }
