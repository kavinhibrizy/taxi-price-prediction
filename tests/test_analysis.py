"""Regression tests for shared Explorer and Audit views."""

import hashlib
import json

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from components.audit import evaluation, paired_metrics
from components.charts import make_pickup_heatmap
from config.model_config import ORIGINAL_FEATURE_COLUMNS
from core.grid import ROOT
from pages.view_03_model_explorer import EDA_SAMPLE_PATH


def test_calendar_and_feature_coverage():
    sample = pd.read_parquet(EDA_SAMPLE_PATH)
    summary = json.loads(EDA_SAMPLE_PATH.with_name("calendar_summary.json").read_text())
    assert (
        hashlib.sha256(EDA_SAMPLE_PATH.read_bytes()).hexdigest()
        == summary["sample_sha256"]
    )
    assert set(ORIGINAL_FEATURE_COLUMNS) - set(sample) == {"pickup_day", "pickup_month"}
    for name, n in [("pickup_day", 31), ("pickup_month", 12)]:
        assert len(summary[name]["counts"]) == n
        assert sum(summary[name]["counts"].values()) == len(sample)
        assert -1 <= summary[name]["corr"] <= 1


def test_heatmap_selected_weekend_cell():
    df = pd.read_parquet(EDA_SAMPLE_PATH)
    sub = df[df.pickup_dayofweek.isin([1, 7])]
    fig = make_pickup_heatmap(
        sub, days=[7, 1], labels={7: "Sab", 1: "Min"}, selected=(7, 18)
    )
    assert list(fig.data[0].y) == ["Sab", "Min"]
    assert fig.data[0].z[0][18] == len(
        sub[(sub.pickup_dayofweek == 7) & (sub.pickup_hour == 18)]
    )
    assert fig.data[1].y[0] == "Sab"


def test_metrics_use_saved_2015_predictions():
    report, df = evaluation()
    for row, col in zip(paired_metrics(report), ["reference", "estimate"]):
        error = df[col] - df.fare
        assert row["rmse"] == pytest.approx((error**2).mean() ** 0.5)
        assert row["mae"] == pytest.approx(error.abs().mean())
        assert row["n"] == len(df)


@pytest.mark.parametrize("lang", ["en", "id"])
def test_fare_lab_navigation_and_charts(lang):
    app = AppTest.from_file(
        str(ROOT / "deploy/streamlit_app.py"), default_timeout=25
    ).run()
    for view, count in (("explorer", 8), ("audit", 3)):
        app.session_state["fare_desk"] = {"view": view, "lang": lang}
        app.run()
        assert not app.exception
        assert len(app.get("plotly_chart")) == count
        assert app.session_state["lang"] == lang
        if view == "explorer":
            app.selectbox(key="v3_feat_sel").select("pickup_day").run()
            assert not app.exception
            assert len(app.get("plotly_chart")) == 8
            app.selectbox(key=f"v3_fare_cat_{lang}").select("high").run()
            app.button(key="reset_explorer").click().run()
            assert not app.exception
            assert app.selectbox(key=f"v3_fare_cat_{lang}_1").value == "all"
            assert app.selectbox(key="v3_feat_sel_1").value == ORIGINAL_FEATURE_COLUMNS[5]
        else:
            for mode in ["reproduced", "cpu"]:
                app.radio(key="audit_set").set_value(mode).run()
                assert not app.exception
                assert len(app.get("plotly_chart")) == 3
            assert len(app.get("download_button")) == 1
