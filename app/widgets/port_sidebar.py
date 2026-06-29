"""COM-port sidebar — lists ports with status chips, refresh, right-click details."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QLabel,
    QMenu,
    QDialog,
    QTextBrowser,
)

from app.utils.port_info import get_ports, port_summary, port_detail_html
from app.utils.advice import chip_advice_html
from app.theme import THEME


class PortSidebar(QWidget):
    """Left sidebar listing COM ports with auto-refresh and plug/unplug detection."""

    port_selected = Signal(dict)   # emits port info dict
    refresh_requested = Signal()   # parent can hook

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._ports: list[dict] = []
        self._selected_device: str = ""
        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._poll_ports)
        self._poll_timer.start(1500)  # check every 1.5 sec
        self._last_device_list: str = ""
        self._build_ui()
        self.refresh()

    # ── UI construction ───────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("🔌 COM Ports")
        title.setStyleSheet("font-weight:800; font-size:14px; color:#e2e4ea;")
        hdr.addWidget(title)
        hdr.addStretch()

        self._count_chip = QLabel("0 ports")
        self._count_chip.setStyleSheet(
            "background:#282c38; color:#8b8f9a; border-radius:8px; "
            "padding:2px 10px; font-size:11px; font-weight:600;"
        )
        hdr.addWidget(self._count_chip)

        refresh_btn = QPushButton("↻")
        refresh_btn.setToolTip("Refresh port list (F5)")
        refresh_btn.setFixedSize(30, 30)
        refresh_btn.setStyleSheet(
            "QPushButton{background:#282c38; border:1px solid #323642; "
            "border-radius:6px; font-size:16px; font-weight:700; color:#00d4aa;}"
            "QPushButton:hover{background:#323642; border-color:#00d4aa;}"
        )
        refresh_btn.clicked.connect(self.refresh)
        hdr.addWidget(refresh_btn)
        layout.addLayout(hdr)

        # Port list
        self._list = QListWidget()
        self._list.setAlternatingRowColors(False)
        self._list.itemClicked.connect(self._on_item_clicked)
        self._list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._on_context_menu)
        layout.addWidget(self._list, stretch=1)

        # Quick tip bar at bottom
        tips_label = QLabel("💡 Right-click a port for chip tips &amp; driver advice")
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet("color:#5a5e6a; font-size:10px; padding:4px;")
        layout.addWidget(tips_label)

        self.setMinimumWidth(240)
        self.setMaximumWidth(340)

    # ── Port scanning ─────────────────────────────────────────────

    def refresh(self):
        """Full port rescan."""
        try:
            self._ports = get_ports()
        except Exception:
            self._ports = []
        self._rebuild_list()

    def _poll_ports(self):
        """Lightweight poll — only rebuild if device list changed."""
        try:
            current = get_ports()
        except Exception:
            return
        current_devs = ",".join(sorted(p["device"] for p in current))
        if current_devs != self._last_device_list:
            self._ports = current
            self._last_device_list = current_devs
            self._rebuild_list()

    def _rebuild_list(self):
        self._list.clear()
        if not self._ports:
            item = QListWidgetItem("  (no COM ports found)")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            item.setForeground(Qt.GlobalColor.gray)
            tip = QListWidgetItem("  Plug in a USB-serial device")
            tip.setFlags(Qt.ItemFlag.NoItemFlags)
            tip.setForeground(Qt.GlobalColor.darkGray)
            self._list.addItem(item)
            self._list.addItem(tip)
            self._count_chip.setText("0 ports")
            return

        self._count_chip.setText(f"{len(self._ports)} port{'s' if len(self._ports)!=1 else ''}")

        for p in self._ports:
            # Determine chip indicator
            chip_icons_map = {
                "ftdi": "🟢", "ch340": "🟡", "cp210x": "🟢",
                "prolific": "🟠", "arduino": "🔵", "esp": "🔵",
                "segger": "🟢", "stlink": "🟢",
            }
            chip_icon = chip_icons_map.get(p["chip_hint"], "⚪") if p["chip_hint"] else ""

            # Build display text
            name = p["name"]
            desc = p["description"][:40] if p["description"] else ""
            mfr = p["manufacturer"][:20] if p["manufacturer"] else ""

            line1 = f" {chip_icon} {name}" if chip_icon else f"  {name}"
            line2_parts = []
            if desc:
                line2_parts.append(desc)
            if mfr:
                line2_parts.append(f"[{mfr}]")
            line2 = "  " + " · ".join(line2_parts) if line2_parts else ""

            item = QListWidgetItem(f"{line1}\n{line2}")
            item.setData(Qt.ItemDataRole.UserRole, p)
            if p["device"] == self._selected_device:
                item.setSelected(True)
            self._list.addItem(item)

    # ── Events ────────────────────────────────────────────────────

    def _on_item_clicked(self, item: QListWidgetItem):
        data = item.data(Qt.ItemDataRole.UserRole)
        if data:
            self._selected_device = data["device"]
            self.port_selected.emit(data)
        else:
            self._selected_device = ""
            self.port_selected.emit({})

    def _on_context_menu(self, pos):
        item = self._list.itemAt(pos)
        if not item:
            return
        data = item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return

        menu = QMenu(self)
        menu.setStyleSheet(self.styleSheet())

        info_action = menu.addAction("📋 Port Details…")
        info_action.triggered.connect(lambda: self._show_port_details(data))

        if data.get("chip_hint"):
            chip_action = menu.addAction("🔧 Chip Driver Tips…")
            chip_action.triggered.connect(lambda: self._show_chip_tips(data))

        menu.addSeparator()

        copy_action = menu.addAction("📋 Copy Port Name")
        copy_action.triggered.connect(
            lambda: self._copy_to_clipboard(data["device"])
        )

        menu.exec(self._list.mapToGlobal(pos))

    def _show_port_details(self, port: dict):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Port Details — {port['device']}")
        dlg.setMinimumSize(480, 400)
        dlg.setStyleSheet(self.styleSheet())

        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(port_detail_html(port))
        layout.addWidget(browser)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        dlg.exec()

    def _show_chip_tips(self, port: dict):
        tips = chip_advice_html(port.get("chip_hint", ""))
        if not tips:
            return

        dlg = QDialog(self)
        dlg.setWindowTitle(f"Chip Advice — {port['device']}")
        dlg.setMinimumSize(520, 360)
        dlg.setStyleSheet(self.styleSheet())

        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(tips)
        layout.addWidget(browser)

        close_btn = QPushButton("Got it")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        dlg.exec()

    def _copy_to_clipboard(self, text: str):
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(text)

    # ── Public helpers ────────────────────────────────────────────

    def select_first_port(self):
        """Programmatically select the first port in the list."""
        if self._list.count() > 0:
            item = self._list.item(0)
            if item and item.data(Qt.ItemDataRole.UserRole):
                self._list.setCurrentItem(item)
                self._on_item_clicked(item)
