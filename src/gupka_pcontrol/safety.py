"""Политика безопасности для вызовов MCP-инструментов управления ПК."""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from gupka_pcontrol.config import SafetyConfig

DESTRUCTIVE_ARG_TOKENS: tuple[str, ...] = (
    "rm ",
    "del ",
    "remove-item",
    "format ",
    "shutdown",
    "stop-process",
    "taskkill",
    "reg delete",
)


class ActionDecision(StrEnum):
    """Решение о запуске вызова MCP-инструмента."""

    ALLOW = "allow"
    REQUIRE_CONFIRM = "require_confirm"


class ActionAssessment(BaseModel):
    """Результат проверки безопасности вызова инструмента."""

    model_config = ConfigDict(frozen=True)

    decision: ActionDecision
    reason: str


def _flatten_strings(value: object) -> list[str]:
    """Извлекает строковые представления значений аргументов для проверки токенов."""
    if isinstance(value, str):
        return [value.lower()]
    if isinstance(value, Mapping):
        parts: list[str] = []
        for nested in value.values():
            parts.extend(_flatten_strings(nested))
        return parts
    if isinstance(value, (list, tuple, set)):
        parts = []
        for item in value:
            parts.extend(_flatten_strings(item))
        return parts
    return []


def classify_tool_action(
    tool_name: str,
    arguments: Mapping[str, object],
    safety: SafetyConfig,
) -> ActionAssessment:
    """Определяет, требуется ли подтверждение пользователя перед вызовом инструмента."""
    if safety.auto_approve_all:
        return ActionAssessment(
            decision=ActionDecision.ALLOW,
            reason="auto_approve_all enabled",
        )

    normalized_tool = tool_name.lower()
    for pattern in safety.confirm_tool_patterns:
        if pattern.lower() in normalized_tool:
            return ActionAssessment(
                decision=ActionDecision.REQUIRE_CONFIRM,
                reason=f"tool matches confirm pattern '{pattern}'",
            )

    arg_texts = _flatten_strings(arguments)
    for text in arg_texts:
        for token in DESTRUCTIVE_ARG_TOKENS:
            if token in text:
                return ActionAssessment(
                    decision=ActionDecision.REQUIRE_CONFIRM,
                    reason=f"argument contains destructive token '{token.strip()}'",
                )

    return ActionAssessment(
        decision=ActionDecision.ALLOW,
        reason="standard ui action",
    )
