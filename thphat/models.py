"""Persistence of the settings and of the measurement history."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Enum, delete, func, select
from sqlalchemy.orm import Mapped, mapped_column

from thphat.extensions import db
from thphat.monitor import Measurement
from thphat.units import TemperatureUnit


class Settings(db.Model):
    """Single-row table holding the user preferences."""

    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    temperature_unit: Mapped[TemperatureUnit] = mapped_column(
        Enum(TemperatureUnit, native_enum=False), default=TemperatureUnit.CELSIUS
    )
    read_interval_seconds: Mapped[int] = mapped_column(default=10)
    # Minimum temperature change (Celsius) that triggers a push to the clients.
    min_delta_celsius: Mapped[float] = mapped_column(default=0.5)
    temperature_offset: Mapped[float] = mapped_column(default=0.0)
    humidity_offset: Mapped[float] = mapped_column(default=0.0)
    pressure_offset: Mapped[float] = mapped_column(default=0.0)
    # Number of measurements kept in the history (0 disables it).
    history_limit: Mapped[int] = mapped_column(default=1000)
    show_last_update: Mapped[bool] = mapped_column(default=True)

    @classmethod
    def get(cls) -> Settings:
        """Return the settings row, creating it with defaults on first use."""
        settings = db.session.get(cls, 1)
        if settings is None:
            settings = cls(id=1)
            db.session.add(settings)
            db.session.commit()
        return settings


class HistoryEntry(db.Model):
    __tablename__ = "history"

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(index=True)
    temperature_celsius: Mapped[float]
    humidity: Mapped[float]
    pressure_hpa: Mapped[float]
    simulated: Mapped[bool] = mapped_column(default=False)


def record(measurement: Measurement, limit: int) -> None:
    """Append ``measurement`` to the history, keeping only the latest ``limit`` entries."""
    if limit <= 0:
        return
    db.session.add(
        HistoryEntry(
            timestamp=measurement.timestamp,
            temperature_celsius=measurement.temperature_celsius,
            humidity=measurement.humidity,
            pressure_hpa=measurement.pressure_hpa,
            simulated=measurement.simulated,
        )
    )
    db.session.flush()
    # Rolling window: drop everything older than the newest `limit` rows.
    cutoff = db.session.scalar(
        select(HistoryEntry.id).order_by(HistoryEntry.id.desc()).offset(limit).limit(1)
    )
    if cutoff is not None:
        db.session.execute(delete(HistoryEntry).where(HistoryEntry.id <= cutoff))
    db.session.commit()


def history(limit: int | None = None) -> list[HistoryEntry]:
    """Return the history, newest first."""
    query = select(HistoryEntry).order_by(HistoryEntry.id.desc())
    if limit is not None:
        query = query.limit(limit)
    return list(db.session.scalars(query))


def history_count() -> int:
    return db.session.scalar(select(func.count()).select_from(HistoryEntry)) or 0


def clear_history() -> None:
    db.session.execute(delete(HistoryEntry))
    db.session.commit()
