import json
import asyncio
from datetime import datetime
from bleak import BleakScanner
from estimator import estimate_distance
from models import BeaconData

TARGET_NAME = "Vd63b93"  # hanya beacon ini yang akan diambil
SCAN_INTERVAL = 3        # dalam detik

devices_data = {}


def detection_callback(device, advertisement_data):
    mac = device.address
    name = device.name or "Unknown"

    # hanya ambil jika nama sesuai target
    if name != TARGET_NAME:
        return

    rssi = advertisement_data.rssi
    uuid = getattr(device, "uuid", None)
    distance = estimate_distance(rssi)

    beacon = BeaconData(
        mac=mac,
        uuid=uuid,
        rssi=rssi,
        rssi_avg=rssi,
        distance_m=distance,
        last_seen=datetime.now()
    )

    devices_data[mac] = beacon.dict()
    print(f"📡 {name} | RSSI: {rssi} | Distance: {distance:.2f} m")

async def scan_ble(duration: int = 2):
    """
    Fungsi ini dipakai FastAPI (sekali scan langsung return data)
    """
    global devices_data
    devices_data = {}

    print(f"🔍 Scanning BLE devices for {duration} seconds...")
    scanner = BleakScanner(detection_callback)
    await scanner.start()
    await asyncio.sleep(duration)
    await scanner.stop()

    # Convert datetime ke string
    for mac, beacon in devices_data.items():
        if isinstance(beacon.get("last_seen"), datetime):
            beacon["last_seen"] = beacon["last_seen"].isoformat()

    # Filter hanya device dengan nama target
    filtered = [b for b in devices_data.values() if b.get("name") == TARGET_NAME]

    print(f" Scan selesai. Ditemukan {len(filtered)} perangkat {TARGET_NAME}.")
    return filtered



async def continuous_scan():
    """Loop scanning setiap 3 detik hanya untuk beacon TARGET_NAME"""
    global devices_data
    print(f" Memulai pemindaian BLE untuk perangkat '{TARGET_NAME}' setiap {SCAN_INTERVAL} detik...\n")

    while True:
        devices_data = {}
        scanner = BleakScanner(detection_callback)

        print(f"Scanning selama {SCAN_INTERVAL} detik...")
        await scanner.start()
        await asyncio.sleep(SCAN_INTERVAL)
        await scanner.stop()

        # konversi datetime agar bisa di-JSON-kan
        for mac, beacon in devices_data.items():
            if isinstance(beacon.get("last_seen"), datetime):
                beacon["last_seen"] = beacon["last_seen"].isoformat()

        # simpan hasil ke file
        with open("ble_filtered.json", "w", encoding="utf-8") as f:
            json.dump(list(devices_data.values()), f, indent=2, ensure_ascii=False)

        if devices_data:
            print(f"Ditemukan {len(devices_data)} perangkat {TARGET_NAME}.\n")
        else:
            print(f"Tidak ada perangkat {TARGET_NAME} terdeteksi.\n")

        # tunggu 3 detik sebelum loop berikutnya
        await asyncio.sleep(SCAN_INTERVAL)


if __name__ == "__main__":
    try:
        asyncio.run(continuous_scan())
    except KeyboardInterrupt:
        print("\n🛑 Pemindaian dihentikan oleh pengguna.")
