# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- Python 3.11 or newer is required: WTForms 3.3 no longer supports 3.10.
- String enums use `enum.StrEnum`.

## [1.0.0] - 2026-12-12

### Added
- `Monitor` class applying calibration offsets and deciding when to notify,
  independent of Flask and of the sensor, with an injectable clock.
- Sampling loop started by the application factory, so the history is
  recorded even when no browser is connected.
- CSV export of the full history (replaces the DataTables export buttons).
- CSRF protection and WTForms validation for the settings; clearing the
  history is a confirmed `POST` request.
- Test suite (pytest) for the sensor layer, monitor, persistence, routes and
  Socket.IO events.
- Tooling: `pyproject.toml`, Ruff (lint and format), pre-commit hooks,
  EditorConfig, GitHub Actions CI and Dependabot.

### Changed
- Package renamed from `flaskr` to `thphat`; the *Stats* page is now
  *History*.
- The history is a rolling window of the latest N measurements; previously
  recording stopped once the limit was reached.
- Temperatures are stored in Celsius; Fahrenheit is a display preference.
- The chart uses timestamps on the x axis, keeps the latest 200 points and
  shows pressure on a secondary axis so it does not flatten the other lines.
- Clients are notified when the temperature moves by the configured delta
  since the last notification.
- Database tables and default settings are created automatically.
- Upgraded to Flask 3, Flask-SocketIO 5, Flask-SQLAlchemy 3 (typed models),
  Bootstrap 5, Socket.IO 4 and a pinned Plotly.js 2; dropped eventlet, jQuery,
  DataTables, d3 and noUiSlider.

### Fixed
- The sampling thread started only after a browser connected.
- Pressure was truncated to an integer before the correction was applied.

### Removed
- `init-db.py`, the custom file logger in `/var/tmp`, the `pandas` and
  `fake-rpi` dependencies and other unused packages.

## [0.1.0] - 2020-05-07

### Added
- First version: Sense HAT readings, live dashboard with Plotly chart,
  settings and stored statistics.

[Unreleased]: https://github.com/francoparodi/THPHat_pi/compare/v1.0.0...develop
[1.0.0]: https://github.com/francoparodi/THPHat_pi/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/francoparodi/THPHat_pi/releases/tag/v0.1.0
