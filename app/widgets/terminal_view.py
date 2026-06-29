"""Scrollable terminal log — RX/TX with timestamps, ASCII/HEX/Both views."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTextCursor, QColor, QTextCharFormat
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QPlainTextEdit,
    QComboBox,
    QCheckBox,
    QPushButton,
    QLabel,
)


class TerminalView(QWidget):
    """Terminal log showing RX/TX data with timestamps and view options."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._raw_log: list[str] = []  # plain-text log for export
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(8, 2, 8, 2)
        toolbar.setSpacing(8)

        lbl = QLabel("📟 Terminal")
        lbl.setStyleSheet("font-weight:700; font-size:13px; color:#e2e4ea;")
        toolbar.addWidget(lbl)

        toolbar.addStretch()

        # View mode
        toolbar.addWidget(QLabel("View:"))
        self._view_mode = QComboBox()
        self._view_mode.addItems(["ASCII", "HEX", "Both"])
        self._view_mode.setCurrentText("Both")
        self._view_mode.setFixedWidth(80)
        self._view_mode.currentTextChanged.connect(self._refresh_display)
        toolbar.addWidget(self._view_mode)

        # Show timestamps
        self._show_ts = QCheckBox("Timestamps")
        self._show_ts.setChecked(True)
        self._show_ts.toggled.connect(self._refresh_display)
        toolbar.addWidget(self._show_ts)

        # Autoscroll
        self._autoscroll = QCheckBox("Autoscroll")
        self._autoscroll.setChecked(True)
        toolbar.addWidget(self._autoscroll)

        # Clear button
        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("actionBtn")
        clear_btn.clicked.connect(self.clear_log)
        toolbar.addWidget(clear_btn)

        layout.addLayout(toolbar)

        # Text area
        self._text = QPlainTextEdit()
        self._text.setReadOnly(True)
        self._text.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self._text.setMaximumBlockCount(20000)
        layout.addWidget(self._text, stretch=1)

    # ── Public API ───────────────────────────────────────────────

    def append_rx(self, data: bytes):
        """Append received data to the log."""
        now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_str = data.hex(" ").upper()
        try:
            ascii_str = data.decode("ascii", errors="replace")
        except Exception:
            ascii_str = repr(data)

        self._raw_log.append(f"[{now}] RX  HEX: {hex_str}")
        if ascii_str.strip():
            self._raw_log.append(f"[{now}] RX  ASCII: {ascii_str.strip()}")

        self._append_formatted(now, "RX", hex_str, ascii_str)
        self._emit_rx(data)

    def append_tx(self, data: bytes):
        """Append transmitted data to the log."""
        now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_str = data.hex(" ").upper()
        try:
            ascii_str = data.decode("ascii", errors="replace")
        except Exception:
            ascii_str = repr(data)

        self._raw_log.append(f"[{now}] TX  HEX: {hex_str}")
        if ascii_str.strip():
            self._raw_log.append(f"[{now}] TX  ASCII: {ascii_str.strip()}")

        self._append_formatted(now, "TX", hex_str, ascii_str)
        self._emit_rx(data)  # reuse same signal

    def append_system(self, message: str):
        """Append a system/info message in muted style."""
        now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self._raw_log.append(f"[{now}] SYS: {message}")

        cursor = self._text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        # Timestamp
        ts_fmt = QTextCharFormat()
        ts_fmt.setForeground(QColor("#6b6f7a"))
        cursor.insertText(f"[{now}] ", ts_fmt)

        # Message
        msg_fmt = QTextCharFormat()
        msg_fmt.setForeground(QColor("#8b8f9a"))
        cursor.insertText(f"{message}\n", msg_fmt)

        self._scroll_to_bottom()

    def clear_log(self):
        """Clear the terminal."""
        self._text.clear()
        self._raw_log.clear()

    def raw_log_text(self) -> str:
        """Return plain-text log for export."""
        return "\n".join(self._raw_log)

    # ── Internals ────────────────────────────────────────────────

    def _emit_rx(self, data: bytes):
        """Override in parent or connect externally."""
        pass  # placeholder — main_window wires a different signal

    def _append_formatted(self, ts: str, direction: str, hex_str: str, ascii_str: str):
        view = self._view_mode.currentText()
        show_ts = self._show_ts.isChecked()

        cursor = self._text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        # Colors
        dir_color = QColor("#00e676") if direction == "TX" else QColor("#40c4ff")
        dir_label = "TX ►" if direction == "TX" else "RX ◄"

        if show_ts:
            ts_fmt = QTextCharFormat()
            ts_fmt.setForeground(QColor("#6b6f7a"))
            cursor.insertText(f"[{ts}] ", ts_fmt)

        dir_fmt = QTextCharFormat()
        dir_fmt.setForeground(dir_color)
        dir_fmt.setFontWeight(700)
        cursor.insertText(f"{dir_label} ", dir_fmt)

        if view in ("ASCII", "Both"):
            ascii_clean = ascii_str.replace("\n", "\\n").replace("\r", "\\r").strip()
            if ascii_clean:
                asc_fmt = QTextCharFormat()
                asc_fmt.setForeground(QColor("#e2e4ea"))
                cursor.insertText(f"{ascii_clean} ", asc_fmt)

        if view in ("HEX", "Both"):
            hex_fmt = QTextCharFormat()
            hex_fmt.setForeground(QColor("#8b8f9a"))
            cursor.insertText(f"[{hex_str}]", hex_fmt)

        cursor.insertText("\n")
        self._scroll_to_bottom()

    def _refresh_display(self):
        """Rebuild display from raw log — used when view/timestamp toggles change."""
        self._text.clear()
        for line in self._raw_log:
            cursor = self._text.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)

            if line.startswith("[") and "SYS:" in line:
                ts_end = line.index("]") + 2
                ts = line[1:ts_end-2]
                msg = line[ts_end:].replace("SYS: ", "", 1)
                ts_fmt = QTextCharFormat()
                ts_fmt.setForeground(QColor("#6b6f7a"))
                if self._show_ts.isChecked():
                    cursor.insertText(f"[{ts}] ", ts_fmt)
                msg_fmt = QTextCharFormat()
                msg_fmt.setForeground(QColor("#8b8f9a"))
                cursor.insertText(f"{msg}\n", msg_fmt)
                continue

            # Parse raw log line
            if "] RX " in line or "] TX " in line:
                # Extract ts, direction, hex/ascii
                ts_end = line.index("]") + 2
                ts = line[1:ts_end-2]
                rest = line[ts_end:]
                if "RX" in rest:
                    direction = "RX"
                else:
                    direction = "TX"

                hex_str = ""
                ascii_str = ""
                if "HEX:" in rest:
                    hex_str = rest.split("HEX:", 1)[1].strip()
                if "ASCII:" in rest:
                    ascii_str = rest.split("ASCII:", 1)[1].strip()

                dir_color = QColor("#00e676") if direction == "TX" else QColor("#40c4ff")
                dir_label = "TX ►" if direction == "TX" else "RX ◄"

                if self._show_ts.isChecked():
                    ts_fmt = QTextCharFormat()
                    ts_fmt.setForeground(QColor("#6b6f7a"))
                    cursor.insertText(f"[{ts}] ", ts_fmt)

                dir_fmt = QTextCharFormat()
                dir_fmt.setForeground(dir_color)
                dir_fmt.setFontWeight(700)
                cursor.insertText(f"{dir_label} ", dir_fmt)

                view = self._view_mode.currentText()
                if view in ("ASCII", "Both") and ascii_str:
                    asc_fmt = QTextCharFormat()
                    asc_fmt.setForeground(QColor("#e2e4ea"))
                    cursor.insertText(f"{ascii_str} ", asc_fmt)
                if view in ("HEX", "Both") and hex_str:
                    hex_fmt = QTextCharFormat()
                    hex_fmt.setForeground(QColor("#8b8f9a"))
                    cursor.insertText(f"[{hex_str}]", hex_fmt)
                cursor.insertText("\n")

        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        if self._autoscroll.isChecked():
            sb = self._text.verticalScrollBar()
            sb.setValue(sb.maximum())

    # ── Getters for settings ─────────────────────────────────────

    def view_mode(self) -> str:
        return self._view_mode.currentText()

    def show_timestamps(self) -> bool:
        return self._show_ts.isChecked()

    def autoscroll_enabled(self) -> bool:
        return self._autoscroll.isChecked()

    def apply_settings(self, settings: dict):
        """Restore view preferences."""
        vm = settings.get("view_mode", "Both")
        idx = self._view_mode.findText(vm)
        if idx >= 0:
            self._view_mode.setCurrentIndex(idx)
        self._show_ts.setChecked(settings.get("show_timestamps", True))
        self._autoscroll.setChecked(settings.get("autoscroll", True))
