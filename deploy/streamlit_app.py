"""Streamlit Community Cloud entry point for NYC Fare Lab."""

import sys
from pathlib import Path

root = str(Path(__file__).resolve().parents[1])
if root not in sys.path:
    sys.path.insert(0, root)

from components.lab import show

show()
