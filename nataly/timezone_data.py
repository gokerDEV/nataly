# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Install the separately licensed timezone boundary database."""

import hashlib
import json
import sqlite3
import tempfile
import urllib.request
import zipfile
from contextlib import closing
from pathlib import Path
from struct import pack
from typing import Any, Optional

from .timezone import timezone_data_path

BOUNDARY_VERSION = "2026f-1970"
SOURCE = (
    "https://github.com/evansiroky/timezone-boundary-builder/"
    "releases/download/2026f/timezones-1970.geojson.zip"
)
SHA256 = "68e52c459f6d5c71566a92e7a451680ca4ce2ac026953c4e5dc6b2411a3b717f"
ATTRIBUTION = (
    "Timezone Boundary Builder (https://github.com/evansiroky/timezone-boundary-builder), "
    "© OpenStreetMap contributors (https://www.openstreetmap.org/copyright). "
    "Database licensed under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/)."
)


def _encode_ring(ring: list[list[float]]) -> tuple[float, float, float, float, bytes]:
    if len(ring) < 4 or ring[0] != ring[-1]:
        raise ValueError("Invalid GeoJSON polygon ring.")
    xs, ys = zip(*[(p[0], p[1]) for p in ring])
    return min(xs), max(xs), min(ys), max(ys), b"".join(pack("<dd", x, y) for x, y in zip(xs, ys))


def build_database(geojson: dict[str, Any], output: Path, version: str) -> None:
    """Convert a GeoJSON FeatureCollection to a local, lossless binary SQLite database."""
    if geojson.get("type") != "FeatureCollection":
        raise ValueError("Expected a GeoJSON FeatureCollection.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        target = Path(temp) / "timezones.sqlite3"
        with closing(sqlite3.connect(target)) as conn:
            conn.executescript("""
                CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE polygons (
                    id INTEGER PRIMARY KEY, tzid TEXT NOT NULL, min_x REAL, max_x REAL,
                    min_y REAL, max_y REAL, exterior BLOB NOT NULL
                );
                CREATE TABLE holes (
                    polygon_id INTEGER NOT NULL, min_x REAL, max_x REAL,
                    min_y REAL, max_y REAL, ring BLOB NOT NULL
                );
                CREATE INDEX holes_polygon_idx ON holes(polygon_id);
                """)
            conn.executemany(
                "INSERT INTO metadata VALUES (?, ?)",
                [("version", version), ("source", SOURCE), ("attribution", ATTRIBUTION)],
            )
            for feature in geojson["features"]:
                zone = feature["properties"]["tzid"]
                geometry = feature["geometry"]
                if geometry["type"] == "Polygon":
                    polygons = [geometry["coordinates"]]
                elif geometry["type"] == "MultiPolygon":
                    polygons = geometry["coordinates"]
                else:
                    raise ValueError("Unsupported timezone geometry type.")
                for polygon in polygons:
                    cursor = conn.execute(
                        "INSERT INTO polygons(tzid,min_x,max_x,min_y,max_y,exterior) "
                        "VALUES (?,?,?,?,?,?)",
                        (zone, *_encode_ring(polygon[0])),
                    )
                    conn.executemany(
                        "INSERT INTO holes VALUES (?,?,?,?,?,?)",
                        [(cursor.lastrowid, *_encode_ring(ring)) for ring in polygon[1:]],
                    )
            if not conn.execute("SELECT 1 FROM polygons LIMIT 1").fetchone():
                raise ValueError("Timezone boundary archive contains no polygons.")
            conn.commit()
        target.replace(output)


def install_timezone_data(archive: Optional[Path] = None, output: Optional[Path] = None) -> Path:
    """Explicitly download or install the pinned, SHA-256-verified upstream archive."""
    target = output or timezone_data_path()
    with tempfile.TemporaryDirectory() as temp:
        if archive is None:
            archive = Path(temp) / "boundaries.zip"
            with urllib.request.urlopen(SOURCE, timeout=60) as response, archive.open("wb") as f:
                while chunk := response.read(1024 * 1024):
                    f.write(chunk)
        digest = hashlib.sha256()
        with archive.open("rb") as f:
            while chunk := f.read(1024 * 1024):
                digest.update(chunk)
        if digest.hexdigest() != SHA256:
            raise ValueError("Timezone archive SHA-256 mismatch.")
        with zipfile.ZipFile(archive) as zipped:
            members = [
                name
                for name in zipped.namelist()
                if name.endswith((".json", ".geojson")) and not name.startswith("__MACOSX/")
            ]
            if len(members) != 1:
                raise ValueError("Expected one GeoJSON file in timezone archive.")
            with zipped.open(members[0]) as data:
                geojson = json.load(data)
        build_database(geojson, target, BOUNDARY_VERSION)
    return target
