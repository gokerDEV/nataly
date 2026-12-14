#!/usr/bin/env python3
"""Basic usage example for the Nataly library."""

from nataly import BodyFilter, ChartLayout, NatalChart, create_orb_config, to_utc


def main() -> None:
    """Demonstrate core Nataly chart, filtering, and layout features."""
    print("=== Nataly Library Basic Usage Example ===\n")

    birth_dt_utc = to_utc("1990-02-27 09:15", "+02:00")
    chart = NatalChart(
        person_name="Joe Doe",
        dt_utc=birth_dt_utc,
        lat=38.4192,
        lon=27.1287,
        orb_config=create_orb_config("Default"),
    )

    sun = chart.get_body_by_name("Sun")
    if sun:
        print(f"Sun: {sun.signed_dms} in House {sun.house} (declination: {sun.declination_dms})")

    lilith = chart.get_body_by_name("Lilith")
    if lilith:
        print(f"Lilith: {lilith.signed_dms} in House {lilith.house}")

    print("\nMajor Planet Positions:")
    planets = chart.get_bodies(
        BodyFilter(
            include_planets=True,
            include_luminaries=True,
            include_asteroids=False,
            include_axes=False,
            include_lunar_nodes=False,
            include_lilith=False,
        )
    )
    for body in planets:
        print(f"  {body.name:<10} {body.sign.name:<12} {body.dms:<10} House {body.house}")

    print(f"\nTotal aspects found: {len(chart.aspects)}")
    for aspect in chart.aspects[:5]:
        print(f"  {aspect.body1.name} {aspect.symbol} {aspect.body2.name} (orb: {aspect.orb_str})")

    layout = ChartLayout(chart)
    layout_data = layout.get_data()
    print(f"\nLayout center: {layout_data['center']}, houses: {len(layout_data['natal']['houses'])}")


if __name__ == "__main__":
    main()
