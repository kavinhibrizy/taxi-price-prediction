"""Model Registry and adapters for NYC FARE DESK.

Supports:
- Reproduced Original PySpark MLlib Random Forest (`original_rf`)
- Reproduced Original PySpark MLlib GBT (`original_gbt`)
- Audit-metadata-only XGBoost on Spark (`xgboost_spark`) — live inference
  is strictly disabled until a trained artifact and verified 40-feature
  preprocessing pipeline are provided.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import numpy as np

from config.model_config import MODEL_CATALOG, ORIGINAL_FEATURE_COLUMNS
from config.settings import MODELS_DIR
from core.feature_engineering import feature_dict_to_vector


class FareModel(ABC):
    """Common adapter interface for fare prediction models."""

    @abstractmethod
    def predict(self, features: dict[str, Any]) -> float:
        """Return a point prediction in USD from a model-specific feature dict."""
        raise NotImplementedError

    @abstractmethod
    def metadata(self) -> dict[str, Any]:
        """Return verified metadata dictionary."""
        raise NotImplementedError

    @property
    @abstractmethod
    def is_live_enabled(self) -> bool:
        raise NotImplementedError


def _eval_tree_node(node: dict[str, Any], vec: list[float]) -> float:
    """Fast scalar traversal of an exact exported PySpark MLlib DecisionTree."""
    cur = node
    while cur["type"] == "internal":
        if vec[cur["feature"]] <= cur["threshold"]:
            cur = cur["left"]
        else:
            cur = cur["right"]
    return float(cur["prediction"])


class ExportedSparkTreeModel(FareModel):
    """Inference adapter for lossless IEEE-754 exported PySpark MLlib trees."""

    def __init__(self, model_id: str, model_dir: Path) -> None:
        self._model_id = model_id
        self._model_dir = model_dir
        self._tree_path = model_dir / "model_trees.json"
        self._meta_path = model_dir / "metadata.json"

        self._catalog_meta = dict(MODEL_CATALOG[model_id])
        self._tree_payload: dict[str, Any] | None = None
        self._artifact_meta: dict[str, Any] = {}

        if self._tree_path.exists():
            self._tree_payload = json.loads(self._tree_path.read_text(encoding="utf-8"))
        if self._meta_path.exists():
            self._artifact_meta = json.loads(self._meta_path.read_text(encoding="utf-8"))

    @property
    def is_live_enabled(self) -> bool:
        return self._tree_payload is not None

    def predict(self, features: dict[str, Any]) -> float:
        if self._tree_payload is None:
            raise RuntimeError(f"Model artifact missing for {self._model_id}: {self._tree_path}")

        expected_cols = tuple(self._tree_payload["feature_columns"])
        if expected_cols != ORIGINAL_FEATURE_COLUMNS:
            raise ValueError(f"Feature schema mismatch for {self._model_id}: {expected_cols}")

        vec = feature_dict_to_vector(features)
        total = 0.0
        for tree in self._tree_payload["trees"]:
            total += tree["weight"] * _eval_tree_node(tree["root"], vec)

        if self._tree_payload["model_type"] == "random_forest":
            denom = self._tree_payload["tree_weights_sum"] or float(self._tree_payload["num_trees"])
            total /= denom

        return float(total)

    def metadata(self) -> dict[str, Any]:
        meta = dict(self._catalog_meta)
        meta["live_enabled"] = self.is_live_enabled
        meta["artifact_status"] = "reproduced_loaded" if self.is_live_enabled else "artifact_missing"
        meta["artifact_path"] = str(self._tree_path.relative_to(MODELS_DIR.parent)) if self._tree_path.exists() else None
        if self._artifact_meta:
            meta["reproduced_metrics"] = {
                "in_sample": self._artifact_meta.get("in_sample_metrics"),
                "holdout_20": self._artifact_meta.get("holdout_20_metrics"),
            }
            meta["feature_importances"] = self._artifact_meta.get("feature_importances", {})
            meta["trained_at_utc"] = self._artifact_meta.get("data_summary", {}).get("trained_at_utc")
            meta["distance_p95_miles"] = self._artifact_meta.get("data_summary", {}).get("distance_p95_miles", 6.0)
            meta["distance_p99_miles"] = self._artifact_meta.get("data_summary", {}).get("distance_p99_miles", 12.0)
            meta["native_spark_save_ok"] = self._artifact_meta.get("native_spark_save_ok", False)
            meta["native_spark_save_note"] = self._artifact_meta.get("native_spark_save_note")
            meta["json_parity_max_abs_diff"] = self._artifact_meta.get("json_parity_max_abs_diff")
            meta["data_summary"] = self._artifact_meta.get("data_summary", {})
        return meta


class MetadataOnlyXGBoostModel(FareModel):
    """XGBoost on Spark adapter stub — live inference strictly disabled."""

    def __init__(self) -> None:
        self._meta = dict(MODEL_CATALOG["xgboost_spark"])

    @property
    def is_live_enabled(self) -> bool:
        return False

    def predict(self, features: dict[str, Any]) -> float:
        raise NotImplementedError(
            "XGBoost live prediction is disabled until a real trained artifact "
            "and verified 40-feature preprocessing pipeline are provided."
        )

    def metadata(self) -> dict[str, Any]:
        meta = dict(self._meta)
        meta["live_enabled"] = False
        meta["artifact_status"] = "metadata_only"
        meta["artifact_path"] = None
        return meta


def load_model_registry() -> dict[str, FareModel]:
    """Instantiate all registered fare model adapters."""
    return {
        "original_gbt": ExportedSparkTreeModel("original_gbt", MODELS_DIR / "original_gbt"),
        "original_rf": ExportedSparkTreeModel("original_rf", MODELS_DIR / "original_rf"),
        "xgboost_spark": MetadataOnlyXGBoostModel(),
    }


def get_live_model_ids(registry: dict[str, FareModel]) -> list[str]:
    """Return IDs of models that have real loaded artifacts ready for inference."""
    return [mid for mid, adapter in registry.items() if adapter.is_live_enabled]
