# Bangladesh Student Performance Analysis

An end-to-end data analytics and web dashboard project analyzing academic performance of HSC students in Bangladesh across demographic, socioeconomic, and study-habit factors.

## Project Structure

- `backend/data/raw/` — Raw CSV dataset (`bangladesh_student_performance.csv`, 10 records × 14 columns)
- `backend/data/processed/` — Cleaned and transformed dataset (`cleaned_student_performance.csv`)
- `backend/modules/` — Modular pipeline (`data_loader`, `data_cleaning`, `data_transformation`, `data_validation`, `eda`, `analysis`, `visualization`, `insights`)
- `backend/routes/` — Flask REST API endpoints (`/api/health`, `/api/summary`, `/api/eda`, `/api/charts`, `/api/insights`, `/api/data`, `/api/pipeline/run`)
- `backend/app.py` — Flask application server serving both the API and frontend dashboard
- `frontend/` — HTML/CSS/JS interactive analytics dashboard
- `outputs/charts/` — Generated PNG visualizations (14 charts)
- `outputs/reports/` — Generated Markdown & JSON reports
- `documentation/` — Data dictionary, cleaning/transformation log, and milestone notes
- `tests/` — Unit and API tests (`unittest`)

## Quick Start

```bash
pip install -r backend/requirements.txt
python -m backend.app
```

Open `http://127.0.0.1:5000` in your browser.

To run tests:

```bash
python -m unittest discover -s tests
```
