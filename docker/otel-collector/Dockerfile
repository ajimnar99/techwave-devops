# Imagen personalizada del OpenTelemetry Collector: imagen oficial + nuestra configuración
FROM otel/opentelemetry-collector-contrib:0.164.0

# La imagen oficial lee la configuración de esta ruta por defecto
COPY config.yaml /etc/otelcol-contrib/config.yaml

# La imagen oficial ya se ejecuta con un usuario sin privilegios
EXPOSE 4317 4318 8889 13133
