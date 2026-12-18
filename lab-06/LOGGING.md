# Logging rules for catshop

The contract for every line `lab-05/app/app.py` writes. Code follows this file; if the two
disagree, one of them is a bug. Derived from the team's observability conventions (§2, §3),
trimmed to what a one-file Flask app needs.

## Rules

1. **stdout only, one JSON object per line.** No files, no plain-text lines, no stray `print`.
   Flask/werkzeug/psycopg output goes through the same formatter.
2. **A flat envelope and one `details` object.** Envelope keys, `snake_case`: `timestamp`
   (ISO-8601 UTC), `level`, `message`, `service`, `env`, and `request_id` when there is a request.
   **Every other field of an event goes inside `details`**, never at the top level.
3. **`message` is an event name, not a sentence.** Stable, lowercase, `snake_case`, from the
   registry below. Every variable goes in its own field, never into the message
   (`db_not_ready` + `attempt=3`, not `"db not ready (3/30)"`).
4. **`details` holds scalars**: `str`, `int`, `float`, `bool`, `None`. No nested objects, no
   request/response dumps. `details` is always present, `{}` when the event has no fields.
5. **One fixed level per event.** The outcome goes in a field, not in a runtime-chosen level.
   - INFO: lifecycle and every successful request (1xx/2xx/3xx)
   - WARN: expected but notable (4xx, a retry)
   - ERROR: unexpected failure (5xx), `details.exc_info` attached when an exception caused it
   - DEBUG: off by default; `LOG_LEVEL` decides
6. **One request line per request**, written in a hook that also runs for failed requests, so
   the failing ones are not the ones that go missing. Fields: `method`, `route` (the **template**, or `unmatched`, never the
   raw path), `status`, `duration_ms`. Every status class is logged, 2xx and 3xx included, only the
   event name and level differ. `/health` and `/metrics` are not logged: probes would drown
   every real request.
7. **Request id**: taken from `X-Request-ID` if it matches `[A-Za-z0-9._-]{1,64}`, otherwise
   invented (`uuid4().hex`). It is returned in the `X-Request-ID` response header and stamped on
   **every** line written while that request is being handled, including errors. A header that
   fails the pattern is replaced, not logged: the value is attacker-controlled and ends up in
   a log line.
8. **Never log**: query strings, raw paths, client IPs, headers, request/response bodies,
   `APP_SECRET`, `DATABASE_URL`, or `str(exc)`. A database error message can contain the
   connection string with its password. Log `exception_type` and a short fixed `reason`
   instead. Fingerprints (`fingerprint()`) are fine.
9. **Tracebacks only on ERROR**, rendered into one string field `details.exc_info`, capped at 4000
   characters keeping the **tail**.
10. **`request_id` is a log field, never a metric label.** Unbounded values belong in the line.
11. **Third-party loggers at WARNING.** The werkzeug access log is pinned off: it prints the raw
    path and client IP, which rule 8 forbids. Our own request line replaces it.

## Event registry

New events are added here in the same change that adds them to the code.

| message | level | `details` | where |
|---|---|---|---|
| `app_started` | INFO | `port`, `config`, `store` | `__main__` |
| `db_ready` | INFO | `attempts` | `init_db` |
| `db_not_ready` | WARN | `attempt`, `max_attempts`, `exception_type` | `init_db` |
| `db_gave_up` | ERROR | `max_attempts` | `init_db` |
| `request_completed` | INFO (1xx, 2xx, 3xx) | `method`, `route`, `status`, `duration_ms` | request hook |
| `request_rejected` | WARN (4xx) | `method`, `route`, `status`, `duration_ms` | request hook |
| `request_failed` | ERROR | `method`, `route`, `status`, `duration_ms`, and when an exception caused it `exception_type`, `exc_info` | request hook, 5xx |

`ready` and `visits` currently return `str(exc)[:200]` in the response body. That is a response,
not a log, but it has the same leak. Same fix: `exception_type` only.

## Deliberate deviations from the team conventions

- **A request id exists at all.** The conventions forbid a home-grown correlation header because
  they correlate by OpenTelemetry `trace_id`. This app has no tracer and the lab requires
  `X-Request-ID`, so the lab wins. If tracing is ever added, `trace_id` replaces it.
- **`message` instead of `event`**, because the lab names that key.
- **Lines outside a request** (startup, DB wait) have no `request_id`. The key is absent, not a
  placeholder.

Example, one request:

```json
{"timestamp":"2026-12-18T10:00:00.123Z","level":"INFO","message":"request_completed","service":"catshop","env":"prod","request_id":"3f9c...","details":{"method":"GET","route":"/cats","status":200,"duration_ms":1.8}}
```
