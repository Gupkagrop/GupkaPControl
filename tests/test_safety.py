"""Тесты политики подтверждения опасных вызовов MCP-инструментов."""

from __future__ import annotations

import pytest

from gupka_pcontrol.config import SafetyConfig
from gupka_pcontrol.safety import ActionDecision, classify_tool_action


@pytest.mark.parametrize(
    "tool_name",
    ["click_tool", "type_tool", "snapshot_tool", "app_tool"],
)
def test_standard_ui_tools_allowed(tool_name: str) -> None:
    assessment = classify_tool_action(tool_name, {"x": 100, "y": 200}, SafetyConfig())
    assert assessment.decision == ActionDecision.ALLOW


@pytest.mark.parametrize(
    "tool_name",
    ["powershell_tool", "shell_tool", "delete_file", "kill_process"],
)
def test_dangerous_tool_names_require_confirmation(tool_name: str) -> None:
    assessment = classify_tool_action(tool_name, {}, SafetyConfig())
    assert assessment.decision == ActionDecision.REQUIRE_CONFIRM


def test_destructive_command_in_arguments_requires_confirmation() -> None:
    assessment = classify_tool_action(
        "run_action",
        {"nested": {"command": "Remove-Item -Recurse C:/temp"}},
        SafetyConfig(),
    )
    assert assessment.decision == ActionDecision.REQUIRE_CONFIRM
    assert "remove-item" in assessment.reason.lower()


def test_auto_approve_all_overrides_confirmation() -> None:
    safety = SafetyConfig(auto_approve_all=True)
    assessment = classify_tool_action(
        "powershell_tool",
        {"command": "Remove-Item -Recurse C:/temp"},
        safety,
    )
    assert assessment.decision == ActionDecision.ALLOW
    assert "auto_approve_all" in assessment.reason
