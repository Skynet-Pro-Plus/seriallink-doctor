# SerialLink Doctor

SerialLink Doctor is a portable Windows desktop tool for inspecting, opening, testing, and troubleshooting COM/serial ports. It is built with Python, PySide6, and pyserial, and can be packaged with PyInstaller as a single no-installer EXE.

The app is aimed at technicians, embedded developers, controls engineers, and anyone diagnosing USB-to-serial adapters, RS-232 links, RS-485 devices, microcontroller UARTs, modems, or Modbus RTU equipment.

## What It Does

SerialLink Doctor combines a serial terminal with practical diagnostic helpers:

- Lists available COM ports and refreshes automatically as devices are plugged in or removed.
- Shows useful port metadata such as description, manufacturer, hardware ID, VID/PID, serial number, location, interface, product, and vendor when available.
- Detects common USB serial chip families using VID/PID and device strings.
- Opens a selected port with configurable baud rate, data bits, parity, stop bits, flow control, DTR, and RTS.
- Displays RX and TX traffic with millisecond timestamps.
- Supports ASCII, HEX, and combined terminal views.
- Sends ASCII or HEX payloads with selectable line endings.
- Includes quick-send buttons for common commands such as `AT`, `ATI`, `HELP`, `STATUS`, `?`, and `PING`.
- Exports the terminal log to a text file.
- Provides built-in help for busy ports, chip-specific driver issues, RS-485 wiring, and general serial troubleshooting.

## Key Features

### COM Port Browser

The left sidebar polls the system every 1.5 seconds and rebuilds the COM list when devices change. Each port entry can show the COM name, description, manufacturer, and a chip hint.

Right-click a port to:

- View detailed port metadata.
- Open chip-specific driver advice when a known chip type is detected.
- Copy the COM port name.

Recognized chip/device families include:

- FTDI
- CH340/CH341
- Silicon Labs CP210x
- Prolific PL2303
- Arduino
- Espressif ESP devices
- SEGGER J-Link
- ST-Link

### Serial Terminal

The main terminal view logs all received and transmitted bytes. The view can be switched between:

- `ASCII`
- `HEX`
- `Both`

Timestamps and autoscroll can be toggled from the terminal toolbar. The terminal keeps an internal plain-text log for export and limits the display to a maximum block count to avoid unbounded UI growth.

### Send Panel

The send panel supports:

- ASCII input.
- HEX input with spaces, dashes, or colons accepted as separators.
- Line endings: none, CR, LF, or CRLF.
- Enter-to-send from the input box.
- Quick-send buttons for common command probes.

### Connection Settings

The settings bar exposes:

- Baud rates from 300 through 2,000,000, with editable custom baud input.
- Data bits: 5, 6, 7, 8.
- Parity: none, even, odd, mark, space.
- Stop bits: 1, 1.5, 2.
- Flow control: none, RTS/CTS, XON/XOFF.
- DTR and RTS toggles.

Settings are disabled while connected so the active serial configuration cannot be changed underneath the open port.

### Diagnostic Tools

The Tools menu includes:

- `Loopback Test`: sends a printable ASCII pattern and lets you verify that TX echoes back to RX. This requires a physical TX-to-RX loopback jumper.
- `Auto-Baud Scan`: tries common baud rates and sends an `AT` trigger while looking for a response.
- `Modbus RTU Probe (FC03)`: scans slave IDs 1 through 10 using Modbus function 03, reading holding registers at address 0.

The Modbus probe is read-only in the Modbus sense: it uses Function 03 and does not write device registers. It still transmits request frames on the bus, so use it only on equipment where probing is appropriate.

### Troubleshooting Guides

The Help menu and port dialogs include guidance for:

- Port busy or access denied errors.
- USB serial driver selection.
- FTDI, CH340/CH341, CP210x, Prolific, Arduino, and ESP adapter behavior.
- RS-485 wiring, A/B polarity, termination, biasing, grounding, slave IDs, parity, and cable concerns.
- General problems such as ghost ports, cable quality, USB power, and Bluetooth SPP interference.

## Project Structure

```text
seriallink-doctor/
|-- main.py                       # Application entry point
|-- requirements.txt              # Python dependencies
|-- build_windows.bat             # Windows PyInstaller build script
|-- SerialLink-Doctor.spec        # PyInstaller spec generated/used for builds
|-- icon.png                      # Window/taskbar/build icon
|-- app/
|   |-- main_window.py            # Main window, menus, orchestration, tools
|   |-- theme.py                  # Dark theme stylesheet and palette values
|   |-- widgets/
|   |   |-- port_sidebar.py       # COM port list, refresh, context menu
|   |   |-- settings_bar.py       # Baud/data/parity/stop/flow/DTR/RTS controls
|   |   |-- terminal_view.py      # RX/TX terminal display and log storage
|   |   |-- send_panel.py         # ASCII/HEX send controls and quick sends
|   |   |-- status_chip.py        # Compact connection status labels
|   |-- workers/
|   |   |-- serial_worker.py      # Background serial connection and I/O
|   |   |-- auto_baud.py          # Common-rate baud scanner helper
|   |   |-- modbus_probe.py       # Modbus RTU FC03 frame/parse/probe helpers
|   |-- utils/
|       |-- advice.py             # HTML troubleshooting guide content
|       |-- export.py             # Terminal log export
|       |-- port_info.py          # COM enumeration and chip detection
|       |-- settings.py           # JSON settings load/save
|-- dist/
|   |-- SerialLink-Doctor.exe     # Built portable executable, when present
```

## Requirements

- Windows 10 or Windows 11 for the intended packaged desktop experience.
- Python 3.10 or newer when running from source.
- A serial device or USB-to-serial adapter for hardware testing.

Python packages:

- `PySide6`
- `pyserial`
- `pyinstaller`

Install them with:

```powershell
pip install -r requirements.txt
```

## Run From Source

From the project directory:

```powershell
python main.py
```

The app will create or update `seriallink_doctor_settings.json` beside the source tree when run from source.

## Build The Windows EXE

From the project directory:

```powershell
.\build_windows.bat
```

The build script:

1. Checks that `python` is available.
2. Installs dependencies from `requirements.txt`.
3. Removes previous `build`, `dist`, and `*.spec` artifacts.
4. Runs PyInstaller in one-file, windowed mode.

The resulting executable is:

```text
dist\SerialLink-Doctor.exe
```

When running as a packaged executable, settings are saved beside the EXE as:

```text
seriallink_doctor_settings.json
```

## Basic Workflow

1. Launch the app.
2. Plug in a USB serial adapter or serial device.
3. Select the COM port in the sidebar.
4. Choose baud rate, parity, stop bits, flow control, DTR, and RTS as needed.
5. Click `Connect`.
6. Watch received data in the terminal.
7. Send ASCII or HEX payloads from the send panel.
8. Use `File > Export Log` to save captured terminal output.

## Loopback Test Workflow

1. Disconnect the serial adapter from external devices.
2. Physically short TX to RX on the adapter.
3. Connect to the COM port in SerialLink Doctor.
4. Run `Tools > Loopback Test`.
5. Confirm that transmitted bytes appear back as received bytes.

This verifies the adapter, driver, selected COM port, and basic transmit/receive path.

## Auto-Baud Scan Notes

Auto-baud scanning tries these common rates:

```text
9600, 19200, 38400, 115200, 57600, 4800, 2400, 1200,
230400, 460800, 921600, 74880
```

The GUI implementation sends `AT\r\n` as a trigger and treats any response as a likely baud match. Devices that do not speak until prompted differently, or that emit only binary data, may not be detected automatically.

## Modbus RTU Probe Notes

The Modbus probe scans slave IDs `1` through `10` using:

- Function: `03` Read Holding Registers
- Start address: `0`
- Register count: `2`
- Stop bits: `1`
- Baud and parity: taken from the current settings bar

If no devices respond, check:

- A/B polarity.
- Common ground.
- Termination and biasing.
- Baud rate.
- Parity, commonly 8-E-1 for Modbus RTU.
- Slave ID range.
- Whether register address 0 is valid for the target device.

## Safety And Limitations

- The app does not require administrator rights for normal COM port access.
- The app does not intentionally write to the Windows registry.
- Terminal sends occur only when the user sends data or runs a diagnostic tool.
- The Modbus probe does not write registers, but it does transmit read requests.
- Serial communication can affect connected equipment; use the tool only where probing is safe.
- Port metadata depends on what Windows and the device driver expose.

## Development Notes

- GUI code lives under `app/widgets` and is assembled by `app/main_window.py`.
- Serial I/O runs in `SerialWorker`, a `QThread` wrapper around pyserial.
- The auto-baud and Modbus helper modules contain reusable functions, though the GUI currently performs step-by-step scans with `QTimer` to keep the interface responsive.
- Settings are loaded and saved through `app/utils/settings.py`.
- Build artifacts under `build/` and `dist/` are generated outputs.

## License

This project is licensed under the MIT License. See `LICENSE` for details.
