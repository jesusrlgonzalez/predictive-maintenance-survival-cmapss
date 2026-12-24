# Tempo: replace by age or by wear?

*English · [Español](README.es.md) · [Deutsch](README.de.md)*

**[Try it](https://huggingface.co/spaces/JesusRLGonzalez/predictive-maintenance-survival-cmapss)** (Spanish) | **[Project page](https://jesusrlgonzalez.github.io/tempo-maintenance/)**

**The question.** A workshop replaces parts by calendar, and many come out in good condition. Is it better to wait until they show wear?

**The answer: by wear, if measuring it is cheap.** On 100 engines **simulated** by NASA, deciding by wear costs 40 % less than replacing them all at the same age. But that advantage disappears if each inspection costs more than 1.9 % of a preventive job.

## How I thought about it

1. **What it looked like.** Finding the best age to replace every engine would be enough.
2. **What stopped me.** My first model looked good (0.82), but it used data from after the moment of the decision. Without it, it scored 0.69, below using age alone (0.71). I rebuilt it on the recent condition of each engine, without looking at the future: 0.85.
3. **What I compared it with.** Letting engines fail, replacing by age, and a perfect decision nobody can make.
4. **What I ruled out.** Promising 40 % in any plant. These are simulated engines, and that figure assumes inspections are free.
5. **What I would do.** First ask what it costs to measure. If a sensor does it, it is worth a trial. If a person has to go each time, replacing by age may still be better.

Concordance (0.85) is how many pairs out of 100 the model gets right about which engine fails first. Guessing gives 50.

## How much can each inspection cost?

The model checks each engine every 5 cycles. This is the highest cost per inspection at which deciding by wear still wins:

| A failure costs | Saving if inspections are free | Maximum per inspection | If a preventive job costs MXN 20,000 |
|---|---:|---:|---:|
| 2 preventive jobs | 28 % | 1.0 % of a preventive job | MXN 204 |
| 5 preventive jobs | 31 % | 1.2 % | MXN 248 |
| 10 preventive jobs | 40 % | 1.9 % (between 1.4 % and 2.2 %) | MXN 384 |
| 50 preventive jobs | 44 % | 3.1 % | MXN 621 |

In the demo, tab «Comparación de políticas», you enter your own costs. I did not test less frequent inspections: they would cost less, but the model would see less.

## What it would take in your company

| You need | Detail |
|---|---|
| Work orders | Equipment, date, and whether the job was corrective or preventive. No sensors needed to start |
| Three costs | A failure, a preventive job and an inspection |
| One person | Whoever decides which equipment stops each week |

**Does this happen where you work?** [Write to me](https://jesusrlgonzalez.github.io/landing/productos/) (Spanish).

> **Provenance.** Version 2 of a personal project from October 2026. The repository was renamed and keeps its history.

---

# Technical detail

[![product-ci](https://github.com/jesusrlgonzalez/tempo-maintenance/actions/workflows/product-ci.yml/badge.svg)](https://github.com/jesusrlgonzalez/tempo-maintenance/actions/workflows/product-ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Which engines should be serviced now, and how much does that save against replacing by age or running to failure?**

With a failure 10 times more expensive than a preventive job, deciding on each engine's **current condition** costs **40 % less** than replacing the whole fleet at a fixed age, with 1 in-service failure out of 100 engines and 91 % of useful life used (against 50 %).

> Portfolio evidence on data **simulated** by NASA. Not a production system and not an aeronautical certification. Costs are illustrative.

![Cost by policy with C_f/C_p = 10](reports/figures/policy_cost_ratio10.png)

## Results

### 1. The business number: cost by policy (100 engines, out of fold)

Cost in units of a preventive job (C_p = 1, C_f = 10). Each engine is evaluated by a model that did not see it.

| Policy | Cost / 1,000 cycles | In-service failures | Useful life used |
|---|---:|---:|---:|
| Run to failure | 48.47 | 100 | 100 % |
| Age replacement t* (whole fleet) | 9.64 | 0 | 50 % |
| **Condition-based (this model)** | **5.80** | **1** | **91 %** |
| Oracle (theoretical bound) | 4.92 | 0 | 98 % |

- Condition − age difference: **−3.84** per 1,000 cycles (95 % CI −4.49 to −2.77, bootstrap by engine).
- The advantage holds for every cost ratio tested (2 to 50): 28 % to 45 % saving against age replacement. See the [sensitivity](reports/figures/policy_sensitivity.png).

### 2. Does it rank which engine will fail first? (official test set, true RUL)

| Model | Concordance with true RUL | 95 % CI | RMSE (cycles) |
|---|---:|---|---:|
| **Condition-based (landmark)** | **0.85** | 0.80–0.89 | 26.9 |
| Age only (population) | 0.71 | 0.66–0.76 | 36.1 |
| Early window (SPEC-001) | 0.69 | 0.63–0.74 | 44.2 |

![Test concordance](reports/figures/test_concordance.png)

Signals from the first 20 cycles add nothing over age; recent condition does. Test Brier score of P(failure within 30 cycles): 0.034 against 0.188 for a constant prediction.

## What makes this analysis different

1. **No look-ahead.** At each inspection `c` the model uses only the last 20 cycles up to `c` (mean, slope and age) and predicts residual life `T − c`. An automated test rewrites the data after `c` and checks that the features do not change.
2. **It fixes its own earlier mistake.** SPEC-001 used slopes over the whole trajectory (C-index 0.78 and 0.82 against true RUL, with leakage). Removing the leakage dropped it to 0.46 against true RUL; this repository documents that step and solves it with the *landmark* approach instead of hiding it.
3. **Uncertainty everywhere.** Grouped 5 × 5 cross-validation (no engine crosses folds), bootstrap 95 % CIs, Brier against the base rate and [calibration](reports/figures/calibration_p30.png).
4. **It measures the decision, not only the model.** A *renewal-reward* backtest of four policies, with the intervention threshold tuned by inner CV on training engines and an oracle as the ceiling.
5. **It says what does not work.** The model overestimates risk when it predicts between ~5 % and ~20 % (conservative for the decision). With a Holm correction, the proportional-hazards assumption of SPEC-001 does hold; both readings are reported.

## Use it with your work orders (MVP)

The **"Tu flota"** mode of the app turns a maintenance export (SAP PM, Maximo or Excel) into a weekly intervention list. No sensors are needed: only equipment, date and order type, plus the hour meter and equipment family if available.

1. **Work orders → lives.** Each life runs from one intervention to the next. It ends in a failure when the closing order is corrective; a preventive order closes it as censored (the unit was serviced before failing).
2. **Weibull per family, with censoring.** The age policy is proposed only when wear is demonstrated (the whole 95 % interval of β above 1). With β ≈ 1 failures are random and the app recommends condition inspection instead of calendar preventive maintenance.
3. **Your costs → optimal interval** (age replacement) and annual saving against the current preventive interval, plus the weekly workload that interval requires.
4. **This week's list:** probability of failure in the next 7 days for each unit, capped by workshop capacity.
5. **Retrospective check:** the model is refitted on the history before the last quarter and, week by week, its list is compared with the failures that happened.

On the bundled example (40 simulated forklifts that wear out, 25 compressors with random failures) it recovers both regimes: forklifts β = 2.48 (95 % CI 2.26–2.70, true 2.5) with an optimal interval of 666 h against the current 2,000 h (−39 % cost); compressors β = 1.11 (0.94–1.28), so no age policy. The retrospective list anticipates 23 % of failures against 8 % by chance. Files are processed in the visitor's browser on the live demo. Pilot protocol: [`docs/MVP_PILOTO.md`](docs/MVP_PILOTO.md) (Spanish).

## How to run it

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows · macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
```

**Decision app (works without the NASA data, in demo mode):**

```bash
streamlit run app/streamlit_app.py
```

Four tabs: this week's decision (which engines to service), policy comparison, fleet reliability and single-engine explanation (the last one needs the local data). The C_f/C_p ratio is set in the sidebar.

**Regenerate all evidence from the raw data** (not in git; download it from NASA's official source):

```bash
python -m pm_survival extract --archive path/to/CMAPSSData.zip --out data/raw/cmapss
python -m pm_survival run   --raw-dir data/raw/cmapss   # SPEC-001 baseline
python -m pm_survival study --raw-dir data/raw/cmapss   # SPEC-003, ~2 min
python tools/make_figures.py
python -m pm_survival.fleet_intake plantilla_ordenes.xlsx   # work-order template for a real fleet
pytest test/product                                      # 85 tests, no NASA data needed
```

**Docker:** `docker build -t pm-survival . && docker run -p 8501:8501 pm-survival`, then open `http://localhost:8501`.

**Publish the demo (Streamlit Community Cloud):** New app → this repository → branch `main` → file `app/streamlit_app.py`. No data upload is needed: the app reads the derived artifacts in `reports/demo/`.

## Where everything is

| What | Where |
|---|---|
| Narrated analysis | [`notebooks/analisis_mantenimiento_por_condicion.ipynb`](notebooks/analisis_mantenimiento_por_condicion.ipynb) (Spanish) |
| Full evaluation with CIs | [`reports/landmark_FD001.md`](reports/landmark_FD001.md) |
| Model cards | [`models/MODEL_CARD_LANDMARK_FD001.md`](models/MODEL_CARD_LANDMARK_FD001.md), [`models/MODEL_CARD_FD001.md`](models/MODEL_CARD_FD001.md) |
| Model and policy code | [`src/pm_survival/landmark.py`](src/pm_survival/landmark.py), [`policies.py`](src/pm_survival/policies.py), [`study.py`](src/pm_survival/study.py) |
| App | [`app/streamlit_app.py`](app/streamlit_app.py) |
| MVP: work orders → weekly list | [`fleet_intake.py`](src/pm_survival/fleet_intake.py), [`fleet.py`](src/pm_survival/fleet.py), [`fleet_report.py`](src/pm_survival/fleet_report.py), [`ui_flota.py`](src/pm_survival/ui_flota.py) |
| Product tests | [`test/product/`](test/product) |
| Specifications | [`SPEC-001`](docs/specs/SPEC-001-cmapss-survival-baseline.md), [`SPEC-002`](docs/specs/SPEC-002-dod-closure.md), [`SPEC-003`](docs/specs/SPEC-003-condition-based-impact.md) |
| L2 taxonomy ↔ sensors | [`docs/taxonomy.md`](docs/taxonomy.md) |

## Monitoring

[`monitoring.py`](src/pm_survival/monitoring.py) compares a new batch of engine cycles with a reference batch: PSI per informative sensor (≥ 0.25 = alert), sensors that froze, and readings outside the reference range (> 5 % = alert). Compare engines in the same age range: young test engines drift against whole training trajectories without anything being wrong. Tests cover a shifted sensor, a frozen sensor and an unchanged batch.

## Reference baseline (SPEC-001)

Fleet Weibull with β ≈ 4.6 (wear-out), a Weibull AFT model on the first 20 cycles and an age-replacement policy: t* ≈ 105 cycles with C_f/C_p = 10. It is the baseline everything above is compared with ([evaluation](reports/eval_FD001.md)).

## Provenance

This repository starts from a single commit (0e1814a, 31 Oct 2026). The earlier C-MAPSS work lives in the published history of [veto-quality-model](https://github.com/jesusrlgonzalez/veto-quality-model): commit [02b27dd](https://github.com/jesusrlgonzalez/veto-quality-model/commit/02b27dd) (4 Oct 2026) added a remaining-useful-life regression (LightGBM with features computed only from past cycles, grouped CV by engine; official test set RMSE 17.2 on FD001 and 14.5 on FD002 against RUL capped at 125, or 18.4 and 26.7 uncapped) and commit [e4a84f0](https://github.com/jesusrlgonzalez/veto-quality-model/commit/e4a84f0) (15 Oct 2026) moved that work here, where it was redone as survival analysis with a condition-based maintenance policy. Those commits are kept as the trace of that decision; the figures above are the current ones.

## Limits

- FD001 has a single operating regime and a single failure mode; FD002–FD004 require retraining and revalidation.
- Illustrative costs; inspection is assumed free, with the last 20 cycles of data available.
- Simulated data: a real plant has measurement noise, dropped sensors and imperfect maintenance.
- The model is not promoted to production.

## Skills demonstrated

| Skill | Evidence |
|---|---|
| Survival analysis / Análisis de supervivencia | `src/pm_survival/models.py`, `src/pm_survival/study.py` (Weibull AFT, Cox) |
| Operations research / Investigación de operaciones | `src/pm_survival/fleet.py` (`weekly_list`: lista limitada por la capacidad del taller), `src/pm_survival/decision.py` |
| Predictive maintenance / Mantenimiento predictivo | `src/pm_survival/fleet.py`, `src/pm_survival/policies.py` |
| IATF 16949 | `src/pm_survival/fleet_report.py` (8.5.1.5) |
| Data visualization, Git, CI, testing / Visualización de datos, Git, integración continua, pruebas | `tools/make_figures.py`, `.github/workflows/`, `test/` |

## License

Code under [MIT](LICENSE). NASA C-MAPSS data are not redistributed; get them from the official source.

---

**Jesús R. L. González** · Data Analyst and Data Scientist · Manufacturing operations and quality · [LinkedIn](https://www.linkedin.com/in/jesus-r-l-gonzalez)
