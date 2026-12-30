"""TechWave Solutions - aplicación web Flask + Redis (contador de visitas)."""
import logging
import os
import socket
import time

import redis
from flask import Flask, g, jsonify, request
from opentelemetry import metrics

from telemetry import setup_telemetry

APP_COLOR = os.getenv("APP_COLOR", "local")      # blue / green 
APP_VERSION = os.getenv("APP_VERSION", "dev")    # SHA del commit

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
log = logging.getLogger("techwave")


def create_app(redis_client=None):
    app = Flask(__name__)
    setup_telemetry(app)

    if redis_client is None:
        redis_client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            password=os.getenv("REDIS_PASSWORD") or None,
            socket_timeout=2,
            decode_responses=True,
        )


    meter = metrics.get_meter("techwave")
    requests_total = meter.create_counter(
        "techwave_http_requests", unit="{request}", description="Peticiones HTTP recibidas")
    request_duration = meter.create_histogram(
        "techwave_http_request_duration", unit="s", description="Duración de las peticiones HTTP",
        explicit_bucket_boundaries_advisory=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5])
    visits_total = meter.create_counter(
        "techwave_visits", unit="{visit}", description="Visitas a la página principal")

    @app.before_request
    def start_timer():
        g.start = time.perf_counter()

    @app.after_request
    def record_metrics(response):
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        attrs = {"endpoint": endpoint, "method": request.method,
                 "status": str(response.status_code), "color": APP_COLOR}
        requests_total.add(1, attrs)
        request_duration.record(time.perf_counter() - g.get("start", time.perf_counter()), attrs)
        return response

    @app.route("/")
    def index():
        try:
            visits = redis_client.incr("visits")
        except redis.RedisError as exc:
            log.error("No se puede conectar con Redis: %s", exc)
            return jsonify(error="Redis no disponible"), 503
        visits_total.add(1, {"color": APP_COLOR})
        log.info("Visita número %s", visits)
        return jsonify(
            message="Hola desde TechWave Solutions",
            visits=visits,
            version=APP_VERSION,
            color=APP_COLOR,
            hostname=socket.gethostname(),
        )

    @app.route("/health")
    def health():
        # esta vivo?
        return jsonify(status="ok", version=APP_VERSION, color=APP_COLOR)

    @app.route("/ready")
    def ready():
        # responde?
        try:
            redis_client.ping()
        except redis.RedisError as exc:
            log.error("Readiness fallida, Redis no responde: %s", exc)
            return jsonify(status="not ready"), 503
        return jsonify(status="ready")

    @app.route("/error")
    def error():
        # alertas
        log.error("Error simulado para probar las alertas")
        return jsonify(error="Error simulado"), 500

    return app


app = create_app()

