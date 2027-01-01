"""Verified preset NYC routes and interactive Folium map component."""

from __future__ import annotations

import json
from typing import Any

import folium
import streamlit as st
from streamlit_folium import st_folium

from config.settings import ASSETS_DIR, COLORS
from core.i18n import t
from core.route_distance import equirectangular_distance_miles

# Verified NYC preset coordinates (lat, lon)
PRESET_ROUTES: dict[str, dict[str, Any]] = {
    "times_sq_jfk": {
        "label_key": "preset_times_sq_jfk",
        "pickup_name": "Times Square",
        "dropoff_name": "JFK Airport",
        "pickup": (40.7580, -73.9855),
        "dropoff": (40.6413, -73.7781),
        "default_hour": 17,
        "default_passengers": 2,
    },
    "wallst_midtown": {
        "label_key": "preset_wallst_midtown",
        "pickup_name": "Wall Street",
        "dropoff_name": "Midtown (Grand Central)",
        "pickup": (40.7074, -74.0113),
        "dropoff": (40.7527, -73.9772),
        "default_hour": 10,
        "default_passengers": 1,
    },
    "brooklyn_lga": {
        "label_key": "preset_brooklyn_lga",
        "pickup_name": "Downtown Brooklyn",
        "dropoff_name": "LaGuardia Airport (LGA)",
        "pickup": (40.6928, -73.9903),
        "dropoff": (40.7769, -73.8740),
        "default_hour": 14,
        "default_passengers": 2,
    },
    "soho_ues": {
        "label_key": "preset_soho_ues",
        "pickup_name": "SoHo",
        "dropoff_name": "Upper East Side",
        "pickup": (40.7233, -74.0030),
        "dropoff": (40.7736, -73.9566),
        "default_hour": 22,
        "default_passengers": 1,
    },
}


def build_nyc_map(
    pickup: tuple[float, float] | None,
    dropoff: tuple[float, float] | None,
    pickup_label: str = "",
    dropoff_label: str = "",
    height: int = 380,
) -> folium.Map:
    """Build a crisp CartoDB Positron Folium map styled to NYC FARE DESK tokens."""
    if pickup and dropoff:
        center = ((pickup[0] + dropoff[0]) / 2.0, (pickup[1] + dropoff[1]) / 2.0)
        dist = equirectangular_distance_miles(
            pickup[0], pickup[1], dropoff[0], dropoff[1]
        )
        zoom = 11 if dist > 7 else (12 if dist > 3 else 13)
    elif pickup:
        center = pickup
        zoom = 12
    else:
        center = (40.7420, -73.9800)
        zoom = 12

    m = folium.Map(
        location=center, zoom_start=zoom, tiles="OpenStreetMap", control_scale=True
    )

    if pickup:
        p_txt = f"{t('pickup')}: {pickup_label}<br>({pickup[0]:.5f}, {pickup[1]:.5f})"
        folium.CircleMarker(
            location=pickup,
            radius=9,
            color=COLORS["asphalt"],
            weight=2.5,
            fill=True,
            fill_color=COLORS["cab_yellow"],
            fill_opacity=1.0,
            popup=folium.Popup(p_txt, max_width=240),
            tooltip=f"{t('pickup')} — {pickup_label}",
        ).add_to(m)

    if dropoff:
        d_txt = (
            f"{t('dropoff')}: {dropoff_label}<br>({dropoff[0]:.5f}, {dropoff[1]:.5f})"
        )
        folium.CircleMarker(
            location=dropoff,
            radius=9,
            color=COLORS["cab_yellow"],
            weight=2.5,
            fill=True,
            fill_color=COLORS["asphalt"],
            fill_opacity=1.0,
            popup=folium.Popup(d_txt, max_width=240),
            tooltip=f"{t('dropoff')} — {dropoff_label}",
        ).add_to(m)

    if pickup and dropoff:
        dist_mi = equirectangular_distance_miles(
            pickup[0], pickup[1], dropoff[0], dropoff[1]
        )
        # Straight-line connector (explicitly labeled as approximate, never road routing)
        folium.PolyLine(
            locations=[pickup, dropoff],
            color=COLORS["asphalt"],
            weight=5,
            opacity=0.35,
        ).add_to(m)
        folium.PolyLine(
            locations=[pickup, dropoff],
            color=COLORS["cab_yellow"],
            weight=3,
            opacity=0.95,
            dash_array="6, 6",
            tooltip=f"{t('approximate_distance')}: {dist_mi:.2f} mi",
        ).add_to(m)

    return m


def render_interactive_route_map(
    pickup: tuple[float, float] | None,
    dropoff: tuple[float, float] | None,
    pickup_label: str,
    dropoff_label: str,
    map_key: str = "nyc_main_map",
    height: int = 380,
) -> tuple[float, float] | None:
    """Render Folium map and return clicked (lat, lon) if user clicked the map."""
    label = (
        "Peta jalan daring"
        if st.session_state.get("lang") == "id"
        else "Online street map"
    )
    if not st.toggle(label, key=map_key + "_tiles"):
        local = st.components.v2.component(
            "local_route",
            html='<svg viewBox="0 0 780 640" style="width:100%;height:100%;background:#ccdeed;cursor:crosshair" aria-label="NYC DCP · A → B"></svg>',
            js=(ASSETS_DIR / "classic-map.js").read_text(),
        )
        event = local(
            key=map_key + "_coast",
            height=height,
            data={
                "shore": json.loads((ASSETS_DIR / "shore.json").read_text()),
                "stops": [pickup, dropoff],
            },
            on_pin_change=lambda: None,
        )
        if event.pin and len(event.pin) == 2:
            return tuple(map(float, event.pin))
        return None
    m = build_nyc_map(pickup, dropoff, pickup_label, dropoff_label, height=height)
    result = st_folium(
        m,
        key=map_key,
        width="100%",
        height=height,
        returned_objects=["last_clicked"],
    )
    if result and result.get("last_clicked"):
        lc = result["last_clicked"]
        return (float(lc["lat"]), float(lc["lng"]))
    return None
