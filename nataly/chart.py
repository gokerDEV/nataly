# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""High-level interface class for managing natal and transit astrological charts."""

import datetime
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, TypedDict, Union

from .config import OrbConfigMap
from .constants import (
    ALL_BODY_NAMES,
    ASTROLOGICAL_BODY_GROUPS,
    BODY_TYPES,
    ELEMENTS,
    MODALITIES,
    VALID_BODY_TYPES,
)
from .engine import AstroEngine
from .models import Aspect, Body, BodyFilter, House, OrbConfig
from .timezone import TimezoneResolution, resolve_timezone, validate_coordinates


class DistributionBucket(TypedDict):
    """Count and list of bodies in a single astrological distribution category."""

    count: int
    bodies: List[Body]


class NatalChart:
    """High-level interface managing all astrological data and analyses for a chart."""

    def __init__(
        self,
        person_name: str,
        dt_utc: datetime.datetime,
        lat: float,
        lon: float,
        orb_config: Optional[Union[OrbConfig, OrbConfigMap]] = None,
        ephe_path: Optional[str] = None,
        house_system: str = "P",
    ) -> None:
        validate_coordinates(lat, lon)
        self.timezone_resolution: Optional[TimezoneResolution] = None
        self.name: str = person_name
        self.datetime_utc: datetime.datetime = (
            dt_utc.astimezone(datetime.timezone.utc) if dt_utc.tzinfo is not None else dt_utc
        )
        self.latitude: float = lat
        self.longitude: float = lon
        self.house_system: str = house_system
        self.orb_config: Optional[Union[OrbConfig, OrbConfigMap]] = orb_config
        self.ephe_path: Optional[str] = ephe_path

        engine = AstroEngine(
            orb_config=orb_config,
            ephe_path=ephe_path,
            house_system=house_system,
        )
        self.planets_names: List[str] = list(ALL_BODY_NAMES)
        self.chart_angles: List[str] = list(ASTROLOGICAL_BODY_GROUPS["chart_angles"])

        self.bodies_dict: Dict[str, Body]
        self.houses: List[House]
        self.bodies_dict, self.houses = engine.get_planets_and_houses(self.datetime_utc, lat, lon)
        self.aspects: List[Aspect] = engine.get_aspects(self.bodies_dict)

        self.planets: List[Body] = [
            b for b in self.bodies_dict.values() if b.name in self.planets_names
        ]
        self.axes: Dict[str, Body] = {
            b.name: b for b in self.bodies_dict.values() if b.name in self.chart_angles
        }
        self.ascendant: Optional[Body] = self.axes.get("AC")
        self.midheaven: Optional[Body] = self.axes.get("MC")

        self.element_distribution: Dict[str, DistributionBucket] = {}
        self.modality_distribution: Dict[str, DistributionBucket] = {}
        self.polarity_distribution: Dict[str, DistributionBucket] = {}
        self.quadrant_distribution: Dict[str, DistributionBucket] = {}
        self.hemisphere_distribution: Dict[str, DistributionBucket] = {}
        self.element_modality_matrix: Dict[str, Dict[str, DistributionBucket]] = {}

        self._calculate_distributions()
        self._calculate_element_modality_matrix()

    @classmethod
    def from_local(
        cls,
        person_name: str,
        datetime: str,
        latitude: float,
        longitude: float,
        timezone: str = "auto",
        *,
        fold: Optional[int] = None,
        data_path: Optional[Path] = None,
        orb_config: Optional[Union[OrbConfig, OrbConfigMap]] = None,
        ephe_path: Optional[str] = None,
        house_system: str = "P",
    ) -> "NatalChart":
        """Build a chart from a local wall time, resolving an IANA zone or UTC offset."""
        resolved = resolve_timezone(
            datetime, timezone, lat=latitude, lon=longitude, fold=fold, data_path=data_path
        )
        chart = cls(
            person_name,
            resolved.datetime_utc,
            latitude,
            longitude,
            orb_config=orb_config,
            ephe_path=ephe_path,
            house_system=house_system,
        )
        chart.timezone_resolution = resolved
        return chart

    def _calculate_distributions(self) -> None:
        """Calculate element, modality, polarity, quadrant, and hemisphere distributions."""
        distribution_names = set(ASTROLOGICAL_BODY_GROUPS["distribution_bodies"])
        bodies_for_distribution = [b for b in self.planets if b.name in distribution_names]

        self.element_distribution = defaultdict(lambda: {"count": 0, "bodies": []})
        self.modality_distribution = defaultdict(lambda: {"count": 0, "bodies": []})
        self.polarity_distribution = defaultdict(lambda: {"count": 0, "bodies": []})
        self.quadrant_distribution = defaultdict(lambda: {"count": 0, "bodies": []})
        self.hemisphere_distribution = defaultdict(lambda: {"count": 0, "bodies": []})

        for body in bodies_for_distribution:
            if body.sign:
                self.element_distribution[body.sign.element]["bodies"].append(body)
                self.modality_distribution[body.sign.modality]["bodies"].append(body)
                self.polarity_distribution[body.sign.polarity]["bodies"].append(body)
            if body.name not in self.chart_angles:
                if 1 <= body.house <= 3:
                    self.quadrant_distribution["1st ◵"]["bodies"].append(body)
                elif 4 <= body.house <= 6:
                    self.quadrant_distribution["2nd ◶"]["bodies"].append(body)
                elif 7 <= body.house <= 9:
                    self.quadrant_distribution["3rd ◷"]["bodies"].append(body)
                elif 10 <= body.house <= 12:
                    self.quadrant_distribution["4th ◴"]["bodies"].append(body)

                if body.house in (1, 2, 3, 10, 11, 12):
                    self.hemisphere_distribution["East ←"]["bodies"].append(body)
                else:
                    self.hemisphere_distribution["West →"]["bodies"].append(body)

                if 1 <= body.house <= 6:
                    self.hemisphere_distribution["North ↓"]["bodies"].append(body)
                else:
                    self.hemisphere_distribution["South ↑"]["bodies"].append(body)

        for dist in (
            self.element_distribution,
            self.modality_distribution,
            self.polarity_distribution,
            self.quadrant_distribution,
            self.hemisphere_distribution,
        ):
            for key in dist:
                dist[key]["count"] = len(dist[key]["bodies"])

    def _calculate_element_modality_matrix(self) -> None:
        """Calculate the 2D distribution of the 14 standard chart bodies by element and modality."""
        self.element_modality_matrix = {
            el: {mod: {"count": 0, "bodies": []} for mod in MODALITIES} for el in ELEMENTS
        }
        distribution_names = set(ASTROLOGICAL_BODY_GROUPS["distribution_bodies"])
        bodies_for_matrix = [b for b in self.planets if b.name in distribution_names]

        for body in bodies_for_matrix:
            if body.sign:
                element = body.sign.element
                modality = body.sign.modality
                if (
                    element in self.element_modality_matrix
                    and modality in self.element_modality_matrix[element]
                ):
                    self.element_modality_matrix[element][modality]["bodies"].append(body)
                    self.element_modality_matrix[element][modality]["count"] += 1

    def get_body_by_name(self, name: str) -> Optional[Body]:
        """Return a celestial body or axis object by its name."""
        return self.bodies_dict.get(name)

    def get_bodies_by_type(self, body_type: BODY_TYPES) -> List[Body]:
        """Return all celestial bodies matching a specific valid body_type."""
        if body_type not in VALID_BODY_TYPES:
            raise ValueError(f"Invalid body_type: {body_type}. Valid types are: {VALID_BODY_TYPES}")
        return [b for b in self.bodies_dict.values() if b.body_type == body_type]

    def get_planets(self, include_luminaries: bool = True) -> List[Body]:
        """Return planets with optional luminary inclusion."""
        if include_luminaries:
            return [b for b in self.bodies_dict.values() if b.body_type in ("Planet", "Luminary")]
        return [b for b in self.bodies_dict.values() if b.body_type == "Planet"]

    def get_luminaries(self) -> List[Body]:
        """Return all luminaries (Sun and Moon)."""
        return [b for b in self.bodies_dict.values() if b.body_type == "Luminary"]

    def get_asteroids(self) -> List[Body]:
        """Return all asteroids."""
        return [b for b in self.bodies_dict.values() if b.body_type == "Asteroid"]

    def get_axes(self) -> List[Body]:
        """Return all chart axes (AC, MC, IC, DC)."""
        return [b for b in self.bodies_dict.values() if b.body_type == "Axis"]

    def get_lunar_nodes(self) -> List[Body]:
        """Return all lunar nodes."""
        return [b for b in self.bodies_dict.values() if b.body_type == "LunarNode"]

    def get_lilith_bodies(self) -> List[Body]:
        """Return all Lilith bodies."""
        return [b for b in self.bodies_dict.values() if b.body_type == "Lilith"]

    def get_bodies(
        self, filter_config: Optional[Union[BodyFilter, Dict[str, Any]]] = None
    ) -> List[Body]:
        """Return all celestial bodies matching an optional BodyFilter or filter dict."""
        if filter_config is None:
            return list(self.bodies_dict.values())
        if isinstance(filter_config, dict):
            filter_config = BodyFilter(**filter_config)
        return [b for b in self.bodies_dict.values() if filter_config.matches(b)]

    def get_bodies_by_names(self, names: List[str]) -> List[Body]:
        """Return celestial bodies matching any of the given names."""
        return [b for b in self.bodies_dict.values() if b.name in names]

    def get_bodies_by_signs(self, signs: List[str]) -> List[Body]:
        """Return celestial bodies positioned in any of the given signs."""
        return [b for b in self.bodies_dict.values() if b.sign.name in signs]

    def get_bodies_by_elements(self, elements: List[str]) -> List[Body]:
        """Return celestial bodies positioned in any of the given elements."""
        return [b for b in self.bodies_dict.values() if b.sign.element in elements]

    def get_bodies_by_modalities(self, modalities: List[str]) -> List[Body]:
        """Return celestial bodies positioned in any of the given modalities."""
        return [b for b in self.bodies_dict.values() if b.sign.modality in modalities]

    def get_bodies_by_houses(self, houses: List[int]) -> List[Body]:
        """Return celestial bodies positioned in any of the given house numbers."""
        return [b for b in self.bodies_dict.values() if b.house in houses]

    def get_bodies_by_dignities(self, dignities: List[str]) -> List[Body]:
        """Return celestial bodies having any of the given dignities."""
        return [b for b in self.bodies_dict.values() if b.dignity in dignities]

    def get_retrograde_bodies(self) -> List[Body]:
        """Return all retrograde celestial bodies."""
        return [b for b in self.bodies_dict.values() if b.is_retrograde]

    def get_direct_bodies(self) -> List[Body]:
        """Return all direct (non-retrograde) celestial bodies."""
        return [b for b in self.bodies_dict.values() if not b.is_retrograde]

    def get_bodies_in_house(self, house_number: int) -> List[Body]:
        """Return all celestial bodies in a specific house."""
        return [b for b in self.bodies_dict.values() if b.house == house_number]

    def get_bodies_in_sign(self, sign_name: str) -> List[Body]:
        """Return all celestial bodies in a specific zodiac sign."""
        return [b for b in self.bodies_dict.values() if b.sign.name == sign_name]

    def get_bodies_in_element(self, element: str) -> List[Body]:
        """Return all celestial bodies in a specific element."""
        return [b for b in self.bodies_dict.values() if b.sign.element == element]

    def get_bodies_in_modality(self, modality: str) -> List[Body]:
        """Return all celestial bodies in a specific modality."""
        return [b for b in self.bodies_dict.values() if b.sign.modality == modality]

    def get_bodies_with_dignity(self, dignity: str) -> List[Body]:
        """Return all celestial bodies with a specific planetary dignity."""
        return [b for b in self.bodies_dict.values() if b.dignity == dignity]

    def __repr__(self) -> str:
        return (
            f"NatalChart(name='{self.name}', datetime_utc={self.datetime_utc}, "
            f"lat={self.latitude}, lon={self.longitude})"
        )
