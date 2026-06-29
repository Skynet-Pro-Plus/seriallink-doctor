"""Settings persistence — saves/loads to local JSON beside the EXE."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

def _settings_path() -> Path:
    """Get path to settings JSON next to the executable (or script)."""
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).resolve().parents[3]  # seriallink-doctor/
    return base / "seriallink_doctor_settings.json"


DEFAULTS: dict[str, Any] = {
    "baud": 9600,
    "data_bits": 8,
    "parity": "None",
    "stop_bits": 1,
    "flow_control": "None",
    "dtr": False,
    "rts": False,
    "view_mode": "Both",        # "ASCII", "HEX", "Both"
    "line_ending": "CRLF",      # "None", "CR", "LF", "CRLF"
    "send_format": "ASCII",     # "ASCII", "HEX"
    "autoscroll": True,
    "show_timestamps": True,
    "window_geometry": None,
    "last_port": "",
}


def load() -> dict[str, Any]:
    """Load settings from JSON, filling in defaults for missing keys."""
    path = _settings_path()
    settings = dict(DEFAULTS)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as fh:
                stored = json.load(fh)
            settings.update(stored)
        except (json.JSONDecodeError, OSError):
            pass  # corrupt file → use defaults
    return settings


def save(settings: dict[str, Any]) -> None:
    """Save settings dict to JSON."""
    path = _settings_path()
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(settings, fh, indent=2, default=str)
    except OSError:
        pass  # non-critical — don't crash if we can't write
