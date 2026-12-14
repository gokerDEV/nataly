"""Pytest reference validation suite against astro.com reference chart 2 (Uskudar, 1997)."""

import pytest

from nataly import NatalChart, to_utc
from nataly.models import parse_dms_to_decimal, parse_longitude_to_decimal
from .references_2 import BIRTH_LOCATION_DETAILED, HOUSES, PLANETS


@pytest.fixture(scope="module")
def reference_chart_2() -> NatalChart:
    """Build the NatalChart corresponding to tests/references_2.py."""
    birth_dt_utc = to_utc("1997-03-28 18:00", "+02:00")
    lon, lat = BIRTH_LOCATION_DETAILED
    return NatalChart(
        person_name="Joe Doe",
        dt_utc=birth_dt_utc,
        lat=lat,
        lon=lon,
    )


def test_reference_2_planetary_positions_and_declinations(
    reference_chart_2: NatalChart,
) -> None:
    """Verify longitudes, houses, speeds, latitudes, and declinations against reference 2."""
    for planet_name, ref_data in PLANETS.items():
        assert planet_name in reference_chart_2.bodies_dict, f"Missing body: {planet_name}"
        lib_body = reference_chart_2.bodies_dict[planet_name]

        assert lib_body.sign.name == ref_data["sign"], f"{planet_name} sign mismatch"
        assert lib_body.house == ref_data["house"], f"{planet_name} house mismatch"

        ref_longitude = parse_longitude_to_decimal(ref_data["longitude"], ref_data.get("sign"))
        diff = abs(lib_body.longitude - ref_longitude)
        diff = min(diff, 360.0 - diff)
        assert diff < 0.001, f"{planet_name} longitude mismatch: {diff:.6f}°"

        ref_lat = parse_dms_to_decimal(ref_data["latitude"])
        assert (
            abs(lib_body.latitude - ref_lat) < 0.001
        ), f"{planet_name} latitude mismatch: {lib_body.latitude} vs {ref_lat}"

        ref_decl = parse_dms_to_decimal(ref_data["declination"])
        assert (
            abs(lib_body.declination - ref_decl) < 0.001
        ), f"{planet_name} declination mismatch: {lib_body.declination} vs {ref_decl}"

        ref_speed = parse_dms_to_decimal(ref_data["speed"])
        assert (
            abs(lib_body.speed - ref_speed) < 0.001
        ), f"{planet_name} speed mismatch: {lib_body.speed} vs {ref_speed}"


def test_reference_2_house_cusps_and_declinations(reference_chart_2: NatalChart) -> None:
    """Verify all 12 Placidus house cusps and exact spherical declinations against reference 2."""
    for house_num, ref_data in HOUSES.items():
        lib_house = reference_chart_2.houses[house_num - 1]
        assert lib_house.sign.name == ref_data["sign"], f"House {house_num} sign mismatch"

        ref_longitude = parse_longitude_to_decimal(ref_data["longitude"], ref_data["sign"])
        diff = abs(lib_house.cusp_longitude - ref_longitude)
        diff = min(diff, 360.0 - diff)
        assert diff < 0.001, f"House {house_num} cusp mismatch: {diff:.6f}°"

        ref_decl = parse_dms_to_decimal(ref_data["declination"])
        assert (
            abs(lib_house.declination - ref_decl) < 0.001
        ), f"House {house_num} declination mismatch: {lib_house.declination} vs {ref_decl}"
