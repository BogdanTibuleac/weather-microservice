from datetime import datetime
from zoneinfo import ZoneInfo
import os

def local_now() -> datetime:
    """Return current local time (naive) based on configured TIMEZONE."""
    tz_name = os.getenv("TIMEZONE", "Europe/Bucharest")
    tz = ZoneInfo(tz_name)
    return datetime.now(tz).replace(tzinfo=None)
