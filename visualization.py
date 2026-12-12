"""Data visualization module generating all 14 Milestone 6 charts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from backend.config import CHARTS_DIR
from backend.modules.eda import PARENT_EDU_ORDER

sns.set_theme(style="whitegrid")


def _save_figure(fig: plt.Figure, output_path: Path) -> str:
    """Save and close a Matplotlib figure, returning its filename."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path.name


def _plot_bar_average(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    title: str,
    xlabel: str,
    ylabel: str,
    output_path: Path,
    order: list[str] | None = None,
    palette: str = "viridis",
) -> str:
    """Create a labeled bar chart comparing group means."""
    grouped = df.groupby(group_col, as_index=False)[value_col].mean()
    if order:
        rank = {label: i for i, label in enumerate(order)}
        grouped["_rank"] = grouped[group_col].map(lambda x: rank.get(x, len(order)))
        grouped = grouped.sort_values("_rank").drop(columns=["_rank"])

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = sns.barplot(
        data=grouped,
        x=group_col,
        y=value_col,
        hue=group_col,
        palette=palette,
        legend=False,
        ax=ax,
    )
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, min(5.4, float(grouped[value_col].max()) * 1.15) if not grouped.empty else 5.0)
    plt.xticks(rotation=20, ha="right")

    for container in bars.containers:
        ax.bar_label(container, fmt="%.2f", padding=3, fontsize=9)

    return _save_figure(fig, output_path)


def _plot_histogram(
    df: pd.DataFrame,
    col: str,
    title: str,
    xlabel: str,
    output_path: Path,
    color: str = "#2563eb",
) -> str:
    """Create a histogram with KDE overlay for a numerical column."""
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df[col], bins=min(8, max(4, df[col].nunique())), kde=True, color=color, ax=ax)
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Number of Students")
    return _save_figure(fig, output_path)


def _plot_scatter(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    xlabel: str,
    ylabel: str,
    output_path: Path,
    color: str = "#0d9488",
) -> str:
    """Create a scatter plot with linear trendline."""
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=df, x=x_col, y=y_col, s=90, color=color, edgecolor="white", ax=ax)
    if len(df) >= 2 and df[x_col].nunique() > 1:
        coeffs = np.polyfit(df[x_col], df[y_col], 1)
        x_vals = np.linspace(df[x_col].min(), df[x_col].max(), 50)
        ax.plot(x_vals, np.polyval(coeffs, x_vals), linestyle="--", color="#ef4444", linewidth=1.6)
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return _save_figure(fig, output_path)


def generate_all_charts(df: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> list[dict[str, Any]]:
    """Generate all 14 Milestone 6 charts and return metadata for API/dashboard use."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    generated: list[dict[str, Any]] = []

    # 1. Gender Distribution - Pie Chart
    fig, ax = plt.subplots(figsize=(7, 5))
    gender_counts = df["Gender"].value_counts()
    ax.pie(
        gender_counts.values,
        labels=gender_counts.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=["#2563eb", "#ec4899", "#10b981"][: len(gender_counts)],
    )
    ax.set_title("Gender Distribution", fontsize=13, fontweight="bold")
    generated.append(
        {
            "id": "gender_distribution_pie",
            "title": "Gender Distribution (Pie Chart)",
            "filename": _save_figure(fig, charts_dir / "gender_distribution_pie.png"),
        }
    )

    # 2. District-wise Student Count - Bar Chart
    fig, ax = plt.subplots(figsize=(8, 5))
    district_counts = df["District"].value_counts().reset_index()
    district_counts.columns = ["District", "Count"]
    bars = sns.barplot(
        data=district_counts,
        x="District",
        y="Count",
        hue="District",
        palette="Blues_d",
        legend=False,
        ax=ax,
    )
    ax.set_title("District-wise Student Count", fontsize=13, fontweight="bold")
    ax.set_xlabel("District")
    ax.set_ylabel("Number of Students")
    for container in bars.containers:
        ax.bar_label(container, fmt="%d", padding=3)
    generated.append(
        {
            "id": "district_student_count_bar",
            "title": "District-wise Student Count (Bar Chart)",
            "filename": _save_figure(fig, charts_dir / "district_student_count_bar.png"),
        }
    )

    # 3. School Type Comparison - Bar Chart
    generated.append(
        {
            "id": "school_type_comparison_bar",
            "title": "School Type Comparison (Bar Chart)",
            "filename": _plot_bar_average(
                df,
                "School_Type",
                "HSC_Result",
                "School Type Comparison (Average HSC Result)",
                "School Type",
                "Average HSC GPA",
                charts_dir / "school_type_comparison_bar.png",
                palette="Set2",
            ),
        }
    )

    # 4. Study Hours Distribution - Histogram
    generated.append(
        {
            "id": "study_hours_distribution_hist",
            "title": "Study Hours Distribution (Histogram)",
            "filename": _plot_histogram(
                df,
                "Study_Hours",
                "Study Hours Distribution",
                "Daily Study Hours",
                charts_dir / "study_hours_distribution_hist.png",
                color="#2563eb",
            ),
        }
    )

    # 5. Attendance Distribution - Histogram
    generated.append(
        {
            "id": "attendance_distribution_hist",
            "title": "Attendance Distribution (Histogram)",
            "filename": _plot_histogram(
                df,
                "Attendance",
                "Attendance Distribution",
                "Attendance (%)",
                charts_dir / "attendance_distribution_hist.png",
                color="#059669",
            ),
        }
    )

    # 6. Parent Education Analysis - Bar Chart
    generated.append(
        {
            "id": "parent_education_analysis_bar",
            "title": "Parent Education Analysis (Bar Chart)",
            "filename": _plot_bar_average(
                df,
                "Parent_Education",
                "HSC_Result",
                "Parent Education vs Average HSC Result",
                "Parent Education",
                "Average HSC GPA",
                charts_dir / "parent_education_analysis_bar.png",
                order=PARENT_EDU_ORDER,
                palette="mako",
            ),
        }
    )

    # 7. Family Income Distribution - Histogram
    generated.append(
        {
            "id": "family_income_distribution_hist",
            "title": "Family Income Distribution (Histogram)",
            "filename": _plot_histogram(
                df,
                "Family_Income",
                "Family Income Distribution",
                "Monthly Family Income (BDT)",
                charts_dir / "family_income_distribution_hist.png",
                color="#7c3aed",
            ),
        }
    )

    # 8. Study Hours vs HSC Result - Scatter Plot
    generated.append(
        {
            "id": "study_hours_vs_hsc_scatter",
            "title": "Study Hours vs HSC Result (Scatter Plot)",
            "filename": _plot_scatter(
                df,
                "Study_Hours",
                "HSC_Result",
                "Study Hours vs HSC Result",
                "Daily Study Hours",
                "HSC Result (GPA)",
                charts_dir / "study_hours_vs_hsc_scatter.png",
                color="#2563eb",
            ),
        }
    )

    # 9. Attendance vs HSC Result - Scatter Plot
    generated.append(
        {
            "id": "attendance_vs_hsc_scatter",
            "title": "Attendance vs HSC Result (Scatter Plot)",
            "filename": _plot_scatter(
                df,
                "Attendance",
                "HSC_Result",
                "Attendance vs HSC Result",
                "Attendance (%)",
                "HSC Result (GPA)",
                charts_dir / "attendance_vs_hsc_scatter.png",
                color="#059669",
            ),
        }
    )

    # 10. Previous GPA vs HSC Result - Scatter Plot
    generated.append(
        {
            "id": "previous_gpa_vs_hsc_scatter",
            "title": "Previous GPA vs HSC Result (Scatter Plot)",
            "filename": _plot_scatter(
                df,
                "Previous_GPA",
                "HSC_Result",
                "Previous GPA vs HSC Result",
                "Previous GPA",
                "HSC Result (GPA)",
                charts_dir / "previous_gpa_vs_hsc_scatter.png",
                color="#d97706",
            ),
        }
    )

    # 11. SSC vs HSC Result - Scatter Plot
    generated.append(
        {
            "id": "ssc_vs_hsc_scatter",
            "title": "SSC vs HSC Result (Scatter Plot)",
            "filename": _plot_scatter(
                df,
                "SSC_Result",
                "HSC_Result",
                "SSC Result vs HSC Result",
                "SSC Result (GPA)",
                "HSC Result (GPA)",
                charts_dir / "ssc_vs_hsc_scatter.png",
                color="#dc2626",
            ),
        }
    )

    # 12. Correlation Heatmap
    num_cols = [
        c
        for c in [
            "Age",
            "Study_Hours",
            "Attendance",
            "Family_Income",
            "Previous_GPA",
            "SSC_Result",
            "HSC_Result",
        ]
        if c in df.columns
    ]
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        df[num_cols].corr(),
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title("Numerical Feature Correlation Heatmap", fontsize=13, fontweight="bold")
    generated.append(
        {
            "id": "correlation_heatmap",
            "title": "Correlation Heatmap",
            "filename": _save_figure(fig, charts_dir / "correlation_heatmap.png"),
        }
    )

    # 13. Internet Access Comparison - Bar Chart
    generated.append(
        {
            "id": "internet_access_comparison_bar",
            "title": "Internet Access Comparison (Bar Chart)",
            "filename": _plot_bar_average(
                df,
                "Internet_Access",
                "HSC_Result",
                "Internet Access vs Average HSC Result",
                "Internet Access",
                "Average HSC GPA",
                charts_dir / "internet_access_comparison_bar.png",
                order=["Yes", "No"],
                palette="coolwarm",
            ),
        }
    )

    # 14. Private Tuition Comparison - Bar Chart
    generated.append(
        {
            "id": "private_tuition_comparison_bar",
            "title": "Private Tuition Comparison (Bar Chart)",
            "filename": _plot_bar_average(
                df,
                "Private_Tuition",
                "HSC_Result",
                "Private Tuition vs Average HSC Result",
                "Private Tuition",
                "Average HSC GPA",
                charts_dir / "private_tuition_comparison_bar.png",
                order=["Yes", "No"],
                palette="crest",
            ),
        }
    )

    return generated
