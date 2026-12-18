"""
Marsik's spaceship shop, now with more than one of it.

Lab 4 ran this somewhere. Lab 5 runs it TWICE, in two environments, from one
image, and the only difference between the two is what the environment handed
it. So this file's job is to make that difference visible:

    /health    nothing            is the process alive
    /ready     THE CONFIGURATION  a hash of what this copy was started with
    /whoami    WHICH COPY         the hostname answering
    /version   WHICH BYTES        the digest this image was deployed as
    /visits    OUR state          a counter, in this environment's own database
    /cats      the shop           the catalogue, with this environment's greeting

Settings live in config.py and logging in jsonlog.py (contract: lab-06/LOGGING.md).
"""
import logging
import socket
import time

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException
from werkzeug.serving import run_simple

from config import (
    APP_ENV,
    APP_SECRET,
    CAT_GREETING,
    CATS_PER_PAGE,
    COUNTER_FILE,
    DATABASE_URL,
    DB_RETRIES,
    GIT_SHA,
    IMAGE_DIGEST,
    INSTANCE_ID,
    LOG_LEVEL,
    PORT,
    config_hash,
    fingerprint,
)

import jsonlog
from jsonlog import event
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

jsonlog.setup(APP_ENV, LOG_LEVEL)

# Labels are bounded: `route` is a template or "unmatched", `status` is a response
# code. Never a raw path, never a request id.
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


CATALOGUE = [
    {"sku": "cat-001", "name": "Marsik", "price": 42.0},
    {"sku": "cat-002", "name": "Sirko", "price": 37.5},
    {"sku": "cat-003", "name": "Barsik", "price": 55.0},
    {"sku": "cat-004", "name": "Murchyk", "price": 29.0},
    {"sku": "cat-005", "name": "Lapka", "price": 61.0},
]


# ── storage ──────────────────────────────────────────────────────────────────
def _db():
    import psycopg

    return psycopg.connect(DATABASE_URL, connect_timeout=3)


def init_db():
    """The database is a separate container and starts at its own pace."""
    for attempt in range(1, DB_RETRIES + 1):
        try:
            with _db() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS visits ("
                    "  id serial PRIMARY KEY, at timestamptz DEFAULT now())"
                )
            event(logging.INFO, "db_ready", attempts=attempt)
            return True
        except Exception as exc:  # noqa: BLE001 — any driver error means "not yet"
            # Never str(exc): a driver message can carry the connection string.
            event(
                logging.WARNING,
                "db_not_ready",
                attempt=attempt,
                max_attempts=DB_RETRIES,
                exception_type=type(exc).__name__,
            )
            time.sleep(1)
    event(logging.ERROR, "db_gave_up", max_attempts=DB_RETRIES)
    return False


def bump_db():
    with _db() as conn:
        conn.execute("INSERT INTO visits DEFAULT VALUES")
        return conn.execute("SELECT count(*) FROM visits").fetchone()[0]


def bump_file():
    COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    n = int(COUNTER_FILE.read_text().strip() or 0) if COUNTER_FILE.exists() else 0
    n += 1
    COUNTER_FILE.write_text(str(n))
    return n


# ── request hooks ────────────────────────────────────────────────────────────
QUIET_ROUTES = {"/health", "/metrics"}


@app.before_request
def start_request():
    g.request_id = jsonlog.request_id(request.headers.get("X-Request-ID"))
    g.started = time.perf_counter()


@app.errorhandler(Exception)
def on_exception(exc):
    # HTTPException must pass through, or every 404 becomes a 500.
    if isinstance(exc, HTTPException):
        return exc
    g.exc_type = type(exc).__name__
    g.exc_info = jsonlog.exc_tail(exc)
    return jsonify(error="internal error", request_id=g.request_id), 500


@app.after_request
def finish_request(response):
    response.headers["X-Request-ID"] = g.request_id
    rule = request.url_rule.rule if request.url_rule else None
    if rule in QUIET_ROUTES:
        return response
    route = rule or "unmatched"
    seconds = time.perf_counter() - g.started
    observe(route, response.status_code, seconds)
    details = {
        "method": request.method,
        "route": route,
        "status": response.status_code,
        "duration_ms": round(seconds * 1000, 2),
    }
    if response.status_code >= 500:
        if "exc_type" in g:
            details["exception_type"] = g.exc_type
            details["exc_info"] = g.exc_info
        event(logging.ERROR, "request_failed", **details)
    elif response.status_code >= 400:
        event(logging.WARNING, "request_rejected", **details)
    else:
        event(logging.INFO, "request_completed", **details)
    return response


# ── routes ───────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    """Liveness. Says nothing about the database, on purpose."""
    return "ok\n"


@app.get("/metrics")
def metrics_endpoint():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.get("/ready")
def ready():
    """Readiness, and the evidence that this environment is its own environment.

    `config` is the hash; `secret` and `database` are fingerprints. Nothing here
    is a secret, and all of it is comparable between two running copies.
    """
    body = {
        "env": APP_ENV,
        "config": config_hash(),
        "greeting": CAT_GREETING,
        "log_level": LOG_LEVEL,
        "cats_per_page": CATS_PER_PAGE,
        "secret": fingerprint(APP_SECRET),
        "database": fingerprint(DATABASE_URL),
        "store": "postgres" if DATABASE_URL else "file",
    }
    try:
        if DATABASE_URL:
            with _db() as conn:
                conn.execute("SELECT 1")
        return jsonify(ready=True, **body)
    except Exception as exc:  # noqa: BLE001
        return jsonify(ready=False, error=type(exc).__name__, **body), 503


@app.get("/whoami")
def whoami():
    """Which copy answered. With one replica this is noise; with two it is the lesson."""
    return jsonify(
        host=socket.gethostname(),
        env=APP_ENV,
        instance=INSTANCE_ID,
        forwarded_for=request.headers.get("X-Forwarded-For"),
        request_id=g.request_id,
    )


@app.get("/version")
def version():
    """Which bytes are running. The promotion check reads this."""
    return jsonify(sha=GIT_SHA, digest=IMAGE_DIGEST, env=APP_ENV)


@app.get("/visits")
def visits():
    """This environment's own state, in this environment's own database."""
    try:
        n = bump_db() if DATABASE_URL else bump_file()
        return jsonify(visits=n, store="postgres" if DATABASE_URL else "file", env=APP_ENV)
    except Exception as exc:  # noqa: BLE001
        event(logging.ERROR, "visits_failed", exception_type=type(exc).__name__)
        return jsonify(error=type(exc).__name__, store="postgres" if DATABASE_URL else "file"), 503


@app.get("/boom")
def boom():
    """A 500 on purpose, so the error path can be seen working."""
    raise RuntimeError("boom")


@app.get("/cats")
def cats():
    """The shop. Paged by a number the environment chose."""
    page = max(1, int(request.args.get("page", "1")))
    start = (page - 1) * CATS_PER_PAGE
    return jsonify(
        greeting=CAT_GREETING,
        env=APP_ENV,
        page=page,
        per_page=CATS_PER_PAGE,
        total=len(CATALOGUE),
        cats=CATALOGUE[start : start + CATS_PER_PAGE],
    )


if __name__ == "__main__":
    if DATABASE_URL:
        init_db()
    event(
        logging.INFO,
        "app_started",
        port=PORT,
        config=config_hash(),
        store="postgres" if DATABASE_URL else "file",
    )
    # Threaded, single process. One process is why a counter in memory is a
    # counter, which matters the moment lab 6 adds one.
    # Not app.run: its banner is plain text on a stdout that must be only JSON.
    run_simple("0.0.0.0", PORT, app, threaded=True)
