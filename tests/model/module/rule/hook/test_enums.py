from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookKind, HookMode, HookName, HookVerdict


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "expected"),
        [
            (
                HookKind,
                {
                    "AFTER_WRITE": "after-write",
                    "AGENT_STOP": "agent-stop",
                    "BEFORE_SHELL": "before-shell",
                    "BEFORE_TOOL": "before-tool",
                    "BEFORE_WRITE": "before-write",
                    "NOTIFICATION": "notification",
                    "SESSION_START": "session-start",
                },
            ),
            (HookMode, {"CI": "ci", "LOCAL": "local"}),
            (
                HookName,
                {
                    "CHECK_TOUCHED": "check-touched",
                    "FORMAT_EDITED": "format-edited",
                    "GUARD_CONFIRM": "guard-confirm",
                    "GUARD_GIT": "guard-git",
                    "GUARD_OWNERSHIP": "guard-ownership",
                    "GUARD_ROLE": "guard-role",
                    "NOTIFY": "notify",
                    "SYNC_BRANCHES": "sync-branches",
                },
            ),
            (HookVerdict, {"ALLOW": "allow", "REFUSE": "refuse", "REPORT": "report"}),
        ],
    )
    def test_each_enum_has_its_exact_members_and_values(self, enum: Type[StrEnum], expected: Dict[str, str]) -> None:
        assert {member.name: member.value for member in enum} == expected

    def test_a_hook_name_is_built_from_its_value(self) -> None:
        assert HookName("check-touched") is HookName.CHECK_TOUCHED

    def test_the_guard_confirm_name_is_built_from_its_value(self) -> None:
        assert HookName("guard-confirm") is HookName.GUARD_CONFIRM

    def test_the_hook_catalogue_has_eight_names(self) -> None:
        assert len(HookName) == 8

    def test_the_notify_name_is_built_from_its_value(self) -> None:
        assert HookName("notify") is HookName.NOTIFY

    def test_a_hook_mode_is_built_from_its_value(self) -> None:
        assert HookMode("ci") is HookMode.CI

    @pytest.mark.parametrize("value", ["check_touched", "", "block"])
    def test_an_unknown_hook_verdict_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid HookVerdict"):
            HookVerdict(value)

    @pytest.mark.parametrize("value", ["after_write", "", "before-all"])
    def test_an_unknown_hook_kind_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid HookKind"):
            HookKind(value)

    @pytest.mark.parametrize("value", ["remote", "", "CI"])
    def test_an_unknown_hook_mode_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid HookMode"):
            HookMode(value)
