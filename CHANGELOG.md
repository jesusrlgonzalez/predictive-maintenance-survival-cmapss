# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `pm_survival.inspection` and a section in «Comparación de políticas»: the highest inspection cost at which condition-based maintenance still beats age replacement. With a failure ten times dearer than a preventive job, 1.9 % of a preventive job per inspection (95 % CI 1.4 % to 2.2 %), inspecting every 5 cycles.

### Renamed
- Repository renamed to `tempo-maintenance`. The READMEs open with the question, the answer and how it was reached; a short German README was added. No previous figure changes. The Hugging Face address keeps its name.

### Security
- Browser demo (Hugging Face Space): the Python requirements are pinned (`plotly==7.1.0`, `lifelines==0.30.3`, `autograd-gamma==0.4.2`, `formulaic==1.2.2`, `interface-meta==2.0.1`, `openpyxl==3.1.5`, `et-xmlfile==2.0.0`), so the code that runs next to an uploaded file no longer changes between visits.
- The demo page sets a Content-Security-Policy whose `connect-src` only allows the page itself, jsDelivr and PyPI; it also applies to the Pyodide worker.
- The upload screen shows a data-use notice naming the third parties that receive the visitor's IP address (jsDelivr, PyPI, Google Fonts).

## [1.2.0] - 2026-10-16

### Added
- MVP for real fleets: "Tu flota" mode in the app. Upload work orders (equipment, date, corrective/preventive, optional hour meter and family) as an Excel template; row-level validation with Spanish messages; processing in the browser on the live demo.
- Work orders → censored lives → Weibull per family (`fleet.py`); age policy only when wear is demonstrated (β 95 % CI above 1); optimal interval, annual saving and weekly workload against the current interval.
- Weekly intervention list capped by workshop capacity, and a retrospective check against random selection.
- One-page report with ISO 9001 / IATF 16949 / ISO 14224 / ISO 55001 references (`fleet_report.py`); pilot protocol (`docs/MVP_PILOTO.md`); ten tests.

## [1.1.0] - 2026-10-16

### Added
- Sensor monitoring: PSI per sensor, frozen-sensor and out-of-range checks (`monitoring.py`).
- Full English README with the Spanish version kept as `README.es.md`.
- Project page on GitHub Pages and a live demo on Hugging Face Spaces, published automatically from `main`.
- Release workflow: notes from this changelog and an evidence bundle attached to every tag.

### Changed
- Repository reduced to the product: model, policies, app, tests, specifications and evidence; scheduled governance jobs removed.
- MIT license text standardised so GitHub detects it.

## [1.0.0] - 2026-10-08

### Added
- Survival table with right-censoring and engine-grouped splits; Weibull and Cox baselines.
- Landmark model using only the last 20 cycles up to each inspection; concordance 0.85 against true RUL.
- Renewal-reward backtest of four maintenance policies: condition-based is 40 % cheaper than age replacement at C_f/C_p = 10.
- Streamlit decision app with demo mode, figures, notebook and Docker image.
