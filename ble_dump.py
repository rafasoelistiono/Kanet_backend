# ble_dump.py
from datetime import datetime
import json
import random

def generate_fake_ble_data(count: int = 5):
    """
    Membuat data simulasi BLE (tanpa scan fisik)
    """
    fake_beacons = []
    base_mac = ["3F:61:CE", "A2:0F:11", "BC:19:FE", "C3:22:AA", "E1:4D:99"]

    for i in range(count):
        rssi = random.randint(-80, -35)
        distance = round(10 ** ((-59 - rssi) / (10 * 2)), 2)  # rumus estimasi jarak
        beacon = {
            "mac": f"{base_mac[i%5]}:{random.randint(0,255):02X}:{random.randint(0,255):02X}",
            "uuid": None if i % 2 == 0 else "E2C56DB5-DFFB-48D2-B060-D0F5A71096E0",
            "rssi": rssi,
            "rssi_avg": round(rssi + random.uniform(-2, 2), 1),
            "distance_m": distance,
            "last_seen": datetime.now().isoformat()
        }
        fake_beacons.append(beacon)

    return fake_beacons


if __name__ == "__main__":
    data = generate_fake_ble_data(5)
    print(json.dumps(data, indent=2))
