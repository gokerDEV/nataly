"""Reference tolerance and reproducible angular residual report."""

import math
from collections import defaultdict
from typing import Any

REFERENCE_TOLERANCE_ARCSEC = 0.6
REFERENCE_TOLERANCE_DEG = REFERENCE_TOLERANCE_ARCSEC / 3600


def report() -> dict[str, Any]:
    """Compare only values actually present in the two rounded reference tables."""
    from nataly import NatalChart
    from nataly.models import parse_dms_to_decimal, parse_longitude_to_decimal
    from . import references, references_2

    samples: dict[str, list[tuple[float, str]]] = defaultdict(list)

    def record(key: str, actual: float, expected: float, label: str) -> None:
        error = abs(actual - expected)
        if key in ("longitude", "house_cusp"):
            error = min(error, 360 - error)
        samples[key].append((error * 3600, label))

    for index, ref in enumerate((references, references_2), start=1):
        lon, lat = ref.BIRTH_LOCATION_DETAILED
        chart = NatalChart("Reference", ref.BIRTH_DATE, lat, lon)
        for name, expected in ref.PLANETS.items():
            body = chart.bodies_dict[name]
            for field in ("longitude", "latitude", "declination", "speed"):
                value = (
                    parse_longitude_to_decimal(expected[field], expected["sign"])
                    if field == "longitude"
                    else parse_dms_to_decimal(expected[field])
                )
                record(field, getattr(body, field), value, f"reference {index}: {name}")
        for number, expected in ref.HOUSES.items():
            house = chart.houses[number - 1]
            record(
                "house_cusp",
                house.cusp_longitude,
                parse_longitude_to_decimal(expected["longitude"], expected["sign"]),
                f"reference {index}: house {number}",
            )
            record(
                "house_declination",
                house.declination,
                parse_dms_to_decimal(expected["declination"]),
                f"reference {index}: house {number}",
            )
    return {
        field: {
            "count": len(values),
            "max_error": max(values)[0],
            "max_error_at": max(values)[1],
            "rmse": math.sqrt(sum(error**2 for error, _ in values) / len(values)),
            "unit": "arcsec/day" if field == "speed" else "arcsec",
        }
        for field, values in samples.items()
    }


if __name__ == "__main__":
    import json

    print(json.dumps(report(), indent=2))
