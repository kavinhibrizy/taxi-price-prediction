"""Recover aggregate feature histograms for the exact classic Explorer sample.

Run python -m scripts.calendar_summary /path/to/train.csv. Individual calendar
dates stay out of the public EDA data. Refuse missing or ambiguous matches.
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

from core.grid import COORDS, ROOT
from scripts.train_grid import SAMPLE


def summarize(raw, sample):
    time = pd.to_datetime(raw.pickup_datetime, utc=True).dt
    rows = raw.assign(
        pickup_dayofweek=(time.weekday + 1) % 7 + 1,
        pickup_hour=time.hour,
        pickup_year=time.year,
        pickup_day=time.day,
        pickup_month=time.month,
    )
    keys = COORDS + [
        "fare_amount",
        "passenger_count",
        "pickup_hour",
        "pickup_year",
        "pickup_dayofweek",
    ]
    cols = ["pickup_day", "pickup_month"]
    joined = sample[keys].merge(rows[keys + cols], on=keys, how="left")
    if (
        len(joined) != len(sample)
        or sample.duplicated(keys).any()
        or joined[cols].isna().any().any()
    ):
        raise ValueError("Incomplete or ambiguous calendar join")
    return {
        name: {
            "counts": joined[name].value_counts().sort_index().to_dict(),
            "corr": float(joined[name].corr(joined.fare_amount)),
        }
        for name in cols
    }


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != SAMPLE:
        raise ValueError("Expected Kaggle 50K train.csv")
    data = ROOT / "data" / "sample"
    source = data / "eda_sample.parquet"
    result = summarize(
        pd.read_csv(path, float_precision="round_trip"), pd.read_parquet(source)
    )
    result["sample_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    (data / "calendar_summary.json").write_text(json.dumps(result, indent=2) + "\n")
