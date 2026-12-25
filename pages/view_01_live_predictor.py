"""View 01 — Live Fare Predictor (Map-First Workspace + Trip Scenario Simulator)."""

from __future__ import annotations

from datetime import date, datetime, time, timezone

import streamlit as st

from components.map_view import PRESET_ROUTES, render_interactive_route_map
from components.reliability_badge import render_reliability_badge
from config.model_config import DEFAULT_MODEL_ID, MODEL_CATALOG
from core.fare_rules import calculate_historical_tlc_fare, is_overnight_hour, is_weekday_rush_hour
from core.feature_engineering import TripInput
from core.i18n import get_lang, t
from core.inference import get_cached_registry, predict_ml_fare
from core.route_distance import equirectangular_distance_miles


def _fmt_signed_usd(val: float) -> str:
    return f"+${val:.2f}" if val >= 0 else f"-${abs(val):.2f}"


def _build_current_trip() -> TripInput | None:
    pickup = st.session_state.get("pickup")
    dropoff = st.session_state.get("dropoff")
    if not pickup or not dropoff:
        return None
    dep_date: date = st.session_state.get("trip_date_val", date(2014, 5, 14))
    dep_hour: int = int(st.session_state.get("trip_hour_val", 10))
    pax: int = int(st.session_state.get("trip_passengers_val", 1))
    dt = datetime.combine(dep_date, time(hour=dep_hour, minute=0), tzinfo=timezone.utc)
    return TripInput(
        pickup_latitude=float(pickup[0]),
        pickup_longitude=float(pickup[1]),
        dropoff_latitude=float(dropoff[0]),
        dropoff_longitude=float(dropoff[1]),
        passenger_count=pax,
        pickup_datetime_utc=dt,
    )


def _apply_preset(preset_id: str) -> None:
    p = PRESET_ROUTES[preset_id]
    st.session_state["pickup"] = p["pickup"]
    st.session_state["dropoff"] = p["dropoff"]
    st.session_state["pickup_label"] = p["pickup_name"]
    st.session_state["dropoff_label"] = p["dropoff_name"]
    st.session_state["trip_hour_val"] = p["default_hour"]
    st.session_state["trip_passengers_val"] = p["default_passengers"]
    st.session_state["active_preset_id"] = preset_id


def render() -> None:
    """Render the map-first Live Fare Predictor with Scenario Simulator."""
    registry = get_cached_registry()
    lang_code = get_lang()

    st.markdown(
        f"""
        <div class="fd-page-header">
          <div class="fd-kicker">{t("v1_kicker")}</div>
          <h1 class="fd-page-title">{t("v1_title")}</h1>
          <div class="fd-page-subtitle">{t("v1_subtitle")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Map (~68%) + Fare Result (~32%)
    col_map, col_result = st.columns([2.125, 1.0], gap="medium")

    with col_map:
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="border-bottom:1px solid #DCE1E5;padding-bottom:8px;margin-bottom:10px;">
                  <div class="fd-section-title">{t('v1_map_title')}</div>
                  <div class="fd-section-caption">{t('tooltip_straight_line')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        c_mode, c_swap, c_clear = st.columns([2.1, 1.0, 0.9], gap="small")
        with c_mode:
            cur_target = st.session_state.get("map_click_mode_val", "pickup")
            click_mode = st.radio(
                label=t("map_click_mode"),
                options=["pickup", "dropoff"],
                index=0 if cur_target == "pickup" else 1,
                format_func=lambda x: t("pickup") if x == "pickup" else t("dropoff"),
                horizontal=True,
                key=f"map_click_target_{lang_code}",
                label_visibility="collapsed",
            )
            st.session_state["map_click_mode_val"] = click_mode
        with c_swap:
            if st.button(t("btn_swap"), key="btn_swap_route", width="stretch"):
                st.session_state["pickup"], st.session_state["dropoff"] = (
                    st.session_state.get("dropoff"),
                    st.session_state.get("pickup"),
                )
                st.session_state["pickup_label"], st.session_state["dropoff_label"] = (
                    st.session_state.get("dropoff_label", t("custom_pin_label")),
                    st.session_state.get("pickup_label", t("custom_pin_label")),
                )
                st.session_state["active_preset_id"] = None
                st.rerun()
        with c_clear:
            if st.button(t("btn_clear"), key="btn_clear_route", width="stretch"):
                st.session_state["pickup"] = None
                st.session_state["dropoff"] = None
                st.session_state["pickup_label"] = "—"
                st.session_state["dropoff_label"] = "—"
                st.session_state["active_preset_id"] = None
                st.rerun()

        pickup = st.session_state.get("pickup")
        dropoff = st.session_state.get("dropoff")
        pickup_label = st.session_state.get("pickup_label", t("custom_pin_label"))
        dropoff_label = st.session_state.get("dropoff_label", t("custom_pin_label"))

        clicked = render_interactive_route_map(
            pickup=pickup,
            dropoff=dropoff,
            pickup_label=pickup_label,
            dropoff_label=dropoff_label,
            map_key="nyc_live_predictor_map",
            height=360,
        )
        last_seen = st.session_state.get("last_map_click_handled")
        if clicked is not None and clicked != last_seen:
            st.session_state["last_map_click_handled"] = clicked
            if click_mode == "pickup":
                st.session_state["pickup"] = clicked
                st.session_state["pickup_label"] = t("custom_pin_label")
            else:
                st.session_state["dropoff"] = clicked
                st.session_state["dropoff_label"] = t("custom_pin_label")
            st.session_state["active_preset_id"] = None
            st.rerun()

        p_cols = st.columns(4, gap="small")
        for col, (pid, pdata) in zip(p_cols, PRESET_ROUTES.items()):
            is_cur = st.session_state.get("active_preset_id") == pid
            with col:
                if st.button(
                    t(pdata["label_key"]),
                    key=f"preset_btn_{pid}",
                    type="primary" if is_cur else "secondary",
                    width="stretch",
                ):
                    _apply_preset(pid)
                    st.rerun()

    # Right Column: Unified Fare Result + Integrated Reliability
    trip = _build_current_trip()
    selected_model_id = st.session_state.get("selected_model_id", DEFAULT_MODEL_ID)
    model_adapter = registry.get(selected_model_id, registry[DEFAULT_MODEL_ID])
    result = None
    tlc_est = None

    with col_result:
        if trip is None:
            st.markdown(
                f"""
                <div class="fd-panel fd-panel-yellow-accent">
                  <div class="fd-panel-header">
                    <div class="fd-section-title">{t("v1_result_title")}</div>
                    <span class="fd-badge fd-badge-neutral">{t("empty_state_title")}</span>
                  </div>
                  <div class="fd-fare-readout">—</div>
                  <div class="fd-placeholder-text">{t("empty_state_desc")}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            result = predict_ml_fare(trip, model_adapter)
            tlc_est = calculate_historical_tlc_fare(trip)
            fare_display = f"${result.prediction_usd:.2f}" if result.prediction_usd is not None else "—"
            diff_display = _fmt_signed_usd(result.prediction_usd - tlc_est.total_usd) if result.prediction_usd is not None else "—"
            dist_mi = equirectangular_distance_miles(
                trip.pickup_latitude, trip.pickup_longitude,
                trip.dropoff_latitude, trip.dropoff_longitude,
            )
            tag_txt = t("model_reproduced_tag") if model_adapter.is_live_enabled else t("model_audit_only_tag")

            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="border-bottom:1px solid #DCE1E5;padding-bottom:8px;margin-bottom:8px;">
                      <div class="fd-section-title">{t("v1_result_title")}</div>
                      <div class="fd-section-caption">{result.model_name} · {tag_txt}</div>
                    </div>
                    <div class="fd-fare-readout">{fare_display}</div>
                    """,
                    unsafe_allow_html=True,
                )
                render_reliability_badge(result.reliability)
                st.markdown(
                    f"""
                    <div style="margin-top:10px;">
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("historical_estimate")}</span>
                        <span class="fd-kv-val">${tlc_est.total_usd:.2f}</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("fare_diff_label")}</span>
                        <span class="fd-kv-val">{diff_display}</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("v2_era_label")}</span>
                        <span class="fd-kv-val">{t("v2_policy_period_pre") if tlc_est.era_id == "pre_2012" else t("v2_policy_period_post")}</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("pickup")} → {t("dropoff")}</span>
                        <span class="fd-kv-val">{pickup_label} → {dropoff_label}</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label" title="{t("tooltip_straight_line")}">{t("approximate_distance")}</span>
                        <span class="fd-kv-val">{dist_mi:.2f} {t("v3_unit_mi")}</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("passengers")} / {t("departure_time")}</span>
                        <span class="fd-kv-val">{trip.passenger_count} · {trip.to_utc_datetime().strftime("%Y-%m-%d %H:%M")} UTC</span>
                      </div>
                      <div class="fd-kv-row">
                        <span class="fd-kv-label">{t("v2_comp_jfk")}</span>
                        <span class="fd-kv-val">{t("val_yes") if tlc_est.is_jfk_manhattan_flat else t("val_no")}</span>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # Structured Trip Parameters Row (persistent across view/lang switches)
    with st.container(border=True):
        st.markdown(f"**{t('v1_params_title')}**")
        pc1, pc2, pc3, pc4, pc5 = st.columns([1.0, 1.2, 1.0, 1.5, 1.0], vertical_alignment="bottom")
        with pc1:
            pax_val = st.number_input(
                t("passengers"),
                min_value=1, max_value=6, step=1,
                value=int(st.session_state.get("trip_passengers_val", 1)),
                key=f"trip_pax_w_{lang_code}",
            )
            st.session_state["trip_passengers_val"] = int(pax_val)
        with pc2:
            date_val = st.date_input(
                t("departure_date"),
                value=st.session_state.get("trip_date_val", date(2014, 5, 14)),
                min_value=date(2009, 1, 1), max_value=date(2015, 6, 30),
                key=f"trip_date_w_{lang_code}",
            )
            st.session_state["trip_date_val"] = date_val
        with pc3:
            cur_hr = int(st.session_state.get("trip_hour_val", 10))
            hr_val = st.selectbox(
                t("departure_time"),
                options=list(range(24)),
                index=cur_hr,
                format_func=lambda h: f"{h:02d}:00 UTC",
                key=f"trip_hour_w_{lang_code}",
            )
            st.session_state["trip_hour_val"] = int(hr_val)
        with pc4:
            model_options = list(MODEL_CATALOG.keys())
            cur_mid = st.session_state.get("selected_model_id", DEFAULT_MODEL_ID)
            chosen_mid = st.selectbox(
                t("selected_model"),
                options=model_options,
                index=model_options.index(cur_mid) if cur_mid in model_options else 0,
                format_func=lambda mid: f"{MODEL_CATALOG[mid]['display_name']} ({MODEL_CATALOG[mid]['framework']})"
                + ("" if registry[mid].is_live_enabled else f" — {t('v4_status_metadata')}"),
                key=f"selected_model_w_{lang_code}",
            )
            st.session_state["selected_model_id"] = chosen_mid
        with pc5:
            st.button(t("btn_calculate"), key="btn_calc_fare", type="primary", width="stretch")

        if pickup and dropoff:
            st.caption(
                f"{t('v1_coords_caption')}: "
                f"pickup=({pickup[0]:.5f}, {pickup[1]:.5f}) · dropoff=({dropoff[0]:.5f}, {dropoff[1]:.5f})"
            )

    # New Interaction: Trip Scenario Simulator (compares Modified vs Baseline)
    if trip is not None and result is not None:
        with st.expander(t("sim_title"), expanded=False):
            st.caption(t("sim_subtitle"))
            live_models = [mid for mid, m in registry.items() if m.is_live_enabled]
            preset_keys = list(PRESET_ROUTES.keys())
            with st.form("trip_scenario_sim_form"):
                sc1, sc2, sc3, sc4, sc5 = st.columns([1.4, 1.0, 1.0, 1.2, 0.9], vertical_alignment="bottom")
                with sc1:
                    sim_preset = st.selectbox(
                        t("v2_scenario_preset"),
                        options=preset_keys,
                        format_func=lambda k: t(PRESET_ROUTES[k]["label_key"]),
                    )
                with sc2:
                    sim_hour = st.slider(t("v2_scenario_hour"), 0, 23, int(trip.to_utc_datetime().hour))
                with sc3:
                    sim_pax = st.number_input(t("passengers"), 1, 6, int(trip.passenger_count))
                with sc4:
                    sim_model = st.selectbox(
                        t("selected_model"),
                        options=live_models,
                        format_func=lambda m: MODEL_CATALOG[m]["display_name"],
                    )
                with sc5:
                    st.form_submit_button(t("sim_btn_run"), type="primary", width="stretch")

            p_info = PRESET_ROUTES[sim_preset]
            sim_dt = datetime.combine(trip.to_utc_datetime().date(), time(hour=int(sim_hour)), tzinfo=timezone.utc)
            sim_trip = TripInput(
                p_info["pickup"][0], p_info["pickup"][1],
                p_info["dropoff"][0], p_info["dropoff"][1],
                int(sim_pax), sim_dt,
            )
            sim_res = predict_ml_fare(sim_trip, registry[sim_model])
            base_dist = equirectangular_distance_miles(
                trip.pickup_latitude, trip.pickup_longitude,
                trip.dropoff_latitude, trip.dropoff_longitude,
            )
            sim_dist = equirectangular_distance_miles(
                sim_trip.pickup_latitude, sim_trip.pickup_longitude,
                sim_trip.dropoff_latitude, sim_trip.dropoff_longitude,
            )
            base_flags = [
                t("v2_flag_overnight") if is_overnight_hour(trip.to_utc_datetime().hour) else "",
                t("v2_flag_rush") if is_weekday_rush_hour(trip.to_utc_datetime().hour, trip.to_utc_datetime().isoweekday() <= 5) else "",
            ]
            sim_flags = [
                t("v2_flag_overnight") if is_overnight_hour(int(sim_hour)) else "",
                t("v2_flag_rush") if is_weekday_rush_hour(int(sim_hour), sim_dt.isoweekday() <= 5) else "",
            ]
            base_surch = " / ".join(f for f in base_flags if f) or t("v2_flag_none")
            sim_surch = " / ".join(f for f in sim_flags if f) or t("v2_flag_none")

            base_fare = result.prediction_usd
            mod_fare = sim_res.prediction_usd
            fare_diff = _fmt_signed_usd(mod_fare - base_fare) if (base_fare is not None and mod_fare is not None) else "—"

            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric(t("sim_base_fare"), f"${base_fare:.2f}" if base_fare is not None else "—")
            m2.metric(t("sim_mod_fare"), f"${mod_fare:.2f}" if mod_fare is not None else "—", delta=fare_diff if fare_diff != "—" else None)
            m3.metric(t("sim_dist_diff"), f"{sim_dist - base_dist:+.2f} {t('v3_unit_mi')}")
            m4.markdown(f"**{t('sim_surcharge_chg')}**\n\n`{base_surch}` → `{sim_surch}`")
            m5.markdown(f"**{t('sim_rel_chg')}**\n\n`{t(result.reliability.label_key)}` → `{t(sim_res.reliability.label_key)}`")
