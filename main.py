import json
import asyncio
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware  # <-- tambahkan ini
from bleak import BleakScanner
from estimator import estimate_distance
from models import BeaconData

# Konfigurasi
TARGET_NAME = "Vd63b93"
SCAN_DURATION = 5
devices_data = {}  # shared memory

# === BLE DETECTION CALLBACK ===
def detection_callback(device, advertisement_data):
    name = device.name or "Unknown"
    if name != TARGET_NAME:
        return

    mac = device.address
    rssi = advertisement_data.rssi
    distance = estimate_distance(rssi)
    beacon = BeaconData(
        mac=mac,
        uuid=None,
        rssi=rssi,
        rssi_avg=rssi,
        distance_m=distance,
        last_seen=datetime.now(),
    )
    devices_data[mac] = beacon.dict()
    print(f" {name} | RSSI: {rssi} | Distance: {distance:.2f} m")

# === BLE SCANNER ===
async def scan_ble():
    """Scan BLE dan update global data"""
    global devices_data
    devices_data = {}

    print(f"Scanning BLE devices for {SCAN_DURATION} seconds...")
    scanner = BleakScanner(detection_callback)
    await scanner.start()
    await asyncio.sleep(SCAN_DURATION)
    await scanner.stop()

    # konversi datetime agar bisa dijadikan JSON
    for mac, beacon in devices_data.items():
        if isinstance(beacon.get("last_seen"), datetime):
            beacon["last_seen"] = beacon["last_seen"].isoformat()

    # simpan ke file
    with open("ble_results.json", "w", encoding="utf-8") as f:
        json.dump(list(devices_data.values()), f, indent=2, ensure_ascii=False)

    print(f"Scan selesai. Ditemukan {len(devices_data)} perangkat {TARGET_NAME}.")

# === FASTAPI APP ===
app = FastAPI(title="BLE Scanner API")

# === Tambahkan CORS Middleware ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # izinkan semua origin
    allow_credentials=True,
    allow_methods=["*"],   # izinkan semua method
    allow_headers=["*"],   # izinkan semua header
)

@app.get("/scan")
async def scan_once():
    """Jalankan scan BLE dan kirim hasil JSON"""
    await scan_ble()
    return JSONResponse(
        content={
            "count": len(devices_data),
            "beacons": list(devices_data.values()),
            "timestamp": datetime.now().isoformat(),
        }
    )

# Jalankan server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9000)
