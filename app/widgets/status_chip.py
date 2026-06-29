"""Compact status indicator chip — a styled QLabel used across the app."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget, QHBoxLayout


class StatusChip(QLabel):
    """A small rounded status badge with text."""

    COLORS: dict[str, str] = {
        "ok":      "#27ae60",
        "warn":    "#f39c12",
        "error":   "#e74c3c",
        "idle":    "#5a5e6a",
        "active":  "#00d4aa",
        "info":    "#3498db",
    }

    def __init__(self, text: str = "", kind: str = "idle", parent: QWidget | None = None):
        super().__init__(text, parent)
        self._kind = kind
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._restyle()

    def set_kind(self, kind: str):
        self._kind = kind
        self._restyle()

    def _restyle(self):
        color = self.COLORS.get(self._kind, self.COLORS["idle"])
        # Always show dot + text with solid background
        dot_map = {"ok": "●", "warn": "●", "error": "●", "idle": "●", "active": "⬤", "info": "●"}
        dot = dot_map.get(self._kind, "●")
        txt = self.text()
        label = f"{dot} {txt}" if txt else dot
        self.setText(label)
        self.setStyleSheet(f"""
            StatusChip {{
                background-color: {color}22;
                color: {color};
                border: 1px solid {color}44;
                border-radius: 10px;
                padding: 3px 10px;
                font-size: 11px;
                font-weight: 700;
            }}
        """)
