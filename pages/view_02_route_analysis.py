"""View 02 — Route & Fare Analysis (Phase 1 Foundation Shell)."""

from __future__ import annotations

import streamlit as st

from config.fare_policy import FARE_POLICIES
from core.i18n import t


def render() -> None:
    """Render the Route & Fare Analysis Phase 1 layout shell."""
    pre = FARE_POLICIES["pre_2012"]
    post = FARE_POLICIES["post_2012"]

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

    st.markdown(
        f'<div class="fd-callout fd-callout-info">{t("warning_no_inference")}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    # Centralized policy reference table (static configuration only — no live calculation)
    st.markdown(
        f"""
        <div class="fd-panel fd-panel-dark-accent">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v2_policy_title")}</div>
              <div class="fd-section-caption">{t("historical_estimate")}</div>
            </div>
            <span class="fd-badge fd-badge-yellow">{t("badge_phase_shell")}</span>
          </div>
          <div class="fd-table-wrap">
            <table class="fd-table">
              <thead>
                <tr>
                  <th>{t("v2_breakdown_title")}</th>
                  <th style="text-align:right;">{t("v2_policy_period_pre")} ({t("v2_period_pre_dates")})</th>
                  <th style="text-align:right;">{t("v2_policy_period_post")} ({t("v2_period_post_dates")})</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>{t("v2_comp_initial")}</td>
                  <td class="num">${pre["initial_charge_usd"]:.2f}</td>
                  <td class="num">${post["initial_charge_usd"]:.2f}</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_distance")}</td>
                  <td class="num">${pre["rate_per_mile_usd"]:.2f}/mi</td>
                  <td class="num">${post["rate_per_mile_usd"]:.2f}/mi</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_jfk")}</td>
                  <td class="num">${pre["jfk_manhattan_flat_usd"]:.2f}</td>
                  <td class="num">${post["jfk_manhattan_flat_usd"]:.2f}</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_overnight")}</td>
                  <td class="num">${pre["overnight_surcharge_usd"]:.2f}</td>
                  <td class="num">${post["overnight_surcharge_usd"]:.2f}</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_rush")}</td>
                  <td class="num">${pre["rush_hour_surcharge_usd"]:.2f}</td>
                  <td class="num">${post["rush_hour_surcharge_usd"]:.2f}</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_mta")}</td>
                  <td class="num">${pre["mta_state_surcharge_usd"]:.2f}</td>
                  <td class="num">${post["mta_state_surcharge_usd"]:.2f}</td>
                </tr>
                <tr>
                  <td>{t("v2_comp_improvement")}</td>
                  <td class="num">${pre["improvement_surcharge_usd"]:.2f}</td>
                  <td class="num">${post["improvement_surcharge_usd"]:.2f}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="fd-callout">{t("v2_policy_note")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="fd-grid-2">
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v2_breakdown_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=4)}</span>
            </div>
            <div class="fd-placeholder-text">{t("v2_breakdown_caption")}</div>
          </div>
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v2_scrubber_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=5)}</span>
            </div>
            <div class="fd-placeholder-text">{t("v2_scrubber_desc")}</div>
          </div>
        </div>
        <div class="fd-panel">
          <div class="fd-panel-header">
            <div class="fd-section-title">{t("v2_comparator_title")}</div>
            <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=5)}</span>
          </div>
          <div class="fd-grid-2">
            <div class="fd-placeholder-frame">
              <div class="fd-placeholder-title">{t("v2_scenario_a")}</div>
              <div class="fd-placeholder-text">{t("empty_state_desc")}</div>
            </div>
            <div class="fd-placeholder-frame">
              <div class="fd-placeholder-title">{t("v2_scenario_b")}</div>
              <div class="fd-placeholder-text">{t("empty_state_desc")}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
