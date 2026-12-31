from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.git import GitHook


class TestScheduledBypass:
    BYPASS = "HSCAFFOLD_GITFLOW_BYPASS"
    SCHEDULED = "HSCAFFOLD_SCHEDULED"

    @staticmethod
    def a_hook(root: Path, environment: Dict[str, str]) -> GitHook:
        class AllowingGitHook(GitHook):
            async def judge(self) -> HookDecision:
                return HookDecision(verdict=HookVerdict.ALLOW, messages=[])

        return AllowingGitHook(root, environment)

    def test_the_bypass_works_without_the_mark(self, tmp_path: Path) -> None:
        assert self.a_hook(tmp_path, {self.BYPASS: "1"}).bypassed() is True

    @pytest.mark.parametrize("mark", ["1", "0", "false"])
    def test_a_scheduled_run_cannot_bypass_the_hooks(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, mark: str
    ) -> None:
        hook = self.a_hook(tmp_path, {self.BYPASS: "1", self.SCHEDULED: mark})

        with caplog.at_level(logging.WARNING):
            assert hook.bypassed() is False

        assert [record.levelno for record in caplog.records] == [logging.WARNING]

    def test_an_empty_mark_leaves_the_bypass_as_it_is(self, tmp_path: Path) -> None:
        assert self.a_hook(tmp_path, {self.BYPASS: "1", self.SCHEDULED: ""}).bypassed() is True
