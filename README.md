# THPHat Pi

[![CI](https://github.com/francoparodi/THPHat_pi/actions/workflows/ci.yml/badge.svg)](https://github.com/francoparodi/THPHat_pi/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A web dashboard for the **T**emperature, **H**umidity and **P**ressure sensors
of the [Raspberry Pi Sense HAT](https://www.raspberrypi.com/products/sense-hat/).
Readings are pushed live to the browser over Socket.IO, plotted with Plotly and
stored in a rolling history that can be exported as CSV.

![Home](docs/THPHat_home.png)

## Features

- Live readings and chart, updated whenever the temperature changes by a
  configurable amount.
- Rolling history of the latest N measurements, viewable in the browser and
  downloadable as CSV.
- Calibration offsets for each sensor (the Sense HAT sits above the CPU, so its
  temperature reads high), Celsius or Fahrenheit display.
- Runs without hardware: if the Sense HAT library is missing, a simulated
  sensor is used automatically.

![Demo](docs/THPHat_demo.gif)

## Architecture

| Module         | Responsibility                                                             |
| -------------- | -------------------------------------------------------------------------- |
| `hardware.py`  | `SenseHatSensor` and `SimulatedSensor` behind a common `Sensor` protocol.   |
| `monitor.py`   | `Monitor`: calibration and notification threshold (no Flask, no hardware). |
| `models.py`    | Settings and history (SQLAlchemy 2.0 typed models), rolling-window storage. |
| `events.py`    | Background sampling loop and Socket.IO `measurement` event.                |
| `views.py`     | Dashboard, history (HTML and CSV) and settings.                            |
| `units.py`     | Celsius/Fahrenheit conversion (data is always stored in Celsius).          |

```
Sense HAT ─► Sensor.read() ─► Monitor.sample() ─┬─► models.record() ─► SQLite
                                                └─► Socket.IO "measurement" ─► browsers
                 ▲
       events.SamplingLoop (every N seconds)
```

## Getting started

Requires Python 3.10 or later. On the Raspberry Pi, enable I²C with
`sudo raspi-config` (Interface Options → I2C).

```sh
git clone https://github.com/francoparodi/THPHat_pi.git
cd THPHat_pi
python3 -m venv --system-site-packages .venv   # the Sense HAT library relies on system packages
source .venv/bin/activate
pip install -e ".[pi]"      # on the Raspberry Pi
# pip install -e ".[dev]"   # on a development machine (simulated sensor)
python wsgi.py              # http://raspberrypi.local:5000
```

### Production

Use a single worker: the sampling loop must run in one process only.

```sh
SECRET_KEY=change-me gunicorn -k gthread --threads 50 -w 1 -b 0.0.0.0:8080 wsgi:app
```

### Configuration

| Variable          | Default               | Description                                |
| ----------------- | --------------------- | ------------------------------------------ |
| `SECRET_KEY`      | random                | Flask secret key.                          |
| `DATABASE_URL`    | `sqlite:///thphat.db` | SQLAlchemy URL (relative to `instance/`).  |
| `SIMULATE_SENSOR` | `0`                   | Set to `1` to force simulated readings.    |

Read interval, notification threshold, offsets and history size are edited from
the **Settings** page:

![Settings](docs/THPHat_settings.png)

![History](docs/THPHat_stats.png)

## Development

```sh
pip install -e ".[dev]"
pre-commit install
pytest --cov
```

## License

Released under the [MIT License](LICENSE).
