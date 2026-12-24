"""View 04 — Model Audit & Comparison (Phase 1 Foundation Shell)."""

from __future__ import annotations

import streamlit as st

from config.model_config import MODEL_CATALOG
from core.i18n import t


def _audit_rows_html() -> str:
    rows = []
    for model_id in ("original_gbt", "original_rf", "xgboost_spark"):
        meta = MODEL_CATALOG[model_id]
        metrics = meta["reported_metrics"]
        is_holdout = meta["reported_eval_split"] == "untouched_holdout"
        eval_badge = (
            f"<span class='fd-badge fd-badge-success'>{t('v4_eval_holdout')}</span>"
            if is_holdout
            else f"<span class='fd-badge fd-badge-warning'>{t('v4_eval_in_sample')}</span>"
        )
        status_badge = (
            f"<span class='fd-badge fd-badge-neutral'>{t('v4_status_metadata')}</span>"
            if meta["artifact_status"] == "metadata_only"
            else f"<span class='fd-badge fd-badge-yellow'>{t('v4_status_planned')}</span>"
        )
        airport_text = t("v4_airport_included") if meta["airport_coverage"] == "included_with_caveats" else t("v4_airport_limited")
        rows.append(
            f"<tr>"
            f"<td><strong>{meta['display_name']}</strong><br>"
            f"<span style='font-size:11px;color:#65717D;'>{meta['framework']} · <span class='fd-mono'>{meta['version']}</span></span></td>"
            f"<td class='nowrap'>{status_badge}</td>"
            f"<td class='nowrap'>{eval_badge}</td>"
            f"<td class='num'>${metrics['rmse']:.4f}</td>"
            f"<td class='num'>${metrics['mae']:.4f}</td>"
            f"<td class='num'>{metrics['r2']:.4f}</td>"
            f"<td class='fd-mono nowrap'>{meta['target_coverage']}</td>"
            f"<td class='nowrap'>{airport_text}</td>"
            f"</tr>"
        )
    return "".join(rows)


def render() -> None:
    """Render the Model Audit & Comparison Phase 1 verified metadata shell."""
    st.markdown(
        f"""
        <div class="fd-page-header">
          <div class="fd-kicker">{t("v4_kicker")}</div>
          <h1 class="fd-page-title">{t("v4_title")}</h1>
          <div class="fd-page-subtitle">{t("v4_subtitle")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="fd-panel fd-panel-dark-accent">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v4_table_title")}</div>
              <div class="fd-section-caption">{t("v4_table_caption")}</div>
            </div>
            <span class="fd-badge fd-badge-neutral">{t("badge_metadata_only")}</span>
          </div>
          <div class="fd-table-wrap">
            <table class="fd-table">
              <thead>
                <tr>
                  <th>{t("v4_col_model")} / {t("v4_col_framework")}</th>
                  <th>{t("v4_col_status")}</th>
                  <th>{t("v4_col_eval")}</th>
                  <th style="text-align:right;">{t("v4_col_rmse")}</th>
                  <th style="text-align:right;">{t("v4_col_mae")}</th>
                  <th style="text-align:right;">{t("v4_col_r2")}</th>
                  <th>{t("v4_col_coverage")}</th>
                  <th>{t("v4_col_airport")}</th>
                </tr>
              </thead>
              <tbody>
                {_audit_rows_html()}
              </tbody>
            </table>
          </div>
          <div class="fd-callout">{t("warning_no_xgb_live")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="fd-grid-2">
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v4_limitations_title")}</div>
              <span class="fd-badge fd-badge-warning">{t("meta_timezone_label")}: UTC</span>
            </div>
            <ul style="margin:0;padding-left:18px;font-size:13px;line-height:1.6;color:#111820;">
              <li>{t("v4_lim_1")}</li>
              <li>{t("v4_lim_2")}</li>
              <li>{t("v4_lim_3")}</li>
              <li>{t("v4_lim_4")}</li>
              <li>{t("v4_lim_5")}</li>
            </ul>
          </div>
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v4_deployment_title")}</div>
              <span class="fd-badge fd-badge-neutral">{t("badge_planned", phase=3)}</span>
            </div>
            <div class="fd-placeholder-text">{t("v4_deployment_desc")}</div>
            <div class="fd-callout fd-callout-info">{t("warning_reproduced_model")}</div>
            <div class="fd-callout fd-callout-info">{t("warning_timezone")}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
