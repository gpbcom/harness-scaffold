from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.push.push import GitPushHook
from tests.core.git.sample_repository import SampleRepository


class TestGitPushHook:
    SHA = "a" * 40
    ZERO = "0" * 40

    @pytest.fixture(autouse=True)
    def _private_git(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.delenv("HSCAFFOLD_GITFLOW_BYPASS", raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        (root / "harness.yaml").write_text(
            "git:\n  main-branch: main\n  development-branch: develop\n", encoding="utf-8"
        )
        return root

    def update(self, ref: str) -> str:
        return f"refs/heads/feature/x {self.SHA} {ref} {self.ZERO}"

    def deletion(self, ref: str) -> str:
        return f"(delete) {self.ZERO} {ref} {self.SHA}"

    @staticmethod
    def judge(root: Path, lines: List[str], environment: Optional[Dict[str, str]] = None) -> HookDecision:
        return asyncio.run(GitPushHook(root, lines, environment or {}).judge())

    @pytest.mark.parametrize("ref", ["refs/heads/develop", "refs/heads/main"])
    def test_a_push_to_a_long_lived_branch_is_refused(self, root: Path, ref: str) -> None:
        decision = self.judge(root, [self.update(ref)])

        assert decision.verdict == HookVerdict.REFUSE
        assert "BR-F6-01" in " ".join(decision.messages)

    @pytest.mark.parametrize("ref", ["refs/heads/develop", "refs/heads/main"])
    def test_the_deletion_of_a_long_lived_branch_is_refused(self, root: Path, ref: str) -> None:
        decision = self.judge(root, [self.deletion(ref)])

        assert decision.verdict == HookVerdict.REFUSE
        assert "BR-F6-01" in " ".join(decision.messages)

    @pytest.mark.parametrize(
        "ref",
        ["refs/heads/feature/x", "refs/heads/feature/develop", "refs/heads/maintenance", "refs/tags/main"],
    )
    def test_a_push_to_another_ref_is_allowed(self, root: Path, ref: str) -> None:
        assert self.judge(root, [self.update(ref)]).verdict == HookVerdict.ALLOW

    def test_a_push_of_nothing_is_allowed(self, root: Path) -> None:
        assert self.judge(root, []).verdict == HookVerdict.ALLOW

    def test_one_long_lived_ref_among_others_refuses_the_push(self, root: Path) -> None:
        lines = [self.update("refs/heads/feature/x"), self.update("refs/heads/develop")]

        assert self.judge(root, lines).verdict == HookVerdict.REFUSE

    def test_the_configured_development_branch_is_protected(self, root: Path) -> None:
        (root / "harness.yaml").write_text("git:\n  development-branch: next\n", encoding="utf-8")

        assert self.judge(root, [self.update("refs/heads/next")]).verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize("ref", ["refs/heads/develop", "refs/heads/main"])
    def test_a_bypass_allows_a_push_to_a_long_lived_branch(self, root: Path, ref: str) -> None:
        lines = [self.update(ref), self.deletion(ref)]

        decision = self.judge(root, lines, {"HSCAFFOLD_GITFLOW_BYPASS": "1"})

        assert decision.verdict == HookVerdict.ALLOW
