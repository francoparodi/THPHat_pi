"""Sensor access: the Raspberry Pi Sense HAT, or a simulation when it is missing."""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from typing import Protocol

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Reading:
    temperature_celsius: float
    humidity: float
    pressure_hpa: float


class Sensor(Protocol):
    simulated: bool

    def read(self) -> Reading | None:
        """Return a reading, or ``None`` if the sensor could not be read this time."""


class SenseHatSensor:
    """Temperature, humidity and pressure from the Sense HAT.

    Note that the HAT sits on top of the CPU, so its temperature reading is a
    few degrees high; use the temperature correction in the settings.
    """

    simulated = False

    def __init__(self) -> None:
        from sense_hat import SenseHat

        self._hat = SenseHat()

    def read(self) -> Reading | None:
        try:
            reading = Reading(
                self._hat.get_temperature(), self._hat.get_humidity(), self._hat.get_pressure()
            )
        except OSError as error:
            logger.warning("Sense HAT read failed: %s", error)
            return None
        # The pressure sensor returns 0 until it has warmed up.
        return reading if reading.pressure_hpa > 0 else None


class SimulatedSensor:
    """Random walk around a plausible indoor climate, for demos and tests."""

    simulated = True

    def __init__(self, seed=None) -> None:
        self._random = random.Random(seed)
        self._temperature, self._humidity, self._pressure = 21.0, 50.0, 1013.0

    def read(self) -> Reading:
        drift = self._random.uniform
        self._temperature = min(35.0, max(5.0, self._temperature + drift(-0.3, 0.3)))
        self._humidity = min(95.0, max(10.0, self._humidity + drift(-1.0, 1.0)))
        self._pressure = min(1050.0, max(960.0, self._pressure + drift(-0.5, 0.5)))
        return Reading(
            round(self._temperature, 1), round(self._humidity, 1), round(self._pressure, 1)
        )


def create_sensor() -> Sensor:
    """Return the Sense HAT if available, a simulated sensor otherwise."""
    try:
        return SenseHatSensor()
    except (ImportError, OSError, RuntimeError) as error:
        logger.warning("Sense HAT not available (%s): using simulated readings", error)
        return SimulatedSensor()
