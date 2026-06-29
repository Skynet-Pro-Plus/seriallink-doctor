"""Auto-baud scanner — tries common rates and listens for a known response."""
from __future__ import annotations

import time
from typing import Callable

import serial

# Common rates to scan, ordered from most common to least
SCAN_RATES = [
    9600, 19200, 38400, 115200, 57600,
    4800, 2400, 1200, 230400, 460800,
    921600, 74880,
]


def scan_baud_rate(
    port: str,
    timeout: float = 0.8,
    send_trigger: bytes | None = None,
    progress_cb: Callable[[int, str], None] | None = None,
) -> int | None:
    """
    Try each baud rate, optionally send a trigger byte, and check for a response.
    Returns the detected baud rate, or None if no response at any rate.

    progress_cb(rate, status) — status is "testing" / "no_response" / "found"
    """
    for rate in SCAN_RATES:
        if progress_cb:
            progress_cb(rate, "testing")

        try:
            ser = serial.Serial()
            ser.port = port
            ser.baudrate = rate
            ser.bytesize = 8
            ser.parity = "N"
            ser.stopbits = 1
            ser.timeout = timeout
            ser.write_timeout = 0.3
            ser.open()

            # Flush any stale data
            ser.reset_input_buffer()

            # Optional: send a trigger (e.g., for AT-based devices)
            if send_trigger:
                ser.write(send_trigger)
                time.sleep(0.15)

            # Try to read
            data = ser.read(64)
            ser.close()

            if data:
                if progress_cb:
                    progress_cb(rate, "found")
                return rate

            if progress_cb:
                progress_cb(rate, "no_response")

        except serial.SerialException:
            if progress_cb:
                progress_cb(rate, "error")
            continue
        except Exception:
            if progress_cb:
                progress_cb(rate, "error")
            continue

    return None
