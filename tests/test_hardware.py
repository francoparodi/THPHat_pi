from thphat.hardware import SimulatedSensor, create_sensor


def test_simulated_sensor_stays_in_a_plausible_range():
    sensor = SimulatedSensor(seed=1)
    readings = [sensor.read() for _ in range(2000)]
    assert all(5 <= r.temperature_celsius <= 35 for r in readings)
    assert all(10 <= r.humidity <= 95 for r in readings)
    assert all(960 <= r.pressure_hpa <= 1050 for r in readings)


def test_create_sensor_falls_back_to_simulation():
    # The sense-hat library is not installed in the test environment.
    assert create_sensor().simulated
