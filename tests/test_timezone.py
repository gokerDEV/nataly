"""Civil-time, geometric lookup and local chart tests with synthetic boundaries."""

import datetime as dt
import os
from pathlib import Path
from typing import Any

import pytest

from nataly import NatalChart, resolve_timezone, timezone_at
from nataly.timezone_data import build_database, install_timezone_data


@pytest.fixture()
def boundary_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # Synthetic geometry, not a claim about actual timezone boundaries.
    regions: dict[str, Any] = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"tzid": "Europe/Istanbul"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [
                        [[25, 35], [45, 35], [45, 43], [25, 43], [25, 35]],
                        [[30, 36], [31, 36], [31, 37], [30, 37], [30, 36]],
                    ],
                },
            },
            {
                "type": "Feature",
                "properties": {"tzid": "America/New_York"},
                "geometry": {
                    "type": "MultiPolygon",
                    "coordinates": [
                        [[[-80, 35], [-70, 35], [-70, 45], [-80, 45], [-80, 35]]],
                        [[[-65, 40], [-64, 40], [-64, 41], [-65, 41], [-65, 40]]],
                    ],
                },
            },
        ],
    }
    path = tmp_path / "zones.sqlite3"
    build_database(regions, path, "test")
    monkeypatch.setenv("NATALY_TIMEZONE_DATA", str(path))
    return path


def test_auto_historical_offset(boundary_data: Path) -> None:
    assert timezone_at(41.666, 26.555, boundary_data) == ("Europe/Istanbul", "test")
    winter = resolve_timezone("1990-02-27T09:15", lat=41.666, lon=26.555)
    summer = resolve_timezone("1990-07-01T09:15", lat=41.666, lon=26.555)
    assert winter.datetime_utc == dt.datetime(1990, 2, 27, 7, 15, tzinfo=dt.timezone.utc)
    assert summer.offset_seconds == 10800
    assert winter.boundary_version == "test"
    assert winter.warnings


def test_lookup_holes_boundaries_and_validation(boundary_data: Path) -> None:
    assert timezone_at(40.5, -64.5) == ("America/New_York", "test")
    for lat, lon in [(36.5, 30.5), (35, 28), (0, 0)]:
        with pytest.raises(ValueError, match="unambiguous"):
            timezone_at(lat, lon)
    with pytest.raises(ValueError, match="Latitude"):
        timezone_at(100, 0)
    with pytest.raises(ValueError, match="Longitude"):
        timezone_at(0, float("nan"))


def test_missing_boundary_data(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="timezone-data install"):
        timezone_at(41.666, 26.555, tmp_path / "missing")


def test_fold_and_gap() -> None:
    with pytest.raises(ValueError, match="Ambiguous"):
        resolve_timezone("2024-11-03T01:30", "America/New_York")
    a = resolve_timezone("2024-11-03T01:30", "America/New_York", fold=0)
    b = resolve_timezone("2024-11-03T01:30", "America/New_York", fold=1)
    assert (b.datetime_utc - a.datetime_utc).total_seconds() == 3600
    with pytest.raises(ValueError, match="Nonexistent"):
        resolve_timezone("2024-03-10T02:30", "America/New_York")
    with pytest.raises(ValueError, match="Unknown"):
        resolve_timezone("2024-01-01T00:00", "Invalid/Timezone")


def test_explicit_offset_and_chart(boundary_data: Path) -> None:
    kathmandu = resolve_timezone("2024-01-01T00:00", "+05:45")
    assert kathmandu.offset_seconds == 20700
    with pytest.raises(ValueError, match="Invalid UTC offset"):
        resolve_timezone("2024-01-01T00:00", "+02:99")
    local = NatalChart.from_local("Example", "1990-02-27T09:15", 38.42, 27.15)
    utc = NatalChart("Example", local.datetime_utc, 38.42, 27.15)
    assert local.bodies_dict == utc.bodies_dict
    assert local.timezone_resolution is not None


def test_bad_archive_rejected(tmp_path: Path) -> None:
    archive = tmp_path / "bad.zip"
    archive.write_bytes(b"bad")
    with pytest.raises(ValueError, match="SHA-256"):
        install_timezone_data(archive, tmp_path / "db")


@pytest.mark.skipif(
    not os.environ.get("NATALY_TEST_REAL_BOUNDARIES"),
    reason="Requires installed upstream timezone boundary dataset",
)
def test_real_boundaries() -> None:
    for lat, lon, zone in [
        (41.666, 26.555, "Europe/Istanbul"),
        (40.7128, -74.006, "America/New_York"),
        (27.7172, 85.324, "Asia/Kathmandu"),
    ]:
        assert timezone_at(lat, lon)[0] == zone
