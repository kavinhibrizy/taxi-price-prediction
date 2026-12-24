"""Exact 10-feature engineering matching pyspark.ipynb (UTC clock convention).

CRITICAL TIMEZONE NOTE:
- The original pyspark.ipynb did NOT set spark.sql.session.timeZone=UTC, so raw
  UTC strings were shifted +7h to local WIB (Asia/Jakarta).
- Per approved decision #4, this dashboard uses UTC wall-clock convention so
  that pickup_hour/day/dayofweek match New York City pickup timestamps directly.
- Helper `spark_dayofweek()` reproduces Spark SQL's `dayofweek()` encoding:
  1 = Sunday, 2 = Monday, ..., 7 = Saturday.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from config.model_config import ORIGINAL_FEATURE_COLUMNS
from core.route_distance import equirectangular_distance_miles


@dataclass(frozen=True)
class TripInput:
    """Structured trip input shared across UI, ML inference, and TLC fare rules."""

    pickup_latitude: float
    pickup_longitude: float
    dropoff_latitude: float
    dropoff_longitude: float
    passenger_count: int
    pickup_datetime_utc: datetime  # Naive or UTC datetime representing NYC wall-clock timestamp

    def to_utc_datetime(self) -> datetime:
        dt = self.pickup_datetime_utc
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)


def spark_dayofweek(dt: datetime) -> int:
    """Convert Python datetime to Spark SQL dayofweek(): 1=Sunday ... 7=Saturday.

    Python's isoweekday(): 1=Monday ... 6=Saturday, 7=Sunday.
    Mapping: (isoweekday % 7) + 1 -> Sun=1, Mon=2, ..., Sat=7.
    """
    return (dt.isoweekday() % 7) + 1


def simulate_original_wib_shift(dt_utc: datetime) -> datetime:
    """Illustrate the original notebook's +7h WIB JVM shift (for audit/tests ONLY)."""
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    return dt_utc.astimezone(timezone(timedelta(hours=7)))


def build_original_features(trip: TripInput, use_legacy_wib_shift: bool = False) -> dict[str, Any]:
    """Build the exact 10-feature dictionary preserving original ordering.

    Order matches config.model_config.ORIGINAL_FEATURE_COLUMNS:
      1. pickup_longitude
      2. pickup_latitude
      3. dropoff_longitude
      4. dropoff_latitude
      5. passenger_count
      6. distance_miles
      7. pickup_hour
      8. pickup_day
      9. pickup_month
     10. pickup_dayofweek
    """
    dt = trip.to_utc_datetime()
    if use_legacy_wib_shift:
        dt = simulate_original_wib_shift(dt)

    dist_mi = equirectangular_distance_miles(
        trip.pickup_latitude,
        trip.pickup_longitude,
        trip.dropoff_latitude,
        trip.dropoff_longitude,
    )

    feats = {
        "pickup_longitude": float(trip.pickup_longitude),
        "pickup_latitude": float(trip.pickup_latitude),
        "dropoff_longitude": float(trip.dropoff_longitude),
        "dropoff_latitude": float(trip.dropoff_latitude),
        "passenger_count": int(trip.passenger_count),
        "distance_miles": float(dist_mi),
        "pickup_hour": int(dt.hour),
        "pickup_day": int(dt.day),
        "pickup_month": int(dt.month),
        "pickup_dayofweek": int(spark_dayofweek(dt)),
    }
    return {col: feats[col] for col in ORIGINAL_FEATURE_COLUMNS}


def feature_dict_to_vector(features: dict[str, Any]) -> list[float]:
    """Convert feature dict to ordered float list matching ORIGINAL_FEATURE_COLUMNS."""
    return [float(features[col]) for col in ORIGINAL_FEATURE_COLUMNS]


def validate_finite_features(features: dict[str, Any]) -> list[str]:
    """Return list of invalid/non-finite feature keys."""
    bad = []
    for col in ORIGINAL_FEATURE_COLUMNS:
        val = features.get(col)
        if val is None or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
            bad.append(col)
    return bad
