"""Independent historical NYC TLC fare-rule calculator (2009–2015).

IMPORTANT:
- Strictly independent from ML prediction (never mixes rule estimates into ML outputs).
- Labeled "Simplified Historical TLC Estimate" because exact slow-traffic wait time,
  real street-routing distance, tolls, tips, and holiday calendars are unavailable.
- All dollar rates and thresholds come exclusively from config.fare_policy.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from config.fare_policy import (
    FARE_POLICIES,
    IMPROVEMENT_SURCHARGE_DATE,
    OVERNIGHT_END_HOUR,
    OVERNIGHT_START_HOUR,
    POLICY_EFFECTIVE_DATE,
    RUSH_END_HOUR,
    RUSH_START_HOUR,
)
from core.feature_engineering import TripInput
from core.route_distance import equirectangular_distance_miles, haversine_distance_miles

# Verified NYC landmark coordinates (lat, lon)
JFK_COORDS = (40.6413, -73.7781)
LGA_COORDS = (40.7769, -73.8740)
EWR_COORDS = (40.6895, -74.1745)
AIRPORT_RADIUS_MILES = 1.5


@dataclass(frozen=True)
class HistoricalFareEstimate:
    """Structured result of the independent Simplified Historical TLC Estimate."""

    total_usd: float
    era_id: str
    period_label: str
    is_jfk_manhattan_flat: bool
    distance_miles: float
    initial_charge_usd: float
    distance_component_usd: float
    jfk_flat_fare_usd: float
    overnight_surcharge_usd: float
    rush_hour_surcharge_usd: float
    mta_state_surcharge_usd: float
    improvement_surcharge_usd: float
    notes_keys: tuple[str, ...]


def infer_fare_era(trip_date: date) -> str:
    """Determine historical policy era from departure date."""
    return "post_2012" if trip_date >= POLICY_EFFECTIVE_DATE else "pre_2012"


def is_in_manhattan(lat: float, lon: float) -> bool:
    """Approximate Manhattan borough bounding polygon check (core island)."""
    return (40.7000 <= lat <= 40.8820) and (-74.0220 <= lon <= -73.9100)


def is_near_point(lat: float, lon: float, target: tuple[float, float], radius_miles: float = AIRPORT_RADIUS_MILES) -> bool:
    return haversine_distance_miles(lat, lon, target[0], target[1]) <= radius_miles


def is_jfk_manhattan_trip(
    pickup_lat: float,
    pickup_lon: float,
    dropoff_lat: float,
    dropoff_lon: float,
) -> bool:
    """Return True when one endpoint is JFK Airport and the other is Manhattan."""
    p_jfk = is_near_point(pickup_lat, pickup_lon, JFK_COORDS)
    d_jfk = is_near_point(dropoff_lat, dropoff_lon, JFK_COORDS)
    p_man = is_in_manhattan(pickup_lat, pickup_lon)
    d_man = is_in_manhattan(dropoff_lat, dropoff_lon)
    return (p_jfk and d_man) or (d_jfk and p_man)


def is_airport_trip(
    pickup_lat: float,
    pickup_lon: float,
    dropoff_lat: float,
    dropoff_lon: float,
) -> bool:
    """Return True when either endpoint is within 1.5 miles of JFK, LGA, or EWR."""
    for target in (JFK_COORDS, LGA_COORDS, EWR_COORDS):
        if is_near_point(pickup_lat, pickup_lon, target) or is_near_point(dropoff_lat, dropoff_lon, target):
            return True
    return False


def is_overnight_hour(hour: int) -> bool:
    """Daily 20:00–05:59 overnight surcharge window."""
    return hour >= OVERNIGHT_START_HOUR or hour < OVERNIGHT_END_HOUR


def is_weekday_rush_hour(hour: int, is_weekday: bool) -> bool:
    """Mon–Fri 16:00–19:59 rush-hour surcharge window (excluding holidays)."""
    return is_weekday and (RUSH_START_HOUR <= hour < RUSH_END_HOUR)


def calculate_historical_tlc_fare(
    trip: TripInput,
    fare_era: str | None = None,
    include_mta_surcharge: bool = True,
    include_improvement_surcharge: bool = True,
) -> HistoricalFareEstimate:
    """Calculate the independent Simplified Historical TLC Estimate (USD).

    For JFK–Manhattan trips:
    - Applies the historical flat fare ($45 pre-Sep 2012, $52 post-Sep 2012).
    - Does NOT add ordinary metered distance charges or overnight surcharge.
    - Notes weekday 4–8 PM surcharge / tolls / tips as documented policy exceptions.
    """
    dt = trip.to_utc_datetime()
    era_id = fare_era if fare_era in FARE_POLICIES else infer_fare_era(dt.date())
    policy = FARE_POLICIES[era_id]

    dist_mi = equirectangular_distance_miles(
        trip.pickup_latitude,
        trip.pickup_longitude,
        trip.dropoff_latitude,
        trip.dropoff_longitude,
    )
    is_weekday = dt.isoweekday() <= 5
    jfk_flat = is_jfk_manhattan_trip(
        trip.pickup_latitude,
        trip.pickup_longitude,
        trip.dropoff_latitude,
        trip.dropoff_longitude,
    )

    notes: list[str] = ["tlc_note_simplified"]

    mta_surcharge = policy["mta_state_surcharge_usd"] if include_mta_surcharge else 0.0
    improvement_surcharge = 0.0
    if include_improvement_surcharge and era_id == "post_2012" and dt.date() >= IMPROVEMENT_SURCHARGE_DATE:
        improvement_surcharge = policy["improvement_surcharge_usd"]

    if jfk_flat:
        initial_charge = 0.0
        distance_component = 0.0
        flat_fare = policy["jfk_manhattan_flat_usd"]
        overnight = 0.0
        rush = 0.0
        notes.append("tlc_note_jfk_flat")
        if is_weekday_rush_hour(dt.hour, is_weekday):
            notes.append("tlc_note_jfk_rush_exception")
        total = flat_fare + mta_surcharge + improvement_surcharge
    else:
        flat_fare = 0.0
        initial_charge = policy["initial_charge_usd"]
        distance_component = dist_mi * policy["rate_per_mile_usd"]
        overnight = policy["overnight_surcharge_usd"] if is_overnight_hour(dt.hour) else 0.0
        rush = policy["rush_hour_surcharge_usd"] if is_weekday_rush_hour(dt.hour, is_weekday) else 0.0
        total = initial_charge + distance_component + overnight + rush + mta_surcharge + improvement_surcharge

    return HistoricalFareEstimate(
        total_usd=round(total, 2),
        era_id=era_id,
        period_label=policy["period_label"],
        is_jfk_manhattan_flat=jfk_flat,
        distance_miles=dist_mi,
        initial_charge_usd=round(initial_charge, 2),
        distance_component_usd=round(distance_component, 2),
        jfk_flat_fare_usd=round(flat_fare, 2),
        overnight_surcharge_usd=round(overnight, 2),
        rush_hour_surcharge_usd=round(rush, 2),
        mta_state_surcharge_usd=round(mta_surcharge, 2),
        improvement_surcharge_usd=round(improvement_surcharge, 2),
        notes_keys=tuple(notes),
    )
