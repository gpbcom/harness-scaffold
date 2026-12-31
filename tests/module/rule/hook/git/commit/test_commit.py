from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.extension.pack.hook.formatter.formatter import HookFormatter
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.commit.commit import GitCommitHook
from tests.core.git.sample_repository import SampleRepository


class TestGitCommitHook:
    REWRITE = "import sys, pathlib\npathlib.Path(sys.argv[1]).write_text('formatted\\n', encoding='utf-8')\n"

    @pytest.fixture(autouse=True)
    def _private_git(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.delenv("HSCAFFOLD_GITFLOW_BYPASS", raising=False)

    @staticmethod
    def git(root: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        (root / "harness.yaml").write_text(
            "git:\n  main-branch: main\n  development-branch: develop\n", encoding="utf-8"
        )
        self.git(root, "add", "harness.yaml")
        self.git(root, "commit", "-q", "-m", "Configure the harness")
        self.git(root, "switch", "-q", "-C", "feature/x")
        return root

    def a_set(self, tmp_path: Path, program: Optional[str] = None, needs: Optional[List[str]] = None) -> List[HookSet]:
        script = tmp_path / "stand_in_formatter.py"
        script.write_text(self.REWRITE, encoding="utf-8")
        command = [program, "{file}"] if program else [sys.executable, str(script), "{file}"]
        formatter = HookFormatter(name="stand-in", pattern=r"\.py$", command=command, needs=needs or [])
        return [HookSet(pack="demo", formatters=[formatter], checks=[])]

    def stage(self, root: Path, name: str, text: str = "x   =  1\n") -> None:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.git(root, "add", name)

    @staticmethod
    def judge(root: Path, sets: List[HookSet], environment: Optional[Dict[str, str]] = None) -> HookDecision:
        return asyncio.run(GitCommitHook(root, environment or {}, sets=sets).judge())

    @pytest.mark.parametrize("branch", ["develop", "main"])
    def test_a_commit_on_a_long_lived_branch_is_refused(self, root: Path, tmp_path: Path, branch: str) -> None:
        self.git(root, "switch", "-q", "-C", branch)
        self.stage(root, "src/new.py")

        decision = self.judge(root, self.a_set(tmp_path))

        assert decision.verdict == HookVerdict.REFUSE
        assert "BR-F6-01" in " ".join(decision.messages)
        assert self.git(root, "show", ":src/new.py") == "x   =  1\n"

    def test_a_commit_on_the_configured_main_branch_is_refused(self, root: Path, tmp_path: Path) -> None:
        (root / "harness.yaml").write_text("git:\n  main-branch: trunk\n", encoding="utf-8")
        self.git(root, "switch", "-q", "-C", "trunk")

        assert self.judge(root, self.a_set(tmp_path)).verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize("branch", ["develop", "main"])
    def test_a_bypass_allows_a_commit_on_a_long_lived_branch(self, root: Path, tmp_path: Path, branch: str) -> None:
        self.git(root, "switch", "-q", "-C", branch)

        decision = self.judge(root, self.a_set(tmp_path), {"HSCAFFOLD_GITFLOW_BYPASS": "1"})

        assert decision.verdict == HookVerdict.ALLOW

    def test_a_staged_file_on_a_work_branch_is_formatted_and_staged_again(self, root: Path, tmp_path: Path) -> None:
        self.stage(root, "src/new.py")
        self.stage(root, "src/app.py")

        decision = self.judge(root, self.a_set(tmp_path))

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []
        assert self.git(root, "show", ":src/new.py") == "formatted\n"
        assert self.git(root, "show", ":src/app.py") == "formatted\n"
        assert self.git(root, "diff", "--name-only") == ""

    def test_a_file_the_formatter_does_not_match_is_left_as_staged(self, root: Path, tmp_path: Path) -> None:
        self.stage(root, "notes.txt")

        decision = self.judge(root, self.a_set(tmp_path))

        assert decision.verdict == HookVerdict.ALLOW
        assert (root / "notes.txt").read_text(encoding="utf-8") == "x   =  1\n"

    def test_a_file_that_is_not_staged_is_not_formatted(self, root: Path, tmp_path: Path) -> None:
        (root / "src" / "app.py").write_text("changed\n", encoding="utf-8")
        (root / "untracked.py").write_text("untracked\n", encoding="utf-8")

        self.judge(root, self.a_set(tmp_path))

        assert (root / "src" / "app.py").read_text(encoding="utf-8") == "changed\n"
        assert (root / "untracked.py").read_text(encoding="utf-8") == "untracked\n"

    def test_a_staged_deletion_is_not_formatted(self, root: Path, tmp_path: Path) -> None:
        self.git(root, "rm", "-q", "src/app.py")

        decision = self.judge(root, self.a_set(tmp_path))

        assert decision.verdict == HookVerdict.ALLOW
        assert not (root / "src" / "app.py").exists()

    def test_a_missing_formatter_is_a_note_and_allows(self, root: Path, tmp_path: Path) -> None:
        self.stage(root, "src/new.py")

        decision = self.judge(root, self.a_set(tmp_path, program="hscaffold-no-such-formatter"))

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages
        assert self.git(root, "show", ":src/new.py") == "x   =  1\n"

    def test_a_missing_need_is_a_note_and_allows(self, root: Path, tmp_path: Path) -> None:
        self.stage(root, "src/new.py")

        decision = self.judge(root, self.a_set(tmp_path, needs=["missing.toml"]))

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages
        assert self.git(root, "show", ":src/new.py") == "x   =  1\n"
