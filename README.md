# Nataly

[![PyPI version](https://badge.fury.io/py/nataly.svg)](https://pypi.org/project/nataly/)
[![Build Status](https://github.com/gokerDEV/nataly/actions/workflows/python-app.yml/badge.svg)](https://github.com/gokerDEV/nataly/actions)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

> **This library was developed to generate artistic natal posters with astronomical precision. For chart visuals and more details, visit: [https://goker.art/natal](https://goker.art/natal)**

A comprehensive Python library for astrological chart calculations, aspect analysis, declination computation, and geometric chart layout extraction.

## Features

- **Natal & Transit Calculations**: Complete birth and transit chart calculations powered by Swiss Ephemeris (`pyswisseph`).
- **Comprehensive Bodies**: Luminaries, planets, asteroids (Ceres, Pallas, Juno, Vesta, Chiron), lunar nodes (True, Mean, South), Black Moon Lilith, and chart angles (AC, MC, IC, DC).
- **House Systems**: Configurable house systems (`Placidus` / `'P'` by default, plus `Whole Sign` / `'W'`, `Koch` / `'K'`, `Equal` / `'E'`, `Campanus` / `'C'`, `Regiomontanus` / `'R'`, `Porphyrius` / `'O'`).
- **Accurate Declinations**: Exact equatorial declinations for celestial bodies, chart angles, and house cusps using true ecliptic obliquity.
- **Aspect Engine**: Major and minor aspects with Astrodienst-compatible 5x5 orb matrices and custom `OrbConfig` support, including full asymmetric transit-to-natal aspect comparison.
- **Distributions & Dignities**: Elements, modalities, polarities, quadrants, hemispheres, element-modality matrix, and classical/modern planetary dignities.
- **Geometric Chart Layout**: Ready-to-render 2D circular coordinates for natal and transit wheels via `ChartLayout`.
- **Bundled Ephemeris Files**: Includes Swiss Ephemeris `.se1` files out of the box (overridable via `ephe_path`).

## Installation

Requires **Python 3.10+**:

```bash
pip install nataly
```

For development installation:

```bash
git clone https://github.com/gokerDEV/nataly.git
cd nataly
pip install -e ".[dev]"
```

### Ephemeris Files

Nataly bundles the required Swiss Ephemeris `.se1` files (`seas_18.se1`, `sepl_18.se1`, `semo_18.se1`, `seplm18.se1`, `semom18.se1`) inside `nataly/ephe/` and configures the path automatically on import. No manual download or `ephe_path` parameter is needed for standard date ranges.

If you want to use a custom Swiss Ephemeris directory (for extended historical epochs or additional asteroids), pass `ephe_path="/path/to/ephe"` to `NatalChart` or set it globally via `set_ephe_path("/path/to/ephe")`.

## Quick Start

```python
from nataly import NatalChart, create_orb_config, to_utc

# Convert local birth time to UTC-aware datetime
birth_dt = to_utc("1990-02-27 09:15", "+02:00")

# Create a natal chart (uses bundled ephemeris & Placidus houses by default)
chart = NatalChart(
    person_name="Joe Doe",
    dt_utc=birth_dt,
    lat=38.4192,  # Izmir, Turkey
    lon=27.1287,
    orb_config=create_orb_config("Default"),
    house_system="Placidus",
)

# Inspect planetary positions and declinations
sun = chart.get_body_by_name("Sun")
print(f"Sun: {sun.signed_dms} in House {sun.house}")
print(f"Sun declination: {sun.declination_dms}")

# List aspects
for aspect in chart.aspects:
    print(f"{aspect.body1.name} {aspect.symbol} {aspect.body2.name} (orb: {aspect.orb_str})")

# Element & modality distributions
print("Elements:", {k: v["count"] for k, v in chart.element_distribution.items()})
print("Modalities:", {k: v["count"] for k, v in chart.modality_distribution.items()})

# House cusps with declinations
for house in chart.houses:
    print(f"House {house.id}: {house.dms} {house.sign.name} (decl: {house.declination_dms})")
```

## Advanced Usage

### Filtering Celestial Bodies

```python
from nataly import BodyFilter

# Only classical/modern planets (excluding luminaries and asteroids)
planets_filter = BodyFilter(
    include_planets=True,
    include_luminaries=False,
    include_asteroids=False,
    include_axes=False,
    include_lunar_nodes=False,
    include_lilith=False,
)
planets = chart.get_bodies(planets_filter)

# Convenience helpers
fire_bodies = chart.get_bodies_by_signs(["Aries", "Leo", "Sagittarius"])
retrograde_bodies = chart.get_retrograde_bodies()
```

### Transit Analysis

```python
import datetime
from nataly import AstroEngine, NatalChart

transit_dt = datetime.datetime.now(datetime.timezone.utc)
transit_chart = NatalChart(
    person_name="Current Transit",
    dt_utc=transit_dt,
    lat=38.4192,
    lon=27.1287,
)

engine = AstroEngine()
transit_aspects = engine.get_aspects(
    transit_chart.bodies_dict,
    chart.bodies_dict,
)
```

### Custom Orb Configuration

```python
from nataly import NatalChart, OrbConfig

custom_orbs = {
    "luminaries": {
        "Conjunction": 10.0,
        "Opposition": 10.0,
        "Trine": 8.0,
        "Square": 8.0,
    },
    "planets": {
        "Conjunction": 8.0,
        "Opposition": 8.0,
        "Trine": 6.0,
        "Square": 6.0,
    },
    "angles": {
        "Conjunction": 1.0,
        "Opposition": 1.0,
        "Trine": 1.0,
        "Square": 1.0,
    },
}

orb_config = OrbConfig.from_dict(custom_orbs)
custom_chart = NatalChart(
    person_name="Custom Orbs",
    dt_utc=birth_dt,
    lat=38.4192,
    lon=27.1287,
    orb_config=orb_config,
)
```

### Geometric Chart Layout

```python
from nataly import ChartLayout

# Supports single natal wheel or bi-wheel with transit_chart
layout = ChartLayout(natal_chart=chart, transit_chart=transit_chart)
layout_data = layout.get_data()

print("Chart center:", layout_data["center"])
print("First house line:", layout_data["natal"]["houses"][0])
print("Transit bodies count:", len(layout_data["transit"]["bodies"]))
```

## Examples

See the `examples/` directory for runnable scripts:

- `examples/basic_usage.py`: Core chart creation, filtering, and geometric layout extraction.
- `examples/config_usage.py`: Ephemeris path and custom `OrbConfig` configuration.
- `examples/astrological_analysis.py`: Full natal and transit tabular report generator.
- `examples/all_bodies_full_report.py`: Complete natal, transit, distribution, and cross-reference tables.
- `examples/reference_2_enhanced_report.py`: Detailed body, asteroid, node, angle, and declination report.

## Dependencies

- `pyswisseph>=2.10.3.2`: Python bindings for the Swiss Ephemeris.

## Development

```bash
pip install -e ".[dev]"
pytest
black --check nataly/ tests/
flake8 nataly/ tests/ --max-line-length=100 --extend-ignore=E203
mypy nataly/
```

## License & Attribution

This project is licensed under the **GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later)** — see the [LICENSE](LICENSE) file for the full text.

Nataly relies on [`pyswisseph`](https://pypi.org/project/pyswisseph/) and bundles ephemeris data files from the **Swiss Ephemeris**, developed and copyrighted by **Astrodienst AG** (Zürich, Switzerland) and distributed under the GNU Affero General Public License v3.0.

## Version History

See [CHANGELOG.md](CHANGELOG.md) for detailed release notes.
