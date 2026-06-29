"""Export terminal log to file."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QWidget


def export_log(parent: QWidget, log_text: str) -> None:
    """Open Save dialog and write the terminal log to a .txt file."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_name = f"SerialLink_Doctor_log_{ts}.txt"
    path_str, _ = QFileDialog.getSaveFileName(
        parent,
        "Export Terminal Log",
        default_name,
        "Text Files (*.txt);;CSV Files (*.csv);;All Files (*)",
    )
    if not path_str:
        return  # user cancelled

    path = Path(path_str)
    try:
        path.write_text(log_text, encoding="utf-8")
    except OSError as exc:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(parent, "Export Failed", str(exc))
