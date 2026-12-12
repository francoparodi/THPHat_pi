from datetime import datetime

from thphat.hardware import Reading
from thphat.monitor import Calibration, Monitor

NOW = datetime(2026, 12, 14, 12, 0)


class FakeSensor:
    simulated = False

    def __init__(self, *readings):
        self.readings = list(readings)

    def read(self):
        return self.readings.pop(0)


def monitor(*readings):
    return Monitor(FakeSensor(*readings), clock=lambda: NOW)


def test_calibration_is_applied():
    m = monitor(Reading(25.0, 40.0, 1000.0))
    measurement, notify = m.sample(Calibration(-3.5, 2, 13), min_delta=0.5)
    assert notify
    assert (measurement.temperature_celsius, measurement.humidity, measurement.pressure_hpa) == (
        21.5,
        42.0,
        1013.0,
    )
    assert m.latest is measurement


def test_notifies_only_after_cumulative_change():
    m = monitor(*(Reading(t, 40, 1000) for t in (20.0, 20.2, 20.4, 20.6)))
    results = [m.sample(Calibration(), min_delta=0.5)[1] for _ in range(4)]
    assert results == [True, False, False, True]


def test_force_notify():
    m = monitor(Reading(20.0, 40, 1000), Reading(20.0, 40, 1000))
    m.sample(Calibration(), 0.5)
    assert m.sample(Calibration(), 0.5, force_notify=True)[1]


def test_failed_read():
    m = monitor(None)
    assert m.sample(Calibration(), 0.5) == (None, False)
    assert m.latest is None
