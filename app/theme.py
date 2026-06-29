# SerialLink Doctor — dark theme & stylesheet
# Premium diagnostics look: deep charcoal, teal accents, live-status chips

THEME = {
    "bg_darkest":  "#111318",
    "bg_dark":     "#1a1d25",
    "bg_card":     "#21242e",
    "bg_input":    "#282c38",
    "bg_hover":    "#2e3240",
    "border":      "#323642",
    "border_focus":"#00d4aa",
    "accent":      "#00d4aa",
    "accent_dim":  "#008866",
    "accent_glow": "#33ffcc",
    "secondary":   "#6c5ce7",
    "warning":     "#f39c12",
    "error":       "#e74c3c",
    "info":        "#3498db",
    "success":     "#27ae60",
    "text_primary":"#e2e4ea",
    "text_secondary":"#8b8f9a",
    "text_muted":  "#5a5e6a",
    "tx_color":    "#00e676",
    "rx_color":    "#40c4ff",
    "ts_color":    "#6b6f7a",

    # Status chip colors
    "chip_ok":     "#27ae60",
    "chip_warn":   "#f39c12",
    "chip_error":  "#e74c3c",
    "chip_idle":   "#5a5e6a",
    "chip_active": "#00d4aa",
}

STYLESHEET = """
/* ===== GLOBAL RESET ===== */
QWidget {
    background-color: #1a1d25;
    color: #e2e4ea;
    font-family: "Segoe UI", "Consolas", sans-serif;
    font-size: 13px;
}

/* ===== MAIN WINDOW ===== */
QMainWindow {
    background-color: #111318;
}

/* ===== MENU BAR ===== */
QMenuBar {
    background-color: #21242e;
    color: #e2e4ea;
    border-bottom: 1px solid #323642;
    padding: 2px 0px;
}
QMenuBar::item {
    padding: 6px 14px;
    background: transparent;
    border-radius: 4px;
    margin: 2px 2px;
}
QMenuBar::item:selected {
    background-color: #323642;
}
QMenu {
    background-color: #21242e;
    border: 1px solid #323642;
    border-radius: 6px;
    padding: 4px;
}
QMenu::item {
    padding: 8px 32px 8px 16px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #00d4aa;
    color: #111318;
}
QMenu::separator {
    height: 1px;
    background: #323642;
    margin: 4px 8px;
}

/* ===== TOOLBAR ===== */
QToolBar {
    background-color: #21242e;
    border-bottom: 1px solid #323642;
    spacing: 6px;
    padding: 4px 8px;
}

/* ===== STATUS BAR ===== */
QStatusBar {
    background-color: #21242e;
    color: #8b8f9a;
    border-top: 1px solid #323642;
    font-size: 12px;
}

/* ===== PUSH BUTTONS ===== */
QPushButton {
    background-color: #282c38;
    color: #e2e4ea;
    border: 1px solid #323642;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #323642;
    border-color: #444a58;
}
QPushButton:pressed {
    background-color: #21242e;
}
QPushButton:disabled {
    background-color: #1a1d25;
    color: #5a5e6a;
    border-color: #282c38;
}
QPushButton#connectBtn {
    background-color: #00d4aa;
    color: #111318;
    border: none;
    font-weight: 700;
    padding: 8px 24px;
}
QPushButton#connectBtn:hover {
    background-color: #00e6b8;
}
QPushButton#connectBtn:disabled {
    background-color: #444a58;
    color: #8b8f9a;
}
QPushButton#disconnectBtn {
    background-color: #e74c3c;
    color: #ffffff;
    border: none;
    font-weight: 700;
    padding: 8px 24px;
}
QPushButton#actionBtn {
    background-color: #2e3240;
    color: #e2e4ea;
    border: 1px solid #444a58;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 600;
}
QPushButton#actionBtn:hover {
    background-color: #3a3f50;
    border-color: #00d4aa;
}
QPushButton#quickSendBtn {
    background-color: #252830;
    color: #00d4aa;
    border: 1px solid #323642;
    border-radius: 4px;
    padding: 4px 12px;
    font-family: "Consolas", monospace;
    font-size: 12px;
}
QPushButton#quickSendBtn:hover {
    background-color: #2e3240;
    border-color: #00d4aa;
    color: #33ffcc;
}

/* ===== LINE EDITS ===== */
QLineEdit {
    background-color: #282c38;
    color: #e2e4ea;
    border: 1px solid #323642;
    border-radius: 6px;
    padding: 7px 10px;
    selection-background-color: #00d4aa;
    selection-color: #111318;
}
QLineEdit:focus {
    border-color: #00d4aa;
}
QLineEdit:disabled {
    background-color: #1a1d25;
    color: #5a5e6a;
}

/* ===== COMBO BOXES ===== */
QComboBox {
    background-color: #282c38;
    color: #e2e4ea;
    border: 1px solid #323642;
    border-radius: 6px;
    padding: 7px 10px;
    min-width: 80px;
}
QComboBox:hover {
    border-color: #444a58;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: right;
    width: 24px;
    border-left: 1px solid #323642;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
}
QComboBox::down-arrow {
    width: 10px;
    height: 10px;
}
QComboBox QAbstractItemView {
    background-color: #21242e;
    border: 1px solid #323642;
    border-radius: 4px;
    selection-background-color: #00d4aa;
    selection-color: #111318;
    outline: none;
    padding: 4px;
}
QComboBox QAbstractItemView::item {
    padding: 6px 10px;
    border-radius: 3px;
}

/* ===== TEXT EDITS ===== */
QTextEdit, QPlainTextEdit {
    background-color: #111318;
    color: #e2e4ea;
    border: 1px solid #323642;
    border-radius: 6px;
    font-family: "Consolas", "Cascadia Code", monospace;
    font-size: 13px;
    selection-background-color: #00d4aa;
    selection-color: #111318;
}
QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #444a58;
}

/* ===== SCROLL BARS ===== */
QScrollBar:vertical {
    background-color: #1a1d25;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background-color: #3a3f50;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #4a5068;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background-color: #1a1d25;
    height: 10px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background-color: #3a3f50;
    border-radius: 5px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #4a5068;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ===== LIST WIDGET ===== */
QListWidget {
    background-color: #1a1d25;
    border: 1px solid #323642;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    padding: 10px 12px;
    border-radius: 6px;
    margin: 2px 0px;
    border: 1px solid transparent;
}
QListWidget::item:hover {
    background-color: #252830;
    border-color: #323642;
}
QListWidget::item:selected {
    background-color: #1a3a30;
    border-color: #00d4aa;
    color: #e2e4ea;
}

/* ===== CHECKBOX ===== */
QCheckBox {
    color: #e2e4ea;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #444a58;
    background-color: #282c38;
}
QCheckBox::indicator:checked {
    background-color: #00d4aa;
    border-color: #00d4aa;
}
QCheckBox::indicator:hover {
    border-color: #00d4aa;
}

/* ===== GROUP BOX ===== */
QGroupBox {
    border: 1px solid #323642;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px 12px 12px 12px;
    font-weight: 700;
    color: #8b8f9a;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0px 8px;
    color: #e2e4ea;
    background-color: #1a1d25;
}

/* ===== SPLITTER ===== */
QSplitter::handle {
    background-color: #323642;
    width: 1px;
    height: 1px;
}
QSplitter::handle:hover {
    background-color: #00d4aa;
}

/* ===== TAB WIDGET ===== */
QTabWidget::pane {
    border: 1px solid #323642;
    border-radius: 6px;
    background-color: #1a1d25;
}
QTabBar::tab {
    background-color: #21242e;
    color: #8b8f9a;
    border: 1px solid #323642;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 18px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background-color: #1a1d25;
    color: #00d4aa;
    border-bottom: 2px solid #00d4aa;
}
QTabBar::tab:hover:!selected {
    color: #e2e4ea;
    background-color: #282c38;
}

/* ===== DIALOG ===== */
QDialog {
    background-color: #1a1d25;
}

/* ===== TOOL TIPS ===== */
QToolTip {
    background-color: #282c38;
    color: #e2e4ea;
    border: 1px solid #444a58;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ===== LABEL ===== */
QLabel {
    color: #e2e4ea;
    background: transparent;
}
QLabel#sectionHeader {
    font-size: 11px;
    font-weight: 700;
    color: #8b8f9a;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 8px;
}
QLabel#statusOk {
    color: #27ae60;
    font-weight: 700;
}
QLabel#statusWarn {
    color: #f39c12;
    font-weight: 700;
}
QLabel#statusError {
    color: #e74c3c;
    font-weight: 700;
}
QLabel#brandTitle {
    font-size: 18px;
    font-weight: 800;
    color: #00d4aa;
    letter-spacing: 0.5px;
}
QLabel#brandSub {
    font-size: 10px;
    color: #5a5e6a;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ===== PROGRESS BAR ===== */
QProgressBar {
    background-color: #282c38;
    border: 1px solid #323642;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background-color: #00d4aa;
    border-radius: 3px;
}
"""
