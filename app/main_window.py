"""Main window — assembles all panels, manages connection state, wires signals."""
from __future__ import annotations

import sys
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QThread
from PySide6.QtGui import QAction, QKeySequence, QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QStatusBar,
    QMenuBar,
    QDialog,
    QTextBrowser,
    QPushButton,
    QMessageBox,
    QApplication,
    QLabel,
)

from app.theme import STYLESHEET, THEME
from app.widgets.status_chip import StatusChip
from app.widgets.port_sidebar import PortSidebar
from app.widgets.settings_bar import SettingsBar
from app.widgets.terminal_view import TerminalView
from app.widgets.send_panel import SendPanel
from app.workers.serial_worker import SerialWorker
from app.workers.auto_baud import scan_baud_rate
from app.workers.modbus_probe import probe_modbus
from app.utils.settings import load, save, DEFAULTS
from app.utils.advice import busy_advice_html, chip_advice_html, rs485_advice_html, GENERAL_TIPS
from app.utils.export import export_log


class MainWindow(QMainWindow):
    """Top-level window for SerialLink Doctor."""

    def __init__(self):
        super().__init__()
        self._settings = load()
        self._worker: SerialWorker | None = None
        self._connected = False
        self._current_port_info: dict = {}
        self._loopback_mode = False

        self._init_ui()
        self._apply_settings()
        self._restore_geometry()
        self.setWindowTitle("SerialLink Doctor — Diagnostic Terminal")

    # ── UI Setup ──────────────────────────────────────────────────

    def _init_ui(self):
        self.setStyleSheet(STYLESHEET)
        self._build_menu_bar()
        self._build_status_bar()

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Left sidebar — port list
        self._port_sidebar = PortSidebar()
        self._port_sidebar.port_selected.connect(self._on_port_selected)

        # Main area
        main_area = QWidget()
        main_layout = QVBoxLayout(main_area)
        main_layout.setContentsMargins(0, 4, 0, 0)
        main_layout.setSpacing(0)

        # Brand strip at top
        brand = QHBoxLayout()
        brand.setContentsMargins(12, 4, 12, 4)
        title_lbl = QLabel("⚡ SerialLink Doctor")
        title_lbl.setObjectName("brandTitle")
        brand.addWidget(title_lbl)
        brand.addStretch()
        subtitle = QLabel("diagnostic terminal v1.0")
        subtitle.setObjectName("brandSub")
        brand.addWidget(subtitle)
        main_layout.addLayout(brand)

        # Settings bar
        self._settings_bar = SettingsBar()
        self._settings_bar.connect_button.clicked.connect(self._toggle_connection)
        main_layout.addWidget(self._settings_bar)

        # Terminal (center, stretches)
        self._terminal = TerminalView()
        main_layout.addWidget(self._terminal, stretch=1)

        # Send panel (bottom pinned)
        self._send_panel = SendPanel()
        self._send_panel.send_requested.connect(self._send_data)
        main_layout.addWidget(self._send_panel)

        # Splitter: sidebar | main
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._port_sidebar)
        splitter.addWidget(main_area)
        splitter.setStretchFactor(0, 0)  # sidebar fixed
        splitter.setStretchFactor(1, 1)  # main stretches
        splitter.setSizes([280, 900])
        root.addWidget(splitter)

    def _build_menu_bar(self):
        mb = self.menuBar()

        # ── File ──
        file_menu = mb.addMenu("&File")
        export_action = QAction("📄 Export Log…", self)
        export_action.setShortcut(QKeySequence("Ctrl+S"))
        export_action.triggered.connect(lambda: export_log(self, self._terminal.raw_log_text()))
        file_menu.addAction(export_action)
        file_menu.addSeparator()
        quit_action = QAction("❌ Exit", self)
        quit_action.setShortcut(QKeySequence("Alt+F4"))
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # ── Tools ──
        tools_menu = mb.addMenu("&Tools")

        loopback_action = QAction("🔄 Loopback Test…", self)
        loopback_action.setShortcut(QKeySequence("Ctrl+L"))
        loopback_action.triggered.connect(self._run_loopback)
        tools_menu.addAction(loopback_action)

        auto_baud_action = QAction("🔍 Auto-Baud Scan…", self)
        auto_baud_action.setShortcut(QKeySequence("Ctrl+B"))
        auto_baud_action.triggered.connect(self._run_auto_baud)
        tools_menu.addAction(auto_baud_action)

        modbus_action = QAction("🔌 Modbus RTU Probe (FC03)…", self)
        modbus_action.setShortcut(QKeySequence("Ctrl+M"))
        modbus_action.triggered.connect(self._run_modbus_probe)
        tools_menu.addAction(modbus_action)

        tools_menu.addSeparator()

        refresh_action = QAction("↻ Refresh Ports", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(lambda: self._port_sidebar.refresh())
        tools_menu.addAction(refresh_action)

        # ── Help ──
        help_menu = mb.addMenu("&Help")

        rs485_action = QAction("🔧 RS-485 Troubleshooting Guide…", self)
        rs485_action.triggered.connect(self._show_rs485_advice)
        help_menu.addAction(rs485_action)

        tips_action = QAction("💡 General Device Tips…", self)
        tips_action.triggered.connect(self._show_general_tips)
        help_menu.addAction(tips_action)

        help_menu.addSeparator()

        about_action = QAction("ℹ️ About SerialLink Doctor…", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _build_status_bar(self):
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)

        self._conn_chip = StatusChip("Disconnected", "idle")
        self._status_bar.addPermanentWidget(self._conn_chip)

        self._port_label = QLabel("No port")
        self._port_label.setStyleSheet("color:#8b8f9a; padding:0 8px;")
        self._status_bar.addWidget(self._port_label)

        self._rx_count_label = QLabel("RX: 0")
        self._rx_count_label.setStyleSheet("color:#40c4ff; padding:0 8px; font-weight:600;")
        self._status_bar.addWidget(self._rx_count_label)

        self._tx_count_label = QLabel("TX: 0")
        self._tx_count_label.setStyleSheet("color:#00e676; padding:0 8px; font-weight:600;")
        self._status_bar.addWidget(self._tx_count_label)

        self._rx_bytes = 0
        self._tx_bytes = 0

    # ── Connection management ─────────────────────────────────────

    def _on_port_selected(self, port_info: dict):
        self._current_port_info = port_info
        if port_info:
            self._port_label.setText(port_info.get("device", "?"))
            # Show chip hint if available
            chip = port_info.get("chip_hint", "")
            chip_labels = {"ftdi": "FTDI", "ch340": "CH340", "cp210x": "CP210x",
                           "prolific": "PL2303", "arduino": "Arduino", "esp": "ESP"}
            if chip:
                self._port_label.setText(
                    f"{port_info.get('device', '?')} [{chip_labels.get(chip, chip)}]"
                )
            # Select first port automatically on initial load
            if not self._connected:
                self._update_connect_button()
        else:
            self._port_label.setText("No port")

    def _toggle_connection(self):
        if self._connected:
            self._disconnect()
        else:
            self._connect()

    def _connect(self):
        port = self._current_port_info.get("device", "")
        if not port:
            self._terminal.append_system("⚠ No COM port selected — pick one from the sidebar")
            return

        self._terminal.append_system(f"🔌 Opening {port} @ {self._settings_bar.baud()} baud…")

        self._worker = SerialWorker()
        self._worker.configure(
            port=port,
            baud=self._settings_bar.baud(),
            data_bits=self._settings_bar.data_bits(),
            parity=self._settings_bar.parity(),
            stop_bits=self._settings_bar.stop_bits(),
            flow_control=self._settings_bar.flow_control(),
            dtr=self._settings_bar.dtr(),
            rts=self._settings_bar.rts(),
        )

        self._worker.connection_status.connect(self._on_connection_status)
        self._worker.connection_error.connect(self._on_connection_error)
        self._worker.data_received.connect(self._on_data_received)
        self._worker.send_error.connect(self._on_send_error)

        self._worker.start()

    def _disconnect(self):
        self._terminal.append_system("🔌 Closing port…")
        if self._worker:
            self._worker.stop()
            self._worker = None
        self._on_connection_status(False)

    def _on_connection_status(self, connected: bool):
        self._connected = connected
        if connected:
            self._conn_chip.set_kind("active")
            self._conn_chip.setText("Connected")
            btn = self._settings_bar.connect_button
            btn.setText("⏹ Disconnect")
            btn.setObjectName("disconnectBtn")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            self._settings_bar.set_controls_enabled(False)
            self._terminal.append_system("✅ Connected — ready for data")
        else:
            self._conn_chip.set_kind("idle")
            self._conn_chip.setText("Disconnected")
            btn = self._settings_bar.connect_button
            btn.setText("⚡ Connect")
            btn.setObjectName("connectBtn")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            self._settings_bar.set_controls_enabled(True)
            self._rx_bytes = 0
            self._tx_bytes = 0
            self._rx_count_label.setText("RX: 0")
            self._tx_count_label.setText("TX: 0")

    def _on_connection_error(self, error: str):
        self._terminal.append_system(f"❌ Error: {error}")

        # If it's a permission/busy error, show advice dialog
        if "access" in error.lower() or "denied" in error.lower() or "busy" in error.lower():
            self._show_busy_advice(error)

        self._on_connection_status(False)

    def _on_data_received(self, data: bytes):
        self._terminal.append_rx(data)
        self._rx_bytes += len(data)
        self._rx_count_label.setText(f"RX: {self._rx_bytes:,}")

        # Loopback test mode: echo data back
        if self._loopback_mode and data:
            self._worker.send(data)

    def _on_send_error(self, error: str):
        self._terminal.append_system(f"❌ Send error: {error}")

    def _send_data(self, data: bytes):
        if not self._connected or not self._worker:
            self._terminal.append_system("⚠ Not connected — cannot send")
            return

        self._worker.send(data)
        self._terminal.append_tx(data)
        self._tx_bytes += len(data)
        self._tx_count_label.setText(f"TX: {self._tx_bytes:,}")

    def _update_connect_button(self):
        """Enable/disable connect button based on port selection."""
        port = self._current_port_info.get("device", "")
        self._settings_bar.connect_button.setEnabled(bool(port) or self._connected)

    # ── Tool: Loopback test ───────────────────────────────────────

    def _run_loopback(self):
        """Transmit a test pattern and check if it's echoed back (requires loopback jumper)."""
        if not self._connected:
            QMessageBox.warning(self, "Not Connected",
                                "You must be connected to a port before running the loopback test.\n\n"
                                "1. Connect to a port\n"
                                "2. Install a loopback jumper: short TX → RX (pins 2 & 3 on DB9, or TX/RX on the adapter)\n"
                                "3. Run this test")
            return

        reply = QMessageBox.question(
            self, "Loopback Test",
            "This will send a test pattern and listen for its echo.\n\n"
            "IMPORTANT: You must have a loopback jumper installed\n"
            "(TX shorted to RX) for this test to pass.\n\n"
            "Proceed?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._terminal.append_system("🔄 === Loopback Test Started ===")
        self._terminal.append_system("   Disconnect any devices, short TX→RX, then run test.")

        # Use a QTimer to perform the test asynchronously
        self._loopback_mode = True

        # Send test pattern
        test_data = bytes(range(32, 127))  # printable ASCII
        self._terminal.append_system(f"   Sending test pattern ({len(test_data)} bytes)…")
        self._worker.send(test_data)
        self._terminal.append_tx(test_data)

        # After 1 second, check results
        QTimer.singleShot(1500, self._finish_loopback)

    def _finish_loopback(self):
        self._loopback_mode = False
        self._terminal.append_system("   Loopback test complete.")
        self._terminal.append_system("   If you see RX = TX bytes above, the loopback is working.")
        self._terminal.append_system("   If no RX shown, check your jumper or cable.")
        self._terminal.append_system("🔄 === Loopback Test Finished ===")

    # ── Tool: Auto-baud scan ──────────────────────────────────────

    def _run_auto_baud(self):
        port = self._current_port_info.get("device", "")
        if not port:
            QMessageBox.warning(self, "No Port", "Select a COM port from the sidebar first.")
            return

        if self._connected:
            QMessageBox.warning(self, "Port Busy", "Disconnect before running auto-baud scan.")
            return

        self._terminal.append_system(f"🔍 Auto-Baud Scan on {port}…")
        self._terminal.append_system("   Trying common rates (this may take ~10 seconds)…")

        # Run scan on a timer to keep UI responsive
        from app.workers.auto_baud import SCAN_RATES
        self._baud_scan_index = 0
        self._baud_scan_port = port
        self._baud_scan_rates = list(SCAN_RATES)
        self._baud_scan_found = None

        QTimer.singleShot(100, self._baud_scan_step)

    def _baud_scan_step(self):
        """Process one baud rate per timer tick (non-blocking)."""
        if self._baud_scan_index >= len(self._baud_scan_rates):
            if self._baud_scan_found:
                self._terminal.append_system(
                    f"✅ Auto-baud detected: {self._baud_scan_found} baud — setting it now."
                )
                # Set the baud rate in settings bar
                for i in range(self._settings_bar._baud.count()):
                    if self._settings_bar._baud.itemText(i) == str(self._baud_scan_found):
                        self._settings_bar._baud.setCurrentIndex(i)
                        break
                else:
                    self._settings_bar._baud.setCurrentText(str(self._baud_scan_found))
            else:
                self._terminal.append_system("❌ Auto-baud: no response at any common rate.")
                self._terminal.append_system("   Try sending a trigger character (e.g., 'AT') or check wiring.")
            return

        rate = self._baud_scan_rates[self._baud_scan_index]
        self._terminal.append_system(f"   Trying {rate} baud…")
        self._baud_scan_index += 1

        try:
            import serial
            ser = serial.Serial()
            ser.port = self._baud_scan_port
            ser.baudrate = rate
            ser.bytesize = 8
            ser.parity = "N"
            ser.stopbits = 1
            ser.timeout = 0.5
            ser.write_timeout = 0.3
            ser.open()
            ser.reset_input_buffer()

            # Try sending AT trigger for modems
            ser.write(b"AT\r\n")
            import time
            time.sleep(0.3)
            data = ser.read(128)
            ser.close()

            if data:
                self._baud_scan_found = rate
                # Skip remaining
                self._baud_scan_index = len(self._baud_scan_rates)
        except Exception:
            pass

        QTimer.singleShot(50, self._baud_scan_step)

    # ── Tool: Modbus RTU probe ────────────────────────────────────

    def _run_modbus_probe(self):
        port = self._current_port_info.get("device", "")
        if not port:
            QMessageBox.warning(self, "No Port", "Select a COM port from the sidebar first.")
            return
        if self._connected:
            QMessageBox.warning(self, "Port Busy", "Disconnect before running Modbus probe.")
            return

        baud = self._settings_bar.baud()
        parity = self._settings_bar.parity()

        self._terminal.append_system(f"🔌 Modbus RTU Probe on {port} @ {baud} 8-{parity}-1")
        self._terminal.append_system("   Scanning slave IDs 1–10 with Function 03 (Read Holding Registers)…")
        self._terminal.append_system("   ⚠ READ-ONLY — no data is written to any device.")

        # Run in background
        self._modbus_scan_index = 1
        self._modbus_scan_port = port
        self._modbus_scan_baud = baud
        self._modbus_scan_parity = parity
        self._modbus_found = []

        QTimer.singleShot(100, self._modbus_scan_step)

    def _modbus_scan_step(self):
        if self._modbus_scan_index > 10:
            if self._modbus_found:
                self._terminal.append_system(f"✅ Modbus probe complete: {len(self._modbus_found)} device(s) found.")
                for dev in self._modbus_found:
                    sid = dev.get("slave_id", dev.get("slave", "?"))
                    regs = dev.get("registers", [])
                    exc = dev.get("exception_name", "")
                    if exc:
                        self._terminal.append_system(f"   Slave {sid}: Exception — {exc}")
                    elif regs:
                        self._terminal.append_system(f"   Slave {sid}: Registers = {regs}")
                    else:
                        self._terminal.append_system(f"   Slave {sid}: Responded (function {dev.get('function', '?')})")
            else:
                self._terminal.append_system("❌ No Modbus devices responded.")
                self._terminal.append_system("   Check: wiring (A/B swap?), baud rate, parity (try 8-E-1), slave IDs, termination.")
            return

        sid = self._modbus_scan_index
        self._modbus_scan_index += 1

        try:
            import serial, struct, time
            from app.workers.modbus_probe import _build_read_holding, _parse_modbus_response

            parity_map = {"E": "E", "N": "N", "O": "O", "M": "M", "S": "S"}
            par = parity_map.get(self._modbus_scan_parity, "E")

            ser = serial.Serial()
            ser.port = self._modbus_scan_port
            ser.baudrate = self._modbus_scan_baud
            ser.bytesize = 8
            ser.parity = par
            ser.stopbits = 1
            ser.timeout = 0.5
            ser.write_timeout = 0.3
            ser.open()
            ser.reset_input_buffer()

            frame = _build_read_holding(sid, 0, 2)
            char_time = (11 / self._modbus_scan_baud) if self._modbus_scan_baud > 0 else 0.001
            time.sleep(char_time * 4.5)
            ser.write(frame)
            time.sleep(0.1)
            response = ser.read(256)
            ser.close()

            if response:
                parsed = _parse_modbus_response(response)
                if parsed:
                    self._modbus_found.append({"slave_id": sid, **parsed})
        except Exception:
            pass

        QTimer.singleShot(80, self._modbus_scan_step)

    # ── Advice dialogs ────────────────────────────────────────────

    def _show_busy_advice(self, error_detail: str):
        html = busy_advice_html(error_detail)
        dlg = QDialog(self)
        dlg.setWindowTitle("Port Busy — Help")
        dlg.setMinimumSize(500, 400)
        dlg.setStyleSheet(self.styleSheet())
        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        browser.setHtml(html)
        layout.addWidget(browser)
        close_btn = QPushButton("Got it")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _show_rs485_advice(self):
        html = rs485_advice_html()
        dlg = QDialog(self)
        dlg.setWindowTitle("RS-485 Troubleshooting Guide")
        dlg.setMinimumSize(560, 520)
        dlg.setStyleSheet(self.styleSheet())
        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        browser.setHtml(html)
        layout.addWidget(browser)
        close_btn = QPushButton("Got it")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _show_general_tips(self):
        tips_html = "<b style='color:#00d4aa;font-size:14px;'>🔧 General Serial Troubleshooting Tips</b><br><br>"
        tips_html += "<br>".join(GENERAL_TIPS)
        dlg = QDialog(self)
        dlg.setWindowTitle("General Troubleshooting Tips")
        dlg.setMinimumSize(500, 350)
        dlg.setStyleSheet(self.styleSheet())
        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        browser.setHtml(tips_html)
        layout.addWidget(browser)
        close_btn = QPushButton("Got it")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _show_about(self):
        about_html = (
            "<div style='text-align:center; padding:20px;'>"
            "<h1 style='color:#00d4aa;'>⚡ SerialLink Doctor</h1>"
            "<p style='color:#8b8f9a;'>Diagnostic Terminal v1.0</p>"
            "<br>"
            "<p>A portable, no-admin-required COM port diagnostic tool</p>"
            "<p>for technicians, engineers, and tinkerers.</p>"
            "<br>"
            "<p style='color:#5a5e6a;'>Built with Python · PySide6 · PySerial</p>"
            "<p style='color:#5a5e6a;'>Open source — use freely, modify at will.</p>"
            "<br>"
            "<p style='color:#8b8f9a;font-size:11px;'>"
            "Features: COM enumeration · RX/TX terminal · loopback test · "
            "auto-baud · Modbus RTU probe · chip/driver tips · RS-485 guide"
            "</p>"
            "</div>"
        )
        QMessageBox.about(self, "About SerialLink Doctor", about_html)

    # ── Settings persistence ──────────────────────────────────────

    def _apply_settings(self):
        self._settings_bar.apply_settings(self._settings)
        self._terminal.apply_settings(self._settings)
        self._send_panel.apply_settings(self._settings)

    def _gather_settings(self) -> dict:
        return {
            "baud": self._settings_bar.baud(),
            "data_bits": self._settings_bar.data_bits(),
            "parity": self._settings_bar.parity(),
            "stop_bits": self._settings_bar.stop_bits(),
            "flow_control": self._settings_bar.flow_control(),
            "dtr": self._settings_bar.dtr(),
            "rts": self._settings_bar.rts(),
            "view_mode": self._terminal.view_mode(),
            "show_timestamps": self._terminal.show_timestamps(),
            "autoscroll": self._terminal.autoscroll_enabled(),
            "send_format": self._send_panel.send_format(),
            "line_ending": self._send_panel.line_ending(),
            "last_port": self._current_port_info.get("device", ""),
        }

    def _restore_geometry(self):
        geo = self._settings.get("window_geometry")
        if geo:
            try:
                # geo is "WxH+X+Y"
                parts = geo.replace("x", " ").replace("+", " ").split()
                if len(parts) >= 4:
                    w, h, x, y = map(int, parts[:4])
                    self.setGeometry(x, y, w, h)
            except Exception:
                self.resize(1200, 750)
        else:
            self.resize(1200, 750)

    # ── Overrides ─────────────────────────────────────────────────

    def closeEvent(self, event):
        # Save settings
        self._settings.update(self._gather_settings())
        self._settings["window_geometry"] = (
            f"{self.width()}x{self.height()}+{self.x()}+{self.y()}"
        )
        save(self._settings)

        # Disconnect cleanly
        if self._worker:
            self._worker.stop()

        event.accept()
