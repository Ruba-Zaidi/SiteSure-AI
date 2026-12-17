# Deploy SiteSure AI

This guide deploys SiteSure AI for free on **Streamlit
Community Cloud** from the GitHub repository
`Ruba-Zaidi/SiteSure-AI`, branch `main`, main file `app.py`.

## Before you start

- Make sure the latest code is pushed to the `main` branch.
- Never commit `.venv`, any `.db` database file, or
  `.streamlit/secrets.toml`. The included `.gitignore` already
  blocks them.
- On Streamlit Community Cloud, SQLite storage is temporary.
  The app automatically loads demo projects when the deployed
  database is empty, so visitors do not see a blank app.
  Records added on the deployed app may disappear when the
  app restarts.

## Create the Streamlit Community Cloud app

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. Click **New app** (or **Create app**).
3. Choose repository: `Ruba-Zaidi/SiteSure-AI`.
4. Choose branch: `main`.
5. Main file path: `app.py`.
6. App URL: choose a clear name if available, for example
   `sitesure-ai-ruba`.
7. In **Advanced settings**, choose Python **3.12** if it is
   offered. Python 3.10 to 3.13 should work.
8. Click **Deploy**.

The first deploy can take a few minutes while packages from
`requirements.txt` install.

## Check the deployed app

Open the app URL and check:

- Home page loads with demo projects and KPI cards.
- Dashboard charts and audit insights appear.
- Measurement Verification live preview updates.
- Scrolling works with the cursor over Length and Quantity
  fields, and the values do not change while scrolling.
- Billing Audit live preview updates.
- Reports CSV and Excel downloads work.
- Settings Light and Dark themes are readable.

If something fails, open **Manage app** in Streamlit
Community Cloud and read the logs. Most first-deploy problems
are a missing file in GitHub or a package install error.

## Share it

Copy the app URL and add it to:

- The GitHub repository **About** section.
- The README, under a **Live Demo** heading.
- Your LinkedIn post and resume project entry.

## Updating later

Every time you push a new commit to `main`, Streamlit
Community Cloud redeploys the app automatically:

```powershell
git add .
git commit -m "Describe your change"
git push origin main
```

## Important limitation

SQLite is stored inside the deployed app container, which is
temporary. Demo data is reloaded automatically when the
database is empty. For permanent records, user accounts, or
many users at once, connect a cloud database.
