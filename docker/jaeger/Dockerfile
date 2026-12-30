# Imagen personalizada de Jaeger v2 (all-in-one, almacenamiento en memoria)
FROM cr.jaegertracing.io/jaegertracing/jaeger:2.21.0

# Por defecto Jaeger solo escucha en localhost; así acepta trazas desde otros pods
ENV JAEGER_LISTEN_HOST=0.0.0.0

EXPOSE 16686 4317
