"""View 02 — Route & Fare Analysis (A: Comparison, B: What-If & Explorer, C: Scenario A/B)."""

from __future__ import annotations

from datetime import date, datetime, time, timezone

import pandas as pd
import streamlit as st

from components.map_view import PRESET_ROUTES
from components.reliability_badge import render_reliability_badge
from config.fare_policy import FARE_POLICIES
from config.model_config import DEFAULT_MODEL_ID, MODEL_CATALOG
from core.fare_rules import calculate_historical_tlc_fare, is_overnight_hour, is_weekday_rush_hour
from core.feature_engineering import TripInput
from core.i18n import get_lang, t
from core.inference import get_cached_registry, predict_ml_fare


def _fmt_signed_usd(val: float) -> str:
    return f"+${val:.2f}" if val >= 0 else f"-${abs(val):.2f}"


def render() -> None:
    """Render Route & Fare Analysis organized into 3 clean sections."""
    registry = get_cached_registry()
    lang_code = get_lang()

    st.markdown(
        f"""
        <div class="fd-page-header">
          <div class="fd-kicker">{t("v2_kicker")}</div>
          <h1 class="fd-page-title">{t("v2_title")}</h1>
          <div class="fd-page-subtitle">{t("v2_subtitle")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pickup = st.session_state.get("pickup")
    dropoff = st.session_state.get("dropoff")
    if not pickup or not dropoff:
        st.info(t("v2_no_route"))
        pickup = PRESET_ROUTES["times_sq_jfk"]["pickup"]
        dropoff = PRESET_ROUTES["times_sq_jfk"]["dropoff"]
        route_label = t("preset_times_sq_jfk")
    else:
        route_label = f"{st.session_state.get('pickup_label', '')} → {st.session_state.get('dropoff_label', '')}"

    # Read What-If controls from session_state first so Section A renders visually above Section B
    wi_hour = int(st.session_state.get("wi_hour_slider", st.session_state.get("trip_hour_val", 17)))
    wi_day_type = st.session_state.get("wi_day_type_val", "weekday")
    wi_era = st.session_state.get("wi_era_val", "post_2012")
    wi_pax = int(st.session_state.get("wi_pax_val", st.session_state.get("trip_passengers_val", 1)))

    base_date = date(2014, 5, 14) if wi_day_type == "weekday" else date(2014, 5, 17)
    if wi_era == "pre_2012":
        base_date = date(2011, 5, 11) if wi_day_type == "weekday" else date(2011, 5, 14)
    wi_dt = datetime.combine(base_date, time(hour=wi_hour, minute=0), tzinfo=timezone.utc)
    wi_trip = TripInput(float(pickup[0]), float(pickup[1]), float(dropoff[0]), float(dropoff[1]), wi_pax, wi_dt)

    model_id = st.session_state.get("selected_model_id", DEFAULT_MODEL_ID)
    model_adapter = registry.get(model_id, registry[DEFAULT_MODEL_ID])
    ml_res = predict_ml_fare(wi_trip, model_adapter)
    tlc_res = calculate_historical_tlc_fare(wi_trip, fare_era=wi_era)

    # -----------------------------------------------------------------------
    # A — Fare Comparison + Fare Component Explorer
    # -----------------------------------------------------------------------
    st.markdown(f"### {t('v2_sec_a')}")
    flags = []
    if is_overnight_hour(wi_hour):
        flags.append(t("v2_flag_overnight"))
    if is_weekday_rush_hour(wi_hour, wi_day_type == "weekday"):
        flags.append(t("v2_flag_rush"))
    flag_str = " · ".join(flags) if flags else t("v2_flag_none")
    day_badge = t("v2_day_weekday") if wi_day_type == "weekday" else t("v2_day_weekend")
    jfk_yn = t("val_yes") if tlc_res.is_jfk_manhattan_flat else t("val_no")

    ml_str = f"${ml_res.prediction_usd:.2f}" if ml_res.prediction_usd is not None else "—"
    diff_str = _fmt_signed_usd(ml_res.prediction_usd - tlc_res.total_usd) if ml_res.prediction_usd is not None else "—"

    col_left, col_right = st.columns([1.38, 1.0], gap="medium")
    with col_left:
        notes_html = "".join(f"<li>{t(nk)}</li>" for nk in tlc_res.notes_keys)
        jfk_row = (
            f"<tr><td>{t('v2_comp_jfk_flat_applied')}</td><td class='num'>${tlc_res.jfk_flat_fare_usd:.2f}</td></tr>"
            if tlc_res.is_jfk_manhattan_flat
            else (
                f"<tr><td>{t('v2_comp_initial')}</td><td class='num'>${tlc_res.initial_charge_usd:.2f}</td></tr>"
                f"<tr><td>{t('v2_comp_distance')} ({tlc_res.distance_miles:.2f} {t('v3_unit_mi')})</td><td class='num'>${tlc_res.distance_component_usd:.2f}</td></tr>"
                f"<tr><td>{t('v2_comp_overnight')}</td><td class='num'>${tlc_res.overnight_surcharge_usd:.2f}</td></tr>"
                f"<tr><td>{t('v2_comp_rush')}</td><td class='num'>${tlc_res.rush_hour_surcharge_usd:.2f}</td></tr>"
            )
        )
        era_period_lbl = t("v2_period_pre_dates") if wi_era == "pre_2012" else t("v2_period_post_dates")
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="fd-panel-header">
                  <div>
                    <div class="fd-section-title">{t("v2_breakdown_title")}</div>
                    <div class="fd-section-caption">{t("historical_estimate")} · {era_period_lbl}</div>
                  </div>
                  <span class="fd-badge fd-badge-yellow">{wi_hour:02d}:00 UTC</span>
                </div>
                <table class="fd-table">
                  <tbody>
                    {jfk_row}
                    <tr><td>{t("v2_comp_mta")}</td><td class="num">${tlc_res.mta_state_surcharge_usd:.2f}</td></tr>
                    <tr><td>{t("v2_comp_improvement")}</td><td class="num">${tlc_res.improvement_surcharge_usd:.2f}</td></tr>
                    <tr style="border-top:2px solid #20262D;">
                      <td><strong>{t("v2_comp_total_rule")}</strong></td>
                      <td class="num"><strong>${tlc_res.total_usd:.2f}</strong></td>
                    </tr>
                    <tr>
                      <td><strong>{t("predicted_fare")} ({ml_res.model_name})</strong></td>
                      <td class="num"><strong>{ml_str}</strong></td>
                    </tr>
                    <tr>
                      <td>{t("v2_diff_ml_rule")}</td>
                      <td class="num">{diff_str}</td>
                    </tr>
                  </tbody>
                </table>
                <div class="fd-callout"><ul style="margin:0;padding-left:18px;">{notes_html}</ul></div>
                """,
                unsafe_allow_html=True,
            )

    with col_right:
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #DCE1E5;padding-bottom:8px;margin-bottom:8px;">
                  <span class="fd-section-title">{t("v2_surcharge_flags")}</span>
                  <span class="fd-badge fd-badge-neutral">{day_badge}</span>
                </div>
                <div class="fd-kv-row">
                  <span class="fd-kv-label">{t("v2_era_label")}</span>
                  <span class="fd-kv-val">{t("v2_policy_period_pre") if wi_era == "pre_2012" else t("v2_policy_period_post")}</span>
                </div>
                <div class="fd-kv-row">
                  <span class="fd-kv-label">{t("v2_surcharge_flags")}</span>
                  <span class="fd-kv-val">{flag_str}</span>
                </div>
                <div class="fd-kv-row">
                  <span class="fd-kv-label">{t("approximate_distance")}</span>
                  <span class="fd-kv-val">{tlc_res.distance_miles:.2f} {t("v3_unit_mi")}</span>
                </div>
                <div class="fd-kv-row">
                  <span class="fd-kv-label">{t("v2_comp_jfk")}</span>
                  <span class="fd-kv-val">{jfk_yn}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            render_reliability_badge(ml_res.reliability)

        # New Interaction: Fare Component Explorer
        policy = FARE_POLICIES[wi_era]
        comp_catalog = [
            ("v2_comp_initial", f"${policy['initial_charge_usd']:.2f}", "v2_exp_initial"),
            ("v2_comp_distance", f"${policy['rate_per_mile_usd']:.2f}/{t('v3_unit_mi')}", "v2_exp_distance"),
            ("v2_comp_jfk", f"${policy['jfk_manhattan_flat_usd']:.2f}", "v2_exp_jfk"),
            ("v2_comp_overnight", f"${policy['overnight_surcharge_usd']:.2f}", "v2_exp_overnight"),
            ("v2_comp_rush", f"${policy['rush_hour_surcharge_usd']:.2f}", "v2_exp_rush"),
            ("v2_comp_mta", f"${policy['mta_state_surcharge_usd']:.2f}", "v2_exp_mta"),
            ("v2_comp_improvement", f"${policy['improvement_surcharge_usd']:.2f}", "v2_exp_improvement"),
        ]
        with st.container(border=True):
            st.markdown(f"**{t('v2_explorer_title')}**")
            sel_comp_idx = st.selectbox(
                t("v2_explorer_select"),
                options=list(range(len(comp_catalog))),
                format_func=lambda i: f"{t(comp_catalog[i][0])} ({comp_catalog[i][1]})",
                key=f"fare_comp_exp_{lang_code}",
            )
            ckey, camt, cdesc_key = comp_catalog[sel_comp_idx]
            with st.popover(f"{t(ckey)} · {camt}", width="stretch"):
                st.markdown(f"**{t(ckey)}** — `{camt}`")
                st.caption(era_period_lbl)
                st.write(t(cdesc_key))

    # -----------------------------------------------------------------------
    # B — What-If Time & Policy Scrubber
    # -----------------------------------------------------------------------
    st.markdown(f"### {t('v2_sec_b')}")
    with st.container(border=True):
        st.caption(f"`{route_label}` · {t('v2_era_note_original')}")
        wc1, wc2, wc3, wc4 = st.columns([1.8, 1.1, 1.1, 1.0], vertical_alignment="bottom")
        with wc1:
            st.slider(
                t("v2_scrubber_hour"), 0, 23,
                value=wi_hour,
                key="wi_hour_slider",
            )
        with wc2:
            new_dt = st.radio(
                t("v2_scrubber_daytype"),
                options=["weekday", "weekend"],
                index=0 if wi_day_type == "weekday" else 1,
                format_func=lambda d: t("v2_day_weekday") if d == "weekday" else t("v2_day_weekend"),
                key=f"wi_day_type_{lang_code}",
            )
            st.session_state["wi_day_type_val"] = new_dt
        with wc3:
            new_era = st.radio(
                t("v2_era_label"),
                options=["pre_2012", "post_2012"],
                index=0 if wi_era == "pre_2012" else 1,
                format_func=lambda e: t("v2_policy_period_pre") if e == "pre_2012" else t("v2_policy_period_post"),
                key=f"wi_era_radio_{lang_code}",
            )
            st.session_state["wi_era_val"] = new_era
        with wc4:
            new_pax = st.number_input(
                t("passengers"), 1, 6,
                value=wi_pax,
                key=f"wi_pax_{lang_code}",
            )
            st.session_state["wi_pax_val"] = int(new_pax)

    # -----------------------------------------------------------------------
    # C — Scenario A / B Comparison
    # -----------------------------------------------------------------------
    st.markdown(f"### {t('v2_sec_c')}")
    with st.container(border=True):
        live_ids = [mid for mid, m in registry.items() if m.is_live_enabled] or [DEFAULT_MODEL_ID]
        preset_keys = list(PRESET_ROUTES.keys())

        col_a, col_b = st.columns(2, gap="medium")
        with col_a:
            st.markdown(f"**{t('v2_scenario_a')}**")
            cur_pa = st.session_state.get("sc_a_preset_val", "wallst_midtown")
            pa = st.selectbox(t("v2_scenario_preset"), preset_keys, index=preset_keys.index(cur_pa) if cur_pa in preset_keys else 1, format_func=lambda k: t(PRESET_ROUTES[k]["label_key"]), key=f"sc_a_preset_{lang_code}")
            st.session_state["sc_a_preset_val"] = pa
            a1, a2, a3 = st.columns(3, gap="small")
            pax_a = a1.number_input(t("v2_scenario_pax"), 1, 6, 1, key="sc_a_pax")
            date_a = a2.date_input(t("v2_scenario_date"), date(2014, 5, 14), min_value=date(2009, 1, 1), max_value=date(2015, 6, 30), key="sc_a_date")
            mod_a = a3.selectbox(t("v2_scenario_model"), live_ids, format_func=lambda m: MODEL_CATALOG[m]["display_name"], key=f"sc_a_model_{lang_code}")
            hour_a = st.slider(t("v2_scenario_hour"), 0, 23, 10, key="sc_a_hour")

        with col_b:
            st.markdown(f"**{t('v2_scenario_b')}**")
            cur_pb = st.session_state.get("sc_b_preset_val", "times_sq_jfk")
            pb = st.selectbox(t("v2_scenario_preset"), preset_keys, index=preset_keys.index(cur_pb) if cur_pb in preset_keys else 0, format_func=lambda k: t(PRESET_ROUTES[k]["label_key"]), key=f"sc_b_preset_{lang_code}")
            st.session_state["sc_b_preset_val"] = pb
            b1, b2, b3 = st.columns(3, gap="small")
            pax_b = b1.number_input(t("v2_scenario_pax"), 1, 6, 2, key="sc_b_pax")
            date_b = b2.date_input(t("v2_scenario_date"), date(2014, 5, 14), min_value=date(2009, 1, 1), max_value=date(2015, 6, 30), key="sc_b_date")
            mod_b = b3.selectbox(t("v2_scenario_model"), live_ids, format_func=lambda m: MODEL_CATALOG[m]["display_name"], key=f"sc_b_model_{lang_code}")
            hour_b = st.slider(t("v2_scenario_hour"), 0, 23, 17, key="sc_b_hour")

        trip_a = TripInput(PRESET_ROUTES[pa]["pickup"][0], PRESET_ROUTES[pa]["pickup"][1], PRESET_ROUTES[pa]["dropoff"][0], PRESET_ROUTES[pa]["dropoff"][1], int(pax_a), datetime.combine(date_a, time(hour=int(hour_a)), tzinfo=timezone.utc))
        trip_b = TripInput(PRESET_ROUTES[pb]["pickup"][0], PRESET_ROUTES[pb]["pickup"][1], PRESET_ROUTES[pb]["dropoff"][0], PRESET_ROUTES[pb]["dropoff"][1], int(pax_b), datetime.combine(date_b, time(hour=int(hour_b)), tzinfo=timezone.utc))
        ra = predict_ml_fare(trip_a, registry[mod_a])
        rb = predict_ml_fare(trip_b, registry[mod_b])
        ta = calculate_historical_tlc_fare(trip_a)
        tb = calculate_historical_tlc_fare(trip_b)

        comp_df = pd.DataFrame([
            {
                t("col_scenario"): t("v2_scenario_a"),
                t("v2_scenario_preset"): t(PRESET_ROUTES[pa]["label_key"]),
                t("v2_scenario_model"): ra.model_name,
                t("approximate_distance"): f"{ta.distance_miles:.2f} {t('v3_unit_mi')}",
                t("v2_scenario_pax"): int(pax_a),
                t("v2_scenario_hour"): f"{int(hour_a):02d}:00",
                t("predicted_fare"): f"${ra.prediction_usd:.2f}" if ra.prediction_usd is not None else "—",
                t("historical_estimate"): f"${ta.total_usd:.2f}",
                t("reliability_label"): t(ra.reliability.label_key),
            },
            {
                t("col_scenario"): t("v2_scenario_b"),
                t("v2_scenario_preset"): t(PRESET_ROUTES[pb]["label_key"]),
                t("v2_scenario_model"): rb.model_name,
                t("approximate_distance"): f"{tb.distance_miles:.2f} {t('v3_unit_mi')}",
                t("v2_scenario_pax"): int(pax_b),
                t("v2_scenario_hour"): f"{int(hour_b):02d}:00",
                t("predicted_fare"): f"${rb.prediction_usd:.2f}" if rb.prediction_usd is not None else "—",
                t("historical_estimate"): f"${tb.total_usd:.2f}",
                t("reliability_label"): t(rb.reliability.label_key),
            },
        ])
        sc_rows_html = "".join(
            f"<tr>"
            f"<td><strong>{r[t('col_scenario')]}</strong></td>"
            f"<td>{r[t('v2_scenario_preset')]}</td>"
            f"<td>{r[t('v2_scenario_model')]}</td>"
            f"<td class='num'>{r[t('approximate_distance')]}</td>"
            f"<td class='num'>{r[t('v2_scenario_pax')]}</td>"
            f"<td class='num'>{r[t('v2_scenario_hour')]}</td>"
            f"<td class='num'><strong>{r[t('predicted_fare')]}</strong></td>"
            f"<td class='num'>{r[t('historical_estimate')]}</td>"
            f"<td><span class='fd-badge {'fd-badge-success' if r[t('reliability_label')] == t('reliability_supported') else 'fd-badge-warning'}'>{r[t('reliability_label')]}</span></td>"
            f"</tr>"
            for r in comp_df.to_dict(orient="records")
        )
        st.markdown(
            f"""
            <div class="fd-table-wrap">
              <table class="fd-table">
                <thead>
                  <tr>
                    <th>{t('col_scenario')}</th>
                    <th>{t('v2_scenario_preset')}</th>
                    <th>{t('v2_scenario_model')}</th>
                    <th style="text-align:right;">{t('approximate_distance')}</th>
                    <th style="text-align:right;">{t('v2_scenario_pax')}</th>
                    <th style="text-align:right;">{t('v2_scenario_hour')}</th>
                    <th style="text-align:right;">{t('predicted_fare')}</th>
                    <th style="text-align:right;">{t('historical_estimate')}</th>
                    <th>{t('reliability_label')}</th>
                  </tr>
                </thead>
                <tbody>{sc_rows_html}</tbody>
              </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if ra.prediction_usd is not None and rb.prediction_usd is not None:
            st.caption(
                f"{t('v2_compare_delta')}: ML `{_fmt_signed_usd(rb.prediction_usd - ra.prediction_usd)}` · "
                f"TLC `{_fmt_signed_usd(tb.total_usd - ta.total_usd)}`"
            )

        st.download_button(
            label=t("v2_btn_download"),
            data=comp_df.to_csv(index=False).encode("utf-8"),
            file_name="nyc_fare_scenario_comparison.csv",
            mime="text/csv",
        )
