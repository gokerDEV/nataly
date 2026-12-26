"""Pytest reference validation suite against ephemeris reference chart 1 (Izmir, 1990)."""

import pytest

from nataly import NatalChart, to_utc
from nataly.models import parse_dms_to_decimal, parse_longitude_to_decimal
from .precision import REFERENCE_TOLERANCE_DEG
from .references import ASPECTS, BIRTH_LOCATION_DETAILED, DISTRIBUTIONS, HOUSES, PLANETS


@pytest.fixture(scope="module")
def reference_chart_1() -> NatalChart:
    """Build the NatalChart corresponding to tests/references.py."""
    birth_dt_utc = to_utc("1990-02-27 09:15", "+02:00")
    lon, lat = BIRTH_LOCATION_DETAILED
    return NatalChart(
        person_name="Jon Doe",
        dt_utc=birth_dt_utc,
        lat=lat,
        lon=lon,
    )


def test_reference_1_planetary_positions(reference_chart_1: NatalChart) -> None:
    """Verify longitudes, signs, houses, speeds, latitudes, and declinations against reference 1."""
    for planet_name, ref_data in PLANETS.items():
        assert planet_name in reference_chart_1.bodies_dict, f"Missing body: {planet_name}"
        lib_body = reference_chart_1.bodies_dict[planet_name]

        assert lib_body.sign.name == ref_data["sign"], f"{planet_name} sign mismatch"
        assert lib_body.house == ref_data["house"], f"{planet_name} house mismatch"

        ref_longitude = parse_longitude_to_decimal(ref_data["longitude"], ref_data.get("sign"))
        diff = abs(lib_body.longitude - ref_longitude)
        diff = min(diff, 360.0 - diff)
        assert diff < REFERENCE_TOLERANCE_DEG, f"{planet_name} longitude mismatch: {diff:.6f}°"

        ref_lat = parse_dms_to_decimal(ref_data["latitude"])
        assert (
            abs(lib_body.latitude - ref_lat) < REFERENCE_TOLERANCE_DEG
        ), f"{planet_name} latitude mismatch: {lib_body.latitude} vs {ref_lat}"

        ref_decl = parse_dms_to_decimal(ref_data["declination"])
        assert (
            abs(lib_body.declination - ref_decl) < REFERENCE_TOLERANCE_DEG
        ), f"{planet_name} declination mismatch: {lib_body.declination} vs {ref_decl}"

        ref_speed = parse_dms_to_decimal(ref_data["speed"])
        assert (
            abs(lib_body.speed - ref_speed) < REFERENCE_TOLERANCE_DEG
        ), f"{planet_name} speed mismatch: {lib_body.speed} vs {ref_speed}"


def test_reference_1_house_cusps(reference_chart_1: NatalChart) -> None:
    """Verify all 12 Placidus house cusps and declinations against reference 1."""
    for house_num, ref_data in HOUSES.items():
        lib_house = reference_chart_1.houses[house_num - 1]
        assert lib_house.sign.name == ref_data["sign"], f"House {house_num} sign mismatch"

        ref_longitude = parse_longitude_to_decimal(ref_data["longitude"], ref_data["sign"])
        diff = abs(lib_house.cusp_longitude - ref_longitude)
        diff = min(diff, 360.0 - diff)
        assert diff < REFERENCE_TOLERANCE_DEG, f"House {house_num} cusp mismatch: {diff:.6f}°"

        ref_decl = parse_dms_to_decimal(ref_data["declination"])
        assert (
            abs(lib_house.declination - ref_decl) < REFERENCE_TOLERANCE_DEG
        ), f"House {house_num} declination mismatch: {lib_house.declination} vs {ref_decl}"


def test_reference_1_aspects(reference_chart_1: NatalChart) -> None:
    """Verify aspect types, orbs, and applying/separating ('a'/'s') status against reference 1."""
    lib_aspects_map = {
        frozenset((a.body1.name, a.body2.name)): a for a in reference_chart_1.aspects
    }
    for (body1, body2), ref_data in ASPECTS.items():
        pair_key = frozenset((body1, body2))
        lib_aspect = lib_aspects_map.get(pair_key)
        assert lib_aspect is not None, f"Missing aspect between {body1} and {body2}"
        assert lib_aspect.aspect_type == ref_data["type"], (
            f"Aspect type mismatch for {body1}-{body2}: "
            f"{lib_aspect.aspect_type} != {ref_data['type']}"
        )

        ref_orb_str = ref_data["orb"]
        expected_applying = "a" in ref_orb_str
        assert lib_aspect.is_applying is expected_applying, (
            f"Applying/Separating mismatch for {body1}-{body2} ({ref_orb_str}): "
            f"got is_applying={lib_aspect.is_applying}"
        )

        ref_orb_clean = ref_orb_str.replace("s", "").replace("a", "")
        ref_orb_val = parse_dms_to_decimal(ref_orb_clean)
        assert (
            abs(ref_orb_val - lib_aspect.orb) <= 0.5 / 60.0 + 1e-6
        ), f"Orb mismatch for {body1}-{body2}: {lib_aspect.orb} vs {ref_orb_val}"


def test_reference_1_distributions(reference_chart_1: NatalChart) -> None:
    """Verify 14-body element x modality matrix against reference distribution counts."""
    for element, modalities in DISTRIBUTIONS.items():
        for modality, expected_bodies in modalities.items():
            actual_bodies = [
                b.name
                for b in reference_chart_1.element_modality_matrix[element][modality]["bodies"]
            ]
            assert set(actual_bodies) == set(expected_bodies), (
                f"Distribution mismatch at {element}/{modality}: "
                f"{actual_bodies} != {expected_bodies}"
            )
