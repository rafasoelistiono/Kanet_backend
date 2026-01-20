KANET Backend - BLE Scanner API
================================

A simple backend for scanning BLE beacons and serving results via an API.
This project uses FastAPI + Bleak to detect BLE devices, estimate distance from RSSI, and store scan results in JSON files.

Features
--------
- One-shot BLE scan via `/scan`
- Filter by target beacon name
- RSSI-based distance estimation with smoothing
- JSON output ready for frontend use
- Extra scripts for continuous scan and fake data

Quick Structure
---------------
- `main.py` runs FastAPI and the `/scan` endpoint
- `scanner.py` continuous scan and save to `ble_filtered.json`
- `estimator.py` distance estimation and smoothing logic
- `models.py` beacon data schema (Pydantic)
- `ble_dump.py` fake data generator (no hardware)

Requirements
------------
- Python 3.10+
- Active BLE adapter (Windows / Linux / macOS)
- Python packages:
  - `fastapi`
  - `uvicorn`
  - `bleak`
  - `pydantic`

Installation
------------
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn bleak pydantic
```

Configuration
-------------
Update target and scan duration in `main.py`:
```python
TARGET_NAME = "Vd63b93"
SCAN_DURATION = 5
```

Run the API Server
------------------
```powershell
python main.py
```
Server runs at `http://127.0.0.1:9000`.

Endpoint
--------
`GET /scan`

Performs a BLE scan for `SCAN_DURATION` seconds and returns JSON results.

Example Response (short)
------------------------
```json
{
  "count": 1,
  "beacons": [
    {
      "mac": "AA:BB:CC:DD:EE:FF",
      "uuid": null,
      "rssi": -62,
      "rssi_avg": -62,
      "distance_m": 1.53,
      "last_seen": "2025-10-27T10:45:12.345678"
    }
  ],
  "timestamp": "2025-10-27T10:45:12.678901"
}
```

Output Files
------------
- `ble_results.json` is created whenever `/scan` is called
- `ble_filtered.json` is created by `scanner.py` during continuous scans

Continuous Scan
---------------
```powershell
python scanner.py
```
This script loops scans every few seconds and writes results to a JSON file.

Data Simulation
---------------
```powershell
python ble_dump.py
```
Generates fake beacon data for testing without BLE hardware.

Notes and Troubleshooting
-------------------------
- If no devices are detected, confirm the beacon name matches `TARGET_NAME`
- Ensure BLE adapter is active and Bluetooth permissions are granted
- On Windows, run the terminal with sufficient permissions if scanning fails

License
-------
Internal / private use.
