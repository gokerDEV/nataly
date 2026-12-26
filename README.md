# Nataly

[![PyPI version](https://img.shields.io/pypi/v/nataly.svg)](https://pypi.org/project/nataly/)
[![Build Status](https://github.com/gokerDEV/nataly/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/gokerDEV/nataly/actions/workflows/python-app.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

> **This library was developed to generate artistic natal posters with astronomical precision. For chart visuals and more details, visit: [https://goker.art/natal](https://goker.art/natal)**

A Python library for high-precision astrological chart calculations, aspect analysis, equatorial declinations, distributions, and geometric chart layout extraction.

## Key Features

- **Astronomical Precision**: Validated against standard astronomical ephemeris reference tables to within sub-arcsecond (`< 0.5"`) accuracy across longitudes, latitudes, speeds, house cusps, and declinations.
- **Comprehensive Celestial Bodies**:
  - **Luminaries**: Sun, Moon
  - **Planets**: Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto
  - **Asteroids & Centaurs**: Ceres, Pallas, Juno, Vesta, Chiron
  - **Lunar Nodes**: True Node, Mean Node, South Node
  - **Hypothetical Points**: Mean Black Moon Lilith
  - **Chart Angles**: Ascendant (`AC`), Midheaven (`MC`), Imum Coeli (`IC`), Descendant (`DC`) with instantaneous diurnal angular speeds (`swe.houses_ex2`).
- **Configurable House Systems**: `Placidus` (`'P'`, default), `Whole Sign` (`'W'`), `Koch` (`'K'`), `Equal` (`'E'`), `Campanus` (`'C'`), `Regiomontanus` (`'R'`), and `Porphyrius` (`'O'`).
- **Exact Declinations**: Equatorial declinations for all celestial bodies (`SEFLG_EQUATORIAL`), chart angles, and house cusps using true ecliptic obliquity (`swe.ECL_NUT`) and exact spherical trigonometry.
- **Comprehensive Aspect Engine**:
  - Major and minor aspects (`Conjunction`, `Opposition`, `Trine`, `Square`, `Sextile`, `Quincunx`, `Sesquiquadrate`, `Semisquare`, `Semisextile`, `Quintile`, `Biquintile`).
  - Built-in `Default` and `Classical` 5x5 orb presets plus custom `OrbConfig` support.
  - True angular-velocity kinematics for **Applying / Separating** (`is_applying`) status (including aspects to `AC` and `MC`) and full asymmetric transit-to-natal aspect comparison.
- **14-Body Distributions & Dignities**: Element, modality, polarity, quadrant, and hemisphere distributions, a 14-point (`10 planets + Chiron + True Node + AC + MC`) 3×4 Element × Modality matrix, and classical/modern planetary dignities (`domicile`, `exaltation`, `detriment`, `fall`).
- **Geometric Chart Layout**: Ready-to-render 2D circular coordinates for single natal wheels and bi-wheel transit charts via `ChartLayout`.
- **Bundled Ephemeris Files**: Ships with required Swiss Ephemeris `.se1` files out of the box (overridable per chart or globally via `ephe_path`) and full PEP 561 static typing (`py.typed`).

## Installation

Requires **Python 3.10+**:

```bash
pip install nataly
```

For local development:

```bash
git clone https://github.com/gokerDEV/nataly.git
cd nataly
pip install -e ".[dev]"
```

### Ephemeris Files

Nataly bundles the core Swiss Ephemeris `.se1` files (`seas_18.se1`, `sepl_18.se1`, `semo_18.se1`, `seplm18.se1`, `semom18.se1`) inside `nataly/ephe/` and configures the path automatically on import. No manual download or `ephe_path` configuration is required for standard date ranges.

To use an external Swiss Ephemeris directory (for extended historical epochs or additional asteroid files), pass `ephe_path="/path/to/ephe"` to `NatalChart` or configure it globally with `set_ephe_path("/path/to/ephe")`.

## Quick Start

```python
from nataly import NatalChart, create_orb_config, to_utc

# Convert local birth time (with optional seconds) to a UTC-aware datetime
birth_dt = to_utc("1990-02-27 09:15", "+02:00")

# Create a natal chart (uses bundled ephemeris & Placidus houses by default)
chart = NatalChart(
    person_name="Jon Doe",
    dt_utc=birth_dt,
    lat=38.4167,  # Izmir, Turkey (38n25)
    lon=27.1500,  # (27e09)
    orb_config=create_orb_config("Default"),
    house_system="Placidus",
)

# Inspect planetary positions, speeds, and declinations
sun = chart.get_body_by_name("Sun")
print(f"Sun: {sun.signed_dms} in House {sun.house} (declination: {sun.declination_dms})")

# Inspect aspects with applying/separating phase
for aspect in chart.aspects:
    phase = "a" if aspect.is_applying else "s"
    print(f"{aspect.body1.name} {aspect.symbol} {aspect.body2.name} ({aspect.orb_str}{phase})")

# 14-body Element, Modality, and 3x4 Element x Modality matrix
print("Elements:", {k: v["count"] for k, v in chart.element_distribution.items()})
print("Modalities:", {k: v["count"] for k, v in chart.modality_distribution.items()})
earth_cardinal = [b.name for b in chart.element_modality_matrix["Earth"]["Cardinal"]["bodies"]]
print("Earth / Cardinal:", earth_cardinal)

# House cusps with rulers and declinations
for house in chart.houses:
    print(f"House {house.id}: {house.dms} {house.sign.name} (decl: {house.declination_dms})")
```

## Advanced Usage

### House Systems

Pass either a Swiss Ephemeris single-letter code or a human-readable name via `house_system`:

```python
whole_sign_chart = NatalChart(
    person_name="Jon Doe",
    dt_utc=birth_dt,
    lat=38.4167,
    lon=27.1500,
    house_system="Whole Sign",  # Supported: Placidus, Whole Sign, Koch, Equal, Campanus, Regiomontanus, Porphyrius
)
```

### Filtering Celestial Bodies

```python
from nataly import BodyFilter

# Only classical/modern planets (excluding luminaries, asteroids, nodes, Lilith, and axes)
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
lilith_bodies = chart.get_lilith_bodies()
```

### Transit Analysis

When comparing two distinct charts (`get_aspects(transit_bodies, natal_bodies)`), Nataly evaluates the full asymmetric cross-product (including same-body returns such as Transit Sun conjunct Natal Sun) and computes `is_applying` against stationary natal positions:

```python
import datetime
from nataly import AstroEngine, NatalChart

transit_dt = datetime.datetime.now(datetime.timezone.utc)
transit_chart = NatalChart(
    person_name="Current Transit",
    dt_utc=transit_dt,
    lat=38.4167,
    lon=27.1500,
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
    lat=38.4167,
    lon=27.1500,
    orb_config=orb_config,
)
```

### Geometric Chart Layout (Single & Bi-Wheel)

```python
from nataly import ChartLayout

# Pass transit_chart to include outer transit ring and transit-to-natal aspect lines
layout = ChartLayout(
    natal_chart=chart,
    transit_chart=transit_chart,
    radius=300,
    rotation_angle=0.0,
)
layout_data = layout.get_data()

print("Chart center:", layout_data["center"])
print("First house line:", layout_data["natal"]["houses"][0])
print("Transit bodies count:", len(layout_data["transit"]["bodies"]))
```

## Examples

Runnable scripts are available in the `examples/` directory:

- `examples/basic_usage.py`: Core chart creation, body filtering, and geometric layout extraction.
- `examples/config_usage.py`: Bundled ephemeris path verification and custom `OrbConfig` presets.
- `examples/astrological_analysis.py`: Structured natal and transit tabular report generator.
- `examples/all_bodies_full_report.py`: Full natal, transit, distribution, and cross-reference tables.
- `examples/reference_2_enhanced_report.py`: Detailed body, asteroid, lunar node, angle, and declination report.

## Dependencies

- `pyswisseph>=2.10.3.2`: Python bindings for the Swiss Ephemeris.

## Development & Verification

```bash
pip install -e ".[dev]"
pytest
black --check nataly/ tests/
flake8 nataly/ tests/ --max-line-length=100 --extend-ignore=E203
mypy nataly/
python -m build && twine check dist/*
```

## License & Attribution

This project is free software licensed under the **GNU Affero General Public License v3.0 or later (`AGPL-3.0-or-later`)**. See the [LICENSE](LICENSE) file for the full license text.

Nataly uses [`pyswisseph`](https://pypi.org/project/pyswisseph/) (Python bindings for the Swiss Ephemeris) and includes Swiss Ephemeris `.se1` data files (`Swiss Ephemeris Inside`) under the GNU Affero General Public License v3.0. Preserved upstream copyright and non-endorsement notices for the bundled `.se1` data files are located in [`nataly/ephe/NOTICE`](nataly/ephe/NOTICE). Upstream Swiss Ephemeris authors have no affiliation with or control over this library. If you run or distribute software or a network service built on Nataly under AGPL-3.0, ensure full compliance with the source-availability requirements of GNU AGPL v3 (including Section 13 for network services).

## Version History

See [CHANGELOG.md](CHANGELOG.md) for detailed release notes.
