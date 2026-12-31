from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.git.git import GuardGitHook

MARKED = {"HSCAFFOLD_SCHEDULED": "1"}
OPERATIONS = [
    ("gh pr ready 3", "gh pr ready"),
    ("gh workflow run release.yml", "gh workflow run"),
    ("gh label delete stale", "gh label delete"),
    ("gh pr edit 3 --remove-label needs-maintainer-approval", "remove the label needs-maintainer-approval"),
    ("gh pr merge 3", "gh pr merge"),
    ("hscaffold ticket approve T9.37", "hscaffold ticket approve"),
    ("hscaffold release", "hscaffold release"),
]


class TestScheduledGuardGit:
    @staticmethod
    def decide(root: Path, command: str, environment: Dict[str, str]) -> HookDecision:
        event = HookEvent(name=HookName.GUARD_GIT, tool="claude-code", cwd=str(root), command=command)
        return asyncio.run(GuardGitHook(environment=environment).decide(event, RuleHooksConfig()))

    @staticmethod
    def assert_refused(decision: HookDecision, operation: str) -> None:
        assert decision.verdict == HookVerdict.REFUSE
        assert decision.messages == [
            f"Refused: a scheduled run cannot run {operation}.",
            f"Rule: {GuardGitHook.SCHEDULED_RULE}",
            "Allowed: A person runs it in their own session.",
        ]

    def test_the_rule_of_a_scheduled_run_is_named(self) -> None:
        assert GuardGitHook.SCHEDULED_RULE == "REQ-T08-08, a scheduled run takes no action reserved to a person."

    @pytest.mark.parametrize(("command", "operation"), OPERATIONS)
    def test_a_reserved_operation_is_refused_under_the_mark_of_the_environment(
        self, tmp_path: Path, command: str, operation: str
    ) -> None:
        self.assert_refused(self.decide(tmp_path, command, MARKED), operation)

    @pytest.mark.parametrize(("command", "operation"), OPERATIONS)
    def test_a_reserved_operation_is_refused_under_the_mark_of_its_own_command(
        self, tmp_path: Path, command: str, operation: str
    ) -> None:
        self.assert_refused(self.decide(tmp_path, f"HSCAFFOLD_SCHEDULED=1 {command}", {}), operation)

    def test_without_the_mark_the_decision_is_the_one_of_today(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, "gh pr ready 3", {})

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_a_command_that_is_not_reserved_is_allowed_under_the_mark(self, tmp_path: Path) -> None:
        decision = self.decide(tmp_path, "hscaffold board watch", MARKED)

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
