# Gunicorn configuration for Django WSGI deployment behind reverse proxies.
import os

exec_type = os.getenv("DJANGO_EXECUTABLE_TYPE", "release").lower()
is_dev = exec_type in ("dev", "development")

# Match the container port exposed in compose.yaml (8080).
bind = os.getenv("GUNICORN_BIND", "0.0.0.0:8080")
chdir = os.getenv("GUNICORN_CHDIR", "/opt/app")
wsgi_app = os.getenv("GUNICORN_WSGI_APP", "config.wsgi:application")

# Use fewer workers/threads in development to reduce memory and reload overhead.
default_workers = "1" if is_dev else "2"
default_threads = "1" if is_dev else "2"
workers = int(os.getenv("GUNICORN_WORKERS", default_workers))
worker_class = os.getenv("GUNICORN_WORKER_CLASS", "gthread")
threads = int(os.getenv("GUNICORN_THREADS", default_threads))

# Auto-reload on code changes only when running in development mode.
reload = os.getenv("GUNICORN_RELOAD", "true" if is_dev else "false").lower() in ("1", "true", "yes", "on")

# Keep worker timeout at or above Nginx proxy_read_timeout (90s).
timeout = int(os.getenv("GUNICORN_TIMEOUT", "90"))
graceful_timeout = int(os.getenv("GUNICORN_GRACEFUL_TIMEOUT", "30"))
# Exceed Nginx upstream keepalive reuse timing to reduce premature close races.
keepalive = int(os.getenv("GUNICORN_KEEPALIVE", "5"))

accesslog = None
errorlog = "-"
loglevel = os.getenv("GUNICORN_LOGLEVEL", "debug" if is_dev else "info")
