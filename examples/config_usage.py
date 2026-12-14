#!/usr/bin/env python3
"""Example showing how to configure ephemeris paths and orb presets in Nataly."""

from nataly import (
    NatalChart,
    OrbConfig,
    create_config,
    get_ephe_path,
    set_ephe_path,
    to_utc,
)


def example_default_bundled_config() -> None:
    print("=== 1. Default Bundled Ephemeris Configuration ===")
    current_path = get_ephe_path()
    print(f"Bundled ephemeris path: {current_path}")
    birth_dt = to_utc("1990-02-27 09:15", "+02:00")
    chart = NatalChart(
        person_name="Joe Doe",
        dt_utc=birth_dt,
        lat=38.4192,
        lon=27.1287,
    )
    print(f"Chart created with {len(chart.get_asteroids())} asteroids.\n")


def example_custom_orb_config() -> None:
    print("=== 2. Custom Orb Configuration ===")
    orb_config = OrbConfig.from_dict(
        {
            "luminaries": {"Conjunction": 8.0, "Opposition": 8.0, "Trine": 6.0, "Square": 6.0},
            "planets": {"Conjunction": 6.0, "Opposition": 6.0, "Trine": 5.0, "Square": 5.0},
        }
    )
    birth_dt = to_utc("1990-02-27 09:15", "+02:00")
    chart = NatalChart(
        person_name="Joe Doe",
        dt_utc=birth_dt,
        lat=38.4192,
        lon=27.1287,
        orb_config=orb_config,
    )
    print(f"Chart created with custom OrbConfig ({len(chart.aspects)} aspects).\n")


def example_config_object() -> None:
    print("=== 3. Standalone Config Validation ===")
    default_path = get_ephe_path()
    set_ephe_path(default_path)
    config = create_config(ephe_path=default_path)
    print(f"Ephemeris path valid: {config.validate_ephe_path()}\n")


if __name__ == "__main__":
    example_default_bundled_config()
    example_custom_orb_config()
    example_config_object()
