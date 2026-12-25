"""Tests for original 10-feature engineering and UTC vs legacy WIB timezone shift."""

from __future__ import annotations

import math
from datetime import datetime, timezone

from config.model_config import ORIGINAL_FEATURE_COLUMNS
from core.feature_engineering import (
    TripInput,
    build_original_features,
    feature_dict_to_vector,
    spark_dayofweek,
    validate_finite_features,
)
from core.route_distance import equirectangular_distance_miles, haversine_distance_miles


def _sample_trip(hour: int = 17, day: int = 15, month: int = 6, year: int = 2009) -> TripInput:
    return TripInput(
        pickup_latitude=40.721319,
        pickup_longitude=-73.844311,
        dropoff_latitude=40.712278,
        dropoff_longitude=-73.841610,
        passenger_count=1,
        pickup_datetime_utc=datetime(year, month, day, hour, 26, 21, tzinfo=timezone.utc),
    )


def test_exact_10_feature_schema_and_order() -> None:
    feats = build_original_features(_sample_trip())
    assert tuple(feats.keys()) == ORIGINAL_FEATURE_COLUMNS
    assert len(feature_dict_to_vector(feats)) == 10
    assert validate_finite_features(feats) == []


def test_equirectangular_matches_original_notebook_sample() -> None:
    # First row of Kaggle train.csv reported ~0.64 miles in pyspark.ipynb Cell 28
    d_eq = equirectangular_distance_miles(40.721319, -73.844311, 40.712278, -73.841610)
    d_hv = haversine_distance_miles(40.721319, -73.844311, 40.712278, -73.841610)
    assert math.isclose(d_eq, 0.64, abs_tol=0.01)
    assert abs(d_eq - d_hv) < 0.005


def test_zero_distance_is_exact_zero() -> None:
    assert equirectangular_distance_miles(40.7580, -73.9855, 40.7580, -73.9855) == 0.0


def test_spark_dayofweek_encoding() -> None:
    # 2009-06-14 is Sunday (1); 2009-06-15 is Monday (2); 2009-06-20 is Saturday (7)
    assert spark_dayofweek(datetime(2009, 6, 14, tzinfo=timezone.utc)) == 1
    assert spark_dayofweek(datetime(2009, 6, 15, tzinfo=timezone.utc)) == 2
    assert spark_dayofweek(datetime(2009, 6, 20, tzinfo=timezone.utc)) == 7


def test_utc_vs_legacy_wib_timezone_discrepancy_documented() -> None:
    """Explicit test proving why dashboard UTC differs from pyspark.ipynb (+7h WIB)."""
    trip = _sample_trip(hour=17, day=15, month=6, year=2009)
    utc_feats = build_original_features(trip, use_legacy_wib_shift=False)
    wib_feats = build_original_features(trip, use_legacy_wib_shift=True)

    assert utc_feats["pickup_hour"] == 17
    assert utc_feats["pickup_day"] == 15
    assert utc_feats["pickup_dayofweek"] == 2  # Monday

    # Matches pyspark.ipynb Cell 27 output: 2009-06-16 00:26:21 (hour 0, day 16, dow 3)
    assert wib_feats["pickup_hour"] == 0
    assert wib_feats["pickup_day"] == 16
    assert wib_feats["pickup_dayofweek"] == 3  # Tuesday
