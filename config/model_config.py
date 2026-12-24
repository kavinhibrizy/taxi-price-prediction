"""Centralized model schema, hyperparameters, and verified audit metadata.

Note on artifact provenance:
- The original trained model binaries from pyspark.ipynb were never saved to disk.
- Reproduced RF and GBT models (Option A) will be labeled explicitly as
  "reproduced" rather than recovered original artifacts.
- XGBoost on Spark is registered here as audit-metadata-only until its trained
  artifact and verified preprocessing pipeline are wired in Phase 6.
"""

from __future__ import annotations

# Exact 10-feature schema and ordering verified from pyspark.ipynb (Cells 30 & 33)
ORIGINAL_FEATURE_COLUMNS = (
    "pickup_longitude",
    "pickup_latitude",
    "dropoff_longitude",
    "dropoff_latitude",
    "passenger_count",
    "distance_miles",
    "pickup_hour",
    "pickup_day",
    "pickup_month",
    "pickup_dayofweek",
)

EARTH_RADIUS_MILES_ORIGINAL = 3959.0

# Model registry catalog (metadata only in Phase 1; no live inference yet)
MODEL_CATALOG = {
    "original_gbt": {
        "model_id": "original_gbt",
        "display_name": "GBT",
        "full_name": "Gradient Boosted Tree Regressor",
        "framework": "PySpark MLlib",
        "version": "1.0-reproduced",
        "artifact_status": "planned_phase_3",
        "live_enabled": False,  # Enabled in Phase 3 after Option A reproduction
        "feature_schema_version": "original_10_v1",
        "feature_count": 10,
        "has_year_feature": False,
        "hyperparameters": {
            "maxIter": 50,
            "maxDepth": 5,
            "seed": 42,
        },
        "target_filter": "IQR [-$3.75, $22.25]",
        "target_coverage": "-$3.75 – $22.25",
        "airport_coverage": "limited",
        "reported_eval_split": "in_sample",
        "reported_metrics": {
            "rmse": 2.1684,
            "mae": 1.5223,
            "r2": 0.7254,
            "source": "pyspark.ipynb (truncated 1,048,575-row CSV; 10% sample = 95,942 rows; in-sample)",
        },
        "timezone_note": "Original notebook omitted spark.sql.session.timeZone=UTC (+7h WIB shift). Dashboard uses UTC.",
    },
    "original_rf": {
        "model_id": "original_rf",
        "display_name": "Random Forest",
        "full_name": "Random Forest Regressor",
        "framework": "PySpark MLlib",
        "version": "1.0-reproduced",
        "artifact_status": "planned_phase_3",
        "live_enabled": False,  # Enabled in Phase 3 after Option A reproduction
        "feature_schema_version": "original_10_v1",
        "feature_count": 10,
        "has_year_feature": False,
        "hyperparameters": {
            "numTrees": 30,
            "maxDepth": 8,
            "minInstancesPerNode": 10,
            "maxBins": 32,
            "seed": 42,
        },
        "target_filter": "IQR [-$3.75, $22.25]",
        "target_coverage": "-$3.75 – $22.25",
        "airport_coverage": "limited",
        "reported_eval_split": "in_sample",
        "reported_metrics": {
            "rmse": 2.2794,
            "mae": 1.6298,
            "r2": 0.6965,
            "source": "pyspark.ipynb (truncated 1,048,575-row CSV; 10% sample = 95,942 rows; in-sample)",
        },
        "timezone_note": "Original notebook omitted spark.sql.session.timeZone=UTC (+7h WIB shift). Dashboard uses UTC.",
    },
    "xgboost_spark": {
        "model_id": "xgboost_spark",
        "display_name": "XGBoost",
        "full_name": "XGBoost on Spark (Tuned)",
        "framework": "XGBoost on Spark",
        "version": "2.0-audit-only",
        "artifact_status": "metadata_only",
        "live_enabled": False,  # Strictly disabled until real artifact & pipeline are wired
        "feature_schema_version": "extended_40_v2",
        "feature_count": 40,
        "has_year_feature": True,
        "hyperparameters": {
            "n_estimators": 400,
            "max_depth": 6,
            "learning_rate": 0.05,
            "min_child_weight": 5,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "reg_lambda": 2.0,
            "seed": 42,
        },
        "target_filter": "TLC bounds [$2.50, $250.00]",
        "target_coverage": "$2.50 – $250.00",
        "airport_coverage": "included_with_caveats",
        "reported_eval_split": "untouched_holdout",
        "reported_metrics": {
            "rmse": 4.0884,
            "mae": 1.7655,
            "r2": 0.8133,
            "source": "outputs/holdout_model_comparison.csv (50K official sample; 7,174 untouched holdout rows)",
        },
        "timezone_note": "Trained with spark.sql.session.timeZone=UTC.",
    },
}

DEFAULT_MODEL_ID = "original_gbt"
