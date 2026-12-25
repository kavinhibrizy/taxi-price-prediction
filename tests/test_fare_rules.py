"""Tests for the independent Simplified Historical TLC Fare Calculator."""

from __future__ import annotations

import math
from datetime import datetime, timezone

from core.fare_rules import calculate_historical_tlc_fare
from core.feature_engineering import TripInput


def _midtown_trip(dt: datetime) -> TripInput:
    return TripInput(
        pickup_latitude=40.7074,
        pickup_longitude=-74.0113,
        dropoff_latitude=40.7527,
        dropoff_longitude=-73.9772,
        passenger_count=1,
        pickup_datetime_utc=dt,
    )


def _jfk_manhattan_trip(dt: datetime) -> TripInput:
    return TripInput(
        pickup_latitude=40.7580,
        pickup_longitude=-73.9855,
        dropoff_latitude=40.6413,
        dropoff_longitude=-73.7781,
        passenger_count=2,
        pickup_datetime_utc=dt,
    )


def test_pre_vs_post_2012_metered_rate() -> None:
    pre = calculate_historical_tlc_fare(_midtown_trip(datetime(2011, 5, 11, 10, 0, tzinfo=timezone.utc)))
    post = calculate_historical_tlc_fare(_midtown_trip(datetime(2014, 5, 14, 10, 0, tzinfo=timezone.utc)))
    assert pre.era_id == "pre_2012"
    assert post.era_id == "post_2012"
    assert post.total_usd > pre.total_usd
    assert pre.overnight_surcharge_usd == 0.0
    assert pre.rush_hour_surcharge_usd == 0.0
    assert math.isclose(pre.distance_component_usd, pre.distance_miles * 2.00, abs_tol=0.02)
    assert math.isclose(post.distance_component_usd, post.distance_miles * 2.50, abs_tol=0.02)


def test_overnight_and_weekday_rush_surcharges() -> None:
    # Wednesday 22:00 -> overnight ($0.50), no rush
    night = calculate_historical_tlc_fare(_midtown_trip(datetime(2014, 5, 14, 22, 0, tzinfo=timezone.utc)))
    assert night.overnight_surcharge_usd == 0.50
    assert night.rush_hour_surcharge_usd == 0.0

    # Wednesday 17:00 -> rush ($1.00), no overnight
    rush = calculate_historical_tlc_fare(_midtown_trip(datetime(2014, 5, 14, 17, 0, tzinfo=timezone.utc)))
    assert rush.rush_hour_surcharge_usd == 1.00
    assert rush.overnight_surcharge_usd == 0.0

    # Saturday 17:00 -> weekend, NO weekday rush surcharge
    wknd = calculate_historical_tlc_fare(_midtown_trip(datetime(2014, 5, 17, 17, 0, tzinfo=timezone.utc)))
    assert wknd.rush_hour_surcharge_usd == 0.0


def test_jfk_flat_fare_no_double_counting() -> None:
    pre = calculate_historical_tlc_fare(_jfk_manhattan_trip(datetime(2011, 5, 11, 22, 0, tzinfo=timezone.utc)))
    post = calculate_historical_tlc_fare(_jfk_manhattan_trip(datetime(2014, 5, 14, 17, 0, tzinfo=timezone.utc)))
    assert pre.is_jfk_manhattan_flat is True
    assert pre.jfk_flat_fare_usd == 45.00
    assert pre.distance_component_usd == 0.0
    assert pre.overnight_surcharge_usd == 0.0  # NOT double-counted
    assert pre.initial_charge_usd == 0.0

    assert post.jfk_flat_fare_usd == 52.00
    assert "tlc_note_jfk_rush_exception" in post.notes_keys


def test_improvement_surcharge_starts_jan_2015() -> None:
    dec_2014 = calculate_historical_tlc_fare(_midtown_trip(datetime(2014, 12, 31, 10, 0, tzinfo=timezone.utc)))
    jan_2015 = calculate_historical_tlc_fare(_midtown_trip(datetime(2015, 1, 2, 10, 0, tzinfo=timezone.utc)))
    assert dec_2014.improvement_surcharge_usd == 0.0
    assert jan_2015.improvement_surcharge_usd == 0.30
