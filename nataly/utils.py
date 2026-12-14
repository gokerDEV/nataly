# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Date/time and logging utilities for the Nataly library."""

import datetime
import logging
from typing import Optional

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


def setup_logging(level: str = "INFO", log_file: Optional[str] = None) -> None:
    """Configure logging specifically for the `nataly` package logger.

    Does not override the host application's root logger configuration.
    """
    log_level = getattr(logging, level.upper(), logging.INFO)
    pkg_logger = logging.getLogger("nataly")
    pkg_logger.setLevel(log_level)

    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

    # Replace previous non-NullHandler handlers configured on the package logger
    for existing in list(pkg_logger.handlers):
        if not isinstance(existing, logging.NullHandler):
            pkg_logger.removeHandler(existing)
            existing.close()

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    pkg_logger.addHandler(stream_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        pkg_logger.addHandler(file_handler)

    logger.setLevel(log_level)


def to_utc(dt_str: str, offset_str: str) -> datetime.datetime:
    """Convert a local datetime string and UTC offset string into a UTC-aware datetime.

    Args:
        dt_str: Local datetime as 'YYYY-MM-DD HH:MM' or 'YYYY-MM-DD HH:MM:SS'.
        offset_str: UTC offset string such as '+02:00', '-05:00', or 'Z'.

    Returns:
        Timezone-aware `datetime.datetime` in UTC.
    """
    cleaned_dt = dt_str.strip()
    parsed: Optional[datetime.datetime] = None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            parsed = datetime.datetime.strptime(cleaned_dt, fmt)
            break
        except ValueError:
            continue
    if parsed is None:
        raise ValueError(f"Invalid datetime string '{dt_str}'. Expected 'YYYY-MM-DD HH:MM[:SS]'.")

    cleaned_offset = offset_str.strip()
    if cleaned_offset.upper() == "Z":
        offset = datetime.timedelta(0)
    else:
        if not cleaned_offset or cleaned_offset[0] not in ("+", "-"):
            raise ValueError(
                f"Invalid offset string '{offset_str}'. Expected '+HH:MM' or '-HH:MM'."
            )
        sign = 1 if cleaned_offset[0] == "+" else -1
        parts = cleaned_offset[1:].split(":")
        if len(parts) != 2:
            raise ValueError(
                f"Invalid offset string '{offset_str}'. Expected '+HH:MM' or '-HH:MM'."
            )
        hours, minutes = int(parts[0]), int(parts[1])
        offset = datetime.timedelta(hours=sign * hours, minutes=sign * minutes)

    utc_dt = parsed - offset
    return utc_dt.replace(tzinfo=datetime.timezone.utc)


__all__ = [
    "setup_logging",
    "to_utc",
]
