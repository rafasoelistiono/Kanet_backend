import asyncio
from bleak import BleakScanner

async def main():
    print("🔍 Scanning BLE devices for 5 seconds...")
    devices = await BleakScanner.discover(timeout=5)
    for d in devices:
        print(f"{d.address} | {d.name}")

asyncio.run(main())
