import os
import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

logger = logging.getLogger(__name__)

def local_now() -> datetime:
    """Return current local time (naive) based on configured TIMEZONE."""
    tz_name = os.getenv("TIMEZONE", "Europe/Bucharest")
    tz = ZoneInfo(tz_name)
    return datetime.now(tz).replace(tzinfo=None)

def to_naive_utc(dt: datetime | None) -> datetime | None:
    """Convert any datetime to naive UTC (tzinfo=None)."""
    if dt is None:
        return None
    if dt.tzinfo:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt

def to_naive_utc_from_iso(iso_str: str) -> datetime:
    """
    Parse an ISO 8601 string (supports trailing 'Z') and return a naive UTC datetime.
    Examples: '2025-11-20T09:14:05.736Z', '2025-11-20T09:14:05+00:00'
    """
    if not iso_str:
        raise ValueError("Empty datetime string")

    # Normalize 'Z' to explicit +00:00 so fromisoformat can parse it
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    # Convert to UTC and drop tzinfo → naive UTC
    return dt.astimezone(timezone.utc).replace(tzinfo=None)

def normalize_and_validate_range(
    start_time: datetime | None,
    end_time: datetime | None
) -> tuple[datetime | None, datetime | None]:
    """Normalize and validate start/end times as naive UTC."""
    start, end = to_naive_utc(start_time), to_naive_utc(end_time)
    if start and end and start >= end:
        msg = f"Invalid time range: start_time ({start}) must be earlier than end_time ({end})"
        logger.warning(msg)
        raise ValueError(msg)
    return start, end

def _normalize_timestamp(value):
    """Convert any timestamp (string or datetime) to naive UTC."""
    if isinstance(value, str):
        return to_naive_utc_from_iso(value)
    if value.tzinfo:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value

