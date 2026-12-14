# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Configuration management for ephemeris paths and orb presets."""

import copy
import logging
import os
from pathlib import Path
from typing import Dict, Optional, Union

from .constants import ORB_CONFIGS
from .models import OrbConfig

logger = logging.getLogger(__name__)

REQUIRED_EPHE_FILES = (
    "seas_18.se1",
    "sepl_18.se1",
    "semo_18.se1",
    "seplm18.se1",
    "semom18.se1",
)

OrbConfigMap = Dict[str, Dict[str, float]]


class NatalyConfig:
    """Configuration holder for Nataly library settings."""

    def __init__(self, ephe_path: Optional[str] = None) -> None:
        self._ephe_path: str = ephe_path or self._get_default_ephe_path()

    @property
    def ephe_path(self) -> str:
        """Return the configured ephemeris files directory."""
        return self._ephe_path

    @ephe_path.setter
    def ephe_path(self, path: str) -> None:
        """Set the ephemeris files directory."""
        self._ephe_path = path

    def _get_default_ephe_path(self) -> str:
        """Return the bundled package ephemeris directory."""
        current_dir = Path(__file__).resolve().parent
        return str(current_dir / "ephe")

    def validate_ephe_path(self) -> bool:
        """Return True if the ephemeris directory exists and contains .se1 files."""
        if not os.path.isdir(self._ephe_path):
            return False
        existing_files = set(os.listdir(self._ephe_path))
        return any(file in existing_files for file in REQUIRED_EPHE_FILES)

    def get_ephe_path(self) -> str:
        """Return the ephemeris directory path, logging a warning if files are missing."""
        if not self.validate_ephe_path():
            logger.warning(
                "Ephemeris files not found in '%s'. Falling back to Moshier ephemeris "
                "(asteroids may be unavailable).",
                self._ephe_path,
            )
        return self._ephe_path


_default_config = NatalyConfig()


def get_config() -> NatalyConfig:
    """Return the global configuration instance."""
    return _default_config


def set_ephe_path(path: str) -> None:
    """Set the global ephemeris directory path."""
    _default_config.ephe_path = path


def get_ephe_path() -> str:
    """Return the global ephemeris directory path."""
    return _default_config.get_ephe_path()


def create_config(ephe_path: Optional[str] = None) -> NatalyConfig:
    """Create a new standalone NatalyConfig instance."""
    return NatalyConfig(ephe_path)


def create_orb_config(
    system: str = "Default",
    custom_orbs: Optional[Union[OrbConfig, OrbConfigMap]] = None,
) -> OrbConfigMap:
    """Create an orb configuration dictionary from a preset name or custom orbs."""
    if custom_orbs is not None:
        if isinstance(custom_orbs, OrbConfig):
            return custom_orbs.to_dict()
        return OrbConfig.from_dict(custom_orbs).to_dict()
    if system not in ORB_CONFIGS:
        system = "Default"
    return copy.deepcopy(ORB_CONFIGS[system])


DEFAULT_ORB_CONFIG: OrbConfigMap = create_orb_config("Default")


def set_default_orb_config(config: Union[OrbConfig, OrbConfigMap]) -> None:
    """Set the global default orb configuration."""
    global DEFAULT_ORB_CONFIG
    if isinstance(config, OrbConfig):
        DEFAULT_ORB_CONFIG = config.to_dict()
    else:
        DEFAULT_ORB_CONFIG = OrbConfig.from_dict(config).to_dict()


def get_default_orb_config() -> OrbConfigMap:
    """Return a copy of the global default orb configuration."""
    return copy.deepcopy(DEFAULT_ORB_CONFIG)
