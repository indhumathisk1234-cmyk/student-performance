"""Milestone 1: Dataset Collection and Understanding.

Loads a CSV dataset with Pandas, inspects its structure and summary statistics,
classifies columns into numerical, categorical, and identifier groups, and
writes a Markdown dataset description report.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path
from typing import Iterable

import pandas as pd

DEFAULT_DATASET = "student_performance.csv"
DEFAULT_REPORT = "dataset_description_report.md"
ID_NAME_PATTERN = re.compile(
    r"(?:^id$|_id$|^id_|student_?id|student_?name|roll_?(?:no|num|number)|"
    r"reg_?(?:no|num|number)|admission_?no|serial_?no|sr_?no)",
    re.IGNORECASE,
)


def resolve_csv_path(explicit_path: str | None, search_dir: Path) -> Path:
    """Resolve the target CSV file path or raise FileNotFoundError."""
    if explicit_path:
        path = Path(explicit_path)
        if not path.is_file():
            raise FileNotFoundError(f"CSV file not found: {path}")
        return path

    default_path = search_dir / DEFAULT_DATASET
    if default_path.is_file():
        return default_path

    csv_files = sorted(search_dir.glob("*.csv"))
    if len(csv_files) == 1:
        return csv_files[0]
    if len(csv_files) > 1:
        names = ", ".join(p.name for p in csv_files)
        raise FileNotFoundError(
            f"Multiple CSV files found ({names}). Pass one explicitly with --file."
        )

    raise FileNotFoundError(
        f"No CSV file found in '{search_dir}'. Place '{DEFAULT_DATASET}' in this "
        "directory or pass a path with --file."
    )


def classify_columns(df: pd.DataFrame) -> dict[str, list[str]]:
    """Classify DataFrame columns into identifier, numerical, and categorical."""
    identifiers: list[str] = []
    numerical: list[str] = []
    categorical: list[str] = []

    row_count = len(df)
    for col in df.columns:
        series = df[col]
        is_numeric = pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series)

        matches_id_name = bool(ID_NAME_PATTERN.search(str(col)))
        is_unique_string_id = (
            row_count >= 10
            and not is_numeric
            and not pd.api.types.is_bool_dtype(series)
            and series.notna().all()
            and series.nunique(dropna=True) == row_count
        )

        if matches_id_name or is_unique_string_id:
            identifiers.append(str(col))
        elif is_numeric:
            numerical.append(str(col))
        else:
            categorical.append(str(col))

    return {
        "identifier": identifiers,
        "numerical": numerical,
        "categorical": categorical,
    }


def capture_info(df: pd.DataFrame) -> str:
    """Capture DataFrame.info() output as a string."""
    buffer = io.StringIO()
    df.info(buf=buffer)
    return buffer.getvalue().strip()


def format_describe(df: pd.DataFrame, columns: Iterable[str], label: str) -> str:
    """Return a formatted describe() table for the given columns, or a note if empty."""
    cols = list(columns)
    if not cols:
        return f"No {label.lower()} columns detected."
    return df[cols].describe(include="all").to_string()


def build_column_inventory(df: pd.DataFrame, groups: dict[str, list[str]]) -> list[dict[str, object]]:
    """Build per-column metadata rows for the dataset description report."""
    role_by_col = {
        col: role.capitalize()
        for role, cols in groups.items()
        for col in cols
    }
    total_rows = len(df)
    inventory: list[dict[str, object]] = []
    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())
        missing_pct = (missing / total_rows * 100.0) if total_rows else 0.0
        inventory.append(
            {
                "column": str(col),
                "dtype": str(series.dtype),
                "non_null": int(series.notna().sum()),
                "missing": missing,
                "missing_pct": f"{missing_pct:.2f}%",
                "unique": int(series.nunique(dropna=True)),
                "role": role_by_col.get(str(col), "Unknown"),
            }
        )
    return inventory


def format_markdown_table(rows: list[dict[str, object]]) -> str:
    """Render a list of homogeneous dicts as a GitHub-flavored Markdown table."""
    if not rows:
        return "_No columns found._"
    headers = list(rows[0].keys())
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def build_report(
    csv_path: Path,
    df: pd.DataFrame,
    groups: dict[str, list[str]],
    info_text: str,
    num_summary: str,
    cat_summary: str,
    id_summary: str,
) -> str:
    """Assemble the complete Markdown dataset description report."""
    rows, cols = df.shape
    memory_kb = df.memory_usage(deep=True).sum() / 1024.0
    duplicate_rows = int(df.duplicated().sum())
    total_missing = int(df.isna().sum().sum())
    inventory_table = format_markdown_table(build_column_inventory(df, groups))

    def fmt_list(items: list[str]) -> str:
        return ", ".join(f"`{item}`" for item in items) if items else "_None detected_"

    sections = [
        f"# Dataset Description Report: `{csv_path.name}`",
        "",
        "## 1. Dataset Overview",
        f"- **Source file:** `{csv_path}`",
        f"- **Rows:** {rows}",
        f"- **Columns:** {cols}",
        f"- **Duplicate rows:** {duplicate_rows}",
        f"- **Total missing cells:** {total_missing}",
        f"- **Memory usage:** {memory_kb:.2f} KB",
        "",
        "## 2. Column Classification",
        f"- **Numerical columns ({len(groups['numerical'])}):** {fmt_list(groups['numerical'])}",
        f"- **Categorical columns ({len(groups['categorical'])}):** {fmt_list(groups['categorical'])}",
        f"- **Identifier columns ({len(groups['identifier'])}):** {fmt_list(groups['identifier'])}",
        "",
        "## 3. Column Names, Data Types & Completeness",
        inventory_table,
        "",
        "## 4. `df.info()` Output",
        "```text",
        info_text,
        "```",
        "",
        "## 5. First 10 Records (`head(10)`)",
        "```text",
        df.head(10).to_string(),
        "```",
        "",
        "## 6. Last 10 Records (`tail(10)`)",
        "```text",
        df.tail(10).to_string(),
        "```",
        "",
        "## 7. Statistical Summary (`describe()`)",
        "### Numerical Columns",
        "```text",
        num_summary,
        "```",
        "",
        "### Categorical Columns",
        "```text",
        cat_summary,
        "```",
        "",
        "### Identifier Columns",
        "```text",
        id_summary,
        "```",
        "",
    ]
    return "\n".join(sections)


def analyze_dataset(csv_path: Path, report_path: Path) -> None:
    """Load CSV, print Milestone 1 outputs, and save the Markdown report."""
    df = pd.read_csv(csv_path)
    groups = classify_columns(df)
    info_text = capture_info(df)
    num_summary = format_describe(df, groups["numerical"], "Numerical")
    cat_summary = format_describe(df, groups["categorical"], "Categorical")
    id_summary = format_describe(df, groups["identifier"], "Identifier")

    print(f"=== Loaded Dataset: {csv_path} ===")
    print(f"\n=== Dataset Shape ===\nRows: {df.shape[0]}, Columns: {df.shape[1]}")
    print(f"\n=== Column Names ===\n{df.columns.tolist()}")
    print(f"\n=== Data Types ===\n{df.dtypes}")
    print(f"\n=== DataFrame Info ===\n{info_text}")
    print(f"\n=== First 10 Records (head) ===\n{df.head(10).to_string()}")
    print(f"\n=== Last 10 Records (tail) ===\n{df.tail(10).to_string()}")
    print(f"\n=== Statistical Summary (Numerical) ===\n{num_summary}")
    print(f"\n=== Statistical Summary (Categorical) ===\n{cat_summary}")
    print("\n=== Column Classification ===")
    print(f"Numerical   : {groups['numerical']}")
    print(f"Categorical : {groups['categorical']}")
    print(f"Identifier  : {groups['identifier']}")

    report = build_report(
        csv_path=csv_path,
        df=df,
        groups=groups,
        info_text=info_text,
        num_summary=num_summary,
        cat_summary=cat_summary,
        id_summary=id_summary,
    )
    report_path.write_text(report, encoding="utf-8")
    print(f"\nReport written to: {report_path}")


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Milestone 1 dataset inspection and reporting.")
    parser.add_argument("--file", "-f", help="Path to the CSV dataset.")
    parser.add_argument(
        "--report",
        "-r",
        default=DEFAULT_REPORT,
        help=f"Output Markdown report path (default: {DEFAULT_REPORT}).",
    )
    args = parser.parse_args()

    work_dir = Path(__file__).resolve().parent
    try:
        csv_path = resolve_csv_path(args.file, work_dir)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    report_path = Path(args.report)
    if not report_path.is_absolute():
        report_path = work_dir / report_path

    analyze_dataset(csv_path, report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
