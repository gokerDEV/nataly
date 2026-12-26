# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Main package initialization for the Nataly astrology library."""

import os

from .chart import NatalChart
from .config import (
    NatalyConfig,
    create_config,
    create_orb_config,
    get_config,
    get_default_orb_config,
    get_ephe_path,
    set_default_orb_config,
    set_ephe_path,
)
from .constants import (
    ALL_BODIES,
    ALL_BODY_NAMES,
    ANGLES,
    ASPECT_DATA,
    ASTEROIDS,
    AXES_NAMES,
    BODY_SYMBOLS,
    BODY_TYPES,
    BODY_TYPE_MAPPINGS,
    DIGNITY_RULES,
    ELEMENTS,
    HOUSE_SYSTEMS,
    LILITH_BODIES,
    LUMINARIES,
    LUNAR_NODES,
    MAJOR_ASPECTS,
    MAJOR_PLANETS,
    MODALITIES,
    PLANETS,
    PLANET_NAMES,
    PLANET_SYMBOLS,
    POLARITIES,
    SIGNS,
    VALID_BODY_TYPES,
)
from .engine import AstroEngine
from .layout import ChartLayout
from .models import Aspect, Body, BodyFilter, House, OrbConfig, Sign
from .utils import setup_logging, to_utc
from .timezone import TimezoneResolution, resolve_timezone, timezone_at

__version__ = "0.4.0"
__author__ = "Göker"
__email__ = "goker@goker.dev"
__license__ = "AGPL-3.0-or-later"
__description__ = (
    "A comprehensive astrology library for natal chart calculations, analysis, "
    "geometric chart layout extraction, and accurate declination calculations."
)

# Automatically configure bundled ephemeris path when present
_package_dir = os.path.dirname(__file__)
_ephe_path = os.path.join(_package_dir, "ephe")
if os.path.isdir(_ephe_path):
    set_ephe_path(_ephe_path)

__all__ = [
    # Core classes
    "NatalChart",
    "AstroEngine",
    "ChartLayout",
    "Body",
    "House",
    "Aspect",
    "Sign",
    "BodyFilter",
    "OrbConfig",
    # Configuration management
    "NatalyConfig",
    "get_config",
    "set_ephe_path",
    "get_ephe_path",
    "create_config",
    "create_orb_config",
    "set_default_orb_config",
    "get_default_orb_config",
    # Utilities
    "to_utc",
    "TimezoneResolution",
    "resolve_timezone",
    "timezone_at",
    "setup_logging",
    # Constants and data
    "SIGNS",
    "BODY_SYMBOLS",
    "PLANET_SYMBOLS",
    "PLANET_NAMES",
    "AXES_NAMES",
    "ASPECT_DATA",
    "MAJOR_ASPECTS",
    "DIGNITY_RULES",
    "MODALITIES",
    "ELEMENTS",
    "POLARITIES",
    "HOUSE_SYSTEMS",
    # Categorized body lists
    "LUMINARIES",
    "MAJOR_PLANETS",
    "ASTEROIDS",
    "LUNAR_NODES",
    "LILITH_BODIES",
    "ANGLES",
    "PLANETS",
    "ALL_BODIES",
    "ALL_BODY_NAMES",
    # Type definitions
    "BODY_TYPES",
    "BODY_TYPE_MAPPINGS",
    "VALID_BODY_TYPES",
]
