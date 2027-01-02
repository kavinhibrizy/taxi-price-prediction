"""View 03 — Model & Data Explorer (6 Interactive Explorers + Balanced 5-Section Grid)."""

from __future__ import annotations

import hashlib
import json

import pandas as pd
import streamlit as st

from components.analysis import chart, heading
from components.charts import (
    make_distance_distribution_chart,
    make_distance_vs_fare_scatter,
    make_fare_distribution_chart,
    make_feature_distribution_mini_chart,
    make_feature_importance_chart,
    make_pickup_heatmap,
    make_pre_post_2012_chart,
)
from config.model_config import ORIGINAL_FEATURE_COLUMNS
from config.settings import PROJECT_ROOT
from core.i18n import get_lang, t
from core.inference import get_cached_registry

EDA_SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "eda_sample.parquet"
REPRO_META_PATH = PROJECT_ROOT / "data" / "metadata" / "reproduction_summary.json"

@st.cache_data(show_spinner=False)
def _calendar():
    path = EDA_SAMPLE_PATH.with_name("calendar_summary.json")
    if not path.exists():
        return {}
    stats = json.loads(path.read_text())
    return stats if stats["sample_sha256"] == hashlib.sha256(EDA_SAMPLE_PATH.read_bytes()).hexdigest() else {}


def _reset():
    # Remount all inputs together so the browser drops its previous widget values.
    st.session_state["explorer_revision"] = st.session_state.get("explorer_revision", 0) + 1


@st.cache_data(show_spinner=False)
def _load_eda_sample() -> pd.DataFrame | None:
    if EDA_SAMPLE_PATH.exists():
        return pd.read_parquet(EDA_SAMPLE_PATH)
    return None


@st.cache_data(show_spinner=False)
def _load_repro_meta() -> dict | None:
    if REPRO_META_PATH.exists():
        return json.loads(REPRO_META_PATH.read_text(encoding="utf-8"))
    return None


def _fmt_bound_usd(val: float) -> str:
    return f"-${abs(val):.2f}" if val < 0 else f"${val:.2f}"


def _feature_specs() -> dict[str, tuple[str, str, str]]:
    return {
        "pickup_longitude": ("Double", t("v3_range_nyc"), "v3_role_coord"),
        "pickup_latitude": ("Double", t("v3_range_nyc"), "v3_role_coord"),
        "dropoff_longitude": ("Double", t("v3_range_nyc"), "v3_role_coord"),
        "dropoff_latitude": ("Double", t("v3_range_nyc"), "v3_role_coord"),
        "passenger_count": ("Integer", "1–6", "v3_role_pax"),
        "distance_miles": ("Double", f"0–50 {t('v3_unit_mi')}", "v3_role_dist"),
        "pickup_hour": ("Integer", "0–23", "v3_role_time"),
        "pickup_day": ("Integer", "1–31", "v3_role_time"),
        "pickup_month": ("Integer", "1–12", "v3_role_time"),
        "pickup_dayofweek": ("Integer", t("v3_range_dow"), "v3_role_time"),
    }


def _feature_rows_html() -> str:
    specs = _feature_specs()
    rows = []
    for idx, feat in enumerate(ORIGINAL_FEATURE_COLUMNS, start=1):
        dtype, rng, role_key = specs[feat]
        rows.append(
            f"<tr>"
            f"<td class='num'>{idx}</td>"
            f"<td class='fd-mono'>{feat}</td>"
            f"<td class='fd-mono'>{dtype}</td>"
            f"<td class='fd-mono'>{rng}</td>"
            f"<td>{t(role_key)}</td>"
            f"</tr>"
        )
    return "".join(rows)


def render(*, lab=False) -> None:
    """Render balanced 5-section interactive Model & Data Explorer."""
    lang_code = get_lang()

    if lab:
        heading("v3")
    else:
        st.markdown(
            f"""
            <div class="fd-page-header">
              <div class="fd-kicker">{t("v3_kicker")}</div>
              <h1 class="fd-page-title">{t("v3_title")}</h1>
              <div class="fd-page-subtitle">{t("v3_subtitle")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    repro_meta = _load_repro_meta()
    eda_df = _load_eda_sample()
    registry = get_cached_registry()

    # Flat editorial stat strip (no nested outer white box)
    if repro_meta:
        iqr_str = f"[{_fmt_bound_usd(repro_meta['iqr_lower'])}, {_fmt_bound_usd(repro_meta['iqr_upper'])}]"
        st.markdown(
            f"""
            <div class="fd-stat-strip">
              <div class="fd-stat-card">
                <div class="fd-stat-label">{t("v3_raw_rows")}</div>
                <div class="fd-stat-value">{repro_meta["raw_rows"]:,}</div>
              </div>
              <div class="fd-stat-card">
                <div class="fd-stat-label">{t("v3_iqr_rows")}</div>
                <div class="fd-stat-value">{repro_meta["iqr_rows"]:,}</div>
              </div>
              <div class="fd-stat-card">
                <div class="fd-stat-label">{t("v3_split_rows")}</div>
                <div class="fd-stat-value">{repro_meta["train_rows_80"]:,} / {repro_meta["test_rows_20"]:,}</div>
              </div>
              <div class="fd-stat-card">
                <div class="fd-stat-label">{t("v3_iqr_bounds")}</div>
                <div class="fd-stat-value">{iqr_str}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if eda_df is None:
        st.warning(t("v3_data_missing"))
        return

    revision = st.session_state.get("explorer_revision", 0) if lab else 0
    suffix = f"_{revision}" if revision else ""
    if lab:
        info, reset = st.columns([5, 1],vertical_alignment="center")
        info.caption(t("v3_sample",n=len(eda_df))+" "+t("v3_cap"))
        reset.button(t("v3_reset"),key="reset_explorer", on_click=_reset, width="stretch")

    # -----------------------------------------------------------------------
    # SECTION 1 (70% / 30%): Interactive Fare Distribution + Distance Dist
    # -----------------------------------------------------------------------
    s1_left, s1_right = st.columns([2.33, 1.0], gap="medium")
    with s1_left:
        with st.container(border=True, key="plotpanel_fare"):
            st.markdown(f"**{t('v3_fare_exp_title')}**")
            fc1, fc2 = st.columns([1.6, 1.0], vertical_alignment="bottom")
            with fc1:
                fare_rng = st.slider(t("v3_fare_range_lbl"), 2.5, 80.0, (2.5, 60.0), step=0.5, key="v3_fare_rng" + suffix)
            with fc2:
                fare_cat = st.selectbox(
                    t("v3_fare_cat_lbl"),
                    options=["all", "short", "mid", "high"],
                    format_func=lambda c: t(f"v3_cat_{c}",lang=lang_code),
                    key=f"v3_fare_cat_{lang_code}" + suffix,
                )
            sub_fare = eda_df[(eda_df["fare_amount"] >= fare_rng[0]) & (eda_df["fare_amount"] <= fare_rng[1])]
            if fare_cat == "short":
                sub_fare = sub_fare[sub_fare["fare_amount"] <= 12.50]
            elif fare_cat == "mid":
                sub_fare = sub_fare[(sub_fare["fare_amount"] > 12.50) & (sub_fare["fare_amount"] <= 22.25)]
            elif fare_cat == "high":
                sub_fare = sub_fare[sub_fare["fare_amount"] > 22.25]

            if len(sub_fare) > 0:
                st.caption(t("v3_filtered_stats", n=len(sub_fare), mean=sub_fare["fare_amount"].mean(), med=sub_fare["fare_amount"].median()))
            else:
                st.caption(t("v3_empty"))
            bounds = {"all": (2.5,80), "short": (2.5,12.5), "mid": (12.5,22.25), "high": (22.25,80)}
            left, right = bounds[fare_cat]
            highlight = (max(fare_rng[0],left),min(fare_rng[1],right)) if len(sub_fare) else None
            chart(make_fare_distribution_chart(eda_df, highlight_range=highlight),lab=lab)

    with s1_right:
        with st.container(border=True, key="plotpanel_distance"):
            st.markdown(f"**{t('v3_chart_dist_hist')}**")
            d_mean = float(eda_df["distance_miles"].mean())
            d_med = float(eda_df["distance_miles"].median())
            d_p95 = float(repro_meta["distance_p95_miles"]) if repro_meta else float(eda_df["distance_miles"].quantile(0.95))
            st.markdown(
                f"""
                <div class="fd-kv-row"><span class="fd-kv-label">{t("v3_mean_median")}</span><span class="fd-kv-val">{d_mean:.2f} / {d_med:.2f} {t('v3_unit_mi')}</span></div>
                <div class="fd-kv-row"><span class="fd-kv-label">p95 ({t('v3_iqr_rows')})</span><span class="fd-kv-val">{d_p95:.2f} {t('v3_unit_mi')}</span></div>
                """,
                unsafe_allow_html=True,
            )
            chart(make_distance_distribution_chart(eda_df, height=377), lab=lab)

    # -----------------------------------------------------------------------
    # SECTION 2 (Full Width): Pickup Activity Heatmap (7 x 24)
    # -----------------------------------------------------------------------
    with st.container(border=True, key="plotpanel_week"):
        hm_top1, hm_top2, hm_top3, hm_top4 = st.columns([1.6, 0.9, 0.85, 1.15], vertical_alignment="center")
        with hm_top1:
            st.markdown(
                f"<div style='padding-top:10px;'><span class='fd-section-title' style='font-size:15px;'>{t('v3_heatmap_title')}</span></div>",
                unsafe_allow_html=True,
            )
        with hm_top2:
            hm_filter = st.selectbox(
                t("v3_heatmap_filter"),
                options=["all", "weekday", "weekend"],
                format_func=lambda k: t(f"v3_hm_{k}",lang=lang_code),
                key=f"v3_hm_filter_{lang_code}" + suffix,
            )
        with hm_top3:
            if lang_code == "id":
                dow_map = {2: "Sen", 3: "Sel", 4: "Rab", 5: "Kam", 6: "Jum", 7: "Sab", 1: "Min"}
            else:
                dow_map = {2: "Mon", 3: "Tue", 4: "Wed", 5: "Thu", 6: "Fri", 7: "Sat", 1: "Sun"}
            days = {"all":[2,3,4,5,6,7,1],"weekday":[2,3,4,5,6],"weekend":[7,1]}[hm_filter]
            pick_day = st.selectbox(t("v3_hm_cell_pick"), options=days, format_func=lambda d: dow_map[d], key=f"v3_hm_day_{lang_code}_{hm_filter}" + suffix)
        with hm_top4:
            pick_hr = st.slider(t("v3_axis_hour"), 0, 23, 18, key="v3_hm_hr" + suffix)

        hm_df = eda_df.copy()
        if hm_filter == "weekday":
            hm_df = hm_df[~hm_df["pickup_dayofweek"].isin([1, 7])]
        elif hm_filter == "weekend":
            hm_df = hm_df[hm_df["pickup_dayofweek"].isin([1, 7])]

        cell_df = hm_df[(hm_df["pickup_dayofweek"] == pick_day) & (hm_df["pickup_hour"] == pick_hr)]
        cell_mean = float(cell_df["fare_amount"].mean()) if len(cell_df) > 0 else 0.0
        peak_row = hm_df.groupby(["pickup_dayofweek", "pickup_hour"])["fare_amount"].count().idxmax() if len(hm_df) > 0 else (2, 18)
        st.caption(
            f"{t('v3_hm_cell_info', day=dow_map[pick_day], hour=pick_hr, count=len(cell_df), mean=cell_mean)} · "
            f"{t('v3_peak')} · {dow_map.get(int(peak_row[0]), 'Mon')} {int(peak_row[1]):02d}:00 UTC"
        )
        chart(make_pickup_heatmap(hm_df,days=days,labels=dow_map,selected=(pick_day,pick_hr)), lab=lab)

    # -----------------------------------------------------------------------
    # SECTION 3 (65% / 35%): Interactive Distance vs Fare + Feature Explorer
    # -----------------------------------------------------------------------
    s3_left, s3_right = st.columns([1.86, 1.0], gap="medium")
    with s3_left:
        with st.container(border=True, key="plotpanel_scatter"):
            st.markdown(f"**{t('v3_dist_exp_title')}**")
            dc1, dc2, dc3 = st.columns([1.2, 1.2, 0.9], vertical_alignment="bottom")
            dist_rng = dc1.slider(t("v3_dist_range_lbl"), 0.0, 25.0, (0.0, 18.0), step=0.5, key="v3_dist_rng" + suffix)
            sc_fare_rng = dc2.slider(t("v3_fare_range_lbl"), 2.5, 100.0, (2.5, 70.0), step=1.0, key="v3_sc_fare_rng" + suffix)
            pax_opt = dc3.selectbox(t("v3_pax_filter_lbl"), options=["all", 1, 2, 3, 4, 5, 6], format_func=lambda n: t("v3_every", lang=lang_code) if n=="all" else str(n), key="v3_sc_pax" + suffix)

            sc_df = eda_df[
                eda_df["distance_miles"].between(dist_rng[0], dist_rng[1])
                & eda_df["fare_amount"].between(sc_fare_rng[0], sc_fare_rng[1])
            ]
            if pax_opt != "all":
                sc_df = sc_df[sc_df["passenger_count"] == int(pax_opt)]
            if sc_df.empty:
                st.caption(t("v3_empty"))
            else:
                varied = sc_df.distance_miles.nunique()>1 and sc_df.fare_amount.nunique()>1
                if varied and len(sc_df)>2:
                    sub_r = float(sc_df.distance_miles.corr(sc_df.fare_amount))
                    st.caption(t("v3_dist_stats",n=len(sc_df),r=sub_r)+" "+t("v3_drawn",n=min(2500,len(sc_df))))
                else:
                    st.caption(t("v3_undefined"))
                chart(make_distance_vs_fare_scatter(sc_df),lab=lab)

    with s3_right:
        with st.container(border=True, key="plotpanel_features"):
            st.markdown(f"**{t('v3_feat_exp_title')}**")
            sel_feat = st.selectbox(t("v3_feat_select"), options=list(ORIGINAL_FEATURE_COLUMNS), index=5, key="v3_feat_sel" + suffix)
            sel_imp_mod = st.selectbox(
                t("v3_feat_model"),
                options=["original_gbt", "original_rf"],
                format_func=lambda m: "GBT" if m == "original_gbt" else "Random Forest",
                key=f"v3_feat_mod_{lang_code}" + suffix,
            )
            specs = _feature_specs()[sel_feat]
            imp_val = registry[sel_imp_mod].metadata().get("feature_importances", {}).get(sel_feat, 0.0)
            distribution = eda_df
            if sel_feat in eda_df.columns:
                corr_val = float(eda_df[sel_feat].corr(eda_df["fare_amount"]))
            else:
                agg = _calendar().get(sel_feat,{})
                corr_val = agg.get("corr")
                if agg:
                    distribution = pd.DataFrame({sel_feat:[int(day) for day,n in agg["counts"].items() for _ in range(n)]})

            st.markdown(
                f"""
                <div class="fd-kv-row"><span class="fd-kv-label">{t("v3_col_type")}</span><span class="fd-kv-val">{specs[0]}</span></div>
                <div class="fd-kv-row"><span class="fd-kv-label">{t("v3_col_range")}</span><span class="fd-kv-val">{specs[1]}</span></div>
                <div class="fd-kv-row"><span class="fd-kv-label">{t("v3_feat_imp_lbl")}</span><span class="fd-kv-val">{imp_val:.4f}</span></div>
                <div class="fd-kv-row"><span class="fd-kv-label">{t("v3_feat_corr_lbl")}</span><span class="fd-kv-val">{f"{corr_val:.3f}" if corr_val is not None else "N/A"}</span></div>
                """,
                unsafe_allow_html=True,
            )
            chart(make_feature_distribution_mini_chart(distribution, sel_feat), lab=lab)

    # -----------------------------------------------------------------------
    # SECTION 4 (2 aligned columns): GBT vs RF Feature Importance
    # -----------------------------------------------------------------------
    st.markdown(f"### {t('v3_importance_title')}")
    fi_c1, fi_c2 = st.columns(2, gap="medium")
    gbt_imp = registry["original_gbt"].metadata().get("feature_importances", {})
    rf_imp = registry["original_rf"].metadata().get("feature_importances", {})
    with fi_c1:
        with st.container(border=True, key="plotpanel_gbt"):
            chart(make_feature_importance_chart(gbt_imp, "GBT — PySpark MLlib (1.0-reproduced)"), lab=lab,title="GBT · PySpark MLlib")
    with fi_c2:
        with st.container(border=True, key="plotpanel_rf"):
            chart(make_feature_importance_chart(rf_imp, "Random Forest — PySpark MLlib (1.0-reproduced)"), lab=lab,title="Random Forest · PySpark MLlib")

    # -----------------------------------------------------------------------
    # SECTION 5 (Full Width): Historical Fare Era Comparison
    # -----------------------------------------------------------------------
    with st.container(border=True, key="plotpanel_era"):
        ec1, ec2 = st.columns([2.2, 1.0], vertical_alignment="bottom")
        with ec1:
            st.markdown(f"**{t('v3_era_title')}**")
            st.caption(t("v3_era_note"))
        with ec2:
            era_mode = st.selectbox(
                t("v3_era_mode"),
                options=["both", "pre", "post"],
                format_func=lambda m: t("v3_era_both", lang=lang_code) if m == "both" else ("2009–2012" if m == "pre" else "2013–2015"),
                key=f"v3_era_mode_{lang_code}" + suffix,
            )
        chart(make_pre_post_2012_chart(eda_df, mode=era_mode), lab=lab)

    # Verified 10-feature schema table
    st.markdown(
        f"""
        <div class="fd-panel fd-panel-dark-accent">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v3_schema_title")}</div>
              <div class="fd-section-caption">{t("v3_schema_caption")}</div>
            </div>
            <span class="fd-badge fd-badge-success">original_10_v1</span>
          </div>
          <div class="fd-table-wrap" tabindex="0">
            <table class="fd-table">
              <thead>
                <tr>
                  <th style="text-align:right;">{t("v3_col_order")}</th>
                  <th>{t("v3_col_feature")}</th>
                  <th>{t("v3_col_type")}</th>
                  <th>{t("v3_col_range")}</th>
                  <th>{t("v3_col_role")}</th>
                </tr>
              </thead>
              <tbody>{_feature_rows_html()}</tbody>
            </table>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
