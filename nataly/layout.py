# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Geometric layout calculations for visualizing natal and transit charts."""

import math
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from .chart import NatalChart
from .engine import AstroEngine
from .models import Aspect, Body


class ChartLayout:
    """Calculate geometric coordinates required to render natal and optional transit charts."""

    def __init__(
        self,
        natal_chart: NatalChart,
        transit_chart: Optional[NatalChart] = None,
        transit_vs_natal_aspects: Optional[List[Aspect]] = None,
        radius: int = 300,
        rotation_angle: float = 0.0,
    ) -> None:
        self.natal_chart: NatalChart = natal_chart
        self.transit_chart: Optional[NatalChart] = transit_chart
        if transit_chart is not None and transit_vs_natal_aspects is None:
            engine = AstroEngine(
                orb_config=natal_chart.orb_config,
                ephe_path=natal_chart.ephe_path,
                house_system=natal_chart.house_system,
            )
            self.transit_vs_natal_aspects: List[Aspect] = engine.get_aspects(
                transit_chart.bodies_dict, natal_chart.bodies_dict
            )
        else:
            self.transit_vs_natal_aspects = transit_vs_natal_aspects or []

        self.radius: int = radius
        self.rotation_angle: float = rotation_angle
        self.center_x: int = radius
        self.center_y: int = radius

        self.house_layouts: List[Dict[str, Any]] = []
        self.body_layouts: List[Dict[str, Any]] = []
        self.aspect_layouts: List[Dict[str, Any]] = []
        self.transit_body_layouts: List[Dict[str, Any]] = []
        self.transit_aspect_layouts: List[Dict[str, Any]] = []

        self._calculate_all_layouts()

    def _get_coords(self, longitude: float, r: int) -> Tuple[float, float]:
        """Convert astrological ecliptic longitude to 2D screen coordinates."""
        angle_rad = math.radians(180.0 + self.rotation_angle - longitude)
        x = self.center_x + r * math.cos(angle_rad)
        y = self.center_y + r * math.sin(angle_rad)
        return x, y

    def _calculate_all_layouts(self) -> None:
        self._calculate_house_layouts()
        self.body_layouts = self._build_body_ring(
            chart=self.natal_chart,
            ring_radius=int(self.radius * 0.7),
            spoke_start_radius=int(self.radius * 0.4),
            step=-25,
        )
        self._calculate_aspect_layouts()
        if self.transit_chart is not None:
            self._calculate_transit_layouts(self.transit_chart)

    def _calculate_house_layouts(self) -> None:
        for i, house in enumerate(self.natal_chart.houses):
            start_x, start_y = self._get_coords(house.cusp_longitude, int(self.radius * 0.4))
            end_x, end_y = self._get_coords(house.cusp_longitude, self.radius)
            next_cusp_lon = self.natal_chart.houses[(i + 1) % 12].cusp_longitude
            diff = (next_cusp_lon - house.cusp_longitude + 360.0) % 360.0
            mid_house_lon = (house.cusp_longitude + diff / 2.0) % 360.0
            label_radius = int(self.radius * 0.45)
            label_x, label_y = self._get_coords(mid_house_lon, label_radius)
            self.house_layouts.append(
                {
                    "id": house.id,
                    "cusp_line_coords": ((start_x, start_y), (end_x, end_y)),
                    "label_coords": (label_x, label_y),
                }
            )

    def _build_body_ring(
        self,
        chart: NatalChart,
        ring_radius: int,
        spoke_start_radius: int,
        step: int,
    ) -> List[Dict[str, Any]]:
        """Build radial coordinates for all unique bodies in a chart."""
        longitude_map: Dict[float, List[Body]] = defaultdict(list)
        seen_names: set[str] = set()
        for body in list(chart.bodies_dict.values()):
            if body.name not in seen_names:
                seen_names.add(body.name)
                longitude_map[round(body.longitude, 1)].append(body)

        label_offset = 20
        layouts: List[Dict[str, Any]] = []

        for lon_group in longitude_map.values():
            for i, body in enumerate(lon_group):
                current_radius = ring_radius + (i * step)
                symbol_x, symbol_y = self._get_coords(body.longitude, current_radius)
                label_x, label_y = self._get_coords(body.longitude, current_radius + label_offset)
                line_start_x, line_start_y = self._get_coords(body.longitude, spoke_start_radius)

                layouts.append(
                    {
                        "name": body.name,
                        "dms": body.dms,
                        "is_retrograde": body.is_retrograde,
                        "symbol_coords": (symbol_x, symbol_y),
                        "label_coords": (label_x, label_y),
                        "line_coords": ((line_start_x, line_start_y), (symbol_x, symbol_y)),
                        "sign_symbol": body.sign.symbol,
                    }
                )
        return layouts

    def _calculate_aspect_layouts(self) -> None:
        natal_lookup = {b["name"]: b for b in self.body_layouts}
        for aspect in self.natal_chart.aspects:
            b1_layout = natal_lookup.get(aspect.body1.name)
            b2_layout = natal_lookup.get(aspect.body2.name)
            if b1_layout and b2_layout:
                start_x, start_y = b1_layout["line_coords"][0]
                end_x, end_y = b2_layout["line_coords"][0]
                self.aspect_layouts.append(
                    {
                        "type": aspect.aspect_type,
                        "symbol": aspect.symbol,
                        "orb_str": aspect.orb_str,
                        "line_coords": ((start_x, start_y), (end_x, end_y)),
                        "body1_name": aspect.body1.name,
                        "body2_name": aspect.body2.name,
                    }
                )

    def _calculate_transit_layouts(self, transit_chart: NatalChart) -> None:
        self.transit_body_layouts = self._build_body_ring(
            chart=transit_chart,
            ring_radius=int(self.radius * 0.9),
            spoke_start_radius=int(self.radius * 0.4),
            step=20,
        )
        transit_lookup = {b["name"]: b for b in self.transit_body_layouts}
        natal_lookup = {b["name"]: b for b in self.body_layouts}

        for aspect in self.transit_vs_natal_aspects:
            t_layout = transit_lookup.get(aspect.body1.name)
            n_layout = natal_lookup.get(aspect.body2.name)
            if t_layout and n_layout:
                start_x, start_y = t_layout["line_coords"][0]
                end_x, end_y = n_layout["line_coords"][0]
                self.transit_aspect_layouts.append(
                    {
                        "type": aspect.aspect_type,
                        "symbol": aspect.symbol,
                        "orb_str": aspect.orb_str,
                        "line_coords": ((start_x, start_y), (end_x, end_y)),
                        "transit_body_name": aspect.body1.name,
                        "natal_body_name": aspect.body2.name,
                    }
                )

    def get_data(self) -> Dict[str, Any]:
        """Return the complete geometric layout dictionary for rendering."""
        transit_data: Optional[Dict[str, Any]] = None
        if self.transit_chart is not None:
            transit_data = {
                "bodies": self.transit_body_layouts,
                "aspects": self.transit_aspect_layouts,
            }

        return {
            "radius": self.radius,
            "center": (self.center_x, self.center_y),
            "rotation_angle": self.rotation_angle,
            "natal": {
                "houses": self.house_layouts,
                "bodies": self.body_layouts,
                "aspects": self.aspect_layouts,
            },
            "transit": transit_data,
        }
