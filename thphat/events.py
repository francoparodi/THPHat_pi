"""Socket.IO events and the background sampling loop."""

from __future__ import annotations

import logging
import threading

from flask import Flask, current_app
from flask_socketio import emit

from thphat import models
from thphat.extensions import socketio
from thphat.models import Settings
from thphat.monitor import Calibration, Measurement, Monitor
from thphat.units import to_display

logger = logging.getLogger(__name__)

MEASUREMENT_EVENT = "measurement"


def calibration(settings: Settings) -> Calibration:
    return Calibration(
        temperature_offset=settings.temperature_offset,
        humidity_offset=settings.humidity_offset,
        pressure_offset=settings.pressure_offset,
    )


def measurement_payload(measurement: Measurement, settings: Settings) -> dict:
    unit = settings.temperature_unit
    return {
        "timestamp": measurement.timestamp.isoformat(timespec="seconds"),
        "temperature": to_display(measurement.temperature_celsius, unit),
        "temperatureUnit": unit.symbol,
        "humidity": measurement.humidity,
        "pressure": measurement.pressure_hpa,
        "simulated": measurement.simulated,
    }


def run_sample(force_notify: bool = False) -> None:
    """Take one sample, store it and broadcast it if it changed enough. Needs an app context."""
    monitor: Monitor = current_app.extensions["monitor"]
    settings = Settings.get()
    measurement, notify = monitor.sample(
        calibration(settings), settings.min_delta_celsius, force_notify
    )
    if measurement is None:
        return
    models.record(measurement, settings.history_limit)
    if notify:
        socketio.emit(MEASUREMENT_EVENT, measurement_payload(measurement, settings))


class SamplingLoop:
    """Periodically run :func:`run_sample` in a Socket.IO background task."""

    def __init__(self, app: Flask) -> None:
        self._app = app
        self._stop = threading.Event()
        self._task = None

    def start(self) -> None:
        if self._task is None:
            self._task = socketio.start_background_task(self._run)

    def stop(self) -> None:
        self._stop.set()
        if self._task is not None:
            self._task.join()
            self._task = None

    def _run(self) -> None:
        while not self._stop.is_set():
            with self._app.app_context():
                try:
                    run_sample()
                except Exception:
                    # Never let one failed sample stop the monitoring.
                    logger.exception("Sampling failed")
                interval = Settings.get().read_interval_seconds
            self._stop.wait(interval)


@socketio.on("connect")
def on_connect() -> None:
    """Send the latest measurement to a newly connected client."""
    latest = current_app.extensions["monitor"].latest
    if latest is not None:
        emit(MEASUREMENT_EVENT, measurement_payload(latest, Settings.get()))
