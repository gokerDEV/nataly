# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Offline coordinate lookup and historical civil-time resolution."""

import datetime as dt
import math
import os
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from struct import iter_unpack
from typing import Optional
from zoneinfo import TZPATH, ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class TimezoneResolution:
    timezone: str
    local_datetime: str
    datetime_utc: dt.datetime
    offset_seconds: int
    fold: int
    tzdb_version: Optional[str]
    boundary_version: Optional[str]
    warnings: tuple[str, ...]


def timezone_data_path() -> Path:
    configured = os.environ.get("NATALY_TIMEZONE_DATA")
    if configured:
        return Path(configured).expanduser()
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / (
        "nataly/timezones.sqlite3"
    )


def validate_coordinates(lat: float, lon: float) -> None:
    if not (math.isfinite(lat) and -90 <= lat <= 90):
        raise ValueError("Latitude must be finite and between -90 and 90.")
    if not (math.isfinite(lon) and -180 <= lon <= 180):
        raise ValueError("Longitude must be finite and between -180 and 180.")


def _ring_contains(blob: bytes, x: float, y: float) -> int:
    """Return 0 outside, 1 inside, 2 on an edge."""
    inside = False
    points = iter_unpack("<dd", blob)
    first = previous = next(points)
    for current in points:
        ax, ay = previous
        bx, by = current
        if (
            min(ax, bx) <= x <= max(ax, bx)
            and min(ay, by) <= y <= max(ay, by)
            and abs((bx - ax) * (y - ay) - (by - ay) * (x - ax)) < 1e-12
        ):
            return 2
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            inside = not inside
        previous = current
    if previous != first:
        raise ValueError("Timezone dataset contains an unclosed ring.")
    return int(inside)


def timezone_at(lat: float, lon: float, data_path: Optional[Path] = None) -> tuple[str, str]:
    """Resolve a current boundary to an IANA zone; never guess on gaps or overlaps."""
    validate_coordinates(lat, lon)
    path = data_path or timezone_data_path()
    if not path.is_file():
        raise ValueError(
            "Timezone boundary data is missing; run 'nataly timezone-data install' "
            "or provide an explicit IANA timezone/UTC offset."
        )
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            version_row = conn.execute("SELECT value FROM metadata WHERE key='version'").fetchone()
            if version_row is None:
                raise ValueError("Timezone dataset has no version.")
            matches: set[str] = set()
            edge = False
            # RFC 7946 polygons at the antimeridian are split. Query both representations.
            for x in ({-180.0, 180.0} if abs(lon) == 180 else {lon}):
                candidates = conn.execute(
                    "SELECT id, tzid, exterior FROM polygons "
                    "WHERE min_x<=? AND max_x>=? AND min_y<=? AND max_y>=?",
                    (x, x, lat, lat),
                )
                for polygon_id, zone, exterior in candidates:
                    outer = _ring_contains(exterior, x, lat)
                    if not outer:
                        continue
                    holes = conn.execute(
                        "SELECT ring FROM holes WHERE polygon_id=? "
                        "AND min_x<=? AND max_x>=? AND min_y<=? AND max_y>=?",
                        (polygon_id, x, x, lat, lat),
                    )
                    states = [_ring_contains(ring, x, lat) for (ring,) in holes]
                    if 1 in states:
                        continue
                    edge |= outer == 2 or 2 in states
                    matches.add(zone)
            if len(matches) != 1 or edge:
                raise ValueError(
                    "No unambiguous timezone at these coordinates; "
                    "provide an explicit IANA timezone or UTC offset."
                )
            return next(iter(matches)), str(version_row[0])
    except sqlite3.Error as exc:
        raise ValueError("Cannot read timezone boundary data; reinstall the dataset.") from exc


def _tzdb_version() -> Optional[str]:
    for directory in TZPATH:
        for name in ("tzdata.zi", "+VERSION"):
            try:
                first = (Path(directory) / name).read_text().splitlines()[0]
                match = re.search(r"\b(\d{4}[a-z]+)\b", first)
                if match:
                    return match.group(1)
            except (OSError, IndexError):
                continue
    return None


def resolve_timezone(
    local_datetime: str,
    timezone: str = "auto",
    *,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    fold: Optional[int] = None,
    data_path: Optional[Path] = None,
) -> TimezoneResolution:
    """Resolve an ISO local time, rejecting nonexistent or ambiguous wall times."""
    if not isinstance(local_datetime, str) or not re.match(
        r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", local_datetime
    ):
        raise ValueError("Invalid datetime string; use YYYY-MM-DDTHH:MM[:SS].")
    if fold not in (None, 0, 1):
        raise ValueError("fold must be 0 or 1.")
    try:
        local = dt.datetime.fromisoformat(
            local_datetime[:-1] + "+00:00" if local_datetime.endswith("Z") else local_datetime
        )
    except ValueError as exc:
        raise ValueError("Invalid datetime string; use YYYY-MM-DDTHH:MM[:SS].") from exc
    if local.tzinfo is not None:
        raise ValueError("Local datetime must not contain an offset; specify timezone separately.")
    boundary_version = None
    warnings: list[str] = []
    if timezone == "auto":
        if lat is None or lon is None:
            raise ValueError("Automatic timezone resolution requires latitude and longitude.")
        timezone, boundary_version = timezone_at(lat, lon, data_path)
    if timezone in ("Z", "UTC") or re.fullmatch(r"[+-]\d{2}:\d{2}", timezone):
        if timezone in ("Z", "UTC"):
            offset = dt.timedelta()
        else:
            hours, minutes = map(int, timezone[1:].split(":"))
            if hours > 23 or minutes > 59:
                raise ValueError("Invalid UTC offset.")
            offset = dt.timedelta(hours=hours, minutes=minutes)
            if timezone.startswith("-"):
                offset = -offset
        fixed = local.replace(tzinfo=dt.timezone(offset))
        return TimezoneResolution(
            timezone,
            local.isoformat(),
            fixed.astimezone(dt.timezone.utc),
            int(offset.total_seconds()),
            0,
            None,
            boundary_version,
            tuple(warnings),
        )
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"Unknown IANA timezone: {timezone}; check system tzdata.") from exc
    candidates = {}
    for f in (0, 1):
        aware = local.replace(tzinfo=zone, fold=f)
        utc = aware.astimezone(dt.timezone.utc)
        if utc.astimezone(zone).replace(tzinfo=None) == local:
            candidates[f] = aware
    if not candidates:
        raise ValueError(
            "Nonexistent local datetime (clock transition). Specify an explicit offset."
        )
    if len({a.utcoffset() for a in candidates.values()}) > 1 and fold is None:
        raise ValueError("Ambiguous local datetime; specify fold=0 or fold=1.")
    resolved = candidates.get(fold if fold is not None else 0)
    if resolved is None:
        raise ValueError("Invalid fold for local datetime.")
    resolved_offset = resolved.utcoffset()
    assert resolved_offset is not None
    if local.year < 1970:
        warnings.append("Pre-1970 historical timezone data may be incomplete.")
    if boundary_version:
        warnings.append("Geographic boundaries are modern; historical boundaries may differ.")
    return TimezoneResolution(
        timezone,
        local.isoformat(),
        resolved.astimezone(dt.timezone.utc),
        int(resolved_offset.total_seconds()),
        resolved.fold,
        _tzdb_version(),
        boundary_version,
        tuple(warnings),
    )
