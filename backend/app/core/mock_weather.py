"""
Mock weather stream generator.
Simulates a 15+ °C temperature drop to trigger the frost-warning pipeline.
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import List

from app.models.schemas import WeatherReading


def generate_mock_stream(
    n_readings: int = 8,
    base_temp: float = 22.0,
    final_drop: float = 18.0,
) -> List[WeatherReading]:
    """
    Returns a list of WeatherReading objects simulating a frost event.
    Temperature starts at base_temp and gradually drops by final_drop °C.
    """
    readings: List[WeatherReading] = []
    now = datetime.utcnow()

    for i in range(n_readings):
        frac = i / max(n_readings - 1, 1)
        # Exponential-ish drop concentrated in the second half
        drop = final_drop * (frac ** 1.5)
        temp = round(base_temp - drop + random.uniform(-0.5, 0.5), 2)
        readings.append(
            WeatherReading(
                timestamp=(now + timedelta(minutes=i * 15)).strftime(
                    "%Y-%m-%dT%H:%M:%SZ"
                ),
                temperature_c=temp,
                humidity_pct=round(random.uniform(60, 95), 1),
                wind_kph=round(random.uniform(5, 30), 1),
            )
        )

    return readings
