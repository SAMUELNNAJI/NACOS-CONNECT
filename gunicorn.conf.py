# Gunicorn configuration for production VPS deployment
import multiprocessing

# Bind to a Unix socket — Nginx will proxy to this
bind = "unix:/run/gunicorn/nacos.sock"

# 2-4 workers per CPU core is the standard rule
workers = multiprocessing.cpu_count() * 2 + 1

# Use gthread worker so async I/O doesn't block (good for Django with WSGI)
worker_class = "gthread"
threads = 2

# Kill a worker if it takes longer than 120 seconds (prevents hangs on slow DB)
timeout = 120

# Keep connections alive for up to 5 seconds for keep-alive requests
keepalive = 5

# Log to stdout/stderr so systemd journal captures everything
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Forward the real client IP from Nginx's X-Forwarded-For header
forwarded_allow_ips = "*"

# Reload workers gracefully when code changes (disable in production, enable for deploys)
reload = False

# Prevent memory leaks — restart a worker after handling this many requests
max_requests = 1000
max_requests_jitter = 100
