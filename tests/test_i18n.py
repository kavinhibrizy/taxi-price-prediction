"""Tests for centralized EN / ID internationalization (Phase 1)."""

from __future__ import annotations

import ast
from pathlib import Path

from core.i18n import TRANSLATIONS, t, validate_translations

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_translation_catalogs_are_symmetric_and_non_empty() -> None:
    report = validate_translations()
    assert report["missing_in_id"] == [], f"Missing in ID: {report['missing_in_id']}"
    assert report["missing_in_en"] == [], f"Missing in EN: {report['missing_in_en']}"
    assert report["empty_in_en"] == [], f"Empty in EN: {report['empty_in_en']}"
    assert report["empty_in_id"] == [], f"Empty in ID: {report['empty_in_id']}"


def test_t_helper_returns_english_and_indonesian() -> None:
    assert t("nav_live_predictor", lang="en") == "Live Fare Predictor"
    assert t("nav_live_predictor", lang="id") == "Prediksi Tarif Langsung"
    assert t("badge_planned", lang="en", phase=2) == "Pending Phase 2"
    assert t("badge_planned", lang="id", phase=2) == "Menunggu Fase 2"


def test_t_helper_marks_missing_keys() -> None:
    assert t("__nonexistent_key__", lang="en") == "[MISSING:__nonexistent_key__]"


def test_all_ui_t_calls_resolve_in_both_languages() -> None:
    """Scan app.py, components/, and pages/ to ensure zero missing t(...) keys."""
    scan_files = [
        PROJECT_ROOT / "app.py",
        *(PROJECT_ROOT / "components").glob("*.py"),
        *(PROJECT_ROOT / "pages").glob("*.py"),
    ]
    used_keys: set[str] = set()
    for py_file in scan_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "t":
                if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                    used_keys.add(node.args[0].value)

    missing_en = sorted(used_keys - set(TRANSLATIONS["en"].keys()))
    missing_id = sorted(used_keys - set(TRANSLATIONS["id"].keys()))
    assert missing_en == [], f"Used UI keys missing in EN: {missing_en}"
    assert missing_id == [], f"Used UI keys missing in ID: {missing_id}"


def test_brand_and_technical_identifiers_preserved() -> None:
    assert TRANSLATIONS["en"]["app_title"] == "NYC FARE DESK"
    assert TRANSLATIONS["id"]["app_title"] == "NYC FARE DESK"
    assert "RMSE" in TRANSLATIONS["id"]["v4_col_rmse"]
    assert "R²" in TRANSLATIONS["id"]["v4_col_r2"]
    assert "spark.sql.session.timeZone=UTC" in TRANSLATIONS["id"]["warning_timezone"]
