"""Centralized historical NYC Yellow Cab fare policy parameters (2009–2015).

IMPORTANT:
These constants represent the project's simplified historical policy assumptions
and verified major NYC TLC rate milestones. They are intentionally isolated from
ML prediction code. Live calculation logic will be implemented in Phase 4.
"""

from __future__ import annotations

from datetime import date

POLICY_EFFECTIVE_DATE = date(2012, 9, 4)
IMPROVEMENT_SURCHARGE_DATE = date(2015, 1, 1)

# Historical fare parameters by policy era
FARE_POLICIES = {
    "pre_2012": {
        "era_id": "pre_2012",
        "period_label": "Jan 1, 2009 – Sep 3, 2012",
        "initial_charge_usd": 2.50,
        "rate_per_mile_usd": 2.00,  # $0.40 per 1/5 mile
        "jfk_manhattan_flat_usd": 45.00,
        "overnight_surcharge_usd": 0.50,  # 20:00–06:00 daily
        "rush_hour_surcharge_usd": 1.00,  # 16:00–20:00 weekdays (excl. holidays)
        "mta_state_surcharge_usd": 0.50,
        "improvement_surcharge_usd": 0.00,
    },
    "post_2012": {
        "era_id": "post_2012",
        "period_label": "Sep 4, 2012 – Jun 30, 2015",
        "initial_charge_usd": 2.50,
        "rate_per_mile_usd": 2.50,  # $0.50 per 1/5 mile
        "jfk_manhattan_flat_usd": 52.00,
        "overnight_surcharge_usd": 0.50,  # 20:00–06:00 daily
        "rush_hour_surcharge_usd": 1.00,  # 16:00–20:00 weekdays (excl. holidays)
        "mta_state_surcharge_usd": 0.50,
        "improvement_surcharge_usd": 0.30,  # Applied from Jan 1, 2015
    },
}

# Time window boundaries (24-hour clock)
OVERNIGHT_START_HOUR = 20  # Inclusive (20:00)
OVERNIGHT_END_HOUR = 6     # Exclusive (up to 05:59)
RUSH_START_HOUR = 16       # Inclusive (16:00)
RUSH_END_HOUR = 20         # Exclusive (up to 19:59)

# Note: JFK–Manhattan flat-rate exceptions (weekday 16:00–20:00 surcharge,
# tolls, tips, and slow-traffic time charges) are documented explicitly in Phase 4.
MIN_PASSENGERS = 1
MAX_PASSENGERS = 6
MAX_DISTANCE_MILES = 50.0
