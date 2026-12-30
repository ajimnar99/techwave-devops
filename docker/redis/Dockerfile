# Imagen personalizada de Redis: imagen oficial Alpine + nuestra configuración endurecida
FROM redis:7.4-alpine

COPY redis.conf /usr/local/etc/redis/redis.conf

# La imagen oficial ya trae el usuario "redis" (UID 999); no ejecutamos como root
USER 999
EXPOSE 6379

# La contraseña llega por la variable REDIS_PASSWORD (Secret en Kubernetes).
# Si no está definida, el contenedor no arranca.
CMD ["sh", "-c", "exec redis-server /usr/local/etc/redis/redis.conf --requirepass \"${REDIS_PASSWORD:?REDIS_PASSWORD no definida}\""]
