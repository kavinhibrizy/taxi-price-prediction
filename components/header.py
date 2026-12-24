"""Asphalt editorial header with persistent EN / ID language switcher."""

from __future__ import annotations

import streamlit as st

from config.model_config import DEFAULT_MODEL_ID, MODEL_CATALOG
from config.settings import (
    DATASET_PERIOD,
    DEFAULT_LANG,
    LOGO_PATH,
    SUPPORTED_LANGS,
    TIMEZONE_CONVENTION,
)
from core.i18n import get_lang, set_lang, t


def _on_language_change() -> None:
    """Keep session language strictly within supported values (never None)."""
    chosen = st.session_state.get("lang_selector_widget")
    if chosen in SUPPORTED_LANGS:
        set_lang(chosen)
    else:
        # Prevent unselecting the active pill from clearing language state
        st.session_state["lang_selector_widget"] = st.session_state.get("lang", DEFAULT_LANG)


def _load_logo_svg() -> str:
    try:
        return LOGO_PATH.read_text(encoding="utf-8")
    except OSError:
        return ""


def render_header() -> None:
    """Render the brand masthead and persistent top-right language switcher."""
    active_model_id = st.session_state.get("selected_model_id", DEFAULT_MODEL_ID)
    model_meta = MODEL_CATALOG.get(active_model_id, MODEL_CATALOG[DEFAULT_MODEL_ID])
    current_lang = get_lang()

    if st.session_state.get("lang_selector_widget") not in SUPPORTED_LANGS:
        st.session_state["lang_selector_widget"] = current_lang

    with st.container(key="fd_masthead_bar"):
        col_brand, col_lang = st.columns([5.2, 1.0], vertical_alignment="center")

        with col_brand:
            logo_svg = _load_logo_svg()
            st.markdown(
                f"""
                <div class="fd-masthead">
                  <div class="fd-brand-group">
                    <div class="fd-logo-wrap">{logo_svg}</div>
                    <div>
                      <div class="fd-brand-name">{t("app_title")}</div>
                      <div class="fd-brand-subtitle">{t("app_subtitle")}</div>
                    </div>
                  </div>
                  <div class="fd-meta-strip">
                    <span class="fd-meta-chip"><strong>{t("meta_model_label")}</strong>{model_meta["display_name"]}</span>
                    <span class="fd-meta-chip"><strong>{t("meta_dataset_label")}</strong>{DATASET_PERIOD}</span>
                    <span class="fd-meta-chip"><strong>{t("meta_timezone_label")}</strong>{TIMEZONE_CONVENTION}</span>
                    <span class="fd-meta-chip"><strong>{t("meta_phase_label")}</strong>{t("meta_phase_value")}</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_lang:
            # Persist language selection using session_state without reloading Spark/models
            st.segmented_control(
                label=t("lang_label"),
                options=list(SUPPORTED_LANGS),
                format_func=lambda code: t(f"lang_{code}_short"),
                key="lang_selector_widget",
                on_change=_on_language_change,
                label_visibility="collapsed",
                help=t("lang_switch_help"),
            )
