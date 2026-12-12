"""Schema and post-cleaning data validation checks."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config import EXPECTED_COLUMNS, NUMERIC_BOUNDS


def validate_schema(
    df: pd.DataFrame, expected_columns: list[str] = EXPECTED_COLUMNS
) -> dict[str, Any]:
    """Verify that the DataFrame is non-empty and contains all expected columns."""
    missing_cols = [col for col in expected_columns if col not in df.columns]
    return {
        "has_rows": len(df) > 0,
        "row_count": int(len(df)),
        "missing_columns": missing_cols,
        "valid": len(df) > 0 and not missing_cols,
    }


def validate_cleaned_data(
    df: pd.DataFrame,
    expected_columns: list[str] = EXPECTED_COLUMNS,
    bounds: dict[str, tuple[float, float]] = NUMERIC_BOUNDS,
) -> dict[str, Any]:
    """Validate schema, uniqueness, completeness, and numerical bounds after cleaning."""
    schema_check = validate_schema(df, expected_columns)
    errors: list[str] = []
    checks: list[dict[str, Any]] = []

    if not schema_check["valid"]:
        errors.append(f"Schema validation failed: missing {schema_check['missing_columns']}")
    checks.append({"name": "schema_check", "passed": schema_check["valid"], "details": schema_check})

    null_total = int(df[expected_columns].isna().sum().sum()) if not schema_check["missing_columns"] else -1
    no_nulls = null_total == 0
    if not no_nulls:
        errors.append(f"Dataset still contains {null_total} missing value(s) in expected columns.")
    checks.append({"name": "completeness_check", "passed": no_nulls, "total_nulls": null_total})

    dup_rows = int(df.duplicated().sum())
    dup_ids = int(df["Student_ID"].duplicated().sum()) if "Student_ID" in df.columns else 0
    unique_ok = dup_rows == 0 and dup_ids == 0
    if not unique_ok:
        errors.append(f"Duplicates found: rows={dup_rows}, Student_ID={dup_ids}.")
    checks.append(
        {
            "name": "uniqueness_check",
            "passed": unique_ok,
            "duplicate_rows": dup_rows,
            "duplicate_student_ids": dup_ids,
        }
    )

    out_of_bounds: dict[str, int] = {}
    for col, (low, high) in bounds.items():
        if col in df.columns:
            count = int(((df[col] < low) | (df[col] > high)).sum())
            if count > 0:
                out_of_bounds[col] = count
    bounds_ok = len(out_of_bounds) == 0
    if not bounds_ok:
        errors.append(f"Out-of-bounds values detected: {out_of_bounds}")
    checks.append({"name": "numeric_bounds_check", "passed": bounds_ok, "violations": out_of_bounds})

    return {
        "passed": len(errors) == 0,
        "checks": checks,
        "errors": errors,
    }
