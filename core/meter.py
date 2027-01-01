"""Serve the frozen chronological model and additive TreeSHAP attributions."""

import gzip
import json
from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd
import xgboost as xgb

from core.grid import COORDS, DIR, features


@lru_cache(maxsize=1)
def load():
    report = json.loads((DIR / "results.json").read_text())
    models = []
    for name in report["selected"].split("+"):
        booster = xgb.Booster()
        booster.load_model(
            bytearray(gzip.decompress((DIR / (name + ".ubj.gz")).read_bytes()))
        )
        booster.set_param({"nthread": 2})
        models.append(booster)
    return report, models


def day_profile(coords, day, pax):
    if len(coords) != 4 or not all(
        type(v) in (float, int) and np.isfinite(v) for v in coords
    ):
        raise ValueError("Invalid coordinates")
    if not all(
        -74.065 <= v <= -73.71 if i % 2 == 0 else 40.575 <= v <= 40.89
        for i, v in enumerate(coords)
    ):
        raise ValueError("Outside map")
    if (
        type(pax) != int
        or not 1 <= pax <= 6
        or type(day) != str
        or not date(2009, 1, 1) <= date.fromisoformat(day) <= date(2015, 6, 30)
    ):
        raise ValueError("Invalid scenario")
    trips = pd.DataFrame(dict(zip(COORDS, coords)), index=range(24))
    trips["passenger_count"] = pax
    trips["pickup_datetime"] = pd.date_range(day, periods=24, freq="h", tz="UTC")
    X = features(trips)
    report, models = load()
    preds = []
    parts = []
    for booster in models:
        inputs = X[booster.feature_names]
        matrix = xgb.DMatrix(inputs, nthread=2)
        preds.append(booster.predict(matrix))
        values = booster.predict(matrix, pred_contribs=True)
        # Explicit groups follow the tested schema in core.grid.
        groups = [
            [4, 5, 6, 7, 8, 9, *range(40, 47)],
            [0, 1, 2, 3, 10, 11, 12, 13, *range(20, 24)],
            [*range(14, 20), 24, 25],
            [26, 27, 28, 34, 47],
            [29, 30, 31, 32, 33, 35, 36, 37, 38],
            [39],
        ]
        if sorted(sum(groups, [])) != list(range(X.shape[1])):
            raise ValueError("SHAP groups do not cover feature schema")
        contrib = pd.DataFrame(values[:, :-1], columns=inputs.columns).reindex(
            columns=X.columns, fill_value=0
        )
        parts.append(
            np.column_stack(
                [values[:, -1]] + [contrib.iloc[:, g].sum(axis=1) for g in groups]
            )
        )
    return dict(
        mi=float(X.haversine.iloc[0]),
        airport=bool(X.airport.iloc[0]),
        rare=bool(X.haversine.iloc[0] > report["p95"]),
        prices=np.mean(preds, axis=0).tolist(),
        shap=np.mean(parts, axis=0).tolist(),
    )
