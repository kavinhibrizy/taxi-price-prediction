"""Equirectangular distance calculation matching pyspark.ipynb exactly.

Original notebook formula (Cells 28 & 33):
    x = (radians(lon2) - radians(lon1)) * cos((radians(lat1) + radians(lat2)) / 2)
    y = radians(lat2) - radians(lat1)
    distance_miles = sqrt(x * x + y * y) * 3959.0

NOTE: Displayed distances must always be labeled "Approximate straight-line distance",
never road distance or ETA.
"""

from __future__ import annotations

import math

from config.model_config import EARTH_RADIUS_MILES_ORIGINAL


def equirectangular_distance_miles(
    pickup_lat: float,
    pickup_lon: float,
    dropoff_lat: float,
    dropoff_lon: float,
    earth_radius_miles: float = EARTH_RADIUS_MILES_ORIGINAL,
) -> float:
    """Compute Equirectangular distance in miles matching the original notebook."""
    lat1_rad = math.radians(float(pickup_lat))
    lon1_rad = math.radians(float(pickup_lon))
    lat2_rad = math.radians(float(dropoff_lat))
    lon2_rad = math.radians(float(dropoff_lon))

    x = (lon2_rad - lon1_rad) * math.cos((lat1_rad + lat2_rad) / 2.0)
    y = lat2_rad - lat1_rad
    return math.sqrt(x * x + y * y) * earth_radius_miles


def haversine_distance_miles(
    pickup_lat: float,
    pickup_lon: float,
    dropoff_lat: float,
    dropoff_lon: float,
    earth_radius_miles: float = 3958.7613,
) -> float:
    """Compute great-circle Haversine distance in miles (for comparison/policy checks)."""
    rlat1 = math.radians(float(pickup_lat))
    rlon1 = math.radians(float(pickup_lon))
    rlat2 = math.radians(float(dropoff_lat))
    rlon2 = math.radians(float(dropoff_lon))
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = math.sin(dlat / 2.0) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlon / 2.0) ** 2
    a = min(1.0, max(0.0, a))
    return 2.0 * earth_radius_miles * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
