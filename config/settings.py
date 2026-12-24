"""Centralized application settings, design tokens, and relative paths."""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Product & Course Metadata
# ---------------------------------------------------------------------------
APP_NAME = "NYC FARE DESK"
DATASET_PERIOD = "2009–2015"
DEFAULT_LANG = "en"
SUPPORTED_LANGS = ("en", "id")
DEFAULT_VIEW = "live_predictor"
TIMEZONE_CONVENTION = "UTC"

# Pinned core UI version (internal CSS selectors depend on Streamlit version)
PINNED_STREAMLIT_VERSION = "1.69.0"

TEAM_MEMBERS = (
    "Calvin Nathaniel Melciades (103012340285)",
    "Kavin Hibrizy Pradipto Eska (103012340295)",
)

# ---------------------------------------------------------------------------
# Design Tokens (NYC Yellow Cab + Asphalt Charcoal + Editorial Canvas)
# ---------------------------------------------------------------------------
COLORS = {
    "cab_yellow": "#F4C542",
    "cab_yellow_dark": "#D9A91E",
    "asphalt": "#20262D",
    "asphalt_soft": "#2C343E",
    "ink": "#111820",
    "canvas": "#F7F7F3",
    "panel": "#FFFFFF",
    "slate": "#65717D",
    "border": "#DCE1E5",
    "success": "#287A61",
    "success_bg": "#ECF5F1",
    "warning": "#B87519",
    "warning_bg": "#FBF4E6",
    "critical": "#B6473F",
    "critical_bg": "#FBECEB",
}

# ---------------------------------------------------------------------------
# Navigation Registry (Ordered top-level views)
# ---------------------------------------------------------------------------
VIEW_IDS = (
    "live_predictor",
    "route_analysis",
    "model_explorer",
    "model_audit",
)

VIEW_LABEL_KEYS = {
    "live_predictor": "nav_live_predictor",
    "route_analysis": "nav_route_analysis",
    "model_explorer": "nav_model_explorer",
    "model_audit": "nav_model_audit",
}

VIEW_CODES = {
    "live_predictor": "01",
    "route_analysis": "02",
    "model_explorer": "03",
    "model_audit": "04",
}

# ---------------------------------------------------------------------------
# Relative Project Paths (zero hardcoded user-specific directories)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"

CSS_PATH = ASSETS_DIR / "styles.css"
LOGO_PATH = ASSETS_DIR / "logo.svg"


def resolve_kagglehub_cache() -> str:
    """Resolve configurable kagglehub cache directory without duplicating data."""
    env_cache = os.environ.get("KAGGLEHUB_CACHE")
    if env_cache:
        return env_cache
    preferred = Path("D:/kagglehub_cache")
    if preferred.exists():
        return str(preferred)
    return str(Path.home() / ".cache" / "kagglehub")
