"""Everything this copy was told by its environment. app.py never reads os.environ itself."""
import hashlib
import json
import os
import socket
from pathlib import Path

# Not in config_hash(): a name is not a configuration.
APP_ENV = os.environ.get("APP_ENV", "local")

# Plain settings, different per environment on purpose.
LOG_LEVEL = os.environ.get("LOG_LEVEL", "info")
CAT_GREETING = os.environ.get("CAT_GREETING", "meow")
CATS_PER_PAGE = int(os.environ.get("CATS_PER_PAGE", "3"))

# Secrets: never printed, only fingerprinted.
APP_SECRET = os.environ.get("APP_SECRET", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")

# Baked in at build time (--build-arg).
GIT_SHA = os.environ.get("GIT_SHA", "unknown")
# Set by the deployment: an image cannot know its own digest.
IMAGE_DIGEST = os.environ.get("IMAGE_DIGEST", "unknown")

DB_RETRIES = int(os.environ.get("DB_RETRIES", "30"))
COUNTER_FILE = Path(os.environ.get("COUNTER_FILE", "/tmp/visits.txt"))
INSTANCE_ID = os.environ.get("INSTANCE_ID", socket.gethostname())
PORT = int(os.environ.get("PORT", "8080"))


def fingerprint(value):
    """Comparable, not readable. Empty is "unset", not the hash of nothing."""
    if not value:
        return "unset"
    return hashlib.sha256(value.encode()).hexdigest()[:12]


def config_hash():
    """One comparable number for what the environment supplied. APP_ENV is not in it."""
    material = {
        "log_level": LOG_LEVEL,
        "cat_greeting": CAT_GREETING,
        "cats_per_page": CATS_PER_PAGE,
        "app_secret": fingerprint(APP_SECRET),
        "database": fingerprint(DATABASE_URL),
    }
    blob = json.dumps(material, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()[:16]
