"""HTTP routes: dashboard, measurement history and settings."""

import csv
import io

from flask import Blueprint, Response, flash, redirect, render_template, url_for

from thphat import models
from thphat.events import run_sample
from thphat.extensions import db
from thphat.forms import ConfirmForm, SettingsForm
from thphat.models import Settings
from thphat.units import TemperatureUnit, to_display

bp = Blueprint("views", __name__)

HISTORY_PAGE_SIZE = 500


@bp.app_context_processor
def inject_settings():
    return {"settings": Settings.get()}


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/history")
def history():
    return render_template(
        "history.html",
        entries=models.history(limit=HISTORY_PAGE_SIZE),
        total=models.history_count(),
        page_size=HISTORY_PAGE_SIZE,
        form=ConfirmForm(),
        to_display=to_display,
    )


@bp.get("/history.csv")
def history_csv():
    unit = Settings.get().temperature_unit
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["timestamp", f"temperature_{unit.value}", "humidity_pct", "pressure_hpa"])
    for entry in models.history():
        writer.writerow(
            [
                entry.timestamp.isoformat(timespec="seconds"),
                to_display(entry.temperature_celsius, unit),
                entry.humidity,
                entry.pressure_hpa,
            ]
        )
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=thphat-history.csv"},
    )


@bp.post("/history/clear")
def clear_history():
    if ConfirmForm().validate_on_submit():
        models.clear_history()
        flash("History cleared.", "success")
    return redirect(url_for("views.history"))


@bp.route("/settings", methods=["GET", "POST"])
def settings():
    current = Settings.get()
    form = SettingsForm(obj=current)
    if not form.is_submitted():
        form.temperature_unit.data = current.temperature_unit.value

    if form.validate_on_submit():
        current.temperature_unit = TemperatureUnit(form.temperature_unit.data)
        current.read_interval_seconds = form.read_interval_seconds.data
        current.min_delta_celsius = float(form.min_delta_celsius.data)
        current.temperature_offset = float(form.temperature_offset.data)
        current.humidity_offset = float(form.humidity_offset.data)
        current.pressure_offset = float(form.pressure_offset.data)
        current.history_limit = form.history_limit.data
        current.show_last_update = form.show_last_update.data
        db.session.commit()
        run_sample(force_notify=True)
        flash("Settings saved.", "success")
        return redirect(url_for("views.index"))

    return render_template("settings.html", form=form)
