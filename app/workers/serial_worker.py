"""Background serial I/O worker — runs in a QThread, never blocks the GUI."""
from __future__ import annotations

import serial
import serial.threaded

from PySide6.QtCore import QThread, Signal, QMutex, QMutexLocker


class _SerialProtocol(serial.threaded.LineReader):
    """PySerial threaded protocol — calls handle_line for each chunk received."""

    TERMINATOR = b""  # raw mode — we handle chunking ourselves

    def __init__(self):
        super().__init__()
        self.rx_callback = None  # set by the worker

    def connection_made(self, transport):
        super().connection_made(transport)
        self.transport = transport

    def handle_line(self, data: bytes):
        """Called with whatever bytes arrive."""
        if self.rx_callback:
            self.rx_callback(data)

    def connection_lost(self, exc):
        if self.rx_callback:
            self.rx_callback(None)  # None = connection lost


class SerialWorker(QThread):
    """Owns the serial connection; lives in a background thread."""

    data_received = Signal(bytes)
    connection_error = Signal(str)       # error message
    connection_status = Signal(bool)     # True = connected
    send_error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._port: str = ""
        self._baud: int = 9600
        self._data_bits: int = 8
        self._parity: str = "N"
        self._stop_bits: float = 1.0
        self._flow_control: str = "None"
        self._dtr: bool = False
        self._rts: bool = False
        self._ser: serial.Serial | None = None
        self._protocol: _SerialProtocol | None = None
        self._reader_thread: serial.threaded.ReaderThread | None = None
        self._mutex = QMutex()
        self._running = False

    # ── Configuration ─────────────────────────────────────────────

    def configure(self, port: str, baud: int, data_bits: int, parity: str,
                  stop_bits: float, flow_control: str, dtr: bool, rts: bool):
        self._port = port
        self._baud = baud
        self._data_bits = data_bits
        self._parity = parity
        self._stop_bits = stop_bits
        self._flow_control = flow_control
        self._dtr = dtr
        self._rts = rts

    # ── Thread lifecycle ─────────────────────────────────────────

    def run(self):
        """Called when QThread starts."""
        self._running = True
        try:
            self._open_and_read()
        except Exception as exc:
            self.connection_error.emit(str(exc))
            self.connection_status.emit(False)
        finally:
            self._running = False

    def stop(self):
        """Request thread termination and clean close."""
        self._running = False
        self._close_serial()
        self.wait(3000)

    # ── Send (called from main thread via signal/slot or direct) ──

    def send(self, data: bytes):
        """Send raw bytes. Thread-safe — can be called from GUI thread."""
        locker = QMutexLocker(self._mutex)
        if self._reader_thread and self._reader_thread.is_alive() and self._protocol:
            try:
                self._protocol.transport.write(data)
            except serial.SerialException as e:
                locker.unlock()
                self.send_error.emit(str(e))

    # ── Internals ─────────────────────────────────────────────────

    def _open_and_read(self):
        """Blocking: open port, enter reader loop."""
        # Open
        flow_map = {
            "None": False, "RTS/CTS": "rtscts", "XON/XOFF": "xonxoff",
            "none": False, "rtscts": "rtscts", "xonxoff": "xonxoff",
        }
        flow = flow_map.get(self._flow_control, False)

        self._ser = serial.Serial()
        self._ser.port = self._port
        self._ser.baudrate = self._baud
        self._ser.bytesize = self._data_bits
        self._ser.parity = self._parity
        self._ser.stopbits = self._stop_bits
        self._ser.rtscts = (flow == "rtscts")
        self._ser.xonxoff = (flow == "xonxoff")
        self._ser.dsrdtr = False
        self._ser.timeout = 0.1
        self._ser.write_timeout = 0.5

        self._ser.open()

        # Apply DTR/RTS after open
        self._ser.dtr = self._dtr
        self._ser.rts = self._rts

        self.connection_status.emit(True)

        # Create protocol
        self._protocol = _SerialProtocol()
        self._protocol.rx_callback = self._on_rx

        # Start reader thread (pySerial's built-in)
        self._reader_thread = serial.threaded.ReaderThread(self._ser, self._protocol)
        self._reader_thread.start()

        # Wait for reader to finish
        try:
            while self._running and self._reader_thread.is_alive():
                self._reader_thread.join(0.5)
        except Exception:
            pass
        finally:
            self._close_serial()
            self.connection_status.emit(False)

    def _on_rx(self, data: bytes | None):
        """Callback from the serial reader thread."""
        if data is None:
            # Connection lost
            self._running = False
            self.connection_error.emit("Device unplugged or connection lost")
            self.connection_status.emit(False)
        else:
            self.data_received.emit(data)

    def _close_serial(self):
        """Safely close everything."""
        locker = QMutexLocker(self._mutex)
        if self._reader_thread and self._reader_thread.is_alive():
            try:
                self._reader_thread.close()
            except Exception:
                pass
        if self._ser and self._ser.is_open:
            try:
                self._ser.close()
            except Exception:
                pass
        self._ser = None
        self._protocol = None
        self._reader_thread = None
