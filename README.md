# NYC Fare Lab

**How much would a New York yellow cab ride have cost in 2015?** Pick two stops, compare 24 departure times and inspect which features moved the estimate. The error explorer shows where the model was least reliable.

[Run the simulator](#run-the-simulator) · [Validation results](models/grid/results.json) · [PySpark notebook](pyspark_nyc_taxi_optimized.ipynb) · [Training code](scripts/train_grid.py)

![Two NYC stops, the hourly fare profile and feature contributions](reports/fare-lab.png)

## What changed on the same 3,382 trips?

Both CPU models learn from 45,393 trips through December 2014. The evaluation uses January–June 2015, a window already reported in the original notebook. The archived Spark run is included for context. Different training backends and sampling order can produce different trees.

| Model | RMSE (USD) ↓ | MAE (USD) ↓ | R² ↑ | Mean prediction minus fare (USD) |
|---|---:|---:|---:|---:|
| Archived Spark XGBoost | 3.6996 | 1.8443 | 0.8816 | — |
| CPU reference, 40 features | 3.4637 | 1.8133 | 0.8962 | −0.2878 |
| **Grid XGB v3, 48 features** | **3.4287** | **1.7717** | **0.8983** | **−0.0531** |

The new model reduces mean absolute error by about **4.2 cents per trip** against the CPU reproduction. For the new model minus the reference, a paired trip bootstrap (2,000 draws, seed 42) gives 95% intervals of **[−$0.0758, −$0.0073] for MAE** and **[−$0.1307, +$0.0605] for RMSE**. RMSE improvement remains uncertain. These intervals condition on fixed models and treat trips as independent. Future dates and refitting can change the results.

- **Selection.** Ten configurations were compared by mean RMSE on two forward folds. Train through 2012 and evaluate 2013, then train through 2013 and evaluate 2014. The winning pseudo-Huber model scored $4.3256 against $4.4229 for the reference. Candidate design used these folds. The 2015 data is excluded from the selection function.
- **Features.** The [shared feature builder](core/grid.py) mirrors the notebook's 40 inputs. Eight additions capture projected displacement along and across the Manhattan grid, direction, detour ratio, near-zero distances and month index. The model uses only information available at pickup. The simulator keeps the source UTC clock without a local-time conversion.
- **Scope.** The [Kaggle sample](https://www.kaggle.com/datasets/dansbecker/new-york-city-taxi-fare-prediction) has 50,000 rows and 48,775 after cleaning. Evaluation covers valid records with fares from $2.50 to $250. Long trips, rare endpoints and airport fares need extra caution. Distances are straight-line approximations. The simulator estimates historical fares and has no live traffic, routing, current rate or quote service.

## Explore the evidence

1. **Simulator** — select a pickup and destination, shift the hour and inspect six signed TreeSHAP groups. The base plus all contributions recovers the estimate before rounding. These associations do not establish causes.
2. **3D pickups** — switch between pickup volume and mean fare, then click a column. Cells cover 0.005° increments within the displayed NYC window and require at least five observations. The map aggregates the full cleaned sample. It does not affect training or evaluation.
3. **[Model & Data Explorer](reports/explorer.png)** — inspect the original eight Plotly charts with fare, weekday, hour, distance and passenger filters. The charts use 7,896 sampled trips. The original IQR pipeline counts are shown separately. Select a feature to compare the tree split weights of GBT and Random Forest.
4. **Models** — switch between chronological results and six archived random-holdout models. Inspect fold scores and original Spark scaling measurements separately.
5. **[Model Audit & Comparison](reports/audit.png)** — switch the RMSE chart between the published reports, reproduced test scores and 2015 CPU models. Select points in the [actual vs predicted plot](reports/diagnostics.png) to update residuals, MAE and RMSE. The CSV includes seven evaluation records and identifies their sources.
6. **Errors** — compare distance bands or the overlapping airport subset. Inspect the distribution of absolute misses and the largest miss in each slice. The simulator reports comparable-trip errors for groups of at least 20. These are descriptive checks, not individualized prediction intervals.
7. **Original dashboard** — preserves the four earlier views and reproduced GBT and Random Forest artifacts. Their training filter excluded high fares above $22.25. The archived Spark XGBoost remains metadata-only. The new simulator loads its own compressed CPU booster.

The original EDA sample omits pickup day and month. The two feature histograms use aggregate counts from a unique match of all 7,896 records to the 50K source. To rebuild them, run `python -m scripts.calendar_summary /path/to/train.csv`. The app verifies the sample checksum before using those summaries. The historical fare chart retains the original year-based comparison (2009–2012 vs 2013–2015).

## Run the simulator

Use a fresh Python 3.12 environment from the repository root. No Java, Kaggle credentials or model training are needed to run the dashboard.

```bash
python -m pip install -r deploy/requirements.txt pytest
python -m pytest -q
python -m streamlit run deploy/streamlit_app.py
```

For Community Cloud use `main`, `deploy/streamlit_app.py` and Python 3.12. The app uses local geographic outlines and fonts. The classic view also offers an optional online street map. The 3D view needs WebGL.

To reproduce the model, download and extract **train.csv** from the linked 50K dataset and run the following from the root. The script verifies the CSV checksum. Use `--dev` to evaluate candidates without writing artifacts. A full run replaces the fitted booster, aggregate cells, error ledger and metrics under `models/grid/`.

```bash
python -m scripts.train_grid /path/to/train.csv --dev
python -m scripts.train_grid /path/to/train.csv
```

**Sources** · [NYC Department of City Planning borough boundaries](https://data.cityofnewyork.us/d/gthc-hcne) clipped and simplified for display. [DM Sans](assets/DM-LICENSE.txt) is bundled under the SIL Open Font License. The original Big Data & AI midterm work and Spark reproduction instructions follow.

---

## Original PySpark study

## Project Structure

| Path | Description |
| :--- | :--- |
| `pyspark_nyc_taxi_optimized.ipynb` | **Audited & optimized 20-section PySpark ML notebook** (fully executed with real outputs & embedded plots) |
| `pyspark.ipynb` | Original notebook preserved untouched as backup |
| `Laporan_Midterm_NYC_Taxi.md` / `.pdf` | Original midterm report (see audit findings before quoting original in-sample metrics) |
| `requirements.txt` | Verified Python environment package versions |
| `outputs/` | Verified CSV summaries and Kaggle submission file (`predictions.csv`) |
| `reports/` | 10 high-DPI exported EDA, modeling, residual, feature-importance, and scaling figures |

## Dataset & Storage

Data is sourced directly via **`kagglehub`** (zero duplicate CSV copies inside this repository):
- **Default executed run (`DATA_MODE = "sample"`):**
  - Train: official 50,000-row Kaggle sample (`dansbecker/new-york-city-taxi-fare-prediction`)
  - Test / submission template: official Kaggle competition `test.csv` (`9,914` rows) & `sample_submission.csv` (`9,914` rows)
- **Full competition scale (`DATA_MODE = "full"`):**
  - Set `NYC_TAXI_DATA_MODE=full` (and optionally `NYC_TAXI_SAMPLE_FRACTION=0.1` for RAM safety) to load the full 5.31 GB (`55,423,856`-row) competition `train.csv` directly via `kagglehub.competition_download()`.

The notebook automatically places `KAGGLEHUB_CACHE` on a drive with ≥ 20 GB free (e.g., `D:\kagglehub_cache`) when available, avoiding filling a tight `C:` drive.

## Verified Environment & Setup

- **Python:** 3.13.13 (Conda env `py313`)
- **Java:** Oracle JDK 22.0.2
- **Apache Spark / PySpark:** `pyspark==4.1.2` (Spark JVM `4.1.1`)
- **XGBoost on Spark:** `xgboost==3.4.0` (`SparkXGBRegressor`, CPU `hist`, `num_workers=1`)

Install dependencies:
```bash
pip install -r requirements.txt
```

Run the notebook end-to-end (requires Kaggle credentials via `~/.kaggle/access_token` or `kaggle.json`):
```bash
jupyter notebook pyspark_nyc_taxi_optimized.ipynb
```

> **Windows Note:** `winutils.exe` (`HADOOP_HOME`) is not required to run Spark modeling or read Parquet (`spark.read.parquet()`). Only native Spark JVM `.write.parquet()` needs `winutils.exe`, so the notebook automatically uses PyArrow for interoperable Snappy Parquet writes on Windows.

## Verified Holdout Results (`DATA_MODE = "sample"`, 15% Untouched Holdout = 7,174 rows)

| Model | Holdout RMSE ($) | Holdout MAE ($) | Holdout R² | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: |
| **XGBoost (Spark, Tuned)** | **4.0884** | **1.7655** | **0.8133** | **20.03** |
| XGBoost (Spark) | 4.1111 | 1.7704 | 0.8113 | 29.79 |
| Random Forest (Tuned) | 4.2649 | 1.9329 | 0.7969 | 89.02* |
| Random Forest | 4.3062 | 2.0011 | 0.7929 | 82.24 |
| Linear Regression | 5.0090 | 2.5220 | 0.7198 | 14.18 |
| Gradient Boosting (GBT) | 5.1239 | 1.9678 | 0.7068 | 235.72 |

*\*Cumulative grid-search duration for Random Forest; best single configuration (`numTrees=80, maxDepth=12, minInstancesPerNode=5`) trained in `48.98s`.*

**Chronological Validation (`2009–2014` → `2015`, 3,382 future trips):**
- `XGBoost (Spark)`: RMSE **`$3.6996`**, MAE `$1.8443`, R² `0.8816`
- `Gradient Boosting (GBT)`: RMSE `$3.8047`, MAE `$1.9961`, R² `0.8748`
- `Linear Regression`: RMSE `$4.6928`, MAE `$3.1180`, R² `0.8095`

> **Academic Integrity Note:** These verified results come from the official **50,000-row Kaggle sample** (`48,775` cleaned rows). Do **not** compare them directly with Kaggle leaderboard scores trained on all `55.4M` rows.

## Submission Validation (`outputs/predictions.csv`)
- Columns: `key,fare_amount`
- Row count: **`9,914`** (exact match with `sample_submission.csv`)
- Exact key alignment: `True`
- Null / NaN / Inf: `0 / 0 / 0`

## Key References
1. [Kaggle — NYC Taxi Fare Prediction Competition](https://www.kaggle.com/competitions/new-york-city-taxi-fare-prediction)
2. [NYC TLC — Taxi Fare History (2009–2015)](https://www.nyc.gov/site/tlc/passengers/taxi-fare.page)
3. [NVIDIA — Spark & XGBoost Taxi Fare Tutorial](https://www.nvidia.com/en-eu/ai-data-science/spark-ebook/tutorial-gpu-accelerated-xgboost/)
4. [Apache Spark 4.1 Documentation](https://spark.apache.org/docs/latest/)
5. [XGBoost `SparkXGBRegressor` Docs](https://xgboost.readthedocs.io/en/stable/python/python_api.html#module-xgboost.spark)
