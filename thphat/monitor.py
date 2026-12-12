"""Turn raw sensor readings into calibrated measurements and decide when to notify."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from thphat.hardware import Sensor


@dataclass(frozen=True)
class Measurement:
    timestamp: datetime
    temperature_celsius: float
    humidity: float
    pressure_hpa: float
    simulated: bool


@dataclass(frozen=True)
class Calibration:
    temperature_offset: float = 0.0
    humidity_offset: float = 0.0
    pressure_offset: float = 0.0


class Monitor:
    """Read the sensor and keep the latest measurement.

    :meth:`sample` returns the new measurement (``None`` if the sensor could
    not be read) and whether clients should be notified: that happens when the
    temperature moved by at least ``min_delta`` since the last notified value,
    so a slow drift is still reported once it adds up.
    """

    def __init__(self, sensor: Sensor, clock: Callable[[], datetime] = datetime.now) -> None:
        self._sensor = sensor
        self._clock = clock
        self._lock = threading.Lock()
        self._notified_temperature: float | None = None
        self.latest: Measurement | None = None

    def sample(
        self, calibration: Calibration, min_delta: float, force_notify: bool = False
    ) -> tuple[Measurement | None, bool]:
        with self._lock:
            reading = self._sensor.read()
            if reading is None:
                return None, False
            measurement = Measurement(
                timestamp=self._clock(),
                temperature_celsius=round(
                    reading.temperature_celsius + calibration.temperature_offset, 1
                ),
                humidity=round(reading.humidity + calibration.humidity_offset, 1),
                pressure_hpa=round(reading.pressure_hpa + calibration.pressure_offset, 1),
                simulated=self._sensor.simulated,
            )
            self.latest = measurement

            notify = (
                force_notify
                or self._notified_temperature is None
                or abs(measurement.temperature_celsius - self._notified_temperature) >= min_delta
            )
            if notify:
                self._notified_temperature = measurement.temperature_celsius
            return measurement, notify
