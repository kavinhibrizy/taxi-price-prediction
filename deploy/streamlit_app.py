"""Lightweight Cloud entry point. The original four workspaces remain accessible."""

import sys
from pathlib import Path

root = str(Path(__file__).resolve().parents[1])
if root not in sys.path:
    sys.path.insert(0, root)

import streamlit as st

if st.query_params.get("view") == "classic":
    from app import main

    main()
    st.link_button("← NYC Fare Lab", "?view=lab")
else:
    from components.lab import show

    show()
