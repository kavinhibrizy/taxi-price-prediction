"""View 03 — Model & Data Explorer (Phase 1 Foundation Shell)."""

from __future__ import annotations

import streamlit as st

from config.model_config import ORIGINAL_FEATURE_COLUMNS
from core.i18n import t


def _feature_rows_html() -> str:
    specs = {
        "pickup_longitude": ("Double", "NYC bounds", "v3_role_coord"),
        "pickup_latitude": ("Double", "NYC bounds", "v3_role_coord"),
        "dropoff_longitude": ("Double", "NYC bounds", "v3_role_coord"),
        "dropoff_latitude": ("Double", "NYC bounds", "v3_role_coord"),
        "passenger_count": ("Integer", "1–6", "v3_role_pax"),
        "distance_miles": ("Double", "0–50 mi", "v3_role_dist"),
        "pickup_hour": ("Integer", "0–23", "v3_role_time"),
        "pickup_day": ("Integer", "1–31", "v3_role_time"),
        "pickup_month": ("Integer", "1–12", "v3_role_time"),
        "pickup_dayofweek": ("Integer", "1–7 (1=Sun)", "v3_role_time"),
    }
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


def render() -> None:
    """Render the Model & Data Explorer Phase 1 layout shell."""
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

    st.markdown(
        f'<div class="fd-callout fd-callout-info">{t("warning_no_inference")}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    # Verified 10-feature schema table
    st.markdown(
        f"""
        <div class="fd-panel fd-panel-dark-accent">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v3_schema_title")}</div>
              <div class="fd-section-caption">{t("v3_schema_caption")}</div>
            </div>
            <span class="fd-badge fd-badge-success">{t("badge_phase_shell")}</span>
          </div>
          <div class="fd-table-wrap">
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
              <tbody>
                {_feature_rows_html()}
              </tbody>
            </table>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="fd-grid-2">
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v3_dataset_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=5)}</span>
            </div>
            <div class="fd-placeholder-frame">
              <div class="fd-placeholder-title">{t("v3_chart_slot_title")}</div>
              <div class="fd-placeholder-text">{t("v3_chart_slot_desc")}</div>
            </div>
          </div>
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v3_importance_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=5)}</span>
            </div>
            <div class="fd-placeholder-frame">
              <div class="fd-placeholder-text">{t("v3_importance_desc")}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
