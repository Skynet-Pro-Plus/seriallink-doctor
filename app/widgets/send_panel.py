"""Send panel — ASCII/HEX input, line endings, quick-send buttons."""
from __future__ import annotations

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QLineEdit,
    QComboBox,
    QPushButton,
    QLabel,
    QButtonGroup,
)


class SendPanel(QWidget):
    """Bottom panel for composing and sending data."""

    send_requested = Signal(bytes)  # emits raw bytes to send

    QUICK_SENDS: list[tuple[str, str]] = [
        ("AT",    "AT\r\n"),
        ("ATI",   "ATI\r\n"),
        ("HELP",  "HELP\r\n"),
        ("STATUS","STATUS\r\n"),
        ("?",     "?\r\n"),
        ("PING",  "PING\r\n"),
    ]

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 8)
        layout.setSpacing(6)

        # Top row: send bar
        send_row = QHBoxLayout()
        send_row.setSpacing(6)

        # Format selector
        send_row.addWidget(QLabel("Format:"))
        self._send_format = QComboBox()
        self._send_format.addItems(["ASCII", "HEX"])
        self._send_format.setCurrentText("ASCII")
        self._send_format.setFixedWidth(80)
        send_row.addWidget(self._send_format)

        # Line ending
        send_row.addWidget(QLabel("Ending:"))
        self._line_ending = QComboBox()
        self._line_ending.addItems(["None", "CR \\r", "LF \\n", "CRLF \\r\\n"])
        self._line_ending.setCurrentText("CRLF \\r\\n")
        self._line_ending.setFixedWidth(100)
        send_row.addWidget(self._line_ending)

        send_row.addStretch()
        layout.addLayout(send_row)

        # Input row
        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Type message then press Enter or click Send…")
        self._input.returnPressed.connect(self._do_send)
        input_row.addWidget(self._input, stretch=1)

        send_btn = QPushButton("▶ Send")
        send_btn.setObjectName("connectBtn")
        send_btn.setFixedWidth(90)
        send_btn.clicked.connect(self._do_send)
        input_row.addWidget(send_btn)

        layout.addLayout(input_row)

        # Quick sends row
        quick_row = QHBoxLayout()
        quick_row.setSpacing(4)

        quick_label = QLabel("Quick:")
        quick_label.setStyleSheet("color:#8b8f9a; font-size:11px;")
        quick_row.addWidget(quick_label)

        for label, payload in self.QUICK_SENDS:
            btn = QPushButton(label)
            btn.setObjectName("quickSendBtn")
            btn.setToolTip(f"Send: {payload.strip()}")
            btn.clicked.connect(lambda checked, p=payload: self.send_requested.emit(p.encode("ascii")))
            quick_row.addWidget(btn)

        quick_row.addStretch()
        layout.addLayout(quick_row)

    # ── Send logic ────────────────────────────────────────────────

    def _do_send(self):
        text = self._input.text()
        if not text:
            return

        fmt = self._send_format.currentText()
        ending = self._line_ending.currentText()

        try:
            if fmt == "HEX":
                # Strip whitespace and validate hex
                hex_clean = text.replace(" ", "").replace("-", "").replace(":", "")
                data = bytes.fromhex(hex_clean)
            else:
                data = text.encode("ascii", errors="replace")
        except (ValueError, Exception) as e:
            # Show error — parent connects a signal
            data = f"[SEND ERROR: {e}]".encode("ascii")

        # Append line ending
        if ending.startswith("CRLF"):
            data += b"\r\n"
        elif ending.startswith("CR"):
            data += b"\r"
        elif ending.startswith("LF"):
            data += b"\n"
        # "None" — no ending

        self.send_requested.emit(data)
        self._input.clear()
        self._input.setFocus()

    # ── Settings ──────────────────────────────────────────────────

    def apply_settings(self, settings: dict):
        fmt = settings.get("send_format", "ASCII")
        idx = self._send_format.findText(fmt)
        if idx >= 0:
            self._send_format.setCurrentIndex(idx)

        le = settings.get("line_ending", "CRLF \\r\\n")
        # Try exact match first, then partial
        idx = self._line_ending.findText(le)
        if idx >= 0:
            self._line_ending.setCurrentIndex(idx)
        else:
            for i in range(self._line_ending.count()):
                if le in self._line_ending.itemText(i):
                    self._line_ending.setCurrentIndex(i)
                    break

    def send_format(self) -> str:
        return self._send_format.currentText()

    def line_ending(self) -> str:
        return self._line_ending.currentText()
