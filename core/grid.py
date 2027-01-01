"""Vectorized training and serving features using the notebook's UTC clock."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "models" / "grid"
COORDS = [
    "pickup_longitude",
    "pickup_latitude",
    "dropoff_longitude",
    "dropoff_latitude",
]
HUBS = {
    "jfk": (40.6413, -73.7781),
    "lga": (40.7769, -73.8740),
    "ewr": (40.6895, -74.1745),
    "midtown": (40.7580, -73.9855),
    "wallst": (40.7074, -74.0113),
}


def miles(a, b, c, d):
    a, b, c, d = [np.radians(x) for x in (a, b, c, d)]
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return 7917.5226 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def features(data):
    """All inputs available at pickup. First 40 mirror the Spark notebook."""
    x = {k: data[k].to_numpy(dtype=float) for k in COORDS}
    b, a, d, c = x.values()
    t = pd.to_datetime(data.pickup_datetime, utc=True).dt
    hr = t.hour.to_numpy()
    dow = (t.dayofweek.to_numpy() + 1) % 7
    ride = miles(a, b, c, d)
    phi = np.radians(29)
    co, si = np.cos(phi), np.sin(phi)
    u, v, w, z = map(np.radians, (a, b, c, d))
    bearing = np.arctan2(
        np.sin(z - v) * np.cos(w),
        np.cos(u) * np.sin(w) - np.sin(u) * np.cos(w) * np.cos(z - v),
    )
    x.update(
        haversine=ride,
        manhattan=miles(a, b, c, b) + miles(a, b, a, d),
        dlat=abs(c - a),
        dlon=abs(d - b),
        bearing_sin=np.sin(bearing) * (ride > 0),
        bearing_cos=np.cos(bearing) * (ride > 0),
        px=b * co + a * si,
        py=-b * si + a * co,
        dx=d * co + c * si,
        dy=-d * si + c * co,
    )
    for k, (lat, lon) in HUBS.items():
        x["p_" + k] = miles(a, b, lat, lon)
        x["d_" + k] = miles(c, d, lat, lon)
    near = {k: np.minimum(x["p_" + k], x["d_" + k]) for k in ("jfk", "lga", "ewr")}
    x.update(
        jfk=near["jfk"] <= 1.5,
        airport=np.minimum.reduce(list(near.values())) <= 1.5,
        year=t.year.to_numpy(),
        month=t.month.to_numpy(),
        day=t.day.to_numpy(),
        hour=hr,
        weekday=dow + 1,
        weekend=np.isin(dow, [0, 6]),
        rush=(dow > 0) & (dow < 6) & (hr >= 16) & (hr <= 19),
        night=(hr >= 20) | (hr < 6),
        regime=(
            pd.to_datetime(data.pickup_datetime, utc=True)
            >= pd.Timestamp("2012-09-04", tz="UTC")
        ).to_numpy(),
        hour_sin=np.sin(hr * np.pi / 12),
        hour_cos=np.cos(hr * np.pi / 12),
        day_sin=np.sin(dow * np.pi / 3.5),
        day_cos=np.cos(dow * np.pi / 3.5),
        passengers=data.passenger_count.to_numpy(),
    )
    # Project into miles before aligning to Manhattan avenues, 29° east of north.
    east = 69.093 * (d - b) * np.cos((u + w) / 2)
    north = 69.093 * (c - a)
    along = si * east + co * north
    across = co * east - si * north
    x.update(
        avenue=abs(along),
        cross=abs(across),
        grid=abs(along) + abs(across),
        northbound=along,
        eastbound=across,
        detour=(abs(along) + abs(across)) / np.maximum(0.01, ride),
        tiny=ride < 0.07,
        date_index=t.year.to_numpy() * 12 + t.month.to_numpy(),
    )
    return pd.DataFrame(x, index=data.index, dtype="float32")


def clean(data):
    df = data.replace([np.inf, -np.inf], np.nan).dropna().drop_duplicates("key").copy()
    df["pickup_datetime"] = pd.to_datetime(
        df.pickup_datetime, utc=True, errors="coerce"
    )
    df = df[
        df.pickup_datetime.notna()
        & df.passenger_count.between(1, 6)
        & df.fare_amount.between(2.5, 250)
    ]
    for k in COORDS:
        df = df[df[k].between(*((-74.4, -72.8) if "longitude" in k else (40.4, 41.9)))]
    return df[
        miles(
            df.pickup_latitude,
            df.pickup_longitude,
            df.dropoff_latitude,
            df.dropoff_longitude,
        )
        <= 100
    ].reset_index(drop=True)
