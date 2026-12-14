# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Core data classes and coordinate conversion utilities for Nataly."""

import copy
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from .constants import (
    BODY_TYPES,
    ORB_ASPECT_GROUPS,
    ORB_CONFIGS,
    SIGNS,
    ZODIAC_SIGN_DEGREES,
)


def parse_dms_to_decimal(dms_str: str) -> float:
    """Parse a Degrees-Minutes-Seconds string into decimal degrees."""
    if not isinstance(dms_str, str):
        return 0.0

    cleaned = dms_str.strip()
    sign = 1.0
    if cleaned.startswith("-"):
        sign = -1.0
        cleaned = cleaned[1:].strip()
    elif cleaned.endswith(("S", "W", "s", "w")):
        sign = -1.0
        cleaned = cleaned[:-1].strip()
    elif cleaned.endswith(("N", "E", "n", "e")):
        cleaned = cleaned[:-1].strip()

    deg, mnt, sec = 0.0, 0.0, 0.0
    normalized = cleaned.replace("°", "d ").replace("'", "m ").replace('"', "s")
    parts = normalized.split()

    for idx, part in enumerate(parts):
        try:
            if part.endswith("d"):
                deg = float(part[:-1])
            elif part.endswith("m"):
                mnt = float(part[:-1])
            elif part.endswith("s"):
                sec = float(part[:-1])
            elif idx == 1 and mnt == 0.0:
                # Handle shorthand DMS strings like "2°33" where trailing "'" is omitted
                mnt = float(part)
        except (ValueError, TypeError):
            continue

    return sign * (deg + mnt / 60.0 + sec / 3600.0)


def parse_longitude_to_decimal(longitude_str: str, sign_name: Optional[str] = None) -> float:
    """Parse a DMS longitude string and optional zodiac sign into absolute degrees (0-360)."""
    decimal_in_sign = parse_dms_to_decimal(longitude_str)

    if sign_name and sign_name in ZODIAC_SIGN_DEGREES:
        sign_offset = ZODIAC_SIGN_DEGREES[sign_name]
        return (sign_offset + decimal_in_sign) % 360.0
    return decimal_in_sign


def decimal_to_dms_string(decimal: float, format_type: str = "position") -> str:
    """Convert decimal degrees to a formatted DMS string (e.g. '8°26'03\"')."""
    if format_type == "position":
        decimal = decimal % 30.0

    decimal = abs(decimal)
    degrees = int(decimal)
    minutes_decimal = (decimal - degrees) * 60.0
    minutes = int(minutes_decimal)
    seconds = int((minutes_decimal - minutes) * 60.0)

    return f"{degrees}°{minutes:02d}'{seconds:02d}\""


@dataclass
class Sign:
    """Static properties of a Zodiac sign."""

    name: str
    symbol: str
    element: str
    modality: str
    polarity: str
    classic_ruler: str
    modern_ruler: Optional[str] = None


def get_sign(sign_name: str) -> Optional[Sign]:
    """Create a Sign object from a sign name using the canonical SIGNS dictionary."""
    data = SIGNS.get(sign_name)
    if data:
        return Sign(**data)
    return None


@dataclass
class Body:
    """Calculated properties of a celestial body or chart angle."""

    name: str
    body_type: BODY_TYPES
    longitude: float
    speed: float
    is_retrograde: bool
    sign: Sign
    house: int
    dignity: str = ""
    latitude: float = 0.0
    declination: float = 0.0

    @property
    def dms(self) -> str:
        """Return longitude in Degrees°Minutes'Seconds\" format within its sign."""
        return decimal_to_dms_string(self.longitude, "position")

    @property
    def signed_dms(self) -> str:
        """Return longitude in DD<SignSymbol>MM'SS\" format."""
        decimal_in_sign = self.longitude % 30.0
        degrees = int(decimal_in_sign)
        minutes_decimal = (decimal_in_sign - degrees) * 60.0
        minutes = int(minutes_decimal)
        seconds = int((minutes_decimal - minutes) * 60.0)
        return f"{degrees}{self.sign.symbol}{minutes:02d}'{seconds:02d}\""

    @property
    def absolute_longitude(self) -> float:
        """Return absolute ecliptic longitude (0-360 degrees)."""
        return self.longitude

    @property
    def absolute_dms(self) -> str:
        """Return absolute longitude in DMS format (0-360 degrees)."""
        return decimal_to_dms_string(self.longitude, "speed")

    @property
    def latitude_dms(self) -> str:
        """Return ecliptic latitude in DMS format."""
        return decimal_to_dms_string(self.latitude, "speed")

    @property
    def declination_dms(self) -> str:
        """Return equatorial declination in DMS format."""
        return decimal_to_dms_string(self.declination, "speed")


@dataclass
class BodyFilter:
    """Filter configuration for celestial bodies."""

    include_planets: bool = True
    include_luminaries: bool = True
    include_asteroids: bool = True
    include_axes: bool = True
    include_lunar_nodes: bool = True
    include_lilith: bool = True
    include_bodies: Optional[List[str]] = None
    exclude_bodies: Optional[List[str]] = None
    include_signs: Optional[List[str]] = None
    exclude_signs: Optional[List[str]] = None
    include_elements: Optional[List[str]] = None
    exclude_elements: Optional[List[str]] = None
    include_modalities: Optional[List[str]] = None
    exclude_modalities: Optional[List[str]] = None
    include_houses: Optional[List[int]] = None
    exclude_houses: Optional[List[int]] = None
    include_dignities: Optional[List[str]] = None
    exclude_dignities: Optional[List[str]] = None
    include_retrograde: Optional[bool] = None

    def matches(self, body: Body) -> bool:
        """Return True if the given body matches all configured filter rules."""
        if body.body_type == "Planet" and not self.include_planets:
            return False
        if body.body_type == "Luminary" and not self.include_luminaries:
            return False
        if body.body_type == "Asteroid" and not self.include_asteroids:
            return False
        if body.body_type == "Axis" and not self.include_axes:
            return False
        if body.body_type == "LunarNode" and not self.include_lunar_nodes:
            return False
        if body.body_type == "Lilith" and not self.include_lilith:
            return False
        if self.include_bodies and body.name not in self.include_bodies:
            return False
        if self.exclude_bodies and body.name in self.exclude_bodies:
            return False
        if self.include_signs and body.sign.name not in self.include_signs:
            return False
        if self.exclude_signs and body.sign.name in self.exclude_signs:
            return False
        if self.include_elements and body.sign.element not in self.include_elements:
            return False
        if self.exclude_elements and body.sign.element in self.exclude_elements:
            return False
        if self.include_modalities and body.sign.modality not in self.include_modalities:
            return False
        if self.exclude_modalities and body.sign.modality in self.exclude_modalities:
            return False
        if self.include_houses and body.house not in self.include_houses:
            return False
        if self.exclude_houses and body.house in self.exclude_houses:
            return False
        if self.include_dignities and body.dignity not in self.include_dignities:
            return False
        if self.exclude_dignities and body.dignity in self.exclude_dignities:
            return False
        if self.include_retrograde is not None and body.is_retrograde != self.include_retrograde:
            return False
        return True


@dataclass
class House:
    """Properties of an astrological house cusp."""

    id: int
    cusp_longitude: float
    sign: Sign
    classic_ruler: Optional[Body] = None
    modern_ruler: Optional[Body] = None
    classic_ruler_house: Optional[int] = None
    modern_ruler_house: Optional[int] = None
    declination: float = 0.0

    @property
    def dms(self) -> str:
        """Return cusp longitude in Degrees°Minutes'Seconds\" format within its sign."""
        return decimal_to_dms_string(self.cusp_longitude, "position")

    @property
    def absolute_longitude(self) -> float:
        """Return absolute cusp longitude (0-360 degrees)."""
        return self.cusp_longitude

    @property
    def absolute_dms(self) -> str:
        """Return absolute cusp longitude in DMS format (0-360 degrees)."""
        return decimal_to_dms_string(self.cusp_longitude, "speed")

    @property
    def declination_dms(self) -> str:
        """Return cusp declination in DMS format."""
        return decimal_to_dms_string(self.declination, "speed")


@dataclass
class Aspect:
    """Aspectual relationship between two celestial bodies."""

    body1: Body
    body2: Body
    aspect_type: str
    symbol: str
    orb: float
    is_applying: bool

    @property
    def orb_str(self) -> str:
        """Return orb value in Degrees°Minutes'Seconds\" format with sign."""
        sign = "-" if self.orb < 0 else ""
        return sign + decimal_to_dms_string(self.orb, "orb")


def _normalize_group_orbs(raw_group: Dict[str, float]) -> Dict[str, float]:
    """Normalize either canonical orb category keys or specific aspect names."""
    canonical_keys = {"major", "sextile", "adjustment", "tension", "creative"}
    if not raw_group:
        return {}
    if any(k in canonical_keys for k in raw_group):
        return {k: float(v) for k, v in raw_group.items() if k in canonical_keys}

    # Map individual aspect names (e.g. 'Conjunction': 8.0) to orb categories
    normalized: Dict[str, float] = {}
    for category, aspect_names in ORB_ASPECT_GROUPS.items():
        matched = [float(raw_group[name]) for name in aspect_names if name in raw_group]
        if matched:
            normalized[category] = max(matched)
    return normalized


@dataclass
class OrbConfig:
    """Configurable orb settings compatible with Astrodienst's 5x5 orb matrix."""

    orb_luminaries: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_luminaries"])
    )
    orb_personal: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_personal"])
    )
    orb_social: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_social"])
    )
    orb_transpersonal_chiron: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_transpersonal_chiron"])
    )
    orb_other_bodies: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_other_bodies"])
    )
    orb_points: Dict[str, float] = field(
        default_factory=lambda: dict(ORB_CONFIGS["Default"]["orb_points"])
    )

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Dict[str, float]]) -> "OrbConfig":
        """Build an OrbConfig from either canonical 'orb_*' keys or simplified keys."""
        base = copy.deepcopy(ORB_CONFIGS["Default"])

        alias_map: Dict[str, List[str]] = {
            "orb_luminaries": ["orb_luminaries"],
            "luminaries": ["orb_luminaries"],
            "orb_personal": ["orb_personal"],
            "personal": ["orb_personal"],
            "planets": ["orb_personal", "orb_social"],
            "major_planets": ["orb_personal", "orb_social"],
            "orb_social": ["orb_social"],
            "social": ["orb_social"],
            "orb_transpersonal_chiron": ["orb_transpersonal_chiron"],
            "outer_planets": ["orb_transpersonal_chiron"],
            "orb_other_bodies": ["orb_other_bodies"],
            "asteroids": ["orb_other_bodies"],
            "orb_points": ["orb_points"],
            "angles": ["orb_points"],
            "cardinal_angles": ["orb_points"],
            "derived_angles": ["orb_points"],
        }

        for key, group_values in config_dict.items():
            targets = alias_map.get(key, [])
            normalized = _normalize_group_orbs(group_values)
            for target in targets:
                base[target].update(normalized)

        return cls(**base)

    def to_dict(self) -> Dict[str, Dict[str, float]]:
        """Convert this OrbConfig to the canonical dictionary format used by AstroEngine."""
        return {
            "orb_luminaries": dict(self.orb_luminaries),
            "orb_personal": dict(self.orb_personal),
            "orb_social": dict(self.orb_social),
            "orb_transpersonal_chiron": dict(self.orb_transpersonal_chiron),
            "orb_other_bodies": dict(self.orb_other_bodies),
            "orb_points": dict(self.orb_points),
        }

    def get(self, key: str, default: Optional[Dict[str, float]] = None) -> Dict[str, float]:
        """Provide dict-like .get() access for direct compatibility with AstroEngine."""
        data = self.to_dict()
        if key in data:
            return data[key]
        return default if default is not None else {}
