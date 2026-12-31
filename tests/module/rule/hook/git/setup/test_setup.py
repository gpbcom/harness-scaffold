from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from pathlib import Path
from typing import List

import pytest

from hscaffold.module.rule.hook.git.setup.setup import GitHookSetup
from tests.core.git.sample_repository import SampleRepository


class TestGitHookSetup:
    HOOKS = ["pre-commit", "pre-push"]

    @pytest.fixture(autouse=True)
    def _private_git(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = SampleRepository().create(tmp_path)
        (root / "harness.yaml").write_text("git:\n  host: plain\n", encoding="utf-8")
        return root

    @staticmethod
    def install(root: Path) -> List[str]:
        return asyncio.run(GitHookSetup(root).install())

    @staticmethod
    def hooks_path(root: Path) -> str:
        done = subprocess.run(["git", "config", "core.hooksPath"], cwd=root, check=True, capture_output=True, text=True)
        return done.stdout.strip()

    def test_the_folder_and_the_hooks_are_named(self) -> None:
        assert GitHookSetup.FOLDER == ".githooks"
        assert list(GitHookSetup.HOOKS) == self.HOOKS

    def test_install_returns_the_written_paths_sorted(self, root: Path) -> None:
        written = self.install(root)

        assert [root / path for path in written] == [root / ".githooks" / name for name in self.HOOKS]

    @pytest.mark.parametrize("name", HOOKS)
    def test_each_hook_is_a_shim_that_calls_hscaffold(self, root: Path, name: str) -> None:
        self.install(root)

        text = (root / ".githooks" / name).read_text(encoding="utf-8")

        assert text.splitlines() == ["#!/bin/sh", f'exec hscaffold git-hook {name} "$@"']

    @pytest.mark.skipif(sys.platform == "win32", reason="Windows has no executable bit.")
    @pytest.mark.parametrize("name", HOOKS)
    def test_each_hook_is_executable(self, root: Path, name: str) -> None:
        self.install(root)

        assert os.access(root / ".githooks" / name, os.X_OK)

    def test_install_points_git_at_the_hooks_folder(self, root: Path) -> None:
        self.install(root)

        assert self.hooks_path(root) == ".githooks"

    def test_a_second_run_changes_nothing(self, root: Path) -> None:
        first = self.install(root)
        before = {path.name: (path.read_bytes(), path.stat().st_mode) for path in (root / ".githooks").iterdir()}

        second = self.install(root)
        after = {path.name: (path.read_bytes(), path.stat().st_mode) for path in (root / ".githooks").iterdir()}

        assert second == first
        assert after == before
        assert sorted(after) == self.HOOKS
        assert self.hooks_path(root) == ".githooks"

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in program is a POSIX shell script.")
    def test_plain_git_runs_the_pre_commit_hook_and_stops_on_its_failure(
        self, root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        programs = tmp_path / "programs"
        programs.mkdir()
        called = tmp_path / "called.txt"
        stand_in = programs / "hscaffold"
        stand_in.write_text(f"#!/bin/sh\necho \"$@\" > '{called}'\nexit 2\n", encoding="utf-8")
        stand_in.chmod(0o755)
        monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
        self.install(root)

        done = subprocess.run(
            ["git", "commit", "--allow-empty", "-q", "-m", "Refused"], cwd=root, check=False, capture_output=True
        )

        assert done.returncode != 0
        assert called.read_text(encoding="utf-8").split() == ["git-hook", "pre-commit"]
