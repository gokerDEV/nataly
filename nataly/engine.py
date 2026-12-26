# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Core astrological calculation engine powered by Swiss Ephemeris."""

import datetime
import math
from typing import Dict, List, Optional, Tuple, Union

import swisseph as swe

from .config import OrbConfigMap, get_default_orb_config, get_ephe_path
from .constants import (
    ALL_BODY_NAMES,
    ASPECT_DATA,
    ASTROLOGICAL_BODY_GROUPS,
    BODY_TYPES,
    BODY_TYPE_MAPPINGS,
    DIGNITY_RULES,
    HOUSE_SYSTEMS,
    ORB_ASPECT_GROUPS,
    ORB_BODY_GROUPS,
    PLANET_MAPPING_SWE,
    SIGN_NAMES_BY_DEGREE,
)
from .models import Aspect, Body, House, OrbConfig, Sign, get_sign

AspectCandidate = Tuple[str, Dict[str, object], float]

ASPECT_STRENGTH: Dict[str, int] = {
    "Conjunction": 1,
    "Opposition": 2,
    "Trine": 3,
    "Square": 4,
    "Sextile": 5,
    "Quincunx": 6,
    "Semisquare": 7,
    "Sesquiquadrate": 8,
    "Semisextile": 9,
    "Quintile": 10,
    "Biquintile": 11,
}


def _ecliptic_longitude_to_declination(longitude_deg: float, obliquity_deg: float) -> float:
    """Convert an ecliptic longitude (with latitude = 0) to equatorial declination."""
    sin_decl = math.sin(math.radians(obliquity_deg)) * math.sin(math.radians(longitude_deg))
    sin_decl = max(-1.0, min(1.0, sin_decl))
    return math.degrees(math.asin(sin_decl))


class AstroEngine:
    """Core class that performs astrological calculations and returns structured models."""

    def __init__(
        self,
        orb_config: Optional[Union[OrbConfig, OrbConfigMap]] = None,
        ephe_path: Optional[str] = None,
        house_system: str = "P",
    ) -> None:
        if orb_config is None:
            self.orb_config: OrbConfigMap = get_default_orb_config()
        elif isinstance(orb_config, OrbConfig):
            self.orb_config = orb_config.to_dict()
        else:
            # Accept either canonical 'orb_*' dict or simplified user dict
            if any(k.startswith("orb_") for k in orb_config):
                self.orb_config = dict(orb_config)
            else:
                self.orb_config = OrbConfig.from_dict(orb_config).to_dict()

        self.ephe_path: str = ephe_path if ephe_path is not None else get_ephe_path()
        swe.set_ephe_path(self.ephe_path)

        if house_system not in HOUSE_SYSTEMS:
            valid = ", ".join(sorted(HOUSE_SYSTEMS.keys()))
            raise ValueError(f"Unsupported house_system '{house_system}'. Valid values: {valid}")
        self.house_system: str = house_system
        self._house_system_code: bytes = HOUSE_SYSTEMS[house_system]
        self.chart_angles: List[str] = list(ASTROLOGICAL_BODY_GROUPS["chart_angles"])

    def _get_sign_from_longitude(self, longitude: float) -> Sign:
        """Return zodiac Sign object corresponding to an ecliptic longitude."""
        sign_index = int((longitude % 360.0) / 30.0)
        sign_name = SIGN_NAMES_BY_DEGREE[sign_index]
        sign = get_sign(sign_name)
        if sign is None:
            raise ValueError(f"Unknown zodiac sign for longitude {longitude}")
        return sign

    def _get_house_from_longitude(self, longitude: float, house_cusps: List[float]) -> int:
        """Return house number (1-12) for a longitude given the 12 house cusps."""
        ac_longitude = house_cusps[0]
        normalized_longitude = (longitude - ac_longitude + 360.0) % 360.0
        for i in range(12):
            cusp_start = (house_cusps[i] - ac_longitude + 360.0) % 360.0
            cusp_end = (house_cusps[(i + 1) % 12] - ac_longitude + 360.0) % 360.0
            if cusp_end < cusp_start:
                if normalized_longitude >= cusp_start or normalized_longitude < cusp_end:
                    return i + 1
            elif cusp_start <= normalized_longitude < cusp_end:
                return i + 1
        return 12

    def _get_dignity(self, body_name: str, sign_name: str) -> str:
        """Return planetary dignity (domicile, exaltation, detriment, fall) or empty string."""
        for dignity, rules in DIGNITY_RULES.items():
            if body_name in rules:
                rule_sign = rules[body_name]
                if isinstance(rule_sign, list) and sign_name in rule_sign:
                    return dignity
                if rule_sign == sign_name:
                    return dignity
        return ""

    def _get_body_type(self, body_name: str) -> BODY_TYPES:
        """Return the celestial body type classification."""
        return BODY_TYPE_MAPPINGS.get(body_name, "Planet")

    def _get_categorized_orb(self, aspect_name: str, p1_name: str, p2_name: str) -> float:
        """Determine the orb limit for a body pair and aspect."""

        def get_orb_group(name: str) -> Optional[str]:
            for group_key, group_list in ORB_BODY_GROUPS.items():
                if name in group_list:
                    return group_key
            return None

        group1 = get_orb_group(p1_name)
        group2 = get_orb_group(p2_name)
        group = group1 or group2 or "orb_other_bodies"

        if group1 and group2:
            if group1 == "orb_other_bodies":
                group = group2
            elif group2 == "orb_other_bodies":
                group = group1
            else:
                group = group1

        if aspect_name in ORB_ASPECT_GROUPS["major"]:
            orb_type = "major"
        elif aspect_name in ORB_ASPECT_GROUPS["sextile"]:
            orb_type = "sextile"
        elif aspect_name in ORB_ASPECT_GROUPS["adjustment"]:
            orb_type = "adjustment"
        elif aspect_name in ORB_ASPECT_GROUPS["tension"]:
            orb_type = "tension"
        elif aspect_name in ORB_ASPECT_GROUPS["creative"]:
            orb_type = "creative"
        else:
            orb_type = "major"

        config = self.orb_config.get(group, {})
        return float(config.get(orb_type, 0.0))

    def _calculate_angular_difference(self, lon1: float, lon2: float) -> float:
        """Return the shortest angular distance (0-180) between two longitudes."""
        diff = abs(lon1 - lon2) % 360.0
        return min(diff, 360.0 - diff)

    def _get_true_obliquity(self, jd_utc: float) -> float:
        """Return the true obliquity of the ecliptic in degrees at Julian Day jd_utc."""
        ecl_nut, _ = swe.calc_ut(jd_utc, swe.ECL_NUT)
        return float(ecl_nut[0])

    def get_planets_and_houses(
        self,
        dt_utc: datetime.datetime,
        lat: float,
        lon: float,
    ) -> Tuple[Dict[str, Body], List[House]]:
        """Calculate celestial body positions and house cusps."""
        if dt_utc.tzinfo is not None:
            dt_utc = dt_utc.astimezone(datetime.timezone.utc)
        ut_hours = (
            dt_utc.hour
            + dt_utc.minute / 60.0
            + dt_utc.second / 3600.0
            + dt_utc.microsecond / 3_600_000_000.0
        )
        jd_utc = swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, ut_hours)
        raw_house_cusps, ascmc, _cusp_speeds, ascmc_speeds = swe.houses_ex2(
            jd_utc, lat, lon, self._house_system_code
        )
        house_cusps: List[float] = [float(c) for c in raw_house_cusps]
        true_obliquity = self._get_true_obliquity(jd_utc)

        bodies_dict: Dict[str, Body] = {}

        for name in ALL_BODY_NAMES:
            planet_id = PLANET_MAPPING_SWE.get(name)
            lon_val = 0.0
            lat_val = 0.0
            decl_val = 0.0
            speed = 0.0

            if name in self.chart_angles:
                if name == "AC":
                    lon_val = float(ascmc[0])
                    speed = float(ascmc_speeds[0])
                elif name == "MC":
                    lon_val = float(ascmc[1])
                    speed = float(ascmc_speeds[1])
                elif name == "IC":
                    lon_val = (float(ascmc[1]) + 180.0) % 360.0
                    speed = float(ascmc_speeds[1])
                elif name == "DC":
                    lon_val = (float(ascmc[0]) + 180.0) % 360.0
                    speed = float(ascmc_speeds[0])
                else:
                    continue
                decl_val = _ecliptic_longitude_to_declination(lon_val, true_obliquity)
            elif name == "South Node":
                if "True Node" in bodies_dict:
                    true_node = bodies_dict["True Node"]
                    lon_val = (true_node.longitude + 180.0) % 360.0
                    speed = true_node.speed
                    lat_val = -true_node.latitude
                    decl_val = -true_node.declination
                else:
                    continue
            elif planet_id is not None:
                try:
                    ecl_output, _ = swe.calc_ut(jd_utc, planet_id, swe.FLG_SPEED)
                    lon_val = float(ecl_output[0])
                    lat_val = float(ecl_output[1])
                    speed = float(ecl_output[3])

                    equ_output, _ = swe.calc_ut(
                        jd_utc, planet_id, swe.FLG_SPEED | swe.FLG_EQUATORIAL
                    )
                    decl_val = float(equ_output[1])
                except swe.Error:
                    continue
            else:
                continue

            sign = self._get_sign_from_longitude(lon_val)
            house = self._get_house_from_longitude(lon_val, house_cusps)
            dignity = self._get_dignity(name, sign.name)
            body_type = self._get_body_type(name)

            bodies_dict[name] = Body(
                name=name,
                body_type=body_type,
                longitude=lon_val,
                speed=speed,
                is_retrograde=(speed < 0.0 and name not in self.chart_angles),
                sign=sign,
                house=house,
                dignity=dignity,
                latitude=lat_val,
                declination=decl_val,
            )

        houses_list: List[House] = []
        for i in range(12):
            cusp_lon = house_cusps[i]
            sign = self._get_sign_from_longitude(cusp_lon)
            classic_ruler = bodies_dict.get(sign.classic_ruler)
            modern_ruler = bodies_dict.get(sign.modern_ruler) if sign.modern_ruler else None
            cusp_declination = _ecliptic_longitude_to_declination(cusp_lon, true_obliquity)

            houses_list.append(
                House(
                    id=i + 1,
                    cusp_longitude=cusp_lon,
                    sign=sign,
                    classic_ruler=classic_ruler,
                    modern_ruler=modern_ruler,
                    classic_ruler_house=classic_ruler.house if classic_ruler else None,
                    modern_ruler_house=modern_ruler.house if modern_ruler else None,
                    declination=cusp_declination,
                )
            )
        return bodies_dict, houses_list

    def _is_aspect_applying(
        self,
        lon1: float,
        speed1: float,
        lon2: float,
        speed2: float,
        target_angle: float,
    ) -> bool:
        """Return True if the angular separation between two bodies is approaching target_angle."""
        dt_days = 1e-5  # ~0.864 seconds forward step
        current_err = abs(self._calculate_angular_difference(lon1, lon2) - target_angle)
        next_lon1 = (lon1 + speed1 * dt_days) % 360.0
        next_lon2 = (lon2 + speed2 * dt_days) % 360.0
        next_err = abs(self._calculate_angular_difference(next_lon1, next_lon2) - target_angle)
        return next_err < current_err

    def get_aspects(
        self,
        bodies1: Dict[str, Body],
        bodies2: Optional[Dict[str, Body]] = None,
    ) -> List[Aspect]:
        """Calculate aspects within one chart or between two distinct charts."""
        single_chart = bodies2 is None or bodies1 is bodies2
        target_bodies = bodies1 if bodies2 is None else bodies2

        aspects: List[Aspect] = []
        processed_pairs: set[Tuple[str, str]] = set()
        b1_items = list(bodies1.values())
        b2_items = list(target_bodies.values())

        for body1 in b1_items:
            for body2 in b2_items:
                if single_chart:
                    if body1.name == body2.name:
                        continue
                    sorted_names = sorted((body1.name, body2.name))
                    pair_key = (sorted_names[0], sorted_names[1])
                    if pair_key in processed_pairs:
                        continue
                    processed_pairs.add(pair_key)

                angular_diff = self._calculate_angular_difference(body1.longitude, body2.longitude)

                valid_aspects: List[AspectCandidate] = []
                for aspect_name, aspect_data in ASPECT_DATA.items():
                    exact_angle = float(aspect_data["angle"])  # type: ignore[arg-type]
                    orb_diff = angular_diff - exact_angle
                    orb_limit = self._get_categorized_orb(aspect_name, body1.name, body2.name)

                    if abs(orb_diff) <= orb_limit:
                        valid_aspects.append((aspect_name, aspect_data, orb_diff))

                best_aspect = self._resolve_aspect_conflicts(valid_aspects)

                if best_aspect is not None:
                    aspect_name, aspect_data, orb_diff = best_aspect
                    exact_angle = float(aspect_data["angle"])  # type: ignore[arg-type]
                    target_speed = body2.speed if single_chart else 0.0
                    is_applying = self._is_aspect_applying(
                        lon1=body1.longitude,
                        speed1=body1.speed,
                        lon2=body2.longitude,
                        speed2=target_speed,
                        target_angle=exact_angle,
                    )

                    aspects.append(
                        Aspect(
                            body1=body1,
                            body2=body2,
                            aspect_type=aspect_name,
                            symbol=str(aspect_data["symbol"]),
                            orb=orb_diff,
                            is_applying=is_applying,
                        )
                    )
        return aspects

    def _resolve_aspect_conflicts(
        self, valid_aspects: List[AspectCandidate]
    ) -> Optional[AspectCandidate]:
        """Resolve aspect conflicts by preferring stronger aspects when within orb."""
        if not valid_aspects:
            return None

        aspect_groups: Dict[int, List[AspectCandidate]] = {}
        for aspect_name, aspect_data, orb_diff in valid_aspects:
            strength = ASPECT_STRENGTH.get(aspect_name, 99)
            aspect_groups.setdefault(strength, []).append((aspect_name, aspect_data, orb_diff))

        for strength in sorted(ASPECT_STRENGTH.values()):
            if strength in aspect_groups:
                aspects_in_group = aspect_groups[strength]
                if len(aspects_in_group) > 1:
                    aspects_in_group.sort(key=lambda x: abs(x[2]))

                aspect_name = aspects_in_group[0][0]
                if not self._has_aspect_conflict(aspect_name, aspect_groups, strength):
                    return aspects_in_group[0]

        return None

    def _has_aspect_conflict(
        self,
        aspect_name: str,
        aspect_groups: Dict[int, List[AspectCandidate]],
        current_strength: int,
    ) -> bool:
        """Return True if a weak minor aspect conflicts with a stronger major aspect."""
        conflicts: Dict[str, List[str]] = {
            "Semisextile": ["Conjunction", "Opposition", "Trine", "Square", "Sextile"],
            "Quincunx": ["Conjunction", "Opposition", "Trine", "Square", "Sextile"],
            "Quintile": ["Conjunction", "Opposition", "Trine", "Square", "Sextile"],
            "Biquintile": ["Conjunction", "Opposition", "Trine", "Square", "Sextile"],
        }

        if aspect_name not in conflicts:
            return False

        for conflict_aspect in conflicts[aspect_name]:
            conflict_strength = ASPECT_STRENGTH.get(conflict_aspect, 99)
            if conflict_strength < current_strength and conflict_strength in aspect_groups:
                return True

        return False
