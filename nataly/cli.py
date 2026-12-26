# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Versioned JSON command line interface for independently installed Nataly."""

import argparse
import datetime as dt
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Optional

import swisseph as swe

from . import __version__
from .chart import NatalChart
from .constants import ALL_BODY_NAMES
from .engine import AstroEngine
from .layout import ChartLayout
from .timezone import resolve_timezone, timezone_data_path
from .timezone_data import ATTRIBUTION, BOUNDARY_VERSION, install_timezone_data

SCHEMA_VERSION = "1"


def _json_default(value: Any) -> str:
    if isinstance(value, dt.datetime):
        return value.isoformat()
    raise TypeError(f"Cannot encode {type(value).__name__}")


def _emit(data: dict[str, Any]) -> None:
    print(json.dumps(data, default=_json_default, ensure_ascii=True, allow_nan=False))


def _chart(payload: dict[str, Any]) -> NatalChart:
    timestamp = payload.get("datetime")
    if not isinstance(timestamp, str):
        raise ValueError("datetime is required (ISO 8601).")
    lat, lon = float(payload["latitude"]), float(payload["longitude"])
    name = payload.get("person_name", "")
    options = {
        "house_system": payload.get("house_system", "P"),
        "orb_config": payload.get("orb_config"),
        "ephe_path": payload.get("ephe_path"),
    }
    parsed = dt.datetime.fromisoformat(
        timestamp[:-1] + "+00:00" if timestamp.endswith("Z") else timestamp
    )
    if parsed.tzinfo is not None:
        if payload.get("timezone") is not None or payload.get("fold") is not None:
            raise ValueError("Do not combine an ISO datetime offset with timezone or fold.")
        return NatalChart(name, parsed, lat, lon, **options)
    return NatalChart.from_local(
        name,
        timestamp,
        lat,
        lon,
        timezone=payload.get("timezone") or "auto",
        fold=payload.get("fold"),
        **options,
    )


def _chart_json(chart: NatalChart) -> dict[str, Any]:
    return {
        "person_name": chart.name,
        "datetime_utc": chart.datetime_utc.isoformat(),
        "latitude": chart.latitude,
        "longitude": chart.longitude,
        "house_system": chart.house_system,
        "timezone_resolution": (
            asdict(chart.timezone_resolution) if chart.timezone_resolution else None
        ),
        "bodies": {name: asdict(body) for name, body in chart.bodies_dict.items()},
        "missing_bodies": [name for name in ALL_BODY_NAMES if name not in chart.bodies_dict],
        "houses": [asdict(house) for house in chart.houses],
        "aspects": [asdict(aspect) for aspect in chart.aspects],
        "distributions": {
            key: {
                label: {"count": bucket["count"], "bodies": [b.name for b in bucket["bodies"]]}
                for label, bucket in getattr(chart, key + "_distribution").items()
            }
            for key in ("element", "modality", "polarity", "quadrant", "hemisphere")
        },
        "element_modality_matrix": {
            el: {
                mod: {"count": bucket["count"], "bodies": [b.name for b in bucket["bodies"]]}
                for mod, bucket in mods.items()
            }
            for el, mods in chart.element_modality_matrix.items()
        },
    }


def _payload(args: argparse.Namespace) -> dict[str, Any]:
    if args.stdin:
        if any(
            getattr(args, key, None) is not None
            for key in (
                "datetime",
                "latitude",
                "longitude",
                "timezone",
                "fold",
                "person_name",
                "house_system",
            )
        ):
            raise ValueError("--stdin cannot be combined with chart input flags.")
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object on stdin.")
        return data
    return {
        k: v
        for k, v in vars(args).items()
        if v is not None
        and k
        not in (
            "command",
            "stdin",
            "format",
        )
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nataly", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("chart", "positions", "aspects", "layout", "timezone"):
        p = sub.add_parser(command)
        p.add_argument("--stdin", action="store_true", help="Read a JSON object from stdin")
        p.add_argument("--datetime")
        p.add_argument("--lat", "--latitude", dest="latitude", type=float)
        p.add_argument("--lon", "--longitude", dest="longitude", type=float)
        p.add_argument("--timezone")
        p.add_argument("--fold", choices=(0, 1), type=int)
        p.add_argument("--format", choices=("json",), default="json")
        if command != "timezone":
            p.add_argument("--name", dest="person_name")
            p.add_argument("--house-system")
    transit = sub.add_parser("transit", help="Compare two charts from a JSON request")
    transit.add_argument("--stdin", action="store_true", required=True)
    sub.add_parser("info")
    data = sub.add_parser("timezone-data")
    data.add_argument("action", choices=("install",))
    data.add_argument("--archive", type=Path)
    data.add_argument("--output", type=Path)
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        command = args.command
        data: Any
        if command == "info":
            data = {
                "version": __version__,
                "engine": "swiss-ephemeris",
                "engine_version": swe.version,
                "license": "AGPL-3.0-or-later",
                "source": "https://github.com/gokerDEV/nataly",
                "timezone_data_path": str(timezone_data_path()),
                "timezone_data_installed": timezone_data_path().is_file(),
                "available_boundary_version": BOUNDARY_VERSION,
                "timezone_data_attribution": ATTRIBUTION,
            }
        elif command == "timezone-data":
            path = install_timezone_data(args.archive, args.output)
            data = {"path": str(path), "version": BOUNDARY_VERSION, "attribution": ATTRIBUTION}
        elif command == "transit":
            payload = _payload(args)
            natal = _chart(payload["natal"])
            transit = _chart(payload["transit"])
            engine = AstroEngine(
                orb_config=natal.orb_config,
                ephe_path=natal.ephe_path,
                house_system=natal.house_system,
            )
            aspects = engine.get_aspects(transit.bodies_dict, natal.bodies_dict)
            data = {
                "natal": _chart_json(natal),
                "transit": _chart_json(transit),
                "aspects": [asdict(a) for a in aspects],
                "layout": ChartLayout(natal, transit, aspects).get_data(),
            }
        else:
            payload = _payload(args)
            if command == "timezone":
                data = asdict(
                    resolve_timezone(
                        payload["datetime"],
                        payload.get("timezone") or "auto",
                        lat=payload.get("latitude"),
                        lon=payload.get("longitude"),
                        fold=payload.get("fold"),
                    )
                )
            else:
                chart = _chart(payload)
                if command == "chart":
                    data = _chart_json(chart)
                elif command == "positions":
                    data = {
                        "datetime_utc": chart.datetime_utc,
                        "bodies": {n: asdict(b) for n, b in chart.bodies_dict.items()},
                    }
                elif command == "aspects":
                    data = [asdict(a) for a in chart.aspects]
                else:
                    data = ChartLayout(chart).get_data()
        _emit({"schema_version": SCHEMA_VERSION, "data": data})
        return 0
    except (ValueError, KeyError, TypeError, OSError, swe.Error) as exc:
        # Keep machine-readable stdout separate from diagnostics.
        print(f"nataly: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
