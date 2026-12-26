# Nataly

[![PyPI version](https://img.shields.io/pypi/v/nataly.svg)](https://pypi.org/project/nataly/)
[![Build Status](https://github.com/gokerDEV/nataly/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/gokerDEV/nataly/actions/workflows/python-app.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

> **This library was developed to generate artistic natal posters with astronomical precision. For chart visuals and more details, visit: [https://goker.art/natal](https://goker.art/natal)**

A Python library for high-precision astrological chart calculations, aspect analysis, equatorial declinations, distributions, and geometric chart layout extraction.

## Key Features

- **Reference precision**: Two whole-arcsecond reference charts pass a **0.6 arcsecond** angular tolerance (0.6 arcsecond/day for speed). Maximum observed angular residual: **0.503609 arcsecond**. See [Accuracy and validation](#accuracy-and-validation).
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

## Local Date and Time

Python 3.10+ provides IANA timezone conversion through the standard-library `zoneinfo`
module. For coordinate-based lookup, install the separately licensed boundary dataset once:

```bash
nataly timezone-data install
```

The installer downloads the pinned Timezone Boundary Builder 2026f “since 1970” archive
(approximately 44 MB compressed), verifies its SHA-256, and converts the original polygon
coordinates into a local SQLite database without adding a Python dependency. Installation
may require substantially more RAM and disk space than the compressed archive. No network
access is needed for subsequent calculations. An already downloaded upstream archive can
be used with `nataly timezone-data install --archive /path/to/timezones-1970.geojson.zip`.

```python
from nataly import NatalChart, resolve_timezone

chart = NatalChart.from_local(
    person_name="Example",
    datetime="1990-02-27T09:15:00",
    latitude=41.666,
    longitude=26.555,
    timezone="auto",
)
print(chart.datetime_utc)
print(chart.timezone_resolution)
```

Specify an IANA identifier (e.g. `Europe/Istanbul`) or explicit offset (`+02:00`) to
bypass the boundary data. The legacy UTC constructor and `to_utc()` remain supported.

- The standard-library timezone rules handle date-specific DST and offsets.
- Ambiguous repeated times must specify `fold=0` (earlier) or `fold=1` (later).
- Nonexistent local times, unknown zones, gaps, overlaps, and exact boundary matches are
  rejected rather than guessed. Explicit timezones or offsets remain available.
- The modern geographic boundaries cannot reconstruct historical border changes, and
  pre-1970 timezone rules may be incomplete. Resolution metadata includes warnings and
  the boundary/TZDB versions when available.
- On Linux, ensure the system `tzdata` package is installed and maintained. On macOS,
  the OS supplies timezone data.
- The database defaults to `$XDG_DATA_HOME/nataly/timezones.sqlite3` (or
  `~/.local/share/nataly/timezones.sqlite3`). Set `NATALY_TIMEZONE_DATA` to an absolute
  database path for a service account.

Boundary data: [Timezone Boundary Builder](https://github.com/evansiroky/timezone-boundary-builder)
(and © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)), licensed
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Its database is separate
from the AGPL Nataly program. The download source and attribution are preserved in
database metadata. See `nataly/timezone_data.py` for the reproducible conversion.

## Command Line Interface

Install the isolated CLI with Python 3.10+ and pipx:

```bash
pipx install nataly
nataly info
nataly timezone-data install
nataly chart --datetime "1990-02-27T09:15:00" --lat 41.666 --lon 26.555 --timezone auto
```

Commands: `chart` (complete chart), `positions`, `aspects`, `layout`, `transit --stdin`, `timezone`,
`timezone-data install`, `info`, and `--version`. An ISO timestamp with an explicit
offset (including `Z`) is accepted without the boundary dataset or a `--timezone` flag.

For application integration, install the CLI independently of the web service and
invoke it using a JSON request on stdin:

```bash
printf '%s' '{"datetime":"1990-02-27T09:15:00","latitude":41.666,"longitude":26.555,"timezone":"Europe/Istanbul","house_system":"P"}' | nataly chart --stdin
```

For transit analysis, use `nataly transit --stdin` with a JSON object containing
`natal` and `transit` chart requests. The response includes both charts, cross-chart
aspects and a bi-wheel layout.

The response is a single JSON object on stdout with `schema_version: "1"` and a `data`
field. Chart output includes bodies, houses, aspects, distributions, timezone metadata
and a list of missing bodies (if any ephemeris data is unavailable). Diagnostics go to
stderr; failure exits nonzero without a chart result. Date, time, location and names
can be passed over stdin rather than appearing in the process argument list.

### Standalone distribution

Nataly provides four installation channels: PyPI, GitHub Releases, a custom
Homebrew tap, and directly downloadable Debian packages. The standalone
packages use Nuitka, include a CPython runtime and Swiss Ephemeris, and do not
require a separate Python install. The timezone boundary database is installed
separately.

See [Distribution and release instructions](docs/DISTRIBUTION.md) for commands,
platform support, building and publishing. See [Licensing](docs/LICENSING.md)
for corresponding source, bundled licenses and service integration constraints.

For a service, use a fixed executable path and pass validated request data (do not
forward arbitrary user-controlled program settings such as `ephe_path`):

```python
import json
import subprocess

payload = {
    "datetime": "1990-02-27T09:15:00",
    "latitude": 41.666,
    "longitude": 26.555,
    "timezone": "auto",
    "house_system": "P",
}
result = subprocess.run(
    ["/usr/bin/nataly", "chart", "--stdin"],
    input=json.dumps(payload),
    capture_output=True,
    text=True,
    check=True,
    timeout=10,
)
chart = json.loads(result.stdout)["data"]
```

The CLI provides a separate process and public JSON protocol rather than importing
Nataly into the service process. This separation does not change the licenses of
Nataly or Swiss Ephemeris and is not a guarantee that the service has no AGPL obligations.

## Accuracy and validation

The two supplied reference tables record whole arcseconds. The previous threshold
(0.001 degree = 3.6 arcseconds) was tightened to **0.6 arcsecond** (0.000166667 degree),
allowing a small margin over whole-arcsecond rounding. The first chart now uses exact
degree/minute coordinates instead of a rounded decimal latitude.

Measured residuals on macOS, Python 3.13, Swiss Ephemeris 2.10.03:

| Field | Samples | Maximum residual | RMSE |
| --- | ---: | ---: | ---: |
| Body longitude | 26 | 0.495668″ | 0.295142″ |
| Body latitude | 26 | 0.462705″ | 0.274065″ |
| Body declination | 26 | 0.503609″ | 0.307122″ |
| Body speed | 26 | 0.483330″/day | 0.298193″/day |
| House cusp longitude | 24 | 0.490852″ | 0.325718″ |
| House cusp declination | 24 | 0.492422″ | 0.280485″ |

This describes agreement with the 152 reference values, not an independent guarantee
of absolute astronomical accuracy across all dates, bodies, and house systems.
The largest angular residual is Mars declination in reference 2. Strict 0.5″ accuracy
across all reference values cannot be claimed.

Reproduce the residual report using the repository:

```bash
python -m tests.precision
pytest tests/test_reference.py tests/test_reference_2.py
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
