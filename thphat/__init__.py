"""THPHat: temperature, humidity and pressure dashboard for the Raspberry Pi Sense HAT."""

from __future__ import annotations

import atexit
import logging
import os

from flask import Flask

# `events` registers its Socket.IO handlers on import; it must be imported
# before `socketio.init_app` so they are attached to every app instance.
from thphat import events, views
from thphat.config import Config
from thphat.extensions import csrf, db, socketio
from thphat.hardware import SimulatedSensor, create_sensor
from thphat.monitor import Monitor

__version__ = "1.0.0"

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def create_app(config: type[Config] = Config) -> Flask:
    """Application factory."""
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    socketio.init_app(app)
    app.register_blueprint(views.bp)

    with app.app_context():
        db.create_all()

    sensor = SimulatedSensor() if app.config["SIMULATE_SENSOR"] else create_sensor()
    app.extensions["monitor"] = Monitor(sensor)

    if app.config["SAMPLING_ENABLED"]:
        loop = events.SamplingLoop(app)
        loop.start()
        atexit.register(loop.stop)

    return app
