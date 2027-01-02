"""Editorial Plotly visualizations styled to NYC FARE DESK design tokens."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config.settings import COLORS
from core.i18n import t

CHART_HEIGHT_STANDARD = 340


def _apply_editorial_layout(fig: go.Figure, title: str, height: int = CHART_HEIGHT_STANDARD) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0.01, y=0.96, font=dict(family="DM Sans, sans-serif", size=14, color=COLORS["ink"])),
        font=dict(family="Inter, sans-serif", size=12, color=COLORS["ink"]),
        paper_bgcolor=COLORS["panel"],
        plot_bgcolor=COLORS["panel"],
        height=height,
        margin=dict(l=48, r=20, t=58, b=44),
        hoverlabel=dict(bgcolor=COLORS["asphalt"], font_color="#FFFFFF", font_family="IBM Plex Mono, monospace"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF0F2", linecolor=COLORS["border"], zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#EDF0F2", linecolor=COLORS["border"], zeroline=False)
    return fig


def make_fare_distribution_chart(df: pd.DataFrame, highlight_range: tuple[float, float] | None = None) -> go.Figure:
    clipped = df["fare_amount"].clip(upper=80)
    fig = go.Figure(go.Histogram(x=clipped, nbinsx=55, marker_color=COLORS["asphalt"]))
    if highlight_range is not None:
        lo, hi = highlight_range
        fig.add_vrect(
            x0=lo, x1=min(hi, 80.0),
            fillcolor=COLORS["cab_yellow"], opacity=0.18, line_width=0,
        )
    for x_val, color, txt, y_pos in [
        (22.25, COLORS["warning"], "IQR $22.25", 0.96),
        (45.0, COLORS["critical"], "JFK $45", 0.84),
        (52.0, COLORS["success"], "JFK $52", 0.70),
    ]:
        fig.add_shape(
            type="line", x0=x_val, x1=x_val, y0=0, y1=1, xref="x", yref="paper",
            line=dict(color=color, width=1.6, dash="dash"),
        )
        fig.add_annotation(
            x=x_val, y=y_pos, xref="x", yref="paper",
            text=txt, showarrow=False, xanchor="left", xshift=4,
            font=dict(family="IBM Plex Mono, monospace", size=10, color=color),
            bgcolor="rgba(255,255,255,0.88)",
        )
    fig.update_layout(showlegend=False, xaxis_title=t("v3_chart_axis_fare"), yaxis_title=t("v3_chart_axis_count"))
    return _apply_editorial_layout(fig, t("v3_chart_fare_dist"))


def make_distance_distribution_chart(df: pd.DataFrame, height: int = CHART_HEIGHT_STANDARD) -> go.Figure:
    clipped = df["distance_miles"].clip(upper=20)
    fig = go.Figure(go.Histogram(x=clipped, nbinsx=45, marker_color=COLORS["cab_yellow_dark"]))
    fig.update_layout(showlegend=False, xaxis_title=t("v3_chart_axis_distance"), yaxis_title=t("v3_chart_axis_count"))
    return _apply_editorial_layout(fig, t("v3_chart_dist_hist"), height=height)


def make_pickup_heatmap(df: pd.DataFrame, *, days=None, labels=None, selected=None) -> go.Figure:
    dow_names = {1: "Sun", 2: "Mon", 3: "Tue", 4: "Wed", 5: "Thu", 6: "Fri", 7: "Sat"}
    dow_names = labels or dow_names
    pivot = (
        df.groupby(["pickup_dayofweek", "pickup_hour"])["fare_amount"]
        .count()
        .unstack(fill_value=0)
        .reindex(index=days or [2, 3, 4, 5, 6, 7, 1], columns=list(range(24)), fill_value=0)
    )
    y_labels = [dow_names[d] for d in pivot.index]
    fig = go.Figure(
        data=go.Heatmap(
            z=pivot.values,
            x=list(range(24)),
            y=y_labels,
            colorscale=[[0.0, "#F7F7F3"], [0.4, "#F4C542"], [1.0, "#20262D"]],
            hovertemplate="%{y} %{x:02d}:00 UTC<br>Trips: %{z:,}<extra></extra>",
        )
    )
    fig.update_xaxes(dtick=1, title=t("v3_axis_hour"))
    if selected:
        day,hour = selected
        fig.add_trace(go.Scatter(x=[hour],y=[dow_names[day]],mode="markers",marker=dict(
            symbol="diamond",size=11,color="#fff",line=dict(color="#091421",width=2)),hoverinfo="skip",showlegend=False))
    fig.update_yaxes(title="")
    return _apply_editorial_layout(fig, t("v3_heatmap_title"), height=320)


def make_distance_vs_fare_scatter(df: pd.DataFrame) -> go.Figure:
    sample = df.sample(n=min(2500, len(df)), random_state=42) if len(df) > 2500 else df
    fig = px.scatter(
        sample,
        x="distance_miles",
        y="fare_amount",
        opacity=0.45,
        color_discrete_sequence=[COLORS["asphalt"]],
        labels={"distance_miles": t("v3_chart_axis_distance"), "fare_amount": t("v3_chart_axis_fare")},
    )
    fig.update_traces(marker=dict(size=4.5))
    return _apply_editorial_layout(fig, t("v3_chart_dist_vs_fare"), height=360)


def make_feature_distribution_mini_chart(df: pd.DataFrame, feature_name: str) -> go.Figure:
    if feature_name not in df.columns:
        return _apply_editorial_layout(go.Figure(), feature_name, height=220)
    fig = go.Figure(go.Histogram(x=df[feature_name], nbinsx=30, marker_color=COLORS["asphalt"]))
    fig.update_layout(showlegend=False, xaxis_title=feature_name, yaxis_title=t("v3_chart_axis_count"))
    return _apply_editorial_layout(fig, feature_name, height=220)


def make_pre_post_2012_chart(df: pd.DataFrame, mode: str = "both") -> go.Figure:
    tmp = df[df["fare_amount"] <= 65].copy()
    tmp["era"] = tmp["is_post_2012"].map({False: "2009–2012", True: "2013–2015"})
    if mode == "pre":
        tmp = tmp[~tmp["is_post_2012"]]
    elif mode == "post":
        tmp = tmp[tmp["is_post_2012"]]

    fig = px.histogram(
        tmp,
        x="fare_amount",
        color="era",
        barmode="overlay",
        histnorm="probability density",
        nbins=45,
        color_discrete_map={
            "2009–2012": COLORS["slate"],
            "2013–2015": COLORS["cab_yellow_dark"],
        },
        opacity=0.62,
        labels={"fare_amount": t("v3_chart_axis_fare"), "era": ""},
    )
    fig.update_yaxes(title=t("v3_axis_density"))
    fig.update_layout(legend=dict(orientation="h", y=1.08, x=0, title_text=""))
    return _apply_editorial_layout(fig, t("v3_era_title"), height=330)


def make_feature_importance_chart(importances: dict[str, float], model_label: str) -> go.Figure:
    if not importances:
        return _apply_editorial_layout(go.Figure(), model_label)
    ser = pd.Series(importances).sort_values(ascending=True)
    fig = go.Figure(
        go.Bar(
            x=ser.values,
            y=ser.index,
            orientation="h",
            marker_color=COLORS["asphalt"],
            text=[f"{v:.4f}" for v in ser.values],
            textposition="outside",
        )
    )
    fig.update_xaxes(range=[0, max(float(ser.max()) * 1.24, 0.1)])
    fig.update_layout(xaxis_title=t("v3_axis_importance"), yaxis_title="")
    return _apply_editorial_layout(fig, model_label, height=340)


def make_audit_rmse_comparison_chart(rows: list[dict]) -> go.Figure:
    df_p = pd.DataFrame(rows)
    color_map = {
        "in_sample": COLORS["warning"],
        "untouched_holdout": COLORS["success"],
    }
    colors = [color_map.get(s, COLORS["slate"]) for s in df_p["split_type"]]
    fig = go.Figure(
        go.Bar(
            x=df_p["label"],
            y=df_p["rmse"],
            marker_color=colors,
            text=[f"${v:.4f}" for v in df_p["rmse"]],
            textposition="outside",
        )
    )
    fig.update_yaxes(range=[0, max(df_p["rmse"].max() * 1.25, 1.0)], title="RMSE (USD)")
    return _apply_editorial_layout(fig, t("v4_chart_rmse_title"), height=300)
