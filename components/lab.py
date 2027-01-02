"""NYC Fare Lab. Model inference runs only in Python."""

import base64
import json

import pandas as pd
import pydeck as pdk
import streamlit as st

from core.grid import DIR, ROOT
from core.meter import day_profile, load

A = ROOT / "assets"
START = dict(coords=[-74.0113, 40.7074, -73.9772, 40.7527], day="2015-05-14", pax=1)


@st.cache_data
def source():
    def read(name):
        return pd.read_csv(ROOT / "outputs" / (name + ".csv")).values.tolist()

    cells = pd.read_csv(DIR / "cells.csv").to_dict("records")
    return dict(
        shore=json.loads((A / "shore.json").read_text()),
        cells=cells,
        report=load()[0],
        errors=pd.read_csv(DIR / "errors.csv").values.tolist(),
        bench=read("holdout_model_comparison"),
        chronological=read("temporal_validation_comparison"),
        scale=read("scaling_experiment"),
    )


@st.cache_data(max_entries=128, show_spinner=False)
def profile(coords, day, pax):
    return day_profile(coords, day, pax)


def density(data, idn, reset):
    def tr(en, id):
        return id if idn else en

    metric = st.radio(
        tr("Column height", "Tinggi kolom"),
        [tr("Pickups", "Penjemputan"), tr("Mean fare", "Rata-rata tarif")],
        horizontal=True,
        key="height" + str(reset),
    )
    count = metric in ("Pickups", "Penjemputan")
    layer = "size" if count else "mean"
    cells = [
        dict(
            row,
            position=[row["lon"], row["lat"]],
            height=row[layer] * (2 if count else 55),
            fare=f"${row['mean']:.2f}",
        )
        for row in data["cells"]
        if -74.065 <= row["lon"] <= -73.71 and 40.575 <= row["lat"] <= 40.89
    ]
    coast = pdk.Layer(
        "PolygonLayer",
        id="shore",
        data=[{"ring": ring} for ring in data["shore"]],
        get_polygon="ring",
        get_fill_color=[36, 55, 74],
        get_line_color=[74, 98, 119],
        line_width_min_pixels=1,
        stroked=True,
    )
    columns = pdk.Layer(
        "ColumnLayer",
        id="bins",
        data=cells,
        get_position="position",
        get_elevation="height",
        radius=158,
        get_fill_color=[254, 197, 55, 225],
        pickable=True,
        auto_highlight=True,
    )
    deck = pdk.Deck(
        layers=[coast, columns],
        initial_view_state=pdk.ViewState(
            latitude=40.749, longitude=-73.977, zoom=11, pitch=52, bearing=28
        ),
        map_provider="carto",
        map_style="data:application/json;base64,"
        + base64.b64encode(
            json.dumps(
                {
                    "version": 8,
                    "sources": {},
                    "layers": [
                        {
                            "id": "night",
                            "type": "background",
                            "paint": {"background-color": "#0f1c2a"},
                        }
                    ],
                }
            ).encode()
        ).decode(),
        tooltip={"text": "{size} " + tr("pickups", "penjemputan") + " · {fare}"},
    )
    selected = st.pydeck_chart(
        deck,
        key="grid" + layer + str(reset),
        on_select="rerun",
        height=440,
        selection_mode="single-object",
    )
    objects = selected.selection.objects.get("bins", [])
    cell = objects[0] if objects else max(cells, key=lambda row: row[layer])
    st.write(
        (
            tr("Selected cell", "Sel terpilih")
            if objects
            else tr("Tallest column", "Kolom tertinggi")
        )
        + f" · {cell['lat']:.3f}, {cell['lon']:.3f} · {cell['size']:,} "
        + tr("pickups", "penjemputan")
        + " · "
        + tr("mean fare", "tarif rata-rata")
        + " "
        + cell["fare"]
    )
    st.caption(
        tr(
            "Click a column. Drag to pan, Shift + drag to tilt. Each 0.005° cell has ≥5 sampled trips. Fares reflect different routes, not a location premium.",
            "Klik kolom. Geser untuk berpindah, Shift + geser untuk memutar. Tiap sel 0,005° memuat ≥5 perjalanan. Rute berbeda bisa memengaruhi rata-rata tarif.",
        )
    )


def show():
    st.set_page_config(
        page_title="NYC Fare Lab",
        page_icon="🚕",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    font = base64.b64encode((A / "dm.woff2").read_bytes()).decode()
    st.html(
        """<style>
    @font-face{font-family:Desk;src:url(data:font/woff2;base64,"""
        + font
        + """)}
    .stApp,[data-testid="stHeader"]{background:#0b121d;color:#edf3fa;color-scheme:dark}
    .stMainBlockContainer{max-width:1320px;padding:24px 36px 40px}
    [data-testid="stHeader"]{display:none}
    [data-testid="stDeckGlJsonChart"]{background:#0f1c2a;border-radius:14px;overflow:hidden}
    [data-testid="stMain"] p{color:#c8d4e0}
    @media(max-width:720px){.stMainBlockContainer{padding:12px 14px 28px}}
    </style>"""
    )
    lab = st.components.v2.component(
        "fare_lab",
        html='<main id="desk"></main>',
        js=(A / "lab.js").read_text(),
        css=(A / "lab.css").read_text(),
    )
    state = st.session_state.get("fare_desk", {})
    view = state.get("view") or "trip"
    language = "id" if state.get("lang") == "id" else "en"
    trip = state.get("trip") or START
    try:
        result = profile(**trip)
    except (TypeError, ValueError, OverflowError):
        st.error("Invalid trip. Scenario reset to Wall Street → Grand Central.")
        trip = START
        result = profile(**trip)
    data = source()
    lab(
        key="fare_desk",
        data={
            **data,
            "trip": trip,
            "profile": result,
            "start": START,
            "activeView": view,
            "language": language,
        },
        default={"trip": START, "view": "trip", "lang": "en"},
        on_trip_change=lambda: None,
        on_view_change=lambda: None,
        on_lang_change=lambda: None,
        on_reset_change=lambda: None,
    )
    if view in ("explorer", "audit"):
        from core.i18n import set_lang
        from pages import view_03_model_explorer, view_04_model_audit

        set_lang(language)
        st.html("<style>" + (A / "analysis.css").read_text() + "</style>")
        with st.container(key="analysis"):
            if view == "explorer":
                view_03_model_explorer.render(lab=True)
            else:
                view_04_model_audit.render(lab=True)
    elif view == "density":
        density(data, state.get("lang") == "id", state.get("reset", 0))
