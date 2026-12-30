# Imagen de la aplicación. 
# ---------- Etapa 1: instalar dependencias ----------
FROM python:3.13-slim AS builder
WORKDIR /build
COPY app/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# ---------- Etapa 2: imagen final ligera ----------
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
# Usuario sin privilegios (nunca ejecutar como root)
RUN groupadd --system --gid 10001 app && \
    useradd --system --uid 10001 --gid app --no-create-home app

WORKDIR /app
# Solo copiamos las dependencias ya instaladas y el código (sin compiladores ni caché)
COPY --from=builder /install /usr/local
COPY app/app.py app/telemetry.py ./

USER 10001
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health', timeout=2)"]
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "app:app"]
