"""The logging contract of lab-06/LOGGING.md. app.py uses setup() and event() only."""
import json
import logging
import re
import sys
import traceback
import uuid
from datetime import datetime, timezone

from flask import g, has_request_context

SERVICE = "catshop"
REQUEST_ID_RE = re.compile(r"[A-Za-z0-9._-]{1,64}")
EXC_INFO_MAX = 4000

_env = "local"
_log = logging.getLogger(SERVICE)


class JsonFormatter(logging.Formatter):
    def format(self, record):
        line = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "message": record.getMessage(),
            "service": SERVICE,
            "env": _env,
        }
        if has_request_context() and "request_id" in g:
            line["request_id"] = g.request_id
        line["details"] = getattr(record, "details", {})
        return json.dumps(line, separators=(",", ":"), default=str)


def setup(env, level):
    global _env
    _env = env
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.WARNING, handlers=[handler], force=True)
    # werkzeug sets itself to INFO if left alone, and its access line has the raw path.
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    _log.setLevel(level.upper())


def event(level, message, **details):
    _log.log(level, message, extra={"details": details})


def request_id(incoming):
    """Client-controlled and logged on every line, so only a plain token is kept."""
    return incoming if REQUEST_ID_RE.fullmatch(incoming or "") else uuid.uuid4().hex


def exc_tail(exc):
    """Capped, keeping the tail: the head of a chained traceback may embed the input."""
    return "".join(traceback.format_exception(exc))[-EXC_INFO_MAX:]
