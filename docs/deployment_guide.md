# Dashboard Deployment Guide — Streamlit Community Cloud

Project: Indonesian F&B Sales & Basket Analytics
Stage: 6B — Streamlit Community Cloud deployment

> **Status: deployment completed. Public access verified.** Anonymous access was tested on 2 January 2027, and the results are in Section 4.1. That test covered the first version (7 marts, 9 charts). The current version (8 marts, 10 charts), commit `6d86491`, was deployed and verified publicly on the same day; the results are in `docs/dashboard_spec.md`, Section 10.9. For the next deployment, use the checklist in Section 4.2.
>
> **Public URL:** <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/>

UI labels in quotes (for example "Create app") come from the official Streamlit documentation. Where the documentation does not name a button or an option, this guide says so instead of guessing.

---

## 1. Before You Start

**Prerequisites**
- A GitHub account with administrative permission on the repository. The Streamlit docs state that "a developer must have administrative permissions to a repository to deploy apps from it". As the repository owner, you have this permission.
- The repository is public. According to the docs, "the default GitHub OAuth scopes are sufficient to work with apps in public GitHub repositories."
- The deployment commit is on `main` on GitHub. For the first deployment, this was `6733c1e` ("Add interactive F&B analytics dashboard").

**No secrets are needed.** The dashboard reads only the eight CSV files in `dashboard/data/`. Leave the "Secrets" field empty, and never commit a `.streamlit/secrets.toml` file.

**What the app needs at runtime**

| Item | Location in the repository | Checked before deployment |
|---|---|---|
| Entrypoint | `dashboard/app.py` | Tracked on `main` |
| Metric functions | `dashboard/metrics.py` | Tracked on `main` |
| Dependencies | `dashboard/requirements.txt` | `streamlit==1.69.0`, `plotly==7.3.0`, `pandas==3.1.2`, `numpy==2.6.0` |
| Data | `dashboard/data/mart_*.csv` (8 files, about 76 KB) | All eight must be tracked and non-empty (`mart_category_sales_value.csv` was added after the first deployment) |
| Theme | `.streamlit/config.toml` (repository root) | Tracked on `main` |

The app does **not** need `data/raw/` or `data/processed/`. Those files are not in the repository, and the app never reads them. It finds its data files relative to `dashboard/app.py`, so it does not depend on the working directory.

---

## 2. Repository Configuration

| Setting | Value |
|---|---|
| Repository | `alethatanishaa/01-indonesian-fnb-analytics` |
| Branch | `main` |
| Main file path | `dashboard/app.py` |
| Python version | 3.12 |
| Dependency file | `dashboard/requirements.txt` (selected automatically; see below) |
| Secrets | None |
| App URL | <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/> (a custom subdomain is optional) |

**Why these settings**
- **Dependency file.** You do not choose it in the UI. The docs state: "Community Cloud will search the directory where your entrypoint file is, then it will search the root of your repository", and it uses the first dependency file it finds.
  - With the entrypoint `dashboard/app.py`, it therefore uses `dashboard/requirements.txt`, not the larger root `requirements.txt`.
  - Within one folder, other dependency files (`uv.lock`, `Pipfile`, `environment.yml`) take priority over `requirements.txt`. Do not add any of them to `dashboard/`.
- **Python 3.12.** `numpy==2.6.0` requires Python 3.12 or newer (PyPI metadata), so Python 3.11 would fail to install it. The dashboard was validated on Python 3.12.16. The docs say Community Cloud "defaults to version 3.12", but defaults can change, so select 3.12 explicitly.
  - The pinned versions have Linux wheels for Python 3.12 on PyPI: pandas and NumPy as `manylinux` x86_64 wheels, Streamlit and Plotly as pure-Python wheels.
- **Working directory.** The docs state that Community Cloud runs `streamlit run` from the repository root, and that `.streamlit/config.toml` is read from the root. This repository keeps its config file there. The docs add that a config file next to a subdirectory entrypoint would also be read and would take precedence; there is none in `dashboard/`.

---

## 3. Deployment Steps

1. **Sign in.** Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account. The exact sign-in labels are on the docs pages "Create your account" and "Connect your GitHub account" under *Get started*; this guide does not repeat them.
2. **Connect GitHub.** When asked, authorize Streamlit to access your GitHub account. For a public repository, the default permissions are sufficient.
3. **Start a new app.** In your workspace, in the upper-right corner, click **"Create app"**. When asked "Do you already have an app?", click **"Yup, I have an app."**
4. **Select the repository.** Choose `alethatanishaa/01-indonesian-fnb-analytics`. The docs also offer **"Paste GitHub URL"** as an alternative, which takes a link to the app file on GitHub: `https://github.com/alethatanishaa/01-indonesian-fnb-analytics/blob/main/dashboard/app.py`.
5. **Select the branch:** `main`.
6. **Enter the main file path:** `dashboard/app.py`. Use forward slashes and the exact lowercase spelling.
7. **Optional: App URL.** Enter a custom subdomain, or leave the default.
8. **Advanced settings.** Click **"Advanced settings"**, select **Python 3.12** from the Python version list, leave **"Secrets"** empty, and click **"Save"**.
   - The docs do not say whether the Python version can be changed after deployment, so set it now.
9. **Deploy.** Confirm the deployment. The docs do not name the final button in the text used for this guide; it is the button that starts the deployment on the same form.
10. **Watch the build.** The docs say "you can watch while it launches" and that "most apps are deployed within a few minutes". The logs appear next to the app. Check that:
    - the installation uses `dashboard/requirements.txt`, with the four pinned packages;
    - there are no installation errors and no `ModuleNotFoundError`.
11. **Open the public URL.** Without a custom subdomain, the docs give the format `https://[GitHub username]-[repo name]-[app path]-[branch name]-[short hash].streamlit.app`; the branch name is left out for `main`. Copy the URL from the browser's address bar for the verification step and for the README; do not retype it, because one wrong character leads to a `not_found` page.

---

## 4. Post-Deployment Verification

### 4.1 Initial Deployment Checklist (2 January 2027, historical record)

This section records the test of the first deployed version, which had **7 data marts and 9 charts**. C10 and the eighth mart did not exist yet.

**Results of 2 January 2027**, tested without signing in on <https://01-indonesian-fnb-analytics-gcydenqbnwjgqgf7iklkwb.streamlit.app/>:

| Test | Result |
|---|---|
| HTTP anonymous access | PASS |
| Fresh browser context #1 | PASS |
| Fresh browser context #2 | PASS |
| KPI rendering | 5/5 PASS |
| C1–C9 rendering | 9/9 PASS |
| Filter functionality (desktop) | PASS |
| C5 tooltip privacy | PASS |
| C6 product table | PASS |
| Mobile 390 px | PASS with cosmetic limitations |

In the checklist below, a ticked box was confirmed on the deployed app in that test. An open box was **not tested, or only partly tested**, on the deployed app; it is not a failure. For a redeployment, use Section 4.2.

Check on the deployed URL with the default filters (all months, all three outlets), unless a step says otherwise.

**Public access**
- [x] An HTTP request with an empty cookie jar ends with status 200 on the app URL, not on a login or `errors/not_found` page.
- [x] The dashboard opens in two fresh browser contexts with no cookies, no local storage, and no login.

**Start-up**
- [x] The app opens without an error message, showing the title "Indonesian F&B Sales & Basket Dashboard" and the subtitle with the Mendeley source and CC BY 4.0 link.
- [x] No "Missing data marts" error appears, meaning all seven CSV marts were found.

**KPI cards (default values)**
- [x] Five KPI cards are shown:

| Card | Main value | Sub-line |
|---|---|---|
| Sales (Including Tax) | Rp1.32B | Net Sales Rp1.18B |
| Transactions | 53,820 | Paid 52,087 |
| AOV (Paid) | Rp25,252 | All Transactions Rp24,438 |
| Two-Item Share | 15.65% | Of paid transactions |
| Zero-Value Share | 3.22% | 1,733 transactions |

**Charts**
- [x] All nine charts render:
  - C1 Monthly sales;
  - C2 Sales by outlet;
  - C3 Outlet share of monthly sales;
  - C4 Transactions per active trading hour;
  - C5 Category share of item occurrences;
  - C6 Occurrences per product, with the "Product table" expander;
  - C7 Two-item share by outlet;
  - C8 Top 10 category pairs;
  - C9 Payment labels, with its table.
- [x] The weekday callout (C4b) is present.
- [ ] The "About the data" expander is present. *(Not tested.)*

**Filters**
- [x] **Outlet filter:** deselect SHOP002. The KPI cards change to Rp1.05B · 43,003 · Rp25,281 · 15.81% · 3.09%.
- [x] **Month filter:** set the month range to Feb–Sep 2025. The KPI cards change to Rp1.18B · 48,448 · Rp25,250 · 15.64% · 3.21%.
- [ ] **Month filter, one month:** set the month range to Apr 2025 only. The KPI cards change to Rp110.2M · 4,439 · Rp25,657 · 16.90% · 3.24%. *(Not tested.)*
- [x] **C3:** always shows all three outlets (SHOP001, SHOP002, SHOP003), even when only one or two outlets are selected. It follows the month range.
- [x] **C6 and C9:** do not change when the month range changes. They do change when an outlet is deselected.
- [x] **C8:** does not change with either filter.
- [ ] **No outlet selected:** deselect all outlets. The message "Select at least one outlet." appears. Then reselect the outlets. *(Not tested.)*

**Privacy decisions**
- [x] **C5 tooltip:** shows only "Share of occurrences", "Occurrences", and "Catalog products". For Add on: 4.27%, 2,649, and 6. It shows no "Products recorded" and no per-product average.
- [ ] **C6:** shows one dot per product (94 products). The Add on row has four dots: Extra Shot (Arabica), Extra Shot (Houseblend), Susu Oat, and Upgrade Beans (Arabica). *(Partly tested: 94 dots and 94 table rows confirmed; the four Add on names were not checked.)*

**Tooltips and layout**
- [ ] Hovering over a point in each chart shows a tooltip. C1 and C3 tooltips show the full month, for example "May 2025". *(Partly tested: only the C5 tooltips were checked.)*
- [ ] **Desktop** (a browser window about 1440 px wide): no horizontal page scroll; labels are not cut off. *(Partly tested: screenshots looked correct; page overflow was not measured at this width.)*
- [x] **Phone** (about 390 px, or the browser's device emulation): no horizontal page scroll; KPI cards show two per row.
  - Vertical month labels in C3 are expected at this width.
  - The product table scrolls inside its own frame, which is also expected.
  - The Streamlit badge covers part of the lower-right corner (cosmetic).
- [ ] **Phone, interaction:** the filters and the product table work at about 390 px. *(Not tested.)*

**Logs**
- [ ] From the app, click **"Manage app"** in the lower-right corner and read the logs. There should be no errors, tracebacks, or `ModuleNotFoundError`. The logs are visible only to users with write access to the repository. *(Not tested: the check was anonymous.)*

### 4.2 Current Deployment Verification Checklist

Use this list for the next deployment and every later one. It covers the current version: **8 data marts, 10 charts (C1–C10), and 130 build checks**. The boxes stay open because the list is reused for each deployment. The results for commit `6d86491` are in `docs/dashboard_spec.md`, Section 10.9; the app logs were not checked.

**Before pushing**
- [ ] `python dashboard/build_data.py` reports "All 130 checks passed".
- [ ] All eight marts are committed:
  - `mart_daily_sales.csv`
  - `mart_monthly_kpis.csv`
  - `mart_hourly_activity.csv`
  - `mart_category_occurrence.csv`
  - `mart_product_occurrence.csv`
  - `mart_payment_labels.csv`
  - `mart_category_pairs.csv`
  - `mart_category_sales_value.csv` (**required, new**)
- [ ] `mart_category_sales_value.csv` is pushed **together with** `dashboard/app.py` and `dashboard/metrics.py`. Without it, the app stops with "Missing data marts".

**After deployment: public access and start-up**
- [ ] The app opens without signing in, in a fresh browser session.
- [ ] No "Missing data marts" error and no exception appears.

**KPI cards**
- [ ] The five cards show the default values listed in Section 4.1.

**Dashboard text** (communication checks, in addition to the numerical checks)
- [ ] **KPI explanations:** each card shows its explanation under the values:
  - Sales (Including Tax): total of all receipts; net sales exclude tax;
  - Transactions: all receipts, including those with a total of zero;
  - AOV (Paid): average transaction value for paid receipts; zero-value transactions are excluded;
  - Two-Item Share: paid receipts that list two items;
  - Zero-Value Share: share of all transactions with a total of zero; the cause is not confirmed.
- [ ] **C4 caption:** it says that evening activity is not consistently higher across all outlet-months, and that the full-period uplift is concentrated in SHOP001 in June, SHOP002 in March, and SHOP003 in March. This text and its percentages stay the same when a filter changes; only the bars change.
- [ ] **C4b weekday callout:** it says that, over the full period, daily transaction volume is similar across weekdays and weekends (about 195–201 transactions per day for all outlets combined). It does not say that they are identical.

**Charts**
- [ ] All ten charts render: C1–C9 as listed in Section 4.1, and C10 Category Occurrence vs Sales Value Share.
- [ ] **C10 legend:** "Occurrence share (all items)" and "Sales value share (paid items)".
- [ ] **C10 values** (occurrence share / sales value share): Coffee 36.2% / 36.0%; Menu Gedhe 20.3% / 26.1%; Other 16.1% / 16.4%; Tea 13.7% / 13.2%; Snacks 9.4% / 7.0%; Add on 4.3% / 1.3%.
- [ ] **C10 tooltip and caption:** the tooltip states the basis of each share, and the caption says that sales value is reconstructed and is not recorded item-level revenue.

**Filters**
- [ ] The outlet and month filters give the KPI values listed in Section 4.1.
- [ ] C3, C6, C8, and C9 follow their filter exceptions, and **C10 does not change** with either filter.

**Privacy**
- [ ] The C5 tooltip shows no "Products recorded". C10 shows categories only: no products, outlets, months, or paid occurrence counts.

**Layout and logs**
- [ ] No horizontal page scroll at about 1440 px and 390 px. The C10 legend and labels are readable at both widths.
- [ ] The app logs ("Manage app") show no errors.

After a redeployment, record the public URL and the checklist results, then update the README and `docs/dashboard_spec.md` if anything changed.

---

## 5. Troubleshooting

All fixes below are made in the repository and pushed to `main`. According to the docs, Community Cloud reinstalls dependencies when a dependency file changes.

| Problem | What to check | Fix |
|---|---|---|
| **Dependency installation fails** | In the logs, find the package that failed. Confirm that the logs refer to `dashboard/requirements.txt`. | Check that the Python version is 3.12: `numpy==2.6.0` cannot be installed on 3.11. Do not add other dependency files to `dashboard/`. Reproduce locally with the dashboard-only environment (below) before changing any pin. Changing a version means leaving the validated environment, so the QA would need to be repeated. |
| **Python version mismatch** | The build logs: the Python version used for the install, and errors such as "requires a different Python" or "No matching distribution found" for NumPy or pandas. | The docs do not say whether the Python version can be changed after deployment. If 3.12 was not selected, delete the app (app menu, "Delete") and deploy it again with Python 3.12 under "Advanced settings". |
| **Missing CSV mart** | The app shows "Missing data marts: …". Check that all eight `dashboard/data/mart_*.csv` files are on `main`: `git ls-tree --name-only origin/main dashboard/data/` | Commit and push any missing mart. Do not try to rebuild the marts on Community Cloud: `build_data.py` needs DuckDB and the processed CSVs, which are only available locally. Rebuild locally (`python dashboard/build_data.py` in the analysis environment), confirm that all 130 checks pass, then commit. |
| **File path error** (`FileNotFoundError`, wrong entrypoint) | That the main file path is exactly `dashboard/app.py` (case-sensitive, forward slashes), and that `app.py`, `metrics.py`, and `data/` are in the same `dashboard/` folder. | Correct the main file path, or redeploy with it. Do not move `app.py` away from `metrics.py` and `data/`, because the app finds them relative to its own location. |
| **App crashes at startup** | Under "Manage app", read the first traceback in the logs. | If it is an import error, see the dependency row. Otherwise reproduce locally (below). To force a fresh start, use "Reboot app" from the logs menu, or "Reboot" from the app's menu in the workspace. |

**Local reproduction with the same dependencies as the deployment**

```bash
python3.12 -m venv .venv-dashboard
source .venv-dashboard/bin/activate
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

This is the environment used for the clean-clone validation (`docs/dashboard_spec.md`, Section 10.5). `.venv-dashboard/` is ignored by Git.

---

## 6. After Deployment

- According to the docs, apps on Community Cloud go to sleep after 12 hours without traffic. A visitor may need to wake the app, which takes a short time.
- Every push to `main` updates the deployed app. Before pushing a change to the dashboard, rerun `dashboard/build_data.py` (130 checks) if the data changed, and repeat the relevant QA.
- **If `dashboard/metrics.py` changed:** check the public app after the deployment. If it shows an error or results from the earlier code, the running process may still hold the old module in memory. Reboot the app from its menu in the workspace, then check again. This recovery step was needed once in this project, after commit `6d86491` (an `AttributeError` at C10). It is not a general Streamlit requirement.
- The "About the data" panel links to the notebooks on the `main` branch on GitHub. Those links work once the repository is public, which it already is.
- Documentation status:
  - README: public URL and two screenshots of the public app (`docs/images/`);
  - `docs/dashboard_spec.md`: status line, roadmap (Phase 6B), and post-deployment validation (Sections 10.6 and 10.9) updated.
