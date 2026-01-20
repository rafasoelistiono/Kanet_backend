from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BeaconData(BaseModel):
    mac: str
    name: Optional[str] = "Unknown"
    uuid: Optional[str] = None
    major: Optional[int] = None
    minor: Optional[int] = None
    tx_power: Optional[int] = -59
    company_id: Optional[int] = None
    battery: Optional[int] = None
    rssi: int
    rssi_avg: float
    distance_m: float
    last_seen: datetime
