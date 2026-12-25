"""Semantic Model Reliability badge and explanation renderer."""

from __future__ import annotations

import streamlit as st

from core.i18n import t
from core.reliability import ReliabilityAssessment


_LEVEL_BADGE_CLASS = {
    "supported": "fd-badge-success",
    "limited_support": "fd-badge-warning",
    "out_of_domain": "fd-badge-critical",
}


def render_reliability_badge(assessment: ReliabilityAssessment, compact: bool = False) -> None:
    """Render an evidence-based reliability badge with optional reason list."""
    css_cls = _LEVEL_BADGE_CLASS.get(assessment.level, "fd-badge-neutral")
    label_txt = t(assessment.label_key)

    st.markdown(
        f'<span class="fd-badge {css_cls}">{t("reliability_label")}: {label_txt}</span>',
        unsafe_allow_html=True,
    )
    if compact:
        return

    if assessment.reason_keys:
        items_html = "".join(f"<li>{t(rk)}</li>" for rk in assessment.reason_keys)
        box_cls = "fd-callout-info" if assessment.level == "supported" else "fd-callout"
        st.markdown(
            f'<div class="fd-callout {box_cls}"><ul style="margin:0;padding-left:18px;">{items_html}</ul></div>',
            unsafe_allow_html=True,
        )
