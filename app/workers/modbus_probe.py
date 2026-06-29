"""Modbus RTU read-only probe — scans slave IDs using Function 03 (Read Holding Registers).

IMPORTANT: This is a READ-ONLY probe. It never writes to devices.
Uses standard Modbus RTU framing with CRC-16.
"""
from __future__ import annotations

import struct
import time
from typing import Callable

import serial


def _crc16(data: bytes) -> int:
    """Modbus CRC-16."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


def _build_read_holding(slave_id: int, start_addr: int = 0, count: int = 1) -> bytes:
    """Build a Modbus RTU Function 03 request frame."""
    frame = struct.pack(">BBHH", slave_id, 0x03, start_addr, count)
    crc = _crc16(frame)
    frame += struct.pack("<H", crc)
    return frame


def _parse_modbus_response(data: bytes) -> dict | None:
    """Parse a Modbus RTU response, return dict with slave_id, function, data, or None."""
    if len(data) < 4:
        return None
    # Minimum valid response for FC03: slave(1) + func(1) + byte_count(1) + data(2*N) + crc(2)
    slave_id = data[0]
    func = data[1]

    if func & 0x80:
        # Exception response
        exc_code = data[2] if len(data) > 2 else 0
        exc_names = {
            1: "Illegal Function", 2: "Illegal Data Address",
            3: "Illegal Data Value", 4: "Slave Device Failure",
            5: "Acknowledge", 6: "Slave Device Busy",
            10: "Gateway Path Unavailable", 11: "Gateway Target Failed",
        }
        return {"slave": slave_id, "function": func & 0x7F, "exception": exc_code,
                "exception_name": exc_names.get(exc_code, f"Code {exc_code}"), "registers": []}

    if func == 0x03:
        byte_count = data[2]
        reg_data = data[3:3 + byte_count]
        registers = []
        for i in range(0, len(reg_data) - 1, 2):
            registers.append(struct.unpack(">H", reg_data[i:i+2])[0])
        # Verify CRC
        expected_crc = _crc16(data[:-2])
        received_crc = struct.unpack("<H", data[-2:])[0]
        crc_ok = (expected_crc == received_crc)
        return {"slave": slave_id, "function": func, "registers": registers,
                "crc_ok": crc_ok, "raw": data.hex(" ").upper()}

    return {"slave": slave_id, "function": func, "registers": [], "raw": data.hex(" ").upper()}


def probe_modbus(
    port: str,
    baud: int = 9600,
    parity: str = "E",
    timeout: float = 0.3,
    start_slave: int = 1,
    end_slave: int = 10,
    register_start: int = 0,
    register_count: int = 2,
    progress_cb: Callable[[int, str, dict | None], None] | None = None,
) -> list[dict]:
    """
    Scan Modbus RTU slave IDs using Function 03 (Read Holding Registers).

    progress_cb(slave_id, status, response_dict_or_None)
        status: "scanning" | "found" | "no_response" | "exception" | "error"

    Returns list of found device dicts.
    """
    parity_map = {"E": "E", "N": "N", "O": "O", "M": "M", "S": "S",
                   "Even": "E", "Odd": "O", "None": "N", "Mark": "M", "Space": "S"}
    par = parity_map.get(parity, "E")

    found: list[dict] = []

    for slave_id in range(start_slave, end_slave + 1):
        if progress_cb:
            progress_cb(slave_id, "scanning", None)

        try:
            ser = serial.Serial()
            ser.port = port
            ser.baudrate = baud
            ser.bytesize = 8
            ser.parity = par
            ser.stopbits = 1
            ser.timeout = timeout
            ser.write_timeout = 0.3
            ser.open()

            # Modbus RTU requires 3.5 character silence before frame
            ser.reset_input_buffer()

            frame = _build_read_holding(slave_id, register_start, register_count)

            # Ensure inter-frame silence (3.5 chars at this baud)
            char_time = (11 / baud) if baud > 0 else 0.001
            time.sleep(char_time * 4.5)

            ser.write(frame)
            time.sleep(0.1)

            # Read response — Modbus RTU max ADU is 256 bytes
            response = ser.read(256)
            ser.close()

            if not response:
                if progress_cb:
                    progress_cb(slave_id, "no_response", None)
                continue

            parsed = _parse_modbus_response(response)

            if parsed is None:
                if progress_cb:
                    progress_cb(slave_id, "error", None)
                continue

            if "exception" in parsed:
                if progress_cb:
                    progress_cb(slave_id, "exception", parsed)
                # Exception still means device exists — record it
                found.append({"slave_id": slave_id, **parsed})
                continue

            if progress_cb:
                progress_cb(slave_id, "found", parsed)
            found.append({"slave_id": slave_id, **parsed})

        except serial.SerialException as e:
            if progress_cb:
                progress_cb(slave_id, "error", {"error": str(e)})
            continue
        except Exception as e:
            if progress_cb:
                progress_cb(slave_id, "error", {"error": str(e)})
            continue

    return found
