import math
from collections import deque

# buffer history RSSI
rssi_history = deque(maxlen=5)

# gunakan juga history jarak untuk smoothing
distance_history = deque(maxlen=3)

def estimate_distance(rssi: int, tx_power: int = -59, n: float = 2.2) -> float:
    """
    Estimasi jarak dari RSSI ke meter, dengan smoothing dinamis & non-linear correction.
    """
    # Tambahkan RSSI ke buffer dan hitung average
    rssi_history.append(rssi)
    avg_rssi = sum(rssi_history) / len(rssi_history)

    # Hitung jarak kasar
    distance_raw = 10 ** ((tx_power - avg_rssi) / (10 * n))

    # Kompres agar rentang jauh tidak terlalu ekstrem
    distance_raw = distance_raw ** 0.75

    # Koreksi empiris berdasarkan data lapangan (fit dengan log kamu)
    # Semakin dekat, gunakan faktor penekan; semakin jauh, jaga stabilitas
    if distance_raw < 1:
        distance_raw *= 0.9   # sedikit kompres untuk jarak dekat
    elif distance_raw > 5:
        distance_raw = 5 + (distance_raw - 5) * 0.5  # separuhkan pertumbuhan setelah 5m

    # Tambahkan ke history jarak dan smoothing dengan EMA ringan
    distance_history.append(distance_raw)
    alpha = 0.4  # smoothing weight, 0.0 = lambat, 1.0 = responsif
    smoothed = (1 - alpha) * (distance_history[-2] if len(distance_history) > 1 else distance_raw) + alpha * distance_raw

    # Batas aman
    smoothed = max(0.2, min(smoothed, 10.0))

    return round(smoothed, 2)
