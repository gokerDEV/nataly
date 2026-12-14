"""Tests for the nataly.utils module."""

import datetime
import logging
from pathlib import Path
import pytest

from nataly.utils import setup_logging, to_utc


class TestToUtc:
    """Test cases for UTC conversion helper."""

    def test_positive_and_negative_offsets(self) -> None:
        dt_plus = to_utc("1990-02-27 09:15", "+02:00")
        assert dt_plus == datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)

        dt_minus = to_utc("1990-02-27 09:15:30", "-05:30")
        assert dt_minus == datetime.datetime(1990, 2, 27, 14, 45, 30, tzinfo=datetime.timezone.utc)

        dt_z = to_utc("2025-01-01 00:00:15", "Z")
        assert dt_z == datetime.datetime(2025, 1, 1, 0, 0, 15, tzinfo=datetime.timezone.utc)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with pytest.raises(ValueError, match="Invalid datetime string"):
            to_utc("27-02-1990", "+02:00")

        with pytest.raises(ValueError, match="Invalid offset string"):
            to_utc("1990-02-27 09:15", "02:00")

        with pytest.raises(ValueError, match="Invalid offset string"):
            to_utc("1990-02-27 09:15", "+0200")


class TestLoggingSetup:
    """Test cases for package-scoped logging configuration."""

    def test_setup_logging_console_and_file(self, tmp_path: Path) -> None:
        setup_logging("INFO")
        pkg_logger = logging.getLogger("nataly")
        assert pkg_logger.level == logging.INFO

        log_file = tmp_path / "nataly_test.log"
        setup_logging("DEBUG", str(log_file))
        assert pkg_logger.level == logging.DEBUG
        logging.getLogger("nataly.utils").debug("test log entry")
        for handler in pkg_logger.handlers:
            handler.flush()
        assert log_file.exists()
        assert "test log entry" in log_file.read_text(encoding="utf-8")
