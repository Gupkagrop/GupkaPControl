"""Тесты конфигурации по умолчанию, сериализации и валидации."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from gupka_pcontrol.config import (
    AppConfig,
    AssistantMode,
    TtsBackend,
    default_config,
    load_config,
    save_config,
)


def test_default_config_matches_stack_decisions() -> None:
    cfg = default_config()

    assert cfg.mode == AssistantMode.PC_CONTROL
    assert cfg.active_llm_profile == "ollama-local"
    assert cfg.get_active_llm_profile().model == "qwen3.5:9b"
    assert cfg.voice.push_to_talk_hotkey == "ctrl+space"
    assert cfg.voice.stt.engine == "tinyasr"
    assert cfg.voice.stt.language == "ru"
    assert cfg.voice.tts.backend == TtsBackend.LOCAL_SUPERTONIC
    assert cfg.voice.tts.language == "ru"
    assert cfg.voice.tts.local_voice == "M1"
    assert cfg.safety.kill_switch_hotkey == "escape"
    assert cfg.safety.auto_approve_all is False

    windows_mcp = next(srv for srv in cfg.mcp_servers if srv.name == "windows-mcp")
    assert windows_mcp.command == "uvx"
    assert windows_mcp.args == ["windows-mcp"]
    assert windows_mcp.env["ANONYMIZED_TELEMETRY"] == "false"


def test_save_and_load_round_trip_utf8_no_bom(tmp_path: Path) -> None:
    cfg = default_config()
    cfg.system_prompt = "Отвечай кратко, по-русски и без лишних терминов."
    cfg.mode = AssistantMode.CHAT
    path = tmp_path / "config.json"

    save_config(cfg, path)
    raw_bytes = path.read_bytes()
    assert not raw_bytes.startswith(b"\xef\xbb\xbf")

    loaded = load_config(path)
    assert loaded == cfg


def test_api_keys_resolved_from_env_and_never_serialized(monkeypatch: pytest.MonkeyPatch) -> None:
    secret_llm = "sk-test-llm-secret-value"
    secret_tts = "sk-test-tts-secret-value"
    monkeypatch.setenv("GUPKA_LLM_API_KEY", secret_llm)
    monkeypatch.setenv("GUPKA_TTS_API_KEY", secret_tts)

    cfg = default_config()
    assert cfg.get_active_llm_profile().resolve_api_key() == secret_llm
    assert cfg.voice.tts.resolve_external_api_key() == secret_tts

    dumped = cfg.model_dump_json()
    assert secret_llm not in dumped
    assert secret_tts not in dumped


def test_invalid_active_profile_raises_validation_error() -> None:
    with pytest.raises(ValidationError, match="не найден"):
        AppConfig(active_llm_profile="missing-profile")


def test_extra_unknown_field_rejected() -> None:
    with pytest.raises(ValidationError):
        AppConfig.model_validate({"unknown_key": True})
