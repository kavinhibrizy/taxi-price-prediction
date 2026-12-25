"""Cached inference orchestration layer (independent of TLC fare rules)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from core.feature_engineering import TripInput, build_original_features
from core.model_registry import FareModel, load_model_registry
from core.reliability import ReliabilityAssessment, assess_reliability


@dataclass(frozen=True)
class InferenceResult:
    """Structured inference output returned to all UI views."""

    prediction_usd: float | None
    model_id: str
    model_name: str
    model_version: str
    feature_schema_version: str
    currency: str
    features: dict[str, Any]
    reliability: ReliabilityAssessment
    metadata: dict[str, Any]


def get_cached_registry() -> dict[str, FareModel]:
    """Return cached model registry across Streamlit reruns (never reloads on lang switch)."""
    try:
        import streamlit as st

        @st.cache_resource(show_spinner=False)
        def _build() -> dict[str, FareModel]:
            return load_model_registry()

        return _build()
    except Exception:
        return load_model_registry()


def predict_ml_fare(trip: TripInput, model: FareModel) -> InferenceResult:
    """Run independent ML fare inference with full input validation & reliability checks."""
    meta = model.metadata()
    model_id = str(meta.get("model_id", "unknown"))
    model_name = str(meta.get("display_name", model_id))
    model_version = str(meta.get("version", "unknown"))
    schema_version = str(meta.get("feature_schema_version", "original_10_v1"))
    dist_p95 = float(meta.get("distance_p95_miles", 6.0))

    features = build_original_features(trip, use_legacy_wib_shift=False)

    # 1. Pre-check input validity (blocks Out-of-Domain or disabled models cleanly)
    pre_rel = assess_reliability(trip, features, meta, predicted_fare=None, training_dist_p95_miles=dist_p95)
    if not pre_rel.allow_inference or not model.is_live_enabled:
        if not model.is_live_enabled and pre_rel.allow_inference:
            rel = ReliabilityAssessment(
                level="out_of_domain",
                label_key="badge_metadata_only",
                reason_keys=("warning_no_xgb_live",),
                allow_inference=False,
                details={"distance_miles": features["distance_miles"]},
            )
        else:
            rel = pre_rel
        return InferenceResult(
            prediction_usd=None,
            model_id=model_id,
            model_name=model_name,
            model_version=model_version,
            feature_schema_version=schema_version,
            currency="USD",
            features=features,
            reliability=rel,
            metadata=meta,
        )

    # 2. Execute real model inference
    pred_usd = float(model.predict(features))

    # 3. Post-prediction reliability assessment (checks IQR upper bound & negative outputs)
    post_rel = assess_reliability(
        trip,
        features,
        meta,
        predicted_fare=pred_usd,
        training_dist_p95_miles=dist_p95,
    )

    return InferenceResult(
        prediction_usd=round(pred_usd, 2),
        model_id=model_id,
        model_name=model_name,
        model_version=model_version,
        feature_schema_version=schema_version,
        currency="USD",
        features=features,
        reliability=post_rel,
        metadata=meta,
    )
