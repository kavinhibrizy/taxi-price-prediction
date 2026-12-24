"""Compact horizontal top navigation bar across the 4 primary views."""

from __future__ import annotations

import streamlit as st

from config.settings import DEFAULT_VIEW, VIEW_CODES, VIEW_IDS, VIEW_LABEL_KEYS
from core.i18n import t


def render_navigation() -> str:
    """Render top navigation buttons and return the active view identifier."""
    active_view = st.session_state.get("active_view", DEFAULT_VIEW)
    if active_view not in VIEW_IDS:
        active_view = DEFAULT_VIEW
        st.session_state["active_view"] = active_view

    cols = st.columns(len(VIEW_IDS), gap="small")
    for col, view_id in zip(cols, VIEW_IDS):
        is_active = view_id == active_view
        label = f"{VIEW_CODES[view_id]}  {t(VIEW_LABEL_KEYS[view_id])}"
        with col:
            if st.button(
                label,
                key=f"nav_btn_{view_id}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                if not is_active:
                    st.session_state["active_view"] = view_id
                    st.rerun()

    st.markdown('<div class="fd-nav-divider"></div>', unsafe_allow_html=True)
    return active_view
