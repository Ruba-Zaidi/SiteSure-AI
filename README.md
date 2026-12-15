# SiteSure AI

### Construction Billing & Measurement Auditor

SiteSure AI is a Streamlit application for recording construction
projects and measurements, auditing contractor bills, checking
unusual measurements, and downloading project reports.

I am building this project step by step to practise Python,
databases, data analysis, machine learning basics, and web
application development with Streamlit.

## Planned features

- Project management
- Measurement verification
- Billing audit
- Dashboard analytics
- Anomaly detection
- Reports and export
- Application settings

## Technology stack

Python, Streamlit, SQLite, Pandas, NumPy, Scikit-learn,
OpenPyXL, Git, GitHub and VS Code.

## Developer

**Ruba Zaidi**

BCA Student | Aspiring AI Engineer

GitHub: [Ruba-Zaidi](https://github.com/Ruba-Zaidi)

## Project structure

The app uses a multi-page structure from the beginning:

```text
SiteSure-AI/
├── app.py
├── assets/
├── config/
├── database/
├── pages/
│   ├── 1_Home.py
│   ├── 2_Dashboard.py
│   ├── 3_Projects.py
│   ├── 4_Measurement.py
│   ├── 5_Billing.py
│   ├── 6_Reports.py
│   └── 7_Settings.py
├── src/
├── requirements.txt
└── README.md
```

## Run locally

```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

The sidebar navigation, page titles and settings page were polished on Day 9.
