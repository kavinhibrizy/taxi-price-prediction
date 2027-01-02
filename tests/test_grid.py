"""Numerical contract for the Cloud artifact and public evaluation ledger."""

import numpy as np
import pandas as pd
import pytest

from core.grid import COORDS, DIR, clean, features
from core.meter import day_profile, load
from scripts.train_grid import metrics, select

ROUTE = [-74.0113, 40.7074, -73.9772, 40.7527]
DAY = "2015-05-14"


def test_served_profile_and_tree_explanations():
    out = day_profile(ROUTE, DAY, 1)
    assert len(out["prices"]) == 24
    assert out["prices"][10] == pytest.approx(21.76394, abs=1e-4)
    assert np.argmin(out["prices"]) == 5
    assert not out["airport"]
    np.testing.assert_allclose(np.sum(out["shap"], axis=1), out["prices"], atol=0.0001)
    airport = day_profile([-73.9855, 40.758, -73.7781, 40.6413], DAY, 2)
    assert airport["airport"] and airport["rare"]
    assert min(airport["prices"]) > 22.25


@pytest.mark.parametrize(
    "coords,day,pax",
    [
        (ROUTE, DAY, 0),
        (ROUTE, DAY, 7),
        (ROUTE, "2015-07-01", 2),
        ([np.nan] * 4, DAY, 1),
        ([0] * 4, DAY, 1),
    ],
)
def test_bounds(coords, day, pax):
    with pytest.raises(ValueError):
        day_profile(coords, day, pax)


def test_clean_and_target_independence():
    sample = pd.DataFrame([ROUTE] * 5, columns=COORDS).assign(
        key=["a", "b", "c", "d", "a"],
        fare_amount=[50, 0, 10, 5, 50],
        pickup_datetime=DAY,
        passenger_count=[2, 1, 1, 8, 2],
    )
    sample.loc[2, "pickup_latitude"] = 0
    frame = clean(sample)
    assert frame.key.tolist() == ["a"]
    X = features(frame)
    assert X.shape == (1, 48)
    assert list(X) == load()[1][0].feature_names
    pd.testing.assert_frame_equal(X, features(frame.drop(columns="fare_amount")))
    with pytest.raises(ValueError, match="exclude"):
        select(X, frame.fare_amount)


def test_same_rows_and_validation():
    r, _ = load()
    assert min(r["folds"], key=lambda k: r["folds"][k]["mean_rmse"]) == r["selected"]
    df = pd.read_csv(DIR / "errors.csv")
    assert len(df) == 3382 and r["train"] == 45393
    for tag, key in [("holdout", "estimate"), ("reference", "reference")]:
        actual = metrics(df.fare, df[key])
        for k, v in actual.items():
            assert v == pytest.approx(r[tag][k], abs=1e-6)
    assert r["holdout"]["mae"] < r["reference"]["mae"]
    assert r["delta95"]["rmse"][0] < 0 < r["delta95"]["rmse"][1]
    assert r["delta95"]["mae"][1] < 0


@pytest.mark.parametrize("entry", ["../deploy/streamlit_app.py", "../app.py"])
@pytest.mark.parametrize("view", [None, "classic"])
def test_entry_points_always_open_fare_lab(entry, view):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(entry, default_timeout=20)
    if view:
        app.query_params["view"] = view
    app.run()
    assert not app.exception
    assert "fare_desk" in app.session_state
    assert not app.get("link_button")
