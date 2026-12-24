"""Evidence-based Model Reliability guardrails (NO fabricated AI confidence).

Three levels:
1. supported       -> "Supported Scenario"
2. limited_support -> "Limited Model Support" (prediction still shown with warning)
3. out_of_domain   -> "Out of Domain" (invalid inference blocked with clear reason)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from config.fare_policy import MAX_DISTANCE_MILES, MAX_PASSENGERS, MIN_PASSENGERS
from core.fare_rules import is_airport_trip, is_jfk_manhattan_trip
from core.feature_engineering import TripInput, validate_finite_features

# Supported NYC Greater Metro geographic bounds (derived from official Kaggle test.csv)
SUPPORTED_LON_MIN = -74.40
SUPPORTED_LON_MAX = -72.80
SUPPORTED_LAT_MIN = 40.40
SUPPORTED_LAT_MAX = 41.90

# Verified IQR upper bound from original pyspark.ipynb Cell 25
ORIGINAL_IQR_UPPER_USD = 22.25
ORIGINAL_IQR_LOWER_USD = -3.75


@dataclass(frozen=True)
class ReliabilityAssessment:
    """Structured reliability result using translation keys for all messages."""

    level: str  # "supported" | "limited_support" | "out_of_domain"
    label_key: str
    reason_keys: tuple[str, ...]
    allow_inference: bool
    details: dict[str, Any]


def assess_input_validity(trip: TripInput, features: dict[str, Any]) -> list[str]:
    """Check strict domain & finiteness validity prior to running inference."""
    reasons: list[str] = []
    bad_feats = validate_finite_features(features)
    if bad_feats:
        reasons.append("rel_reason_nonfinite")
        return reasons

    if not (MIN_PASSENGERS <= int(trip.passenger_count) <= MAX_PASSENGERS):
        reasons.append("rel_reason_invalid_pax")

    coords = [
        (trip.pickup_latitude, trip.pickup_longitude),
        (trip.dropoff_latitude, trip.dropoff_longitude),
    ]
    for lat, lon in coords:
        if not (math.isfinite(lat) and math.isfinite(lon)):
            reasons.append("rel_reason_nonfinite")
            break
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
            reasons.append("rel_reason_invalid_coords")
            break
        if not (SUPPORTED_LAT_MIN <= lat <= SUPPORTED_LAT_MAX and SUPPORTED_LON_MIN <= lon <= SUPPORTED_LON_MAX):
            reasons.append("rel_reason_outside_nyc")
            break

    dist_mi = float(features["distance_miles"])
    if dist_mi < 0.0 or dist_mi > MAX_DISTANCE_MILES:
        reasons.append("rel_reason_distance_gt_50")

    return list(dict.fromkeys(reasons))


def assess_reliability(
    trip: TripInput,
    features: dict[str, Any],
    model_meta: dict[str, Any],
    predicted_fare: float | None = None,
    training_dist_p95_miles: float = 6.0,
) -> ReliabilityAssessment:
    """Evaluate reliability tier across input validity, distribution, target, and route."""
    invalid_reasons = assess_input_validity(trip, features)
    if invalid_reasons:
        return ReliabilityAssessment(
            level="out_of_domain",
            label_key="reliability_out_of_domain",
            reason_keys=tuple(invalid_reasons),
            allow_inference=False,
            details={"distance_miles": features.get("distance_miles")},
        )

    limited_reasons: list[str] = []
    dist_mi = float(features["distance_miles"])
    is_iqr_model = "IQR" in str(model_meta.get("target_filter", ""))

    jfk_manh = is_jfk_manhattan_trip(
        trip.pickup_latitude,
        trip.pickup_longitude,
        trip.dropoff_latitude,
        trip.dropoff_longitude,
    )
    any_airport = is_airport_trip(
        trip.pickup_latitude,
        trip.pickup_longitude,
        trip.dropoff_latitude,
        trip.dropoff_longitude,
    )

    if is_iqr_model and jfk_manh:
        limited_reasons.append("rel_reason_jfk_iqr")
    elif is_iqr_model and any_airport:
        limited_reasons.append("rel_reason_airport_iqr")

    if dist_mi == 0.0:
        limited_reasons.append("rel_reason_zero_distance")
    elif dist_mi > training_dist_p95_miles:
        limited_reasons.append("rel_reason_rare_distance")

    if predicted_fare is not None:
        if is_iqr_model and predicted_fare > ORIGINAL_IQR_UPPER_USD:
            limited_reasons.append("rel_reason_target_above_iqr")
        elif is_iqr_model and predicted_fare < 0.0:
            limited_reasons.append("rel_reason_negative_pred")

    if limited_reasons:
        return ReliabilityAssessment(
            level="limited_support",
            label_key="reliability_limited",
            reason_keys=tuple(dict.fromkeys(limited_reasons)),
            allow_inference=True,
            details={
                "distance_miles": dist_mi,
                "is_jfk_manhattan": jfk_manh,
                "is_airport_trip": any_airport,
                "p95_distance_miles": training_dist_p95_miles,
                "iqr_upper_usd": ORIGINAL_IQR_UPPER_USD if is_iqr_model else None,
            },
        )

    return ReliabilityAssessment(
        level="supported",
        label_key="reliability_supported",
        reason_keys=("rel_reason_in_range",),
        allow_inference=True,
        details={
            "distance_miles": dist_mi,
            "is_jfk_manhattan": jfk_manh,
            "is_airport_trip": any_airport,
            "p95_distance_miles": training_dist_p95_miles,
        },
    )
