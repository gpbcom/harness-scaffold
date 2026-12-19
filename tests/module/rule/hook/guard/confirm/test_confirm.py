from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.confirm.confirm import GuardConfirmHook


class TestGuardConfirmHook:
    @staticmethod
    def decide(root: Path, command: Optional[str]) -> HookDecision:
        event = HookEvent(name=HookName.GUARD_CONFIRM, tool="claude-code", cwd=str(root), command=command)
        return asyncio.run(GuardConfirmHook().decide(event, RuleHooksConfig()))

    def assert_refused(self, decision: HookDecision) -> None:
        assert decision.verdict == HookVerdict.REFUSE
        assert len(decision.messages) == 3
        assert decision.messages[0].startswith("Refused:")
        assert decision.messages[1].startswith("Rule: BR-F3-08 and REQ-T08-07")
        assert decision.messages[2].startswith("Allowed:")

    def test_the_hook_is_named_guard_confirm_for_the_tickets_module(self) -> None:
        assert GuardConfirmHook.NAME == HookName.GUARD_CONFIRM
        assert GuardConfirmHook.MODULE == "tickets"

    def test_the_hook_fails_closed(self) -> None:
        assert GuardConfirmHook.FAILS_CLOSED is True

    @pytest.mark.parametrize(
        "command",
        [
            "hscaffold upgrade --yes",
            "hscaffold uninstall --scope project --yes",
            "hscaffold rule add x --yes=true",
            "uv run hscaffold upgrade -y",
            "python -m hscaffold upgrade --yes",
            "/usr/local/bin/hscaffold upgrade --yes",
            "cd x && hscaffold upgrade --yes",
            'bash -c "hscaffold upgrade --yes"',
        ],
    )
    def test_a_yes_passed_to_hscaffold_is_refused_with_the_rule(self, tmp_path: Path, command: str) -> None:
        self.assert_refused(self.decide(tmp_path, command))

    def test_the_refusal_is_logged_at_info_without_the_command(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        command = "hscaffold upgrade --yes"
        with caplog.at_level(logging.INFO):
            self.decide(tmp_path, command)

        records = [record for record in caplog.records if record.levelno == logging.INFO]
        assert records
        assert all(command not in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize(
        "command", ["hscaffold upgrade", "hscaffold upgrade --dry-run", "git commit --yes", "ls", None]
    )
    def test_a_command_without_a_yes_for_hscaffold_is_allowed_with_no_message(
        self, tmp_path: Path, command: Optional[str]
    ) -> None:
        decision = self.decide(tmp_path, command)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_an_unreadable_command_is_refused(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, 'hscaffold upgrade "--yes')

        self.assert_refused(decision)
        assert "cannot be read" in decision.messages[0]
