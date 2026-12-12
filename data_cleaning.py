"""Data cleaning, outlier detection, and Milestone 3 quality checks."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config import NUMERIC_BOUNDS


def check_null_values(df: pd.DataFrame) -> dict[str, int]:
    """Return null value counts per column."""
    return {str(col): int(count) for col, count in df.isna().sum().items()}


def check_duplicate_records(df: pd.DataFrame) -> int:
    """Return count of exact duplicate rows."""
    return int(df.duplicated().sum())


def check_duplicate_student_ids(df: pd.DataFrame, id_col: str = "Student_ID") -> dict[str, Any]:
    """Check for duplicate Student_ID entries."""
    if id_col not in df.columns:
        return {"count": 0, "duplicate_ids": []}
    dup_mask = df[id_col].duplicated(keep="first")
    dup_ids = df.loc[dup_mask, id_col].dropna().astype(str).unique().tolist()
    return {"count": int(dup_mask.sum()), "duplicate_ids": dup_ids}


def check_incorrect_values(
    df: pd.DataFrame, bounds: dict[str, tuple[float, float]] = NUMERIC_BOUNDS
) -> dict[str, int]:
    """Count out-of-range or unparseable values in bounded numerical columns."""
    issues: dict[str, int] = {}
    for col, (low, high) in bounds.items():
        if col not in df.columns:
            continue
        numeric_series = pd.to_numeric(df[col], errors="coerce")
        non_null_original = df[col].notna()
        unparseable = (non_null_original & numeric_series.isna()).sum()
        out_of_range = ((numeric_series < low) | (numeric_series > high)).sum()
        issues[col] = int(unparseable + out_of_range)
    return issues


def identify_outliers(
    df: pd.DataFrame, columns: list[str] | None = None
) -> dict[str, dict[str, Any]]:
    """Identify numerical outliers using the 1.5 * IQR rule."""
    target_cols = columns or [
        c for c in df.select_dtypes(include="number").columns if c != "Student_ID"
    ]
    outliers: dict[str, dict[str, Any]] = {}
    for col in target_cols:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (series < lower) | (series > upper)
        outliers[col] = {
            "lower_bound": round(lower, 4),
            "upper_bound": round(upper, 4),
            "count": int(mask.sum()),
            "values": [float(v) for v in series[mask].tolist()],
        }
    return outliers


def validate_numerical_columns(
    df: pd.DataFrame, bounds: dict[str, tuple[float, float]] = NUMERIC_BOUNDS
) -> dict[str, dict[str, Any]]:
    """Summarize min, max, null count, and out-of-bounds count for numerical columns."""
    summary: dict[str, dict[str, Any]] = {}
    for col, (low, high) in bounds.items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        out_of_range = int(((series < low) | (series > high)).sum())
        summary[col] = {
            "expected_min": low,
            "expected_max": high,
            "actual_min": None if series.dropna().empty else float(series.min()),
            "actual_max": None if series.dropna().empty else float(series.max()),
            "null_count": int(series.isna().sum()),
            "out_of_range_count": out_of_range,
            "valid": out_of_range == 0,
        }
    return summary


def clean_dataset(
    df: pd.DataFrame, bounds: dict[str, tuple[float, float]] = NUMERIC_BOUNDS
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run all Milestone 3 checks and return the cleaned DataFrame and audit report."""
    cleaned = df.copy()
    initial_rows = len(cleaned)

    nulls_before = check_null_values(cleaned)
    dup_records_before = check_duplicate_records(cleaned)
    dup_ids_before = check_duplicate_student_ids(cleaned)
    incorrect_before = check_incorrect_values(cleaned, bounds)
    outliers_before = identify_outliers(cleaned, list(bounds.keys()))
    numerical_validation_before = validate_numerical_columns(cleaned, bounds)

    actions: list[str] = []

    if dup_records_before > 0:
        cleaned = cleaned.drop_duplicates().reset_index(drop=True)
        actions.append(f"Removed {dup_records_before} exact duplicate row(s).")

    if "Student_ID" in cleaned.columns:
        missing_id_count = int(cleaned["Student_ID"].isna().sum())
        if missing_id_count > 0:
            cleaned = cleaned.dropna(subset=["Student_ID"]).reset_index(drop=True)
            actions.append(f"Dropped {missing_id_count} row(s) missing Student_ID.")

        dup_id_count = int(cleaned["Student_ID"].duplicated(keep="first").sum())
        if dup_id_count > 0:
            cleaned = cleaned.drop_duplicates(subset=["Student_ID"], keep="first").reset_index(drop=True)
            actions.append(f"Removed {dup_id_count} duplicate Student_ID record(s).")

    for col, (low, high) in bounds.items():
        if col not in cleaned.columns:
            continue
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
        invalid_mask = (cleaned[col] < low) | (cleaned[col] > high)
        invalid_count = int(invalid_mask.sum())
        if invalid_count > 0:
            cleaned.loc[invalid_mask, col] = pd.NA
            actions.append(f"Replaced {invalid_count} out-of-range value(s) in '{col}' with NaN for imputation.")

    for col in cleaned.columns:
        if col == "Student_ID":
            continue
        missing_count = int(cleaned[col].isna().sum())
        if missing_count == 0:
            continue
        if pd.api.types.is_numeric_dtype(cleaned[col]):
            fill_value = float(cleaned[col].median())
            cleaned[col] = cleaned[col].fillna(fill_value)
            actions.append(f"Imputed {missing_count} missing value(s) in '{col}' with median ({fill_value:.2f}).")
        else:
            mode_series = cleaned[col].mode(dropna=True)
            fill_value = str(mode_series.iloc[0]) if not mode_series.empty else "Unknown"
            cleaned[col] = cleaned[col].fillna(fill_value)
            actions.append(f"Imputed {missing_count} missing value(s) in '{col}' with mode ('{fill_value}').")

    if not actions:
        actions.append("No structural errors required modification; dataset passed cleaning checks.")

    report = {
        "initial_rows": initial_rows,
        "final_rows": len(cleaned),
        "nulls_before": nulls_before,
        "nulls_after": check_null_values(cleaned),
        "duplicate_records_before": dup_records_before,
        "duplicate_student_ids_before": dup_ids_before,
        "incorrect_values_before": incorrect_before,
        "outliers_iqr": outliers_before,
        "numerical_validation_before": numerical_validation_before,
        "numerical_validation_after": validate_numerical_columns(cleaned, bounds),
        "actions_taken": actions,
    }
    return cleaned, report
