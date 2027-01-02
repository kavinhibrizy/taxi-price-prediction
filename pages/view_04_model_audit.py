"""View 04 — Model Audit & Comparison (Consistent Tables, Precision & Error Honesty)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.analysis import heading
from components.audit import comparison, diagnostics
from components.charts import make_audit_rmse_comparison_chart
from core.i18n import t
from core.inference import get_cached_registry


def render(*,lab=False) -> None:
    """Render Model Audit & Comparison with zero overflow and full i18n."""
    registry = get_cached_registry()

    if lab:
        heading("v4")
    else:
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

    # 1. Registered Models & Evaluation Context Table
    rows = []
    chart_rows = []
    export_rows = []
    for model_id in ("original_gbt", "original_rf", "xgboost_spark"):
        meta = registry[model_id].metadata()
        metrics = meta["reported_metrics"]
        is_holdout = meta["reported_eval_split"] == "untouched_holdout"
        eval_badge = (
            f"<span class='fd-badge fd-badge-success'>{t('v4_eval_holdout')}</span>"
            if is_holdout
            else f"<span class='fd-badge fd-badge-warning'>{t('v4_eval_in_sample')}</span>"
        )
        status_badge = (
            f"<span class='fd-badge fd-badge-success'>{t('v4_repro_tag')}</span>"
            if meta["live_enabled"]
            else f"<span class='fd-badge fd-badge-neutral'>{t('v4_status_metadata')}</span>"
        )
        airport_text = t("v4_airport_included") if meta["airport_coverage"] == "included_with_caveats" else t("v4_airport_limited")
        rows.append(
            f"<tr>"
            f"<td><strong>{meta['display_name']}</strong><br>"
            f"<span style='font-size:11px;color:var(--muted,#65717D);'>{meta['framework']} · <span class='fd-mono'>{meta['version']}</span></span></td>"
            f"<td class='nowrap'>{status_badge}</td>"
            f"<td class='nowrap'>{eval_badge}</td>"
            f"<td class='num'>${metrics['rmse']:.4f}</td>"
            f"<td class='num'>${metrics['mae']:.4f}</td>"
            f"<td class='num'>{metrics['r2']:.4f}</td>"
            f"<td class='fd-mono nowrap'>{meta['target_coverage']}</td>"
            f"<td class='nowrap'>{airport_text}</td>"
            f"</tr>"
        )
        chart_rows.append({
            "label": f"{meta['display_name']} ({'Holdout' if is_holdout else 'In-sample'})",
            "rmse": float(metrics["rmse"]),
            "split_type": meta["reported_eval_split"],
        })
        export_rows.append({
            "model": meta["display_name"],
            "framework": meta["framework"],
            "version": meta["version"],
            "live_enabled": meta["live_enabled"],
            "eval_split": meta["reported_eval_split"],
            "rmse": metrics["rmse"],
            "mae": metrics["mae"],
            "r2": metrics["r2"],
            "target_coverage": meta["target_coverage"],
            "source": metrics["source"],
        })

    if lab:
        comparison(chart_rows,registry,export_rows)

    st.markdown(
        f"""
        <div class="fd-panel fd-panel-dark-accent">
          <div class="fd-panel-header">
            <div>
              <div class="fd-section-title">{t("v4_table_title")}</div>
              <div class="fd-section-caption">{t("v4_table_caption")}</div>
            </div>
            <span class="fd-badge fd-badge-neutral">{t("v4_arch_badge") if lab else t("badge_metadata_only")}</span>
          </div>
          <div class="fd-table-wrap" tabindex="0">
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
              <tbody>{"".join(rows)}</tbody>
            </table>
          </div>
          <div class="fd-callout">{t("v4_old_xgb") if lab else t("warning_no_xgb_live")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Reproduced Artifacts Table (Unified editorial HTML styling, 4-decimal precision, localized)
    repro_rows_html = []
    for mid in ("original_gbt", "original_rf"):
        m = registry[mid].metadata()
        rm = m.get("reproduced_metrics")
        if rm and rm.get("in_sample") and rm.get("holdout_20"):
            repro_rows_html.append(
                f"<tr>"
                f"<td><strong>{m['display_name']}</strong></td>"
                f"<td class='fd-mono'>{m['version']}</td>"
                f"<td class='num'>${rm['in_sample']['rmse']:.4f}</td>"
                f"<td class='num'>${rm['holdout_20']['rmse']:.4f}</td>"
                f"<td class='num'>${rm['holdout_20']['mae']:.4f}</td>"
                f"<td class='num'>{rm['holdout_20']['r2']:.4f}</td>"
                f"<td class='num'>{m.get('json_parity_max_abs_diff', 0.0):.2e}</td>"
                f"</tr>"
            )
    if repro_rows_html:
        st.markdown(
            f"""
            <div class="fd-panel">
              <div class="fd-panel-header">
                <div>
                  <div class="fd-section-title">{t("v4_repro_title")}</div>
                  <div class="fd-section-caption">{t("v4_repro_caption")}</div>
                </div>
                <span class="fd-badge fd-badge-success">{t("v4_option_a_badge")}</span>
              </div>
              <div class="fd-table-wrap" tabindex="0">
                <table class="fd-table">
                  <thead>
                    <tr>
                      <th>{t("v4_col_model")}</th>
                      <th>{t("v4_col_version")}</th>
                      <th style="text-align:right;">{t("v4_col_in_rmse")}</th>
                      <th style="text-align:right;">{t("v4_col_hold_rmse")}</th>
                      <th style="text-align:right;">{t("v4_col_hold_mae")}</th>
                      <th style="text-align:right;">{t("v4_col_hold_r2")}</th>
                      <th style="text-align:right;">{t("v4_parity_label")}</th>
                    </tr>
                  </thead>
                  <tbody>{"".join(repro_rows_html)}</tbody>
                </table>
              </div>
              <div class="fd-callout fd-callout-info">{t("v4_winutils_note")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if lab:
        diagnostics()
    else:
        # 3. RMSE visual context chart + Honest Error Explorer availability notice
        with st.container(border=True):
            st.plotly_chart(make_audit_rmse_comparison_chart(chart_rows), width="stretch", config={"displayModeBar": "hover", "displaylogo": False})

        st.markdown(
            f"""
            <div class="fd-panel">
              <div class="fd-panel-header">
                <div class="fd-section-title">{t("v4_err_exp_title")}</div>
                <span class="fd-badge fd-badge-neutral">{t("badge_metadata_only")}</span>
              </div>
              <div class="fd-callout fd-callout-info">{t("v4_err_unavailable")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 4. Balanced Bottom Limitations & Runtime Notes
    st.markdown(
        f"""
        <div class="fd-grid-2">
          <div class="fd-panel">
            <div class="fd-panel-header">
              <div class="fd-section-title">{t("v4_limitations_short")}</div>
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
              <span class="fd-badge fd-badge-success">{t("v4_option_a_badge")}</span>
            </div>
            <div class="fd-callout fd-callout-info">{t("warning_reproduced_model")}</div>
            <div class="fd-callout fd-callout-info">{t("warning_timezone")}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.download_button(
        label=t("v4_btn_download_audit"),
        data=pd.DataFrame(export_rows).to_csv(index=False).encode("utf-8"),
        file_name="nyc_fare_desk_audit_summary.csv",
        mime="text/csv",
        on_click="ignore",
    )
