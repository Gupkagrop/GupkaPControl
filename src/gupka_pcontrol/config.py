"""Модели конфигурации, значения по умолчанию и безопасное чтение/запись JSON."""

from __future__ import annotations

import os
from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DEFAULT_SYSTEM_PROMPT = (
    "Ты — GupkaPControl, локальный голосовой ИИ-ассистент для Windows. "
    "Отвечай кратко, по-русски и естественно для озвучки. "
    "В режиме общения поддерживай живой диалог без лишних действий на ПК. "
    "В режиме управления ПК выполняй задачи пользователя через доступные MCP-инструменты "
    "и честно предупреждай перед потенциально опасными операциями."
)

DEFAULT_CONFIRM_PATTERNS: list[str] = [
    "shell",
    "powershell",
    "cmd",
    "delete",
    "remove",
    "kill",
    "terminate",
    "shutdown",
    "reboot",
    "registry",
]


class AssistantMode(StrEnum):
    """Режим работы ассистента: обычный диалог или управление ПК."""

    CHAT = "chat"
    PC_CONTROL = "pc_control"


class TtsBackend(StrEnum):
    """Поддерживаемые движки синтеза речи."""

    LOCAL_SUPERTONIC = "local_supertonic"
    EXTERNAL_OPENAI = "external_openai"
    DISABLED = "disabled"


class StrictModel(BaseModel):
    """Базовая модель конфигурации, запрещающая неизвестные поля."""

    model_config = ConfigDict(extra="forbid")


class LlmProviderProfile(StrictModel):
    """Профиль OpenAI-совместимого LLM-провайдера (локального или облачного)."""

    name: str = Field(min_length=1)
    base_url: str = "http://localhost:11434/v1"
    model: str = "qwen3.5:9b"
    api_key_env: str = "GUPKA_LLM_API_KEY"
    timeout_seconds: float = Field(default=60.0, gt=0.0)

    def resolve_api_key(self) -> str | None:
        """Возвращает API-ключ из переменной окружения без хранения в JSON."""
        value = os.environ.get(self.api_key_env)
        return value if value else None


class SttConfig(StrictModel):
    """Настройки локального распознавания речи."""

    engine: Literal["tinyasr"] = "tinyasr"
    language: str = "ru"
    threads: int = Field(default=4, ge=1, le=32)


class TtsConfig(StrictModel):
    """Настройки локального (Supertonic 3) и внешнего TTS-провайдера."""

    backend: TtsBackend = TtsBackend.LOCAL_SUPERTONIC
    language: str = "ru"
    local_voice: str = "M1"
    external_base_url: str = "https://api.openai.com/v1"
    external_model: str = "gpt-4o-mini-tts"
    external_voice: str = "alloy"
    external_api_key_env: str = "GUPKA_TTS_API_KEY"

    def resolve_external_api_key(self) -> str | None:
        """Возвращает API-ключ внешнего TTS из переменной окружения."""
        value = os.environ.get(self.external_api_key_env)
        return value if value else None


class VoiceConfig(StrictModel):
    """Параметры голосового контура и горячей клавиши Push-to-Talk."""

    push_to_talk_hotkey: str = "ctrl+space"
    stt: SttConfig = Field(default_factory=SttConfig)
    tts: TtsConfig = Field(default_factory=TtsConfig)


class McpServerConfig(StrictModel):
    """Описание запускаемого MCP-сервера."""

    name: str = Field(min_length=1)
    command: str = Field(min_length=1)
    args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)
    enabled: bool = True


class SafetyConfig(StrictModel):
    """Политика подтверждения опасных действий и экстренного стопа."""

    auto_approve_all: bool = False
    kill_switch_hotkey: str = "escape"
    confirm_tool_patterns: list[str] = Field(default_factory=lambda: list(DEFAULT_CONFIRM_PATTERNS))


def _default_llm_profiles() -> list[LlmProviderProfile]:
    return [
        LlmProviderProfile(
            name="ollama-local",
            base_url="http://localhost:11434/v1",
            model="qwen3.5:9b",
            api_key_env="GUPKA_LLM_API_KEY",
        )
    ]


def _default_mcp_servers() -> list[McpServerConfig]:
    return [
        McpServerConfig(
            name="windows-mcp",
            command="uvx",
            args=["windows-mcp"],
            env={"ANONYMIZED_TELEMETRY": "false"},
            enabled=True,
        )
    ]


class AppConfig(StrictModel):
    """Корневая конфигурация GupkaPControl."""

    mode: AssistantMode = AssistantMode.PC_CONTROL
    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    active_llm_profile: str = "ollama-local"
    llm_profiles: list[LlmProviderProfile] = Field(default_factory=_default_llm_profiles)
    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    mcp_servers: list[McpServerConfig] = Field(default_factory=_default_mcp_servers)
    safety: SafetyConfig = Field(default_factory=SafetyConfig)

    @model_validator(mode="after")
    def _validate_active_profile(self) -> AppConfig:
        available = {profile.name for profile in self.llm_profiles}
        if self.active_llm_profile not in available:
            msg = (
                f"Активный LLM-профиль '{self.active_llm_profile}' не найден. "
                f"Доступные: {sorted(available)}"
            )
            raise ValueError(msg)
        return self

    def get_active_llm_profile(self) -> LlmProviderProfile:
        """Возвращает текущий активный профиль LLM."""
        for profile in self.llm_profiles:
            if profile.name == self.active_llm_profile:
                return profile
        msg = f"Активный LLM-профиль '{self.active_llm_profile}' отсутствует"
        raise KeyError(msg)


def default_config() -> AppConfig:
    """Создаёт конфигурацию со значениями по умолчанию."""
    return AppConfig()


def load_config(path: Path) -> AppConfig:
    """Читает и валидирует JSON-конфигурацию в UTF-8 без BOM."""
    raw = path.read_text(encoding="utf-8")
    return AppConfig.model_validate_json(raw)


def save_config(config: AppConfig, path: Path) -> None:
    """Сохраняет JSON-конфигурацию в UTF-8 без BOM."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = config.model_dump_json(indent=2)
    path.write_text(f"{serialized}\n", encoding="utf-8", newline="\n")
