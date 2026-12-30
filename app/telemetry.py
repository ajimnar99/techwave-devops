"""Configuración de OpenTelemetry"""
import os
import socket

def setup_telemetry(app):
    if os.getenv("OTEL_SDK_DISABLED", "false").lower() == "true":
        return
    
    from opentelemetry import metrics, trace
    from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.flask import FlaskInstrumentor
    from opentelemetry.instrumentation.redis import RedisInstrumentor
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    
    
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")

    # Atributos que identifican quién envía los datos
    resource = Resource.create({
        "service.name": os.getenv("OTEL_SERVICE_NAME", "techwave-app"),
        "service.version": os.getenv("APP_VERSION", "dev"),
        "service.instance.id": socket.gethostname(),
    })
    
    
    # Trazas: se agrupan en lotes y se envían al collector
    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True))
    )
    trace.set_tracer_provider(tracer_provider)
    
    
    
    # Métricas: se envían al collector cada 15 segundos
    reader = PeriodicExportingMetricReader(
        OTLPMetricExporter(endpoint=endpoint, insecure=True),
        export_interval_millis=15000,
    )
    metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader]))
    
    
    # Instrumentación automática: cada petición HTTP y cada comando Redis genera un span
    FlaskInstrumentor().instrument_app(app, excluded_urls="health,ready")
    RedisInstrumentor().instrument()
