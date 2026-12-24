"""View 01 — Live Fare Predictor (Phase 1 Foundation Shell)."""

from __future__ import annotations

import streamlit as st

from core.i18n import t


def render() -> None:
    """Render the map-first Live Fare Predictor Phase 1 layout shell."""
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

    st.markdown(
        f'<div class="fd-callout fd-callout-info">{t("warning_no_inference")}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    col_map, col_result = st.columns([1.85, 1.0], gap="medium")

    with col_map:
        st.markdown(
            f"""
            <div class="fd-panel fd-panel-dark-accent">
              <div class="fd-panel-header">
                <div>
                  <div class="fd-section-title">{t("v1_map_title")}</div>
                  <div class="fd-section-caption">{t("v1_map_caption")}</div>
                </div>
                <span class="fd-badge fd-badge-yellow">{t("badge_planned", phase=2)}</span>
              </div>
              <div class="fd-placeholder-frame fd-placeholder-map">
                <div>
                  <div class="fd-placeholder-title">{t("v1_map_placeholder_title")}</div>
                  <div class="fd-placeholder-text">{t("v1_map_placeholder_desc")}</div>
                </div>
                <div>
                  <div class="fd-chip-row">
                    <span class="fd-route-pill">{t("preset_times_sq_jfk")}</span>
                    <span class="fd-route-pill">{t("preset_wallst_midtown")}</span>
                    <span class="fd-route-pill">{t("preset_brooklyn_lga")}</span>
                    <span class="fd-route-pill">{t("preset_soho_ues")}</span>
                  </div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_result:
        st.markdown(
            f"""
            <div class="fd-panel fd-panel-yellow-accent">
              <div class="fd-panel-header">
                <div>
                  <div class="fd-section-title">{t("v1_result_title")}</div>
                  <div class="fd-section-caption">{t("v1_result_model_meta")}</div>
                </div>
                <span class="fd-badge fd-badge-neutral">{t("badge_illustrative")}</span>
              </div>
              <div class="fd-fare-readout">--.--</div>
              <div style="margin-bottom:14px;">
                <span class="fd-badge fd-badge-neutral">{t("reliability_label")}: {t("reliability_awaiting")}</span>
              </div>
              <div class="fd-kv-row">
                <span class="fd-kv-label">{t("pickup")}</span>
                <span class="fd-kv-val">—</span>
              </div>
              <div class="fd-kv-row">
                <span class="fd-kv-label">{t("dropoff")}</span>
                <span class="fd-kv-val">—</span>
              </div>
              <div class="fd-kv-row">
                <span class="fd-kv-label" title="{t("tooltip_straight_line")}">{t("approximate_distance")}</span>
                <span class="fd-kv-val">— mi</span>
              </div>
              <div class="fd-kv-row">
                <span class="fd-kv-label">{t("passengers")}</span>
                <span class="fd-kv-val">—</span>
              </div>
              <div class="fd-kv-row">
                <span class="fd-kv-label">{t("departure_time")}</span>
                <span class="fd-kv-val">— UTC</span>
              </div>
              <div class="fd-callout fd-callout-info">{t("v1_result_placeholder_note")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Compact Trip Parameters Strip
    st.markdown(
        f"""
        <div class="fd-panel">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v1_params_title")}</div>
              <div class="fd-section-caption">{t("v1_params_caption")}</div>
            </div>
            <span class="fd-badge fd-badge-neutral">{t("badge_phase_shell")}</span>
          </div>
          <div class="fd-grid-4">
            <div class="fd-param-slot">
              <div class="fd-param-label">{t("passengers")}</div>
              <div class="fd-param-value fd-mono">{t("v1_param_passengers_ph")}</div>
            </div>
            <div class="fd-param-slot">
              <div class="fd-param-label">{t("departure_date")}</div>
              <div class="fd-param-value fd-mono">{t("v1_param_date_ph")}</div>
            </div>
            <div class="fd-param-slot">
              <div class="fd-param-label">{t("departure_time")}</div>
              <div class="fd-param-value fd-mono">{t("v1_param_time_ph")}</div>
            </div>
            <div class="fd-param-slot">
              <div class="fd-param-label">{t("selected_model")}</div>
              <div class="fd-param-value fd-mono">{t("v1_param_model_ph")}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Secondary Comparison & Reliability Slots
    st.markdown(
        f"""
        <div class="fd-grid-2">
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v1_compare_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=4)}</span>
            </div>
            <div class="fd-placeholder-text">{t("v1_compare_desc")}</div>
          </div>
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("reliability_label")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=4)}</span>
            </div>
            <div class="fd-placeholder-text">{t("v1_reliability_desc")}</div>
          </div>
        </div>
        <div class="fd-panel">
          <div class="fd-panel-header">
            <div class="fd-section-title">{t("v1_whatif_title")}</div>
            <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=5)}</span>
          </div>
          <div class="fd-placeholder-text">{t("v1_whatif_desc")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
