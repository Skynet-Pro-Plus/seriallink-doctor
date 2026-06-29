"""Diagnostic advice: port-busy, chip tips, RS-485 guidance."""
from __future__ import annotations

# ── Port-busy advice ──────────────────────────────────────────────

BUSY_ADVICE = [
    "🔍 <b style='color:#f39c12'>Port is busy — another application has it open.</b>",
    "<br><br><b>Common culprits:</b>",
    "<br>• Arduino IDE Serial Monitor",
    "<br>• PuTTY / Tera Term / RealTerm",
    "<br>• Cura / Pronterface (3D printer slicers)",
    "<br>• Another instance of <b>SerialLink Doctor</b>",
    "<br>• Device Manager 'Browse' dialog",
    "<br><br><b>Fix:</b> Close any app that might have the port open, then retry.",
    "<br>If unsure, unplug &amp; replug the USB cable — Windows will release the handle.",
    "<br><br><span style='color:#5a5e6a'>Error detail: ",
]


# ── Chip-specific tips ────────────────────────────────────────────

CHIP_TIPS = {
    "ftdi": [
        "🟢 <b>FTDI chip detected.</b> Generally the most reliable USB-UART bridge.",
        "<br>• Use the <b>latest FTDI driver</b> from ftdichip.com — Windows Update versions can be buggy.",
        "<br>• If the port appears as 'USB Serial Port' with a ⚠️, install the FTDI VCP driver.",
        "<br>• <b>Counterfeit FTDI chips:</b> if the port disappears after a few bytes, you may have a clone.",
        "<br>• Try lowering the baud rate or disabling flow control if data drops.",
    ],
    "ch340": [
        "🟡 <b>CH340/CH341 chip detected.</b> Widely used, but needs the right driver.",
        "<br>• Download the official driver from <b>wch.cn/downloads</b> (WCH manufacturer site).",
        "<br>• Windows 10/11 may auto-install a driver — but it's often <b>outdated</b>.",
        "<br>• CH340G (SOP-16) needs an external crystal; CH340C (SOP-16) has built-in — timing issues? Check chip revision.",
        "<br>• <b>High baud (&gt;115200) instability:</b> CH340 is not great above 500kbps — try FTDI or CP210x for higher rates.",
        "<br>• <b>Driver signature:</b> On 64-bit Windows you may need to disable driver signature enforcement for older CH340 driver versions.",
    ],
    "cp210x": [
        "🟢 <b>Silicon Labs CP210x chip detected.</b> Excellent reliability, good driver support.",
        "<br>• Use the <b>Silicon Labs CP210x Universal Driver</b> from silabs.com.",
        "<br>• CP2102N is the current-gen; CP2102 (older) can have issues above 1 Mbps.",
        "<br>• If the device enumerates but won't open, check it's not stuck in HID mode (some have configurable boot modes).",
        "<br>• Use <b>Simplicity Studio</b> or <b>Xpress Configurator</b> to customize VID/PID, strings, and GPIO modes.",
    ],
    "prolific": [
        "🟠 <b>Prolific PL2303 chip detected.</b> Watch out for driver issues.",
        "<br>• There are <b>many counterfeit PL2303</b> chips on the market. Prolific actively blocks clones in their driver.",
        "<br>• If you see 'Error 10' or 'This device cannot start', you likely have a counterfeit — try an <b>older driver (v3.3.2.102)</b>.",
        "<br>• Genuine PL2303TA/RA/SA chips are fine; avoid unbranded eBay/Aliexpress cables.",
        "<br>• <b>Recommendation:</b> Replace with FTDI or CP210x cable for critical work.",
        "<br>• PL2303HX (older) is end-of-life and unsupported on Windows 11.",
    ],
    "arduino": [
        "🔵 <b>Arduino detected.</b>",
        "<br>• The Arduino resets on serial open (DTR toggle) — this is <b>normal behavior</b>.",
        "<br>• If you need to prevent reset, connect a 10µF cap between RST and GND, or disable DTR in settings.",
        "<br>• Some clones use CH340 instead of the ATmega16U2 — check chip hints above.",
        "<br>• At 1200 baud, some boards enter bootloader mode — avoid if you just want comms.",
    ],
    "esp": [
        "🔵 <b>Espressif chip (ESP32/ESP8266) detected.</b>",
        "<br>• ESP chips use DTR/RTS for auto-programming — toggling them may put the chip into download mode.",
        "<br>• If the device stops responding, manually reset it (EN pin low→high) or power-cycle.",
        "<br>• ESP32 ROM baud is 115200; ESP8266 boots at 74880 baud (weird rate — use custom baud).",
        "<br>• <b>CP210x or CH340</b> bridge is usually on-board — see corresponding chip tips above.",
    ],
}


# ── RS-485 advice ─────────────────────────────────────────────────

RS485_ADVICE = [
    "🔧 <b style='color:#f39c12'>RS-485 Troubleshooting Guide</b>",
    "<br><br><b>1. A/B Swap</b> — The #1 RS-485 mistake.",
    "<br>• A (non-inverting / + / D+) → connect to A on all devices.",
    "<br>• B (inverting / − / D−) → connect to B on all devices.",
    "<br>• Some manufacturers swap A/B labels. If nothing works, <b>swap the wires</b> and try again.",
    "<br>• Measure with a multimeter: idle RS-485 should have A &gt; B by ~200 mV.",
    "<br><br><b>2. Termination (120 Ω)</b>",
    "<br>• RS-485 needs a 120 Ω resistor <b>at both ends of the bus</b> (between A and B).",
    "<br>• Missing termination → signal reflections → corrupted data at higher baud rates.",
    "<br>• Too many terminators → overloaded drivers → weak signal.",
    "<br>• <b>Rule:</b> Exactly two terminators — one at the master, one at the farthest slave.",
    "<br><br><b>3. Biasing / Fail-Safe</b>",
    "<br>• Add pull-up (A to VCC, ~680 Ω) and pull-down (B to GND, ~680 Ω) at one point on the bus.",
    "<br>• This guarantees a known idle state when no driver is active.",
    "<br>• Some transceivers (e.g., MAX3089) have built-in fail-safe — check your chip datasheet.",
    "<br><br><b>4. Ground Reference</b>",
    "<br>• RS-485 is differential, but a <b>common ground</b> (GND wire) is still essential.",
    "<br>• Without GND, common-mode voltage can drift beyond the transceiver's ±7 V limit → damage!",
    "<br>• Run a dedicated GND wire alongside A/B — especially across buildings or power supplies.",
    "<br><br><b>5. Slave ID &amp; Protocol</b>",
    "<br>• Modbus RTU: each slave needs a unique 1–247 address. Duplicate IDs = bus collision.",
    "<br>• Try scanning IDs 1–247 with function 03 (Read Holding Registers) using the built-in probe.",
    "<br>• <b>Parity:</b> Modbus RTU standard is 8-E-1 (8 data, Even parity, 1 stop).",
    "<br>• Some devices use 8-N-2 instead — check the device manual.",
    "<br>• <b>Baud:</b> Common Modbus rates: 9600, 19200, 38400. Must match <i>all</i> devices on the bus.",
    "<br><br><b>6. Cable Type</b>",
    "<br>• Use <b>twisted pair</b> (A/B twisted together) — Cat5 works well for short runs.",
    "<br>• For long runs (&gt;100 m) use proper RS-485 cable (Belden 3106A or similar) with a shield tied to GND at <b>one end only</b>.",
    "<br>• <b>Stub length:</b> Keep device drops under 30 cm from the main bus. Daisy-chain, don't star!",
    "<br>• Maximum nodes: 32 unit loads (standard). Use 1/4 or 1/8 load transceivers for &gt;32 devices.",
]


def chip_advice_html(chip_hint: str) -> str:
    """Return HTML advice string for a given chip hint, or empty string."""
    lines = CHIP_TIPS.get(chip_hint)
    if lines:
        return "".join(lines)
    return ""


def busy_advice_html(error_detail: str = "") -> str:
    """Return HTML advice for port-busy situations."""
    base = "".join(BUSY_ADVICE)
    return base + (error_detail or "Access is denied.") + "</span>"


def rs485_advice_html() -> str:
    """Return the full RS-485 troubleshooting guide as HTML."""
    return "".join(RS485_ADVICE)


# ── General device debugging tips ─────────────────────────────────

GENERAL_TIPS = [
    "• <b>Driver Check:</b> Open Device Manager (Win+X → Device Manager) → Ports (COM &amp; LPT).",
    "  A ⚠️ yellow triangle means driver issue — right-click → Update Driver.",
    "• <b>USB Power:</b> Some USB-UART adapters brown out under load. Try a powered USB hub.",
    "• <b>Cable length:</b> USB 2.0 max is 5 m without an active repeater.",
    "• <b>Windows COM port limit:</b> COM1–COM256. Ports above COM16 may need manual assignment.",
    "• <b>Ghost ports:</b> Unplugged devices may leave hidden COM ports → open Device Manager,",
    "  View → Show hidden devices, then uninstall grayed-out COM ports.",
    "• <b>Port reservation:</b> COM1–COM4 are often reserved even if not physically present.",
    "• <b>Bluetooth SPP:</b> Incoming BT virtual COM ports can interfere — disable BT if not needed.",
]
