"""COM port enumeration with friendly names, manufacturer, VID/PID."""
from __future__ import annotations

import subprocess
import sys
from typing import Any

import serial.tools.list_ports


def _winmgmt_list() -> list[dict[str, Any]]:
    """Use serial.tools.list_ports for cross-platform port info with Windows extras."""
    ports: list[dict[str, Any]] = []
    for p in serial.tools.list_ports.comports():
        info: dict[str, Any] = {
            "device": p.device,
            "name": p.name or p.device,
            "description": p.description or "",
            "manufacturer": p.manufacturer or "",
            "hwid": p.hwid or "",
            "vid": None,
            "pid": None,
            "serial_number": p.serial_number or "",
            "location": p.location or "",
            "interface": p.interface or "",
            "product": p.product or "",
            "vendor": p.vendor or "",
        }
        # Parse VID/PID out of hwid — typical format: "USB VID:PID=XXXX:YYYY ..."
        hwid = info["hwid"].upper()
        if "VID" in hwid and "PID" in hwid:
            # Try VID:PID=XXXX:YYYY
            import re
            m = re.search(r"VID[:_]?([0-9A-F]{4}).*?PID[:_]?([0-9A-F]{4})", hwid)
            if m:
                info["vid"] = m.group(1)
                info["pid"] = m.group(2)
        # If manufacturer still empty, derive from VID
        if not info["manufacturer"] and info["vid"]:
            info["manufacturer"] = _vid_to_name(info["vid"])
        # Detect chip type
        info["chip_hint"] = _detect_chip(info["description"], info["hwid"],
                                          info["vid"], info["pid"])
        ports.append(info)
    return ports


def _vid_to_name(vid: str) -> str:
    """Map USB VID to common manufacturer names."""
    _VID_MAP: dict[str, str] = {
        "0403": "FTDI",
        "067B": "Prolific",
        "10C4": "Silicon Labs (CP210x)",
        "1A86": "QinHeng (CH340/CH341)",
        "2E8A": "Raspberry Pi",
        "2341": "Arduino",
        "0483": "STMicroelectronics",
        "1366": "SEGGER",
        "0D28": "NXP / mbed",
        "1FC9": "NXP LPC",
        "04D8": "Microchip",
        "1B4F": "SparkFun",
        "239A": "Adafruit",
        "2B73": "Particle",
        "303A": "Espressif",
    }
    return _VID_MAP.get(vid.upper(), "")


def _detect_chip(desc: str, hwid: str, vid: str | None, pid: str | None) -> str:
    """Heuristic chip-type detection."""
    combined = (desc + " " + hwid).upper()
    if "FTDI" in combined or vid == "0403":
        return "ftdi"
    if "CH340" in combined or "CH341" in combined or vid == "1A86":
        return "ch340"
    if "CP210" in combined or "CP2102" in combined or "CP2104" in combined or vid == "10C4":
        return "cp210x"
    if "PL2303" in combined or "PROLIFIC" in combined or vid == "067B":
        return "prolific"
    if "ARDUINO" in combined or vid == "2341":
        return "arduino"
    if "ESP" in combined or vid == "303A" or vid == "10C4":
        return "esp"
    if "SEGGER" in combined or "J-LINK" in combined or vid == "1366":
        return "segger"
    if "STLINK" in combined or "ST-LINK" in combined or vid == "0483":
        return "stlink"
    return ""


def get_ports() -> list[dict[str, Any]]:
    """Return list of all COM ports with metadata."""
    return _winmgmt_list()


def port_summary(p: dict[str, Any]) -> str:
    """Friendly one-line summary for a port dict."""
    parts = [p["device"]]
    if p["description"]:
        parts.append(f"– {p['description']}")
    if p["manufacturer"]:
        parts.append(f"[{p['manufacturer']}]")
    return " ".join(parts)


def port_detail_html(p: dict[str, Any]) -> str:
    """Rich HTML detail card for tooltip or info dialog."""
    chip_icons = {
        "ftdi":    "🟢 FTDI",
        "ch340":   "🟡 CH340/CH341",
        "cp210x":  "🟢 Silicon Labs CP210x",
        "prolific":"🟠 Prolific PL2303",
        "arduino": "🔵 Arduino",
        "esp":     "🔵 Espressif",
        "segger":  "🟢 SEGGER J-Link",
        "stlink":  "🟢 ST-Link",
    }

    lines = [
        f"<b style='color:#00d4aa'>{p['device']}</b>",
        f"<br><b>Name:</b> {p['name']}",
        f"<br><b>Description:</b> {p['description'] or '<i>N/A</i>'}",
    ]
    if p["manufacturer"]:
        lines.append(f"<br><b>Manufacturer:</b> {p['manufacturer']}")
    if p["vid"] and p["pid"]:
        lines.append(f"<br><b>VID/PID:</b> {p['vid']}:{p['pid']}")
    if p["serial_number"]:
        lines.append(f"<br><b>Serial:</b> {p['serial_number']}")
    if p["location"]:
        lines.append(f"<br><b>Location:</b> {p['location']}")
    if p["chip_hint"]:
        lines.append(f"<br><b>Chip:</b> {chip_icons.get(p['chip_hint'], p['chip_hint'])}")
    if p["hwid"]:
        lines.append(f"<br><b>HWID:</b> <span style='font-size:10px;color:#5a5e6a'>{p['hwid']}</span>")
    return "".join(lines)
