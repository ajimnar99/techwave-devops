import os
import sys


os.environ["OTEL_SDK_DISABLED"] = "true"
sys.path.insert(0,os.path.join(os.path.dirname(__file__), ".."))

import fakeredis
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app(redis_client=fakeredis.FakeRedis(decode_responses=True))
    app.testing = True
    return app.test_client()

def test_index_cuenta_visitas(client):
    assert client.get("/").get_json()["visits"] == 1
    assert client.get("/").get_json()["visits"] == 2


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_ready_con_redis(client):
    assert client.get("/ready").status_code == 200


def test_ready_sin_redis():
    server = fakeredis.FakeServer()
    server.connected = False
    app = create_app(redis_client=fakeredis.FakeRedis(server=server))
    assert app.test_client().get("/ready").status_code == 503


def test_error_devuelve_500(client):
    assert client.get("/error").status_code == 500
