from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.git import GitHook
from tests.core.git.sample_repository import SampleRepository


class TestGitHook:
    BYPASS = "HSCAFFOLD_GITFLOW_BYPASS"

    @pytest.fixture(autouse=True)
    def _private_git(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.delenv(self.BYPASS, raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    @staticmethod
    def a_hook(root: Path, environment: Optional[Dict[str, str]] = None) -> GitHook:
        class AllowingGitHook(GitHook):
            async def judge(self) -> HookDecision:
                return HookDecision(verdict=HookVerdict.ALLOW, messages=[])

        return AllowingGitHook(root, environment)

    def test_the_bypass_setting_and_the_rule_are_named(self) -> None:
        assert GitHook.BYPASS_SETTING == self.BYPASS
        assert GitHook.RULE == "BR-F6-01, long-lived branches change only through pull requests."
        assert GitHook.DEFAULT_BRANCHES == ("main", "develop")

    def test_the_base_hook_cannot_be_built(self, root: Path) -> None:
        with pytest.raises(TypeError):
            GitHook(root)  # type: ignore[abstract]

    def test_a_subclass_gives_its_own_decision(self, root: Path) -> None:
        assert asyncio.run(self.a_hook(root, {}).judge()).verdict == HookVerdict.ALLOW

    def test_a_missing_harness_file_gives_the_default_branches(self, root: Path) -> None:
        assert self.a_hook(root, {}).long_lived() == ["develop", "main"]

    @pytest.mark.parametrize(
        ("text", "branches"),
        [
            ("", ["develop", "main"]),
            ("project:\n  name: demo\n", ["develop", "main"]),
            ("git:\n  host: plain\n", ["develop", "main"]),
            ("git:\n  main-branch: trunk\n", ["develop", "trunk"]),
            ("git:\n  development-branch: next\n", ["main", "next"]),
            ("git:\n  main-branch: trunk\n  development-branch: integration\n", ["integration", "trunk"]),
        ],
    )
    def test_the_long_lived_branches_are_read_from_the_harness_file(
        self, root: Path, text: str, branches: List[str]
    ) -> None:
        (root / "harness.yaml").write_text(text, encoding="utf-8")

        assert self.a_hook(root, {}).long_lived() == branches

    @pytest.mark.parametrize(
        ("environment", "bypassed"),
        [
            ({}, False),
            ({"HSCAFFOLD_GITFLOW_BYPASS": ""}, False),
            ({"HSCAFFOLD_GITFLOW_BYPASS": "1"}, True),
            ({"HSCAFFOLD_GITFLOW_BYPASS": "yes"}, True),
        ],
    )
    def test_only_a_non_empty_bypass_setting_bypasses(
        self, root: Path, environment: Dict[str, str], bypassed: bool
    ) -> None:
        assert self.a_hook(root, environment).bypassed() is bypassed

    def test_without_an_environment_the_hook_reads_that_of_the_process(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(self.BYPASS, "1")

        assert self.a_hook(root).bypassed() is True
