from datetime import datetime, timedelta

from thphat import models
from thphat.models import Settings
from thphat.monitor import Measurement


def _measurement(i):
    return Measurement(datetime(2026, 1, 1) + timedelta(minutes=i), 20 + i, 50, 1000, False)


def test_default_settings(app):
    settings = Settings.get()
    assert settings.history_limit == 1000
    assert Settings.get() is settings


def test_history_is_a_rolling_window(app):
    for i in range(10):
        models.record(_measurement(i), limit=3)
    entries = models.history()
    assert models.history_count() == 3
    assert [e.temperature_celsius for e in entries] == [29, 28, 27]


def test_history_disabled(app):
    models.record(_measurement(0), limit=0)
    assert models.history_count() == 0


def test_clear_history(app):
    models.record(_measurement(0), limit=10)
    models.clear_history()
    assert models.history() == []
