"""Train on the Kaggle 50K sample. Run from the project root with -m."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

from core.grid import DIR, clean, features

SAMPLE = "021d3c33a5e4c2cc8b1bcae233293ec20f6470ce8eae00b660d39384dbf74758"
BASE = dict(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.08,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_lambda=1,
)
BALANCED = dict(
    n_estimators=330,
    max_depth=6,
    learning_rate=0.055,
    subsample=0.9,
    colsample_bytree=0.9,
    reg_lambda=8,
    min_child_weight=10,
)
CANDIDATES = {
    "reference": BASE,
    "grid": BASE,
    "regularized": BALANCED,
    "robust": dict(
        BALANCED,
        objective="reg:pseudohubererror",
        huber_slope=4,
        base_score=10,
        min_child_weight=2,
    ),
    "huber10": dict(
        BALANCED,
        objective="reg:pseudohubererror",
        huber_slope=10,
        base_score=10,
        min_child_weight=4,
    ),
    "huber20": dict(
        BALANCED,
        objective="reg:pseudohubererror",
        huber_slope=20,
        base_score=10,
        min_child_weight=5,
    ),
    "smooth": dict(
        BALANCED, n_estimators=450, max_depth=5, reg_lambda=12, min_child_weight=16
    ),
}


def metrics(y, p):
    diff = np.asarray(p, dtype=float) - np.asarray(y)
    return dict(
        n=len(diff),
        rmse=float(np.sqrt(np.mean(diff**2))),
        mae=float(np.mean(abs(diff))),
        r2=float(1 - np.sum(diff**2) / np.sum((np.asarray(y) - np.mean(y)) ** 2)),
        bias=float(np.mean(diff)),
    )


def fit(X, y, name, year):
    xx = X.iloc[:, :40] if name == "reference" else X
    train = X.year < year
    val = X.year == year
    model = xgb.XGBRegressor(
        **CANDIDATES[name], tree_method="hist", random_state=42, n_jobs=3
    )
    model.fit(xx[train], y[train])
    pred = model.predict(xx[val])
    return model, pred, metrics(y[val], pred)


def select(X, y):
    if X.year.max() >= 2015:
        raise ValueError("Development must exclude 2015")
    scores = {}
    for year in [2013, 2014]:
        preds = {n: fit(X, y, n, year)[1] for n in CANDIDATES}
        for n in ("huber10", "huber20", "robust"):
            preds["regularized+" + n] = (preds["regularized"] + preds[n]) / 2
        for name, p in preds.items():
            scores.setdefault(name, {"folds": []})["folds"].append(
                metrics(y[X.year == year], p)
            )
    for name, s in scores.items():
        s["mean_rmse"] = float(np.mean([f["rmse"] for f in s["folds"]]))
        print(name, s["mean_rmse"], flush=True)
    return min(scores, key=lambda n: scores[n]["mean_rmse"]), scores


def main(path, dev=False):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SAMPLE:
        raise ValueError("Expected the documented Kaggle train.csv")
    df = clean(pd.read_csv(path))
    X = features(df)
    y = df.fare_amount
    train = X.year < 2015
    print(len(df), train.sum(), (~train).sum(), flush=True)
    assert (len(df), train.sum()) == (48775, 45393)
    best, validation = select(X[train], y[train])
    print("Selected", best, flush=True)
    if dev:
        return

    DIR.mkdir(parents=True, exist_ok=True)
    import gzip

    baseline = fit(X, y, "reference", 2015)
    preds = []
    for name in best.split("+"):
        model, p, _ = fit(X, y, name, 2015)
        raw = model.get_booster().save_raw(raw_format="ubj")
        (DIR / (name + ".ubj.gz")).write_bytes(gzip.compress(raw, mtime=0))
        preds.append(p)
    pred = np.mean(preds, axis=0)
    actual = y[~train].to_numpy()
    holdout = metrics(actual, pred)
    print(baseline[2], holdout)
    # Paired differences on the same evaluation rows. Resample trips, not model fits.
    rng = np.random.default_rng(42)
    deltas = []
    for _ in range(2000):
        ix = rng.integers(len(actual), size=len(actual))
        a, b = [metrics(actual[ix], p[ix]) for p in (pred, baseline[1])]
        deltas.append([a[k] - b[k] for k in ("rmse", "mae")])
    ci = np.quantile(deltas, [0.025, 0.975], axis=0).T
    report = dict(
        version=xgb.__version__,
        source_sha256=SAMPLE,
        selected=best,
        folds=validation,
        train=int(train.sum()),
        p95=float(X.haversine[train].quantile(0.95)),
        holdout=holdout,
        reference=baseline[2],
        delta95=dict(rmse=ci[0].tolist(), mae=ci[1].tolist()),
    )
    (DIR / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    test = X[~train]
    # Store an error ledger without trip IDs, dates or precise coordinates.
    ledger = pd.DataFrame(
        dict(
            mi=test.haversine,
            hour=test.hour.astype(int),
            airport=test.airport.astype(int),
            fare=actual,
            estimate=pred,
            reference=baseline[1],
        )
    )
    ledger.to_csv(DIR / "errors.csv", index=False, float_format="%.7f")
    # 0.005 degree pickup bins, no individual pickup/dropoff pairs.
    bins = df.assign(
        lon=(df.pickup_longitude * 200).round() / 200,
        lat=(df.pickup_latitude * 200).round() / 200,
    )
    cells = bins.groupby(["lon", "lat"]).fare_amount.agg(["size", "mean"]).reset_index()
    cells[cells["size"] >= 5].to_csv(
        DIR / "cells.csv", index=False, float_format="%.4f"
    )


if __name__ == "__main__":
    main(sys.argv[1], "--dev" in sys.argv)
