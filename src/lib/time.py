"""Canonical UTC timestamp helpers. All DDB datetimes use `%Y-%m-%dT%H:%M:%S.%f+0000` — pynamodb requires literal `+0000`."""

from datetime import datetime, timezone

from pynamodb.attributes import UTCDateTimeAttribute

UTC_DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%f+0000"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime(UTC_DATETIME_FORMAT)


def to_iso(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime(UTC_DATETIME_FORMAT)


def parse_iso(value: str) -> datetime:
    """Parse canonical form plus `Z` and `+00:00` variants; returns tz-aware UTC (see docs/implementation-notes.md)."""
    s = value.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+0000"
    elif s.endswith("+00:00"):
        s = s[:-6] + "+0000"
    if "." not in s.split("T", 1)[-1]:
        s = s[:-5] + ".000000" + s[-5:]
    return datetime.strptime(s, UTC_DATETIME_FORMAT).replace(tzinfo=timezone.utc)


def normalize_iso(value: str) -> str:
    return to_iso(parse_iso(value))


class FlexibleUTCDateTimeAttribute(UTCDateTimeAttribute):
    """Reads pynamodb's strict `+0000` format and ISO 8601 variants; writes emit strict form."""

    def deserialize(self, value: str) -> datetime:
        try:
            return super().deserialize(value)
        except ValueError:
            return parse_iso(value)
