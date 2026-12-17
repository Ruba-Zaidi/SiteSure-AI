# SiteSure AI

### Construction Billing & Measurement Auditor

SiteSure AI is a Streamlit application for recording construction
projects and measurements, auditing contractor bills, checking
unusual measurements, and downloading project reports.

I built this project step by step to practise Python, databases,
data analysis, machine learning basics, and web application
development with Streamlit.

The application has a clear navy-and-teal design with readable
Light and Dark themes, live calculation previews, project health
scores, audit insights, a contractor summary, a data-quality
checker, history search, and an all-projects report export.

---

## Features

### Project Management
- Create, search, filter, sort, edit and delete projects.
- Project cards show budget, billed amount, budget used,
  health score and record counts.
- Store location, contractor and budget.
- Duplicate project details are blocked.
- Deleting a project also removes its measurement and billing
  records, after a clear warning.

### Measurement Verification
- Live preview while typing: calculated volume, reported
  volume and variance update before saving.
- Calculate volume using length × width × height × items.
- Optionally compare the calculated volume with a reported volume.
- See the variance in cubic metres and percentage.
- Save measurement history for each project.

### Billing Audit
- Live audit preview: expected cost, discrepancy and status
  update before saving.
- Calculate expected cost using quantity × rate.
- Compare the contractor's billed amount with expected cost.
- Detect overbilling, underbilling and verified bills.
- See the discrepancy amount and percentage.

### Anomaly Detection
- Invalid or missing measurement values are always checked.
- A project with at least 12 measurements uses Scikit-learn
  **Isolation Forest**.
- Smaller projects use a statistical **IQR** check because there
  is not enough data to train a useful ML model.
- The app and reports say which method was used.
- A flag means “please verify this record”; it does not prove fraud.

### Dashboard
- Audit insights: overbilling rate, largest discrepancy,
  highest budget use and flagged measurements.
- Project health scores with budget progress bars.
- Contractor summary and recent activity.
- Project, measurement and billing totals.
- Normal, review and high-risk measurement counts.
- Separate billed and expected-cost bars.
- Budget-used percentage, which stays readable when project
  budgets are very different.

### Reports & Export
- Data-quality checker for duplicate, zero-value, missing
  and overbilling records.
- Measurement and billing CSV downloads.
- All-projects summary CSV and Excel export.
- Complete Excel report with Project Summary, Measurements and
  Billing Audit sheets.
- Empty projects still produce a valid report with headings and
  zero totals.

### Settings
- Light and Dark themes with readable text in the header,
  sidebar, cards, inputs, tables, charts and alerts.
- Live preview before saving preferences.
- Wide or Centered layout.
- Small, Medium or Large text.
- Accent colour, sidebar behaviour and landing page.
- Success, warning and error message switches.
- Professional Material icons are used throughout, and
  mouse/touchpad scrolling keeps working
  when the cursor is over text, number and select fields,
  instead of the page feeling stuck.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| SQLite | Local database |
| Pandas | Tables, summaries and report data |
| NumPy | Numerical work used by the data libraries |
| Scikit-learn | Isolation Forest anomaly detection |
| OpenPyXL | Formatted Excel reports |
| Git & GitHub | Version control and project hosting |
| VS Code | Development environment |

---

## Project Architecture

```text
SiteSure-AI/
├── app.py
├── README.md
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── assets/
│   └── logo.png
├── config/
│   └── settings.json
├── database/
│   └── db.py
├── docs/
│   └── screenshots/
├── pages/
│   ├── 1_Home.py
│   ├── 2_Dashboard.py
│   ├── 3_Projects.py
│   ├── 4_Measurement.py
│   ├── 5_Billing.py
│   ├── 6_Reports.py
│   └── 7_Settings.py
├── scripts/
│   └── create_demo_data.py
├── src/
│   ├── anomaly_detection.py
│   ├── calculations.py
│   ├── demo_data.py
│   ├── insights.py
│   ├── reports.py
│   ├── settings.py
│   └── ui.py
└── tests/
    ├── test_anomaly_and_reports.py
    ├── test_calculations.py
    ├── test_database.py
    └── test_insights.py
```

The SQLite database file is created locally when the app runs.
It is not stored in GitHub.

---

## Installation & Setup

Python **3.10 to 3.13** is recommended for the most reliable
package installation.

### 1. Clone the repository

```bash
git clone https://github.com/Ruba-Zaidi/SiteSure-AI.git
cd SiteSure-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
.venv\Scripts\activate.bat
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

Streamlit will show a local address such as
`http://localhost:8501`. Open that address in your browser.

---

## Run the Tests

```bash
python -m unittest discover -s tests -v
```

The tests check calculations, validation, database migration,
project totals, anomaly methods and Excel report generation.

---

## Optional Demo Data

Demo data is stored separately in `database/demo_sitesure.db`.
It does not replace your real `database/sitesure.db` file.

Create the demo database:

```bash
python scripts/create_demo_data.py
```

Run the app with demo data on Windows PowerShell:

```powershell
$env:SITESURE_DB_PATH = "database\demo_sitesure.db"
streamlit run app.py --server.port 8502
```

Run the app with demo data on macOS/Linux:

```bash
SITESURE_DB_PATH=database/demo_sitesure.db streamlit run app.py --server.port 8502
```

Then open `http://localhost:8502` in your browser.

---

## Screenshots

Screenshots of the application are stored in
`docs/screenshots/`.

![SiteSure AI Home](docs/screenshots/home.png)

![SiteSure AI Dashboard](docs/screenshots/dashboard.png)

---

## Application Workflow

```text
Create Project
      ↓
Add Measurements
      ↓
Audit Billing
      ↓
Check Dashboard and Anomaly Flags
      ↓
Download CSV or Excel Report
```

---

## Deployment

The app is ready for **Streamlit Community Cloud** using this
GitHub repository, the `main` branch and `app.py` as the main
file. See [DEPLOYMENT.md](DEPLOYMENT.md) for exact step-by-step
instructions.

On Streamlit Community Cloud, SQLite storage is temporary.
If the database is empty when the deployed app starts, demo
projects are loaded automatically so the app is not blank.
Records added on the deployed app may be lost when the app
restarts. For permanent multi-user data, a cloud database
would be needed for that use.

---

## Future Improvements

- OCR invoice extraction.
- More realistic construction data for stronger ML evaluation.
- User login and role-based access.
- Cloud database for permanent multi-user storage.
- Invoice and material details for each billing record.
- Automated screenshot and deployment checks.

---

## ‍Developer

**Ruba Zaidi**

BCA Student | Aspiring AI Engineer

GitHub: [Ruba-Zaidi](https://github.com/Ruba-Zaidi)

LinkedIn: [Ruba Zaidi](https://linkedin.com/in/ruba-zaidi-29b100352)

---

## Project Status

SiteSure AI was built step by step over 14 days. It includes
safer validation, a clear professional UI, readable Light/Dark
themes, database migration, automated tests, demo data,
Isolation Forest anomaly detection for larger projects, and a
tested fix for scrolling over form fields.
