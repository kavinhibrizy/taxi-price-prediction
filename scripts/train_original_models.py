"""Reproducible Option A training script for the original PySpark MLlib models.

Reproduces pyspark.ipynb hyperparameters and 10-feature schema:
- Random Forest Regressor: numTrees=30, maxDepth=8, minInstancesPerNode=10, maxBins=32, seed=42
- Gradient Boosted Tree Regressor: maxIter=50, maxDepth=5, seed=42
- Exact 10-feature ordering: config.model_config.ORIGINAL_FEATURE_COLUMNS
- Distance formula: Equirectangular approximation (R = 3959.0 miles)
- Target filtering: Original IQR method (Q1 - 1.5*IQR, Q3 + 1.5*IQR)

IMPORTANT PROVENANCE NOTE:
- The original trained model binaries from pyspark.ipynb were never saved to disk.
- Models generated here are explicitly labeled as REPRODUCED artifacts.
- Dashboard timezone convention is UTC wall-clock (original notebook omitted
  spark.sql.session.timeZone=UTC, causing a +7h WIB shift).

Windows Persistence Handling:
- Attempts native PySpark MLlib `model.save()` first.
- On Windows without `winutils.exe`, native Hadoop writes fail. When that happens,
  this script exports the EXACT IEEE-754 decision-tree structure directly from
  the trained PySpark JVM model objects to JSON, verifying numerical parity
  against `spark_model.transform()` before saving metadata.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)

import kagglehub
import numpy as np
import pandas as pd
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import GBTRegressor, RandomForestRegressor
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType

from config.model_config import EARTH_RADIUS_MILES_ORIGINAL, ORIGINAL_FEATURE_COLUMNS
from config.settings import MODELS_DIR, resolve_kagglehub_cache

SEED = 42
DATA_DIR_METADATA = PROJECT_ROOT / "data" / "metadata"
DATA_DIR_SAMPLE = PROJECT_ROOT / "data" / "sample"

TRAIN_SCHEMA = StructType([
    StructField("key", StringType(), True),
    StructField("fare_amount", DoubleType(), True),
    StructField("pickup_datetime", StringType(), True),
    StructField("pickup_longitude", DoubleType(), True),
    StructField("pickup_latitude", DoubleType(), True),
    StructField("dropoff_longitude", DoubleType(), True),
    StructField("dropoff_latitude", DoubleType(), True),
    StructField("passenger_count", IntegerType(), True),
])


def _extract_jvm_node(jvm_node: Any) -> dict[str, Any]:
    """Recursively extract an exact IEEE-754 Spark MLlib DecisionTree node."""
    class_name = jvm_node.getClass().getSimpleName()
    if "InternalNode" in class_name:
        split = jvm_node.split()
        split_cls = split.getClass().getSimpleName()
        if "ContinuousSplit" not in split_cls:
            raise ValueError(f"Unsupported split type: {split_cls}")
        return {
            "type": "internal",
            "feature": int(split.featureIndex()),
            "threshold": float(split.threshold()),
            "left": _extract_jvm_node(jvm_node.leftChild()),
            "right": _extract_jvm_node(jvm_node.rightChild()),
        }
    return {
        "type": "leaf",
        "prediction": float(jvm_node.prediction()),
    }


def export_ensemble_to_json(spark_model: Any, model_type: str, out_path: Path) -> dict[str, Any]:
    """Export trained Spark MLlib RF or GBT ensemble to lossless JSON."""
    trees_java = spark_model._java_obj.trees()
    weights_java = list(spark_model._java_obj.treeWeights())
    trees_json = []
    for i in range(len(trees_java)):
        trees_json.append({
            "weight": float(weights_java[i]),
            "root": _extract_jvm_node(trees_java[i].rootNode()),
        })

    payload = {
        "format": "pyspark_mllib_exact_trees_json_v1",
        "model_type": model_type,
        "feature_columns": list(ORIGINAL_FEATURE_COLUMNS),
        "num_trees": len(trees_json),
        "tree_weights_sum": float(sum(weights_java)),
        "trees": trees_json,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


def _predict_node_np(node: dict[str, Any], X: np.ndarray) -> np.ndarray:
    if node["type"] == "leaf":
        return np.full(X.shape[0], node["prediction"], dtype=np.float64)
    feat_idx = node["feature"]
    mask_left = X[:, feat_idx] <= node["threshold"]
    out = np.empty(X.shape[0], dtype=np.float64)
    if np.any(mask_left):
        out[mask_left] = _predict_node_np(node["left"], X[mask_left])
    if np.any(~mask_left):
        out[~mask_left] = _predict_node_np(node["right"], X[~mask_left])
    return out


def predict_exported_json(payload: dict[str, Any], X: np.ndarray) -> np.ndarray:
    preds = np.zeros(X.shape[0], dtype=np.float64)
    for tree in payload["trees"]:
        preds += tree["weight"] * _predict_node_np(tree["root"], X)
    if payload["model_type"] == "random_forest":
        denom = payload["tree_weights_sum"] or float(payload["num_trees"])
        preds /= denom
    return preds


def try_native_save(spark_model: Any, target_dir: Path) -> tuple[bool, str]:
    """Attempt native Spark MLlib model.save(); report Windows winutils block cleanly."""
    try:
        spark_model.write().overwrite().save(str(target_dir))
        return True, "native_spark_save_ok"
    except Exception as exc:
        msg = str(exc).splitlines()[0][:240]
        return False, msg


def main() -> None:
    os.environ["KAGGLEHUB_CACHE"] = resolve_kagglehub_cache()
    t_start = time.perf_counter()

    ds_dir = kagglehub.dataset_download("dansbecker/new-york-city-taxi-fare-prediction")
    train_csv_path = str(Path(ds_dir) / "train.csv")
    print(f"Using Kaggle 50K official sample: {train_csv_path}")

    spark = (
        SparkSession.builder
        .appName("NYC_Fare_Desk_Reproduce_Original")
        .master("local[4]")
        .config("spark.driver.memory", "3g")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    try:
        df_raw = spark.read.schema(TRAIN_SCHEMA).csv(train_csv_path, header=True)
        raw_count = df_raw.count()

        # Reproduce original missing-value drop
        df_nonnull = df_raw.dropna()
        nonnull_count = df_nonnull.count()
        missing_summary = (
            df_raw.select([F.sum(F.col(c).isNull().cast("int")).alias(c) for c in df_raw.columns])
            .collect()[0]
            .asDict()
        )

        # Reproduce original IQR fare filtering
        q1, q3 = df_nonnull.approxQuantile("fare_amount", [0.25, 0.75], 0.01)
        iqr = q3 - q1
        iqr_lower = q1 - 1.5 * iqr
        iqr_upper = q3 + 1.5 * iqr
        df_iqr = df_nonnull.filter((F.col("fare_amount") >= iqr_lower) & (F.col("fare_amount") <= iqr_upper))
        iqr_count = df_iqr.count()

        # Exact original 10-feature engineering (UTC wall-clock convention!)
        lat1_r = F.radians(F.col("pickup_latitude"))
        lon1_r = F.radians(F.col("pickup_longitude"))
        lat2_r = F.radians(F.col("dropoff_latitude"))
        lon2_r = F.radians(F.col("dropoff_longitude"))
        x = (lon2_r - lon1_r) * F.cos((lat1_r + lat2_r) / 2.0)
        y = lat2_r - lat1_r
        dist_mi = F.sqrt(x * x + y * y) * F.lit(EARTH_RADIUS_MILES_ORIGINAL)

        df_feat = (
            df_iqr
            .withColumn("pickup_ts", F.to_timestamp(F.col("pickup_datetime")))
            .withColumn("pickup_hour", F.hour("pickup_ts"))
            .withColumn("pickup_day", F.dayofmonth("pickup_ts"))
            .withColumn("pickup_month", F.month("pickup_ts"))
            .withColumn("pickup_dayofweek", F.dayofweek("pickup_ts"))
            .withColumn("distance_miles", dist_mi)
            .dropna(subset=list(ORIGINAL_FEATURE_COLUMNS) + ["fare_amount"])
            .filter((F.col("distance_miles") >= 0.0) & (F.col("distance_miles") <= 50.0))
            .filter(
                (~F.isnan(F.col("fare_amount")))
                & (F.col("fare_amount") != float("inf"))
                & (F.col("fare_amount") != float("-inf"))
            )
            .withColumn("label", F.col("fare_amount").cast("double"))
            .cache()
        )
        clean_count = df_feat.count()

        # Assemble exact 10-feature vector
        assembler = VectorAssembler(inputCols=list(ORIGINAL_FEATURE_COLUMNS), outputCol="features")
        df_assembled = assembler.transform(df_feat).select("key", "label", "features", *ORIGINAL_FEATURE_COLUMNS).cache()

        # Training percentiles for evidence-based reliability guardrails
        dist_p95 = float(df_assembled.approxQuantile("distance_miles", [0.95], 0.01)[0])
        dist_p99 = float(df_assembled.approxQuantile("distance_miles", [0.99], 0.01)[0])
        fare_min_clean = float(df_assembled.agg(F.min("label")).collect()[0][0])
        fare_max_clean = float(df_assembled.agg(F.max("label")).collect()[0][0])

        # Reproducible 80/20 split for honest holdout metrics of reproduced models
        # (We also report in-sample training error alongside holdout error for transparency!)
        train_df, test_df = df_assembled.randomSplit([0.80, 0.20], seed=SEED)
        train_df = train_df.cache()
        test_df = test_df.cache()
        train_count = train_df.count()
        test_count = test_df.count()

        eval_rmse = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="rmse")
        eval_mae = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="mae")
        eval_r2 = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="r2")

        def eval_all(model_obj: Any, sdf: Any) -> dict[str, float]:
            p = model_obj.transform(sdf)
            return {
                "rmse": float(eval_rmse.evaluate(p)),
                "mae": float(eval_mae.evaluate(p)),
                "r2": float(eval_r2.evaluate(p)),
            }

        # ------------------------------------------------------------------
        # 1. Train Reproduced Random Forest (exact original hyperparameters)
        # ------------------------------------------------------------------
        print("Training Reproduced Random Forest (numTrees=30, maxDepth=8, minInstancesPerNode=10, maxBins=32)...")
        t0 = time.perf_counter()
        rf_est = RandomForestRegressor(
            featuresCol="features",
            labelCol="label",
            numTrees=30,
            maxDepth=8,
            minInstancesPerNode=10,
            maxBins=32,
            seed=SEED,
        )
        rf_model = rf_est.fit(train_df)
        rf_train_sec = time.perf_counter() - t0
        rf_in_sample = eval_all(rf_model, train_df)
        rf_holdout = eval_all(rf_model, test_df)
        rf_imp = {col: float(val) for col, val in zip(ORIGINAL_FEATURE_COLUMNS, rf_model.featureImportances.toArray())}

        rf_dir = MODELS_DIR / "original_rf"
        rf_dir.mkdir(parents=True, exist_ok=True)
        rf_native_ok, rf_native_msg = try_native_save(rf_model, rf_dir / "spark_native")
        rf_json_payload = export_ensemble_to_json(rf_model, "random_forest", rf_dir / "model_trees.json")

        # ------------------------------------------------------------------
        # 2. Train Reproduced GBT (exact original hyperparameters)
        # ------------------------------------------------------------------
        print("Training Reproduced GBT (maxIter=50, maxDepth=5, seed=42)...")
        t0 = time.perf_counter()
        gbt_est = GBTRegressor(
            featuresCol="features",
            labelCol="label",
            maxIter=50,
            maxDepth=5,
            seed=SEED,
        )
        gbt_model = gbt_est.fit(train_df)
        gbt_train_sec = time.perf_counter() - t0
        gbt_in_sample = eval_all(gbt_model, train_df)
        gbt_holdout = eval_all(gbt_model, test_df)
        gbt_imp = {col: float(val) for col, val in zip(ORIGINAL_FEATURE_COLUMNS, gbt_model.featureImportances.toArray())}

        gbt_dir = MODELS_DIR / "original_gbt"
        gbt_dir.mkdir(parents=True, exist_ok=True)
        gbt_native_ok, gbt_native_msg = try_native_save(gbt_model, gbt_dir / "spark_native")
        gbt_json_payload = export_ensemble_to_json(gbt_model, "gbt", gbt_dir / "model_trees.json")

        # ------------------------------------------------------------------
        # 3. Verify Exact Parity: Spark JVM vs Exported JSON Trees
        # ------------------------------------------------------------------
        parity_sample_pd = test_df.limit(200).toPandas()
        X_par = parity_sample_pd[list(ORIGINAL_FEATURE_COLUMNS)].to_numpy(dtype=np.float64)

        rf_spark_p = rf_model.transform(test_df.limit(200)).select("prediction").toPandas()["prediction"].to_numpy()
        rf_json_p = predict_exported_json(rf_json_payload, X_par)
        rf_max_diff = float(np.max(np.abs(rf_spark_p - rf_json_p)))

        gbt_spark_p = gbt_model.transform(test_df.limit(200)).select("prediction").toPandas()["prediction"].to_numpy()
        gbt_json_p = predict_exported_json(gbt_json_payload, X_par)
        gbt_max_diff = float(np.max(np.abs(gbt_spark_p - gbt_json_p)))

        print(f"Parity check (200 rows) -> RF max |diff|: {rf_max_diff:.2e} | GBT max |diff|: {gbt_max_diff:.2e}")

        # Save real metadata JSON for both reproduced models
        trained_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        common_data_meta = {
            "dataset_ref": "dansbecker/new-york-city-taxi-fare-prediction (official 50K Kaggle sample)",
            "raw_rows": raw_count,
            "non_null_rows": nonnull_count,
            "iqr_q1": float(q1),
            "iqr_q3": float(q3),
            "iqr_lower": float(iqr_lower),
            "iqr_upper": float(iqr_upper),
            "iqr_rows": iqr_count,
            "clean_rows_after_dist_filter": clean_count,
            "train_rows_80": train_count,
            "test_rows_20": test_count,
            "missing_counts": {k: int(v) for k, v in missing_summary.items()},
            "distance_p95_miles": dist_p95,
            "distance_p99_miles": dist_p99,
            "fare_min_clean": fare_min_clean,
            "fare_max_clean": fare_max_clean,
            "timezone_convention": "UTC",
            "distance_formula": "equirectangular_R_3959",
            "trained_at_utc": trained_at,
        }

        rf_meta = {
            "model_id": "original_rf",
            "provenance": "reproduced_artifact_option_a",
            "framework": "PySpark MLlib (exact tree export)",
            "version": "1.0-reproduced",
            "feature_columns": list(ORIGINAL_FEATURE_COLUMNS),
            "hyperparameters": {"numTrees": 30, "maxDepth": 8, "minInstancesPerNode": 10, "maxBins": 32, "seed": SEED},
            "train_time_sec": round(rf_train_sec, 3),
            "in_sample_metrics": rf_in_sample,
            "holdout_20_metrics": rf_holdout,
            "feature_importances": rf_imp,
            "native_spark_save_ok": rf_native_ok,
            "native_spark_save_note": rf_native_msg,
            "json_parity_max_abs_diff": rf_max_diff,
            "data_summary": common_data_meta,
        }
        (rf_dir / "metadata.json").write_text(json.dumps(rf_meta, indent=2), encoding="utf-8")

        gbt_meta = {
            "model_id": "original_gbt",
            "provenance": "reproduced_artifact_option_a",
            "framework": "PySpark MLlib (exact tree export)",
            "version": "1.0-reproduced",
            "feature_columns": list(ORIGINAL_FEATURE_COLUMNS),
            "hyperparameters": {"maxIter": 50, "maxDepth": 5, "seed": SEED},
            "train_time_sec": round(gbt_train_sec, 3),
            "in_sample_metrics": gbt_in_sample,
            "holdout_20_metrics": gbt_holdout,
            "feature_importances": gbt_imp,
            "native_spark_save_ok": gbt_native_ok,
            "native_spark_save_note": gbt_native_msg,
            "json_parity_max_abs_diff": gbt_max_diff,
            "data_summary": common_data_meta,
        }
        (gbt_dir / "metadata.json").write_text(json.dumps(gbt_meta, indent=2), encoding="utf-8")

        # ------------------------------------------------------------------
        # 4. Save compact real EDA sample & metadata for View 03 (Plotly)
        #    (Avoids spinning up Spark inside Streamlit just to draw charts!)
        # ------------------------------------------------------------------
        DATA_DIR_METADATA.mkdir(parents=True, exist_ok=True)
        DATA_DIR_SAMPLE.mkdir(parents=True, exist_ok=True)
        (DATA_DIR_METADATA / "reproduction_summary.json").write_text(json.dumps(common_data_meta, indent=2), encoding="utf-8")

        # Export bounded 8,000-row realistic sample from raw (with UTC date parts) for View 03 interactive plots
        df_eda_export = (
            df_raw.dropna()
            .withColumn("pickup_ts", F.to_timestamp("pickup_datetime"))
            .withColumn("pickup_year", F.year("pickup_ts"))
            .withColumn("pickup_hour", F.hour("pickup_ts"))
            .withColumn("pickup_dayofweek", F.dayofweek("pickup_ts"))
            .withColumn(
                "distance_miles",
                F.sqrt(
                    F.pow((F.radians("dropoff_longitude") - F.radians("pickup_longitude")) * F.cos((F.radians("pickup_latitude") + F.radians("dropoff_latitude")) / 2.0), 2)
                    + F.pow(F.radians("dropoff_latitude") - F.radians("pickup_latitude"), 2)
                ) * F.lit(EARTH_RADIUS_MILES_ORIGINAL),
            )
            .filter(
                F.col("fare_amount").between(2.50, 250.0)
                & F.col("passenger_count").between(1, 6)
                & F.col("pickup_longitude").between(-74.40, -72.80)
                & F.col("pickup_latitude").between(40.40, 41.90)
                & F.col("dropoff_longitude").between(-74.40, -72.80)
                & F.col("dropoff_latitude").between(40.40, 41.90)
                & F.col("distance_miles").between(0.0, 50.0)
            )
            .sample(withReplacement=False, fraction=min(1.0, 8000.0 / max(raw_count, 1)), seed=SEED)
            .select("fare_amount", "distance_miles", "pickup_longitude", "pickup_latitude",
                    "dropoff_longitude", "dropoff_latitude", "passenger_count",
                    "pickup_year", "pickup_hour", "pickup_dayofweek")
            .toPandas()
        )
        df_eda_export["is_post_2012"] = df_eda_export["pickup_year"] >= 2013
        df_eda_export.to_parquet(DATA_DIR_SAMPLE / "eda_sample.parquet", index=False)

        elapsed = time.perf_counter() - t_start
        print(f"\n=== Option A Reproduction Complete ({elapsed:.1f}s) ===")
        print(f"RF  -> native_save={rf_native_ok} | in_sample RMSE=${rf_in_sample['rmse']:.4f} | holdout_20 RMSE=${rf_holdout['rmse']:.4f}, R2={rf_holdout['r2']:.4f}")
        print(f"GBT -> native_save={gbt_native_ok} | in_sample RMSE=${gbt_in_sample['rmse']:.4f} | holdout_20 RMSE=${gbt_holdout['rmse']:.4f}, R2={gbt_holdout['r2']:.4f}")
        print(f"EDA sample saved: {len(df_eda_export):,} rows -> data/sample/eda_sample.parquet")
        if not rf_native_ok:
            print(f"Windows winutils note: {rf_native_msg}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
