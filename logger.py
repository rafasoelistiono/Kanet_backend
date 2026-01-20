import asyncio
import json
from datetime import datetime, timedelta
from bleak import BleakScanner
import math
import os

# ===== Konfigurasi =====
TARGET_NAME = "Vd63b93"     # isi dengan nama beacon kamu, atau None untuk semua
SCAN_DURATION = 120         # durasi pantauan (detik)
LOG_FILE = "beacon_log.json"

# ===== Fungsi estimasi jarak =====
def estimate_distance(rssi: int, tx_power: int = -59, n: float = 2.0):
    if rssi == 0:
        return None
    return round(10 ** ((tx_power - rssi) / (10 * n)), 2)

# ===== Tempat penyimpanan data =====
beacons_data = {}

# ===== Callback realtime =====
def detection_callback(device, advertisement_data):
    name = device.name or "Unknown"
    if TARGET_NAME and name != TARGET_NAME:
        return

    mac = device.address
    rssi = device.rssi
    distance = estimate_distance(rssi)
    timestamp = datetime.now().isoformat()

    beacons_data[mac] = {
        "name": name,
        "mac": mac,
        "rssi": rssi,
        "distance_m": distance,
        "last_seen": timestamp,
    }

    # Simpan JSON realtime
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(list(beacons_data.values()), f, indent=2, ensure_ascii=False)

    print(f"📡 {name} | RSSI: {rssi} | Distance: {distance} m | {timestamp}")

# ===== Fungsi utama =====
async def monitor_realtime():
    print(f"🔍 Memulai pemantauan BLE (target: {TARGET_NAME or 'semua'}) selama {SCAN_DURATION/60:.1f} menit...")
    scanner = BleakScanner()
    scanner.register_detection_callback(detection_callback)
    await scanner.start()

    start_time = datetime.now()
    try:
        while (datetime.now() - start_time) < timedelta(seconds=SCAN_DURATION):
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Dihentikan manual.")
    finally:
        await scanner.stop()
        print(f"✅ Pemantauan selesai. Data disimpan di '{LOG_FILE}'.")

if __name__ == "__main__":
    asyncio.run(monitor_realtime())
