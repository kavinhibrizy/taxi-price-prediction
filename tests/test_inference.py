"""Tests for reproduced RF/GBT inference, model switching, and XGBoost guard."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from core.feature_engineering import TripInput
from core.inference import predict_ml_fare
from core.model_registry import load_model_registry


def _sample_manhattan_trip() -> TripInput:
    return TripInput(
        pickup_latitude=40.7074,
        pickup_longitude=-74.0113,
        dropoff_latitude=40.7527,
        dropoff_longitude=-73.9772,
        passenger_count=1,
        pickup_datetime_utc=datetime(2014, 5, 14, 10, 0, tzinfo=timezone.utc),
    )


def test_reproduced_rf_and_gbt_inference_live() -> None:
    registry = load_model_registry()
    trip = _sample_manhattan_trip()

    for mid in ("original_gbt", "original_rf"):
        model = registry[mid]
        assert model.is_live_enabled is True
        res = predict_ml_fare(trip, model)
        assert res.prediction_usd is not None
        assert 2.5 <= res.prediction_usd <= 25.0
        assert res.currency == "USD"
        assert res.feature_schema_version == "original_10_v1"
        assert res.metadata["json_parity_max_abs_diff"] < 1e-10


def test_xgboost_live_prediction_strictly_disabled() -> None:
    registry = load_model_registry()
    xgb_model = registry["xgboost_spark"]
    assert xgb_model.is_live_enabled is False

    res = predict_ml_fare(_sample_manhattan_trip(), xgb_model)
    assert res.prediction_usd is None
    assert "warning_no_xgb_live" in res.reliability.reason_keys

    with pytest.raises(NotImplementedError):
        xgb_model.predict({})


def test_jfk_trip_returns_prediction_with_limited_support_warning() -> None:
    registry = load_model_registry()
    jfk_trip = TripInput(
        pickup_latitude=40.7580,
        pickup_longitude=-73.9855,
        dropoff_latitude=40.6413,
        dropoff_longitude=-73.7781,
        passenger_count=2,
        pickup_datetime_utc=datetime(2014, 5, 14, 17, 0, tzinfo=timezone.utc),
    )
    res = predict_ml_fare(jfk_trip, registry["original_gbt"])
    assert res.prediction_usd is not None  # Never blocks demo!
    assert res.reliability.level == "limited_support"
    assert "rel_reason_jfk_iqr" in res.reliability.reason_keys
