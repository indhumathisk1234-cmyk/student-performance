# Data Dictionary & Transformation Documentation

## 1. Raw Dataset Schema (`bangladesh_student_performance.csv`)
10 student records across 14 columns:

| Column | Type | Description | Validation Bounds |
| --- | --- | --- | --- |
| `Student_ID` | Identifier (`str`) | Unique student identifier (e.g., `BD202501`) | Non-null, unique |
| `Age` | Numerical (`int64`) | Student age in years | `14` to `25` |
| `Gender` | Categorical (`str`) | Student gender (`Male`, `Female`) | Standardized Title Case |
| `District` | Categorical (`str`) | Home district in Bangladesh | Standardized Title Case |
| `School_Type` | Categorical (`str`) | Institution type (`Public`, `Private`) | Standardized Title Case |
| `Study_Hours` | Numerical (`float64`) | Average daily self-study hours | `0.0` to `16.0` |
| `Attendance` | Numerical (`float64`) | Class attendance percentage | `0.0` to `100.0` |
| `Parent_Education` | Categorical (`str`) | Highest parental education level | Standardized Title Case |
| `Family_Income` | Numerical (`float64`) | Monthly household income (BDT) | `0.0` to `1,000,000.0` |
| `Internet_Access` | Categorical (`str`) | Home internet availability (`Yes`, `No`) | Canonical `Yes`/`No` |
| `Private_Tuition` | Categorical (`str`) | Receives private tutoring (`Yes`, `No`) | Canonical `Yes`/`No` |
| `Previous_GPA` | Numerical (`float64`) | Prior exam GPA on a 5.00 scale | `0.0` to `5.0` |
| `SSC_Result` | Numerical (`float64`) | Secondary School Certificate GPA | `0.0` to `5.0` |
| `HSC_Result` | Numerical (`float64`) | Higher Secondary Certificate GPA | `0.0` to `5.0` |

## 2. Data Cleaning Rules (`backend/modules/data_cleaning.py`)
- Exact duplicate records are detected and removed.
- Missing or duplicate `Student_ID` rows are removed (keeping the first occurrence).
- Numerical columns are coerced to numeric types and checked against domain bounds; out-of-range values are replaced with `NaN` prior to imputation.
- IQR (`1.5 * IQR`) outlier detection is computed and recorded for all numerical features.
- Missing numerical values (such as the missing `Family_Income` cell in `BD202508`) are imputed with the column median; missing categorical values are imputed with the column mode.

## 3. Data Transformations (`backend/modules/data_transformation.py`)
1. **Type Corrections:** `Student_ID` cast to trimmed string, `Age` cast to `int64`, continuous metrics cast to `float64`.
2. **Categorical Standardization:**
   - Trimmed leading/trailing whitespace and collapsed internal spaces.
   - Normalized `Gender` (`male ` -> `Male`, ` Female ` -> `Female`), `School_Type` (`public ` -> `Public`), and `Internet_Access` (`yes` -> `Yes`).
3. **Derived Features:**
   - `GPA_Improvement`: `round(HSC_Result - SSC_Result, 2)`
   - `Average_Academic_GPA`: `round((Previous_GPA + SSC_Result + HSC_Result) / 3, 2)`
   - `Performance_Tier`: `Excellent` (>= 4.50), `Good` (>= 4.00), `Average` (>= 3.50), `Needs Improvement` (< 3.50)
   - `Study_Intensity`: `High` (>= 6.0 hrs), `Moderate` (>= 4.0 hrs), `Low` (< 4.0 hrs)
   - `Income_Bracket`: `High` (> 60,000 BDT), `Middle` (30,000–60,000 BDT), `Low` (< 30,000 BDT)
