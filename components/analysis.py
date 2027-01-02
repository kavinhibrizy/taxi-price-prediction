"""Shared chart presentation for the original desk and Fare Lab."""

import streamlit as st

from core.i18n import t


def style_lab(fig):
    """Keep the Plotly traces and interactions, adapt ink to a dark panel."""
    light = "#e3edf7"
    panel = "#121e2d"
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=panel,
        plot_bgcolor=panel,
        font=dict(family="Desk, sans-serif", color=light, size=12),
        title=dict(text=""),
        margin=dict(l=40, r=14, t=12, b=44),
        hoverlabel=dict(font_family="monospace", bgcolor="#091421", font_color="#fff"),
        modebar=dict(
            bgcolor="rgba(18,30,45,.92)", color="#a6bbcc", activecolor="#ffca38"
        ),
    )
    for axis in [fig.update_xaxes, fig.update_yaxes]:
        axis(
            automargin=True,
            gridcolor="#26384c",
            linecolor="#364e63",
            tickfont_color="#b8cada",
            title_font=dict(color="#bdcede", size=12),
            title_standoff=8,
        )
    for trace in fig.data:
        if trace.type == "heatmap":
            trace.update(
                colorscale=[
                    [0, "#1b3146"],
                    [0.4, "#51799d"],
                    [0.75, "#ffbf35"],
                    [1, "#fff4c0"],
                ],
                colorbar=dict(thickness=10, len=0.88, xpad=4),
                xgap=2,
                ygap=2,
            )
            fig.update_xaxes(dtick=2)
            fig.update_yaxes(autorange="reversed")
        elif trace.type in ("bar", "histogram", "scatter", "scattergl"):
            palette = {"#20262D": "#83b1d1", "#D9A91E": "#ffca38", "#65717D": "#84b7df"}
            if isinstance(trace.marker.color, str):
                trace.marker.color = palette.get(trace.marker.color, trace.marker.color)
            if trace.type == "bar":
                trace.update(cliponaxis=False, textfont=dict(size=11, color=light))
                if trace.orientation == "h":
                    fig.update_xaxes(range=[0, max(trace.x) * 1.46])
                    fig.update_yaxes(tickfont_size=10)
                else:
                    fig.update_xaxes(tickfont_size=11)
    for annotation in fig.layout.annotations:
        annotation.update(bgcolor=panel, font_color="#f1f5fa")
    if fig.layout.barmode == "overlay":
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    return fig


def chart(fig, *, lab=False, title=None, key=None):
    if lab:
        if title:
            st.markdown(f"**{title}**")
        style_lab(fig)
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None if lab else "streamlit",
        key=key,
        config={"displayModeBar": "hover", "displaylogo": False, "responsive": True},
    )


def heading(key):
    st.markdown(
        f'<div class="fd-page-header"><h1 class="fd-page-title">{t(key + "_title")}</h1>'
        f'<div class="fd-page-subtitle">{t(key + "_subtitle")}</div></div>',
        unsafe_allow_html=True,
    )
