from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import subprocess
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.setup.generation.repository.exception import SERepositoryInitGitFailed
from hscaffold.module.setup.generation.repository.init import RepositoryInit

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")
needs_posix = pytest.mark.skipif(sys.platform == "win32", reason="The fake Git is a shell script")


class TestRepositoryInit:
    def _fake_git(self, tmp_path: Path, body: str) -> Path:
        script = tmp_path / "fake-git"
        script.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        script.chmod(0o755)
        return script

    def executed(self, project: Path, executable: str = "git") -> RepositoryInit:
        repository = RepositoryInit(project, executable)
        asyncio.run(repository.execute())
        return repository

    def test_it_is_an_async_runnable(self, tmp_path: Path) -> None:
        assert isinstance(RepositoryInit(tmp_path), AsyncRunnable)

    @needs_git
    def test_an_empty_folder_gets_a_git_folder(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        repository = self.executed(project)
        assert repository.reason is None
        assert repository.created is True
        assert (project / ".git").is_dir()

    @needs_git
    def test_the_new_repository_holds_no_commit_and_no_remote(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        self.executed(project)
        log = subprocess.run(["git", "log"], cwd=project, capture_output=True, text=True, check=False)
        remote = subprocess.run(["git", "remote"], cwd=project, capture_output=True, text=True, check=False)
        assert log.returncode != 0
        assert remote.stdout.strip() == ""

    @needs_git
    def test_a_folder_that_is_a_repository_is_left_as_it_is(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        (project / ".git").mkdir(parents=True)
        before = sorted(str(path) for path in project.rglob("*"))
        repository = self.executed(project)
        assert repository.reason == "already a Git repository"
        assert repository.created is False
        assert sorted(str(path) for path in project.rglob("*")) == before

    def test_an_existing_repository_runs_nothing(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        repository = self.executed(tmp_path, str(tmp_path / "missing"))
        assert repository.reason == RepositoryInit.ALREADY_REPOSITORY
        assert repository.command is None

    @pytest.mark.parametrize("has_git_folder", [True, False])
    def test_initialize_decides_from_the_git_folder(self, tmp_path: Path, has_git_folder: bool) -> None:
        if has_git_folder:
            (tmp_path / ".git").mkdir()
        repository = RepositoryInit(tmp_path)
        asyncio.run(repository.initialize())
        assert repository.existing is has_git_folder

    def test_an_executable_that_does_not_exist_is_refused_by_name(self, tmp_path: Path) -> None:
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            self.executed(tmp_path, "no-such-git-executable")
        assert "no-such-git-executable" in str(raised.value)

    @needs_posix
    def test_a_git_that_fails_is_reported_with_its_message(self, tmp_path: Path) -> None:
        script = self._fake_git(tmp_path, "echo >&2\necho 'fatal: cannot init here' >&2\nexit 3")
        project = tmp_path / "project"
        project.mkdir()
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            self.executed(project, str(script))
        assert "fatal: cannot init here" in str(raised.value)
        assert str(project) in str(raised.value)
        assert "hscaffold init" in str(raised.value)

    @needs_posix
    def test_a_git_that_fails_without_a_message_is_reported_with_its_exit_code(self, tmp_path: Path) -> None:
        script = self._fake_git(tmp_path, "exit 4")
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            self.executed(tmp_path, str(script))
        assert "exit code 4" in str(raised.value)

    @needs_posix
    def test_a_git_that_hangs_is_killed_and_refused(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        script = self._fake_git(tmp_path, "exec sleep 30")
        monkeypatch.setattr(RepositoryInit, "GIT_TIMEOUT_S", 0.2)
        repository = RepositoryInit(tmp_path, str(script))
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            asyncio.run(repository.execute())
        assert "took longer than" in str(raised.value)
        assert repository.command is not None
        assert repository.command.process is not None
        assert repository.command.process.returncode is not None

    def test_close_before_initialize_is_safe(self, tmp_path: Path) -> None:
        asyncio.run(RepositoryInit(tmp_path).close())
