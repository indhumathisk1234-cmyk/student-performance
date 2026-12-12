"""Dataset loading and Milestone 2 inspection utilities."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pandas as pd

from backend.config import RAW_DATA_DIR, RAW_DATA_FILE

IDENTIFIER_COLUMNS = {"Student_ID"}


def resolve_dataset_path(file_path: str | Path | None = None) -> Path:
    """Resolve the input CSV file path, defaulting to the configured raw dataset."""
    if file_path is not None:
        resolved = Path(file_path)
        if not resolved.is_file():
            raise FileNotFoundError(f"Dataset file not found: {resolved}")
        return resolved

    if RAW_DATA_FILE.is_file():
        return RAW_DATA_FILE

    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))
    if csv_files:
        return csv_files[0]

    raise FileNotFoundError(f"No CSV dataset found in {RAW_DATA_DIR}")


def load_csv(file_path: str | Path | None = None) -> pd.DataFrame:
    """Load the complete CSV dataset using Pandas."""
    path = resolve_dataset_path(file_path)
    return pd.read_csv(path)


def separate_column_types(df: pd.DataFrame) -> dict[str, list[str]]:
    """Separate DataFrame columns into identifier, numerical, and categorical lists."""
    identifier_cols = [c for c in df.columns if c in IDENTIFIER_COLUMNS]
    numerical_cols = [
        c
        for c in df.select_dtypes(include="number").columns
        if c not in IDENTIFIER_COLUMNS
    ]
    categorical_cols = [
        c
        for c in df.columns
        if c not in IDENTIFIER_COLUMNS and c not in numerical_cols
    ]
    return {
        "identifier": identifier_cols,
        "numerical": numerical_cols,
        "categorical": categorical_cols,
    }


def inspect_dataset(df: pd.DataFrame, preview_rows: int = 5) -> dict[str, Any]:
    """Generate Milestone 2 understanding metadata and descriptive statistics."""
    info_buf = io.StringIO()
    df.info(buf=info_buf)
    col_groups = separate_column_types(df)

    num_desc = (
        df[col_groups["numerical"]].describe().round(4).to_dict()
        if col_groups["numerical"]
        else {}
    )
    cat_desc = (
        df[col_groups["categorical"]].astype(str).describe().to_dict()
        if col_groups["categorical"]
        else {}
    )

    return {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "columns": df.columns.tolist(),
        "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
        "info": info_buf.getvalue().strip(),
        "head": df.head(preview_rows).astype(object).where(df.head(preview_rows).notna(), None).to_dict(orient="records"),
        "tail": df.tail(preview_rows).astype(object).where(df.tail(preview_rows).notna(), None).to_dict(orient="records"),
        "column_groups": col_groups,
        "describe_numerical": num_desc,
        "describe_categorical": cat_desc,
    }
