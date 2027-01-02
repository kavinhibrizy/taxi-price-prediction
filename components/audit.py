"""Compare within each evaluation population, retaining the original RMSE chart."""

import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.analysis import chart, style_lab
from components.charts import make_audit_rmse_comparison_chart
from core.grid import DIR
from core.i18n import get_lang, t


@st.cache_data(show_spinner=False)
def evaluation():
    return json.loads((DIR / "results.json").read_text()), pd.read_csv(
        DIR / "errors.csv"
    )


def paired_metrics(report):
    return [
        dict(
            model=label,
            framework="XGBoost CPU",
            version=version,
            live_enabled=key == "holdout",
            eval_split="2015",
            source="models/grid/results.json",
            target_coverage="$2.50 – $250",
            **report[key],
        )
        for key, label, version in [
            ("reference", "CPU · 40", "reference"),
            ("holdout", "Grid XGB · v3", report["selected"]),
        ]
    ]


def comparison(archive, registry, export):
    report, _ = evaluation()
    lang = get_lang()
    current = paired_metrics(report)
    reproduced = []
    for mid in ["original_gbt", "original_rf"]:
        meta = registry[mid].metadata()
        scores = meta.get("reproduced_metrics", {}).get("holdout_20")
        if scores:
            reproduced.append(
                dict(
                    model=meta["display_name"],
                    version=meta["version"],
                    framework=meta["framework"],
                    live_enabled=meta["live_enabled"],
                    eval_split="reproduced_holdout_20",
                    source=f"models/{mid}/metadata.json",
                    n=meta["data_summary"]["test_rows_20"],
                    target_coverage=meta["target_coverage"],
                    **scores,
                )
            )
    export.extend([*reproduced, *current])
    with st.container(border=True, key="plotpanel_audit"):
        mode = st.radio(
            t("v4_context"),
            ["archived", "reproduced", "cpu"],
            horizontal=True,
            format_func=lambda m: t("v4_" + m, lang=lang),
            key="audit_set",
        )
        rows = archive
        if mode == "archived":
            st.caption(t("v4_table_caption"))
        else:
            table = current if mode == "cpu" else reproduced
            if not table:
                st.info(t("v3_data_missing"))
                return
            rows = [
                dict(
                    label=item["model"],
                    rmse=item["rmse"],
                    split_type="untouched_holdout",
                )
                for item in table
            ]
            if mode == "cpu":
                lo, hi = report["delta95"]["rmse"]
                note = t("v4_cpu_note", n=table[0]["n"], lo=lo, hi=hi)
                st.caption(note + (" " + t("v4_uncertain") if lo <= 0 <= hi else ""))
            else:
                st.caption(t("v4_repro_note", n=table[0]["n"]))
        fig = make_audit_rmse_comparison_chart(rows)
        if mode == "archived":
            fig.update_xaxes(
                tickmode="array",
                tickvals=[r["label"] for r in rows],
                ticktext=[r["label"].replace(" (", "<br>(") for r in rows],
            )
        else:
            fig.update_traces(marker_color=["#83b1d1", "#ffca38"])
        chart(
            fig,
            lab=True,
            key="audit_rmse",
            title=t("v4_arch_title" if mode == "archived" else "v4_test_title"),
        )
        if mode != "archived":
            st.caption(
                " · ".join(
                    f"{row['model']}  MAE ${row['mae']:.4f} / R² {row['r2']:.4f}"
                    for row in table
                )
            )


def clear_points():
    st.session_state["audit_revision"] = st.session_state.get("audit_revision", 0) + 1


def diagnostics():
    _, df = evaluation()
    with st.container(border=True, key="plotpanel_residual"):
        title, picker = st.columns([2, 1], vertical_alignment="center")
        title.markdown("**" + t("v4_err_exp_title") + " · 2015**")
        title.caption(t("v4_old_errors"))
        model = picker.selectbox(
            t("v4_cpu_model"),
            ["estimate", "reference"],
            format_func=lambda col: (
                "Grid XGB · v3" if col == "estimate" else "CPU · 40"
            ),
            key="audit_model",
        )
        diff = df[model] - df.fare
        st.caption(t("v4_diagnostic", bias=diff.mean()))
        left, right = st.columns(2)
        with left:
            fig = go.Figure(
                go.Scattergl(
                    x=df.fare,
                    y=df[model],
                    mode="markers",
                    marker=dict(size=6, color="#86bde3", opacity=0.55),
                    hovertemplate="%{x:$.2f} → %{y:$.2f}<extra></extra>",
                )
            )
            end = max(df.fare.max(), df[model].max()) * 1.04
            fig.add_shape(
                type="line",
                x0=0,
                y0=0,
                x1=end,
                y1=end,
                line=dict(color="#ffca38", dash="dash"),
            )
            fig.update_layout(
                xaxis_title=t("v4_actual"),
                yaxis_title=t("v4_prediction"),
                height=335,
                dragmode="select",
                showlegend=False,
            )
            st.markdown("**" + t("v4_scatter") + "**")
            style_lab(fig)
            event = st.plotly_chart(
                fig,
                theme=None,
                key=f"audit_actual_{model}_{st.session_state.get('audit_revision', 0)}",
                width="stretch",
                config={"displaylogo": False},
                on_select="rerun",
            )
        ix = event.selection.point_indices
        subset = df.iloc[ix] if ix else df
        error = subset[model] - subset.fare
        with right:
            fig = go.Figure(
                go.Scattergl(
                    x=subset[model],
                    y=error,
                    mode="markers",
                    marker=dict(size=6, color="#ffca38", opacity=0.52),
                    hovertemplate="%{x:$.2f} · %{y:+.2f}<extra></extra>",
                )
            )
            fig.add_hline(y=0, line_color="#a5d1f5", line_dash="dash")
            fig.update_layout(
                xaxis_title=t("v4_prediction"), yaxis_title=t("v4_residual"), height=335
            )
            st.markdown("**" + t("v4_res_title") + "**")
            chart(fig, lab=True, key="audit_residual")
        st.caption(
            t(
                "v4_selected",
                n=len(subset),
                mae=error.abs().mean(),
                rmse=(error**2).mean() ** 0.5,
            )
        )
        if ix:
            st.button(t("v4_clear"), on_click=clear_points, key="audit_clear")
