"""Settings, read from the environment. Everything has a default that makes the demo run."""
import os
from pathlib import Path

BASE = Path(__file__).resolve().parent

DB_PATH = Path(os.environ.get("BRAIN_DB", BASE / "demo.db"))
AUDIT_PATH = Path(os.environ.get("BRAIN_AUDIT_LOG", BASE.parent / "audit.jsonl"))

# The address people's laptops reach the server at. The install script is filled in with it.
PUBLIC_URL = os.environ.get("BRAIN_PUBLIC_URL", "http://localhost:8000")

# Who may call. A verified identity whose e-mail is outside this domain is refused.
EMAIL_DOMAIN = os.environ.get("BRAIN_EMAIL_DOMAIN", "acme.example")

# DEMO ONLY: fixed tokens instead of a real sign-in. "token=email,token=email".
# Replace server/identity.py with your identity provider before anyone but you connects.
DEV_TOKENS = dict(
    pair.split("=", 1)
    for pair in os.environ.get("BRAIN_DEV_TOKENS", "dev-alice=alice@acme.example").split(",")
    if "=" in pair
)

# The only tables warehouse_query may read. The raw table, which holds personal data, is not here.
ALLOWED_TABLES = {"enrollments_pii_free", "monthly_completion", "customers"}

# A result larger than this is refused, never cut short: half an answer reads like a whole one.
MAX_ROWS = int(os.environ.get("BRAIN_MAX_ROWS", "2000"))
