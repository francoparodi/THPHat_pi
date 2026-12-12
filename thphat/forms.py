"""WTForms definitions."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, DecimalField, IntegerField, SelectChoice, SelectField, SubmitField
from wtforms.validators import InputRequired, NumberRange

from thphat.units import TemperatureUnit

UNIT_CHOICES = [
    SelectChoice(TemperatureUnit.CELSIUS.value, "Celsius (°C)"),
    SelectChoice(TemperatureUnit.FAHRENHEIT.value, "Fahrenheit (°F)"),
]


class SettingsForm(FlaskForm):
    temperature_unit = SelectField("Temperature unit", choices=UNIT_CHOICES)
    read_interval_seconds = IntegerField(
        "Read the sensor every (seconds)", validators=[InputRequired(), NumberRange(1, 1800)]
    )
    min_delta_celsius = DecimalField(
        "Notify clients when the temperature changes by at least (°C)",
        places=1,
        validators=[InputRequired(), NumberRange(0, 10)],
    )
    temperature_offset = DecimalField(
        "Temperature correction (°C)", places=1, validators=[InputRequired(), NumberRange(-20, 20)]
    )
    humidity_offset = DecimalField(
        "Humidity correction (%)", places=0, validators=[InputRequired(), NumberRange(-30, 30)]
    )
    pressure_offset = DecimalField(
        "Pressure correction (hPa)", places=0, validators=[InputRequired(), NumberRange(-100, 100)]
    )
    history_limit = IntegerField(
        "Measurements kept in the history (0 = disabled)",
        validators=[InputRequired(), NumberRange(0, 100_000)],
    )
    show_last_update = BooleanField("Show the time of the last update")
    submit = SubmitField("Save")


class ConfirmForm(FlaskForm):
    """Empty form used for confirmations: it only carries the CSRF token."""

    submit = SubmitField("Confirm")
