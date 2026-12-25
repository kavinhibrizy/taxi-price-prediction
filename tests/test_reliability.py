"""Tests for 3-tier evidence-based Model Reliability guardrails."""

from __future__ import annotations

from datetime import datetime, timezone

from config.model_config import MODEL_CATALOG
from core.feature_engineering import TripInput, build_original_features
from core.reliability import assess_reliability


def _make(lat1, lon1, lat2, lon2, pax=1, hour=10) -> tuple[TripInput, dict]:
    trip = TripInput(lat1, lon1, lat2, lon2, pax, datetime(2014, 5, 14, hour, 0, tzinfo=timezone.utc))
    return trip, build_original_features(trip)


def test_supported_manhattan_trip() -> None:
    trip, feats = _make(40.7074, -74.0113, 40.7527, -73.9772, pax=1)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=12.50, training_dist_p95_miles=6.0)
    assert rel.level == "supported"
    assert rel.allow_inference is True


def test_jfk_limited_support_on_iqr_model() -> None:
    trip, feats = _make(40.7580, -73.9855, 40.6413, -73.7781, pax=2)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=20.00, training_dist_p95_miles=6.0)
    assert rel.level == "limited_support"
    assert rel.allow_inference is True
    assert "rel_reason_jfk_iqr" in rel.reason_keys


def test_prediction_above_iqr_triggers_limited_support() -> None:
    trip, feats = _make(40.7074, -74.0113, 40.7527, -73.9772, pax=1)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=25.00, training_dist_p95_miles=6.0)
    assert rel.level == "limited_support"
    assert "rel_reason_target_above_iqr" in rel.reason_keys


def test_distance_over_50_miles_is_out_of_domain() -> None:
    # NYC to Philadelphia (> 75 miles) -> outside box and > 50 mi
    trip, feats = _make(40.7580, -73.9855, 39.9526, -75.1652, pax=1)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=None)
    assert rel.level == "out_of_domain"
    assert rel.allow_inference is False


def test_invalid_passenger_count_is_out_of_domain() -> None:
    trip, feats = _make(40.7074, -74.0113, 40.7527, -73.9772, pax=0)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=None)
    assert rel.level == "out_of_domain"
    assert "rel_reason_invalid_pax" in rel.reason_keys


def test_outside_nyc_coords_is_out_of_domain() -> None:
    trip, feats = _make(0.0, 0.0, 40.7527, -73.9772, pax=1)
    rel = assess_reliability(trip, feats, MODEL_CATALOG["original_gbt"], predicted_fare=None)
    assert rel.level == "out_of_domain"
    assert "rel_reason_outside_nyc" in rel.reason_keys
