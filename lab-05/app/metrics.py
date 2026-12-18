"""Prometheus metrics. Labels are bounded: `route` is a template or "unmatched",
`status` is a response code. Never a raw path, never a request id."""
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# Tiny ms-scale responses live at the bottom; 1 s is already an outage.
BUCKETS = (0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1)

REQUESTS = Counter("app_requests_total", "Requests served", ["route", "status"])
ERRORS = Counter("app_errors_total", "Responses with a 5xx status", ["route"])
LATENCY = Histogram("app_request_seconds", "Request latency", ["route"], buckets=BUCKETS)


def observe(route, status, seconds):
    REQUESTS.labels(route, str(status)).inc()
    LATENCY.labels(route).observe(seconds)
    if status >= 500:
        ERRORS.labels(route).inc()


def render():
    return generate_latest(), CONTENT_TYPE_LATEST
