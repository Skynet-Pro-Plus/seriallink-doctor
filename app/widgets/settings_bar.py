"""Port settings bar — baud, data, parity, stop, flow, DTR/RTS controls."""
from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QWidget,
    QComboBox,
    QLabel,
    QCheckBox,
    QPushButton,
)


BAUD_RATES = [
    "300", "600", "1200", "2400", "4800",
    "9600", "14400", "19200", "38400",
    "57600", "74880", "115200", "230400",
    "250000", "460800", "500000", "921600",
    "1000000", "1500000", "2000000",
]
DATA_BITS = ["5", "6", "7", "8"]
PARITY = ["None", "Even", "Odd", "Mark", "Space"]
STOP_BITS = ["1", "1.5", "2"]
FLOW = ["None", "RTS/CTS", "XON/XOFF"]


class SettingsBar(QWidget):
    """Horizontal bar with all serial configuration controls."""

    settings_changed = Signal()  # emit when any control changes — parent can reapply

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # Baud rate
        layout.addWidget(QLabel("Baud"))
        self._baud = QComboBox()
        self._baud.setEditable(True)
        self._baud.addItems(BAUD_RATES)
        self._baud.setCurrentText("9600")
        self._baud.setMinimumWidth(100)
        self._baud.currentTextChanged.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._baud)

        # Separator
        sep1 = QLabel("│")
        sep1.setStyleSheet("color:#323642; font-size:16px;")
        sep1.setFixedWidth(16)
        layout.addWidget(sep1)

        # Data bits
        layout.addWidget(QLabel("Data"))
        self._data = QComboBox()
        self._data.addItems(DATA_BITS)
        self._data.setCurrentText("8")
        self._data.setFixedWidth(60)
        self._data.currentTextChanged.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._data)

        # Parity
        layout.addWidget(QLabel("Parity"))
        self._parity = QComboBox()
        self._parity.addItems(PARITY)
        self._parity.setCurrentText("None")
        self._parity.currentTextChanged.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._parity)

        # Stop bits
        layout.addWidget(QLabel("Stop"))
        self._stop = QComboBox()
        self._stop.addItems(STOP_BITS)
        self._stop.setCurrentText("1")
        self._stop.setFixedWidth(60)
        self._stop.currentTextChanged.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._stop)

        # Flow control
        layout.addWidget(QLabel("Flow"))
        self._flow = QComboBox()
        self._flow.addItems(FLOW)
        self._flow.setCurrentText("None")
        self._flow.currentTextChanged.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._flow)

        # Separator
        sep2 = QLabel("│")
        sep2.setStyleSheet("color:#323642; font-size:16px;")
        sep2.setFixedWidth(16)
        layout.addWidget(sep2)

        # DTR
        self._dtr = QCheckBox("DTR")
        self._dtr.toggled.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._dtr)

        # RTS
        self._rts = QCheckBox("RTS")
        self._rts.toggled.connect(lambda: self.settings_changed.emit())
        layout.addWidget(self._rts)

        layout.addStretch()

        # Connect / Disconnect button
        self._connect_btn = QPushButton("⚡ Connect")
        self._connect_btn.setObjectName("connectBtn")
        self._connect_btn.setFixedWidth(130)
        layout.addWidget(self._connect_btn)

        self.setStyleSheet("padding:2px 0px;")

    # ── Accessors ─────────────────────────────────────────────────

    def baud(self) -> int:
        try:
            return int(self._baud.currentText())
        except ValueError:
            return 9600

    def data_bits(self) -> int:
        return int(self._data.currentText())

    def parity(self) -> str:
        return self._parity.currentText()[0]  # N, E, O, M, S

    def stop_bits(self) -> float:
        return float(self._stop.currentText())

    def flow_control(self) -> str:
        return self._flow.currentText()

    def dtr(self) -> bool:
        return self._dtr.isChecked()

    def rts(self) -> bool:
        return self._rts.isChecked()

    @property
    def connect_button(self) -> QPushButton:
        return self._connect_btn

    # ── Setters (restore saved settings) ───────────────────────────

    def apply_settings(self, settings: dict):
        """Load values from a settings dict."""
        baud = str(settings.get("baud", 9600))
        idx = self._baud.findText(baud)
        if idx >= 0:
            self._baud.setCurrentIndex(idx)
        else:
            self._baud.setCurrentText(baud)

        data = str(settings.get("data_bits", 8))
        self._data.setCurrentText(data)

        parity_map = {"None": "None", "N": "None", "Even": "Even", "E": "Even",
                       "Odd": "Odd", "O": "Odd", "Mark": "Mark", "M": "Mark",
                       "Space": "Space", "S": "Space"}
        self._parity.setCurrentText(parity_map.get(str(settings.get("parity", "None")), "None"))

        stop = str(settings.get("stop_bits", 1))
        if stop in ("1.0", "1"):
            self._stop.setCurrentText("1")
        else:
            self._stop.setCurrentText(stop)

        flow_map = {"None": "None", "RTS/CTS": "RTS/CTS", "XON/XOFF": "XON/XOFF",
                     "none": "None", "rtscts": "RTS/CTS", "xonxoff": "XON/XOFF"}
        self._flow.setCurrentText(flow_map.get(str(settings.get("flow_control", "None")), "None"))

        self._dtr.setChecked(bool(settings.get("dtr", False)))
        self._rts.setChecked(bool(settings.get("rts", False)))

    def set_controls_enabled(self, enabled: bool):
        """Enable/disable all setting controls (not the connect button)."""
        for w in [self._baud, self._data, self._parity, self._stop, self._flow,
                   self._dtr, self._rts]:
            w.setEnabled(enabled)
