"""CLI protocol tests."""

import io
import json
import subprocess
import sys

import pytest

from nataly.cli import main


@pytest.mark.parametrize("command", ["chart", "positions", "aspects", "layout"])
def test_chart_commands(command: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert (
        main([command, "--datetime", "1990-02-27T07:15Z", "--lat", "38.42", "--lon", "27.15"]) == 0
    )
    out = capsys.readouterr()
    assert not out.err
    data = json.loads(out.out)
    assert data["schema_version"] == "1"
    assert data["data"]
    if command == "chart":
        assert len(data["data"]["bodies"]) == 23
        assert len(data["data"]["houses"]) == 12


def test_stdin(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "datetime": "1990-02-27T09:15",
                    "timezone": "Europe/Istanbul",
                    "latitude": 38.42,
                    "longitude": 27.15,
                }
            )
        ),
    )
    assert main(["chart", "--stdin"]) == 0
    out = json.loads(capsys.readouterr().out)["data"]
    assert out["datetime_utc"] == "1990-02-27T07:15:00+00:00"
    assert out["timezone_resolution"]["offset_seconds"] == 7200


def test_error_clean_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["chart", "--datetime", "1990-02-27T07:15Z", "--lat", "99", "--lon", "27.15"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Latitude" in captured.err


def test_module_invocation() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "nataly", "info"], check=True, capture_output=True, text=True
    )
    assert json.loads(result.stdout)["data"]["engine"] == "swiss-ephemeris"


def test_transit_cli(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    birth = {"datetime": "1990-02-27T07:15Z", "latitude": 38.42, "longitude": 27.15}
    current = {**birth, "datetime": "2026-12-26T12:00Z"}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"natal": birth, "transit": current})))
    assert main(["transit", "--stdin"]) == 0
    data = json.loads(capsys.readouterr().out)["data"]
    assert data["aspects"]
    assert len(data["layout"]["transit"]["bodies"]) == 23
