"""Smoke-тесты CLI-интерфейса gupka-pcontrol."""

from __future__ import annotations

from pathlib import Path

import pytest

from gupka_pcontrol import __version__
from gupka_pcontrol.__main__ import main
from gupka_pcontrol.config import AppConfig, default_config, save_config


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["--version"])
    captured = capsys.readouterr()

    assert code == 0
    assert captured.out.strip() == __version__
    assert captured.err == ""


def test_cli_print_default_config(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["--print-default-config"])
    captured = capsys.readouterr()

    assert code == 0
    parsed = AppConfig.model_validate_json(captured.out)
    assert parsed == default_config()


def test_cli_check_config_valid(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "valid.json"
    save_config(default_config(), path)

    code = main(["--check-config", str(path)])
    captured = capsys.readouterr()

    assert code == 0
    assert "OK:" in captured.out
    assert captured.err == ""


def test_cli_check_config_missing_and_invalid(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing_code = main(["--check-config", str(tmp_path / "missing.json")])
    missing_out = capsys.readouterr()
    assert missing_code == 1
    assert missing_out.out == ""
    assert "Ошибка конфигурации" in missing_out.err

    invalid_path = tmp_path / "invalid.json"
    invalid_path.write_text('{"bad_field": 123}', encoding="utf-8")
    invalid_code = main(["--check-config", str(invalid_path)])
    invalid_out = capsys.readouterr()
    assert invalid_code == 1
    assert invalid_out.out == ""
    assert "Ошибка конфигурации" in invalid_out.err
