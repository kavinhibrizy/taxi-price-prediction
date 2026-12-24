# New York City Taxi Fare Prediction Using PySpark

**Course:** Big Data & AI (Midterm Project)  
**Team Members:**
- Calvin Nathaniel Melciades (`103012340285`)
- Kavin Hibrizy Pradipto Eska (`103012340295`)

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
