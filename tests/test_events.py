from thphat import models
from thphat.events import SamplingLoop, run_sample
from thphat.extensions import socketio


def _measurements(sio):
    return [e["args"][0] for e in sio.get_received() if e["name"] == "measurement"]


def test_sample_is_broadcast_and_recorded(socket_client):
    run_sample()
    (payload,) = _measurements(socket_client)
    assert payload["simulated"] is True
    assert {"temperature", "humidity", "pressure", "timestamp", "temperatureUnit"} <= set(payload)
    assert models.history_count() == 1


def test_new_client_receives_latest_measurement(app, client):
    run_sample()
    sio = socketio.test_client(app, flask_test_client=client)
    assert len(_measurements(sio)) == 1
    sio.disconnect()


def test_no_measurement_before_first_sample(socket_client):
    assert _measurements(socket_client) == []


def test_sampling_loop_runs_and_stops(app):
    loop = SamplingLoop(app)
    loop.start()
    loop.stop()
    assert app.extensions["monitor"].latest is not None
