from __future__ import annotations

import io
import os
import subprocess
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.hook.git.flow.flow import GitHookFlow
from tests.core.git.sample_repository import SampleRepository


class TestGitHookFlow:
    SHA = "a" * 40
    ZERO = "0" * 40

    @pytest.fixture(autouse=True)
    def _private_git(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.delenv("HSCAFFOLD_GITFLOW_BYPASS", raising=False)

    @staticmethod
    def switch(root: Path, branch: str) -> None:
        subprocess.run(["git", "switch", "-q", "-C", branch], cwd=root, check=True, capture_output=True)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        (root / "harness.yaml").write_text(
            "git:\n  main-branch: main\n  development-branch: develop\n", encoding="utf-8"
        )
        self.switch(root, "feature/x")
        return root

    def line(self, ref: str) -> str:
        return f"refs/heads/feature/x {self.SHA} {ref} {self.ZERO}\n"

    @staticmethod
    def answer(root: Path, name: str, text: str = "") -> Tuple[ExitCode, str]:
        err = io.StringIO()
        flow = GitHookFlow(root, source=io.StringIO(text), out=io.StringIO(), err=err)
        return flow.answer(name), err.getvalue()

    def test_a_push_to_a_long_lived_branch_read_from_the_source_is_refused(self, root: Path) -> None:
        text = self.line("refs/heads/feature/x") + self.line("refs/heads/develop")

        code, err = self.answer(root, "pre-push", text)

        assert code == ExitCode.USAGE
        assert "BR-F6-01" in err

    def test_a_push_to_a_work_branch_succeeds(self, root: Path) -> None:
        code, _ = self.answer(root, "pre-push", self.line("refs/heads/feature/x"))

        assert code == ExitCode.SUCCESS

    def test_a_commit_on_a_work_branch_succeeds(self, root: Path) -> None:
        code, _ = self.answer(root, "pre-commit")

        assert code == ExitCode.SUCCESS

    def test_a_commit_on_a_long_lived_branch_is_refused(self, root: Path) -> None:
        self.switch(root, "develop")

        code, err = self.answer(root, "pre-commit")

        assert code == ExitCode.USAGE
        assert "BR-F6-01" in err

    def test_an_unknown_name_is_refused_with_a_message(self, root: Path) -> None:
        code, err = self.answer(root, "pre-nothing")

        assert code == ExitCode.USAGE
        assert err.strip()

    def test_setup_succeeds_and_prints_the_written_paths(self, root: Path) -> None:
        out = io.StringIO()
        flow = GitHookFlow(root, source=io.StringIO(""), out=out, err=io.StringIO())

        code = flow.setup()

        lines = out.getvalue().splitlines()
        assert code == ExitCode.SUCCESS
        assert [root / line for line in lines] == [root / ".githooks" / name for name in ("pre-commit", "pre-push")]
        assert all((root / line).is_file() for line in lines)

    def test_without_a_root_the_flow_works_in_the_current_folder(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self.switch(root, "develop")
        monkeypatch.chdir(root)

        flow = GitHookFlow(source=io.StringIO(""), out=io.StringIO(), err=io.StringIO())

        assert flow.answer("pre-commit") == ExitCode.USAGE
