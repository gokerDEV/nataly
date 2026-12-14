# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-15

### Changed (Breaking / Legal)
- **License Transition to GNU AGPL-3.0-or-later**: Updated project license from MIT to **GNU Affero General Public License v3.0 or later** for full compliance with Swiss Ephemeris (Astrodienst AG) and `pyswisseph`.
- **Python Version Support**: Dropped EOL Python 3.7–3.9 support; minimum required version is now **Python 3.10** (tested on 3.10–3.13).
- **Removed Unused Template Boilerplate**: Removed non-astrological template module `nataly.core` (`NatalyCore`, `example_function`, `process_data`, `create_core`) and generic file helpers from `nataly.utils`.
- **Bundled Ephemeris Packaging**: Moved Swiss Ephemeris `.se1` data files into `nataly/ephe/` so they ship inside wheels and sdists and work out of the box without requiring a manual `ephe_path`.

### Added
- **Black Moon Lilith Calculation**: Connected `Lilith` to Swiss Ephemeris (`swe.MEAN_APOG`) so `chart.get_lilith_bodies()` and `Lilith` positions/declinations are calculated properly.
- **Configurable House Systems**: Added `house_system` parameter to `NatalChart` and `AstroEngine` (`Placidus`, `Whole Sign`, `Koch`, `Equal`, `Campanus`, `Regiomontanus`, `Porphyrius`).
- **Bi-Wheel Transit Layout**: Implemented `transit_chart` and `transit_vs_natal_aspects` rendering coordinates in `ChartLayout.get_data()["transit"]`.
- **PEP 561 Typing Support**: Added `nataly/py.typed` and complete `mypy` strict type annotations across all modules.
- **Sub-minute Time Precision**: Included seconds and microseconds in Julian Day calculations and extended `to_utc()` to accept `YYYY-MM-DD HH:MM:SS` and return timezone-aware UTC datetimes.

### Fixed
- **Exact House Cusp & Angle Declinations**: Replaced the small-angle approximation (`obliquity * sin(longitude)`) with the exact spherical trigonometry formula $\delta = \arcsin(\sin\varepsilon \cdot \sin\lambda)$ using Swiss Ephemeris true obliquity (`swe.ECL_NUT`), and computed declinations for chart angles (`AC`, `MC`, `IC`, `DC`).
- **Astronomical Applying/Separating (`is_applying`) Calculation**: Replaced sign-based `orb_diff < 0` heuristic with true angular-velocity kinematics using `swe.houses_ex2` instantaneous `AC`/`MC` speeds (`53/53` match with Astrodienst `a`/`s` aspect tables).
- **14-Body Element/Modality Distribution Matrix**: Updated distributions and `element_modality_matrix` to include the 14 standard astrological points (`10 planets + Chiron + True Node + AC + MC`) matching Astrodienst charts.
- **Transit-to-Natal Aspect Symmetry Bug**: Fixed `AstroEngine.get_aspects(bodies1, bodies2)` skipping same-named bodies (e.g., Transit Sun vs. Natal Sun) and asymmetric cross-pairs when comparing two distinct charts.
- **`OrbConfig` Compatibility**: Fixed `OrbConfig.from_dict()` and `AstroEngine` integration so passing an `OrbConfig` instance no longer raises `AttributeError`.
- **Package Exports (`__all__`)**: Defined and exported all constants listed in `nataly.__all__` (`PLANET_SYMBOLS`, `PLANET_NAMES`, `AXES_NAMES`, `MAJOR_ASPECTS`, `LUMINARIES`, `MAJOR_PLANETS`, `ASTEROIDS`, `LUNAR_NODES`, `LILITH_BODIES`, `ANGLES`, `PLANETS`, `ALL_BODIES`).
- **Library Logging Hygiene**: Replaced import-time `logging.basicConfig()` in `nataly.utils` with `logging.NullHandler()`.

## [0.1.6] - 2025-07-24

### Changed
- Updated house cusp declination calculation on ecliptic cusps and bumped package metadata to `0.1.6`.

## [0.1.5] - 2025-07-24

### Added
- Equatorial declination calculations for celestial bodies (`SEFLG_EQUATORIAL`) and house cusps.
- Absolute 360° longitude properties (`absolute_longitude`, `absolute_dms`) on `Body` and `House`.
- Expanded astrological chart report examples.

## [0.1.4] - 2025-07-22

### Changed
- Removed `pytz` dependency in favor of standard library `datetime.timezone` and added `to_utc` helper.
- Added asteroid ephemeris file documentation and validation examples.

## [0.1.3] - 2025-07-21

### Added
- `ChartLayout` class for extracting geometric 2D chart layout coordinates.

## [0.1.2] - 2025-07-21

### Changed
- Package metadata and build workflow updates (`0.1.1` – `0.1.2`).

## [0.1.0] - 2025-07-21

### Added
- Initial release with Swiss Ephemeris natal chart calculations, Placidus houses, 5x5 orb matrix aspects, planetary dignities, body filtering, and element/modality/polarity/quadrant/hemisphere distributions.
