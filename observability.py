import json
import logging
import time

from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# Metrics: numbers that Prometheus will collect
REQUESTS = Counter("linkpulse_requests_total", "Requests", ["path", "status"])
LATENCY = Histogram("linkpulse_request_seconds", "Response time", ["path"])
LINKS = Counter("linkpulse_links_total", "Links analysed", ["verdict"])

# Logs: one JSON line per request
log = logging.getLogger("linkpulse")
log.addHandler(logging.StreamHandler())
log.setLevel(logging.INFO)


def record(request, status, seconds):
    route = request.scope.get("route")
    path = route.path if route else "unknown"
    REQUESTS.labels(path, status).inc()
    LATENCY.labels(path).observe(seconds)
    level = "ERROR" if status >= 500 else "WARNING" if status >= 400 else "INFO"
    log.info(json.dumps({
        "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "level": level,
        "method": request.method,
        "path": request.url.path,
        "status": status,
        "duration_ms": round(seconds * 1000, 2),
    }))


def setup(app):
    # Runs around every request
    @app.middleware("http")
    async def observe(request, call_next):
        start = time.perf_counter()
        status = 500  # stays 500 if the code crashes
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            record(request, status, time.perf_counter() - start)

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)