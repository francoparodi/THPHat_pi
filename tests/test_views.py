from datetime import datetime

from thphat import models
from thphat.events import run_sample
from thphat.models import Settings
from thphat.monitor import Measurement
from thphat.units import TemperatureUnit


def test_dashboard(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b'id="chart"' in response.data


def test_history_page(client):
    run_sample()
    response = client.get("/history")
    assert response.status_code == 200
    assert b"hPa" in response.data


def test_empty_history(client):
    assert b"No measurements yet." in client.get("/history").data


def test_history_csv_uses_display_unit(client):
    Settings.get().temperature_unit = TemperatureUnit.FAHRENHEIT
    models.record(Measurement(datetime(2026, 1, 1, 8), 20.0, 55.0, 1012.0, False), limit=10)
    response = client.get("/history.csv")
    assert response.mimetype == "text/csv"
    lines = response.get_data(as_text=True).splitlines()
    assert lines[0] == "timestamp,temperature_F,humidity_pct,pressure_hpa"
    assert lines[1] == "2026-01-01T08:00:00,68.0,55.0,1012.0"


def test_clear_history(client):
    run_sample()
    response = client.post("/history/clear")
    assert response.status_code == 302
    assert models.history_count() == 0


def test_update_settings(client):
    response = client.post(
        "/settings",
        data={
            "temperature_unit": "F",
            "read_interval_seconds": "60",
            "min_delta_celsius": "0.2",
            "temperature_offset": "-4.0",
            "humidity_offset": "0",
            "pressure_offset": "5",
            "history_limit": "50",
            "show_last_update": "y",
        },
    )
    assert response.status_code == 302
    settings = Settings.get()
    assert settings.temperature_unit is TemperatureUnit.FAHRENHEIT
    assert settings.history_limit == 50
    assert settings.temperature_offset == -4.0


def test_invalid_settings(client):
    response = client.post("/settings", data={"temperature_unit": "C", "history_limit": "-1"})
    assert response.status_code == 200
    assert Settings.get().history_limit == 1000
