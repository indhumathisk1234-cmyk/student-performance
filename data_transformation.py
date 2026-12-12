"""Data transformation and feature engineering utilities (Milestone 4)."""

from __future__ import annotations

from typing import Any

import pandas as pd

YES_NO_MAP = {
    "yes": "Yes",
    "y": "Yes",
    "true": "Yes",
    "1": "Yes",
    "no": "No",
    "n": "No",
    "false": "No",
    "0": "No",
}

GENDER_MAP = {
    "male": "Male",
    "m": "Male",
    "female": "Female",
    "f": "Female",
}

CATEGORICAL_COLUMNS = [
    "Gender",
    "District",
    "School_Type",
    "Parent_Education",
    "Internet_Access",
    "Private_Tuition",
]

FLOAT_COLUMNS = [
    "Study_Hours",
    "Attendance",
    "Family_Income",
    "Previous_GPA",
    "SSC_Result",
    "HSC_Result",
]


def correct_data_types(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Enforce consistent Python/Pandas types across identifier, numeric, and categorical fields."""
    result = df.copy()
    log: list[str] = []

    if "Student_ID" in result.columns:
        result["Student_ID"] = result["Student_ID"].astype(str).str.strip()
        log.append("Cast 'Student_ID' to trimmed string.")

    if "Age" in result.columns:
        result["Age"] = pd.to_numeric(result["Age"], errors="coerce").round().astype("int64")
        log.append("Cast 'Age' to int64.")

    for col in FLOAT_COLUMNS:
        if col in result.columns:
            result[col] = pd.to_numeric(result[col], errors="coerce").astype("float64")
    log.append(f"Cast continuous columns { [c for c in FLOAT_COLUMNS if c in result.columns] } to float64.")

    for col in CATEGORICAL_COLUMNS:
        if col in result.columns:
            result[col] = result[col].astype(str).str.strip()
    log.append("Trimmed whitespace on categorical string columns.")

    return result, log


def standardize_categorical_values(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Normalize casing and canonical labels for categorical columns."""
    result = df.copy()
    log: list[str] = []

    if "Gender" in result.columns:
        result["Gender"] = result["Gender"].str.strip().str.lower().map(
            lambda v: GENDER_MAP.get(v, v.title())
        )
        log.append("Standardized 'Gender' values to canonical Title Case ('Male', 'Female').")

    for col in ("Internet_Access", "Private_Tuition"):
        if col in result.columns:
            result[col] = result[col].str.strip().str.lower().map(
                lambda v: YES_NO_MAP.get(v, v.title())
            )
            log.append(f"Standardized '{col}' values to 'Yes' / 'No'.")

    for col in ("District", "School_Type", "Parent_Education"):
        if col in result.columns:
            result[col] = result[col].str.strip().str.replace(r"\s+", " ", regex=True).str.title()
            log.append(f"Normalized whitespace and Title Case for '{col}'.")

    return result, log


def _categorize_performance(gpa: float) -> str:
    if gpa >= 4.50:
        return "Excellent"
    if gpa >= 4.00:
        return "Good"
    if gpa >= 3.50:
        return "Average"
    return "Needs Improvement"


def _categorize_study_hours(hours: float) -> str:
    if hours >= 6.0:
        return "High"
    if hours >= 4.0:
        return "Moderate"
    return "Low"


def _categorize_income(income: float) -> str:
    if income > 60000:
        return "High"
    if income >= 30000:
        return "Middle"
    return "Low"


def create_derived_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Add engineered analytical features for downstream EDA and dashboard filtering."""
    result = df.copy()
    log: list[str] = []

    if {"HSC_Result", "SSC_Result"}.issubset(result.columns):
        result["GPA_Improvement"] = (result["HSC_Result"] - result["SSC_Result"]).round(2)
        log.append("Created 'GPA_Improvement' = HSC_Result - SSC_Result.")

    if {"Previous_GPA", "SSC_Result", "HSC_Result"}.issubset(result.columns):
        result["Average_Academic_GPA"] = (
            (result["Previous_GPA"] + result["SSC_Result"] + result["HSC_Result"]) / 3.0
        ).round(2)
        log.append("Created 'Average_Academic_GPA' = mean(Previous_GPA, SSC_Result, HSC_Result).")

    if "HSC_Result" in result.columns:
        result["Performance_Tier"] = result["HSC_Result"].apply(_categorize_performance)
        log.append("Created 'Performance_Tier' from HSC_Result thresholds.")

    if "Study_Hours" in result.columns:
        result["Study_Intensity"] = result["Study_Hours"].apply(_categorize_study_hours)
        log.append("Created 'Study_Intensity' ('Low', 'Moderate', 'High') from Study_Hours.")

    if "Family_Income" in result.columns:
        result["Income_Bracket"] = result["Family_Income"].apply(_categorize_income)
        log.append("Created 'Income_Bracket' ('Low', 'Middle', 'High') from Family_Income.")

    return result, log


def transform_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run all Milestone 4 transformations and return transformed DataFrame plus log."""
    typed_df, type_log = correct_data_types(df)
    std_df, std_log = standardize_categorical_values(typed_df)
    final_df, derived_log = create_derived_columns(std_df)

    transformation_doc = {
        "type_corrections": type_log,
        "categorical_standardization": std_log,
        "derived_columns": derived_log,
        "resulting_columns": final_df.columns.tolist(),
        "resulting_dtypes": {str(c): str(t) for c, t in final_df.dtypes.items()},
    }
    return final_df, transformation_doc
