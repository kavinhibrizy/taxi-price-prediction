"""NYC FARE DESK — Main Streamlit Application Entry Point."""

from __future__ import annotations

import base64
from datetime import date

import streamlit as st

from components.header import render_header
from components.map_view import PRESET_ROUTES
from components.navigation import render_navigation
from config.model_config import DEFAULT_MODEL_ID
from config.settings import (
    APP_NAME,
    CSS_PATH,
    DEFAULT_LANG,
    DEFAULT_VIEW,
    SUPPORTED_LANGS,
    VIEW_IDS,
)
from core.i18n import t
from pages import (
    view_01_live_predictor,
    view_02_route_analysis,
    view_03_model_explorer,
    view_04_model_audit,
)

VIEW_RENDERERS = {
    "live_predictor": view_01_live_predictor.render,
    "route_analysis": view_02_route_analysis.render,
    "model_explorer": view_03_model_explorer.render,
    "model_audit": view_04_model_audit.render,
}


def _init_session_state() -> None:
    if st.session_state.get("lang") not in SUPPORTED_LANGS:
        st.session_state["lang"] = DEFAULT_LANG
    if st.session_state.get("active_view") not in VIEW_IDS:
        st.session_state["active_view"] = DEFAULT_VIEW
    if "selected_model_id" not in st.session_state:
        st.session_state["selected_model_id"] = DEFAULT_MODEL_ID

    # Initialize default verified route once (Wall Street -> Midtown)
    if "pickup" not in st.session_state:
        default_p = PRESET_ROUTES["wallst_midtown"]
        st.session_state["pickup"] = default_p["pickup"]
        st.session_state["dropoff"] = default_p["dropoff"]
        st.session_state["pickup_label"] = default_p["pickup_name"]
        st.session_state["dropoff_label"] = default_p["dropoff_name"]
        st.session_state["active_preset_id"] = "wallst_midtown"
        st.session_state["trip_passengers_val"] = default_p["default_passengers"]
        st.session_state["trip_hour_val"] = default_p["default_hour"]
        st.session_state["trip_date_val"] = date(2014, 5, 14)


def _inject_styles() -> None:
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        font = base64.b64encode(CSS_PATH.with_name("dm.woff2").read_bytes()).decode()
        css = f"@font-face{{font-family:'DM Sans';src:url(data:font/woff2;base64,{font})}}" + css
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _render_footer() -> None:
    st.markdown(
        f"""
        <div class="fd-footer">
          <span>{t("footer_left")}</span>
          <span class="fd-mono">{t("footer_right")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _init_session_state()
    _inject_styles()
    render_header()
    active_view = render_navigation()

    renderer = VIEW_RENDERERS.get(active_view)
    if renderer is None:
        st.error(t("error_missing_view"))
    else:
        renderer()

    _render_footer()


if __name__ == "__main__":
    main()
