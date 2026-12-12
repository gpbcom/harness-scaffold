from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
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

    @needs_git
    def test_an_empty_folder_gets_a_git_folder(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        assert RepositoryInit().initialise(project) is None
        assert (project / ".git").is_dir()

    @needs_git
    def test_the_new_repository_holds_no_commit_and_no_remote(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        RepositoryInit().initialise(project)
        log = subprocess.run(["git", "log"], cwd=project, capture_output=True, text=True, check=False)
        remote = subprocess.run(["git", "remote"], cwd=project, capture_output=True, text=True, check=False)
        assert log.returncode != 0
        assert remote.stdout.strip() == ""

    @needs_git
    def test_a_folder_that_is_a_repository_is_left_as_it_is(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        (project / ".git").mkdir(parents=True)
        before = sorted(str(path) for path in project.rglob("*"))
        assert RepositoryInit().initialise(project) == "already a Git repository"
        assert sorted(str(path) for path in project.rglob("*")) == before

    def test_an_existing_repository_runs_nothing(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        assert RepositoryInit(str(tmp_path / "missing")).initialise(tmp_path) == RepositoryInit.ALREADY_REPOSITORY

    @pytest.mark.parametrize("has_git_folder", [True, False])
    def test_is_repository_follows_the_git_folder(self, tmp_path: Path, has_git_folder: bool) -> None:
        if has_git_folder:
            (tmp_path / ".git").mkdir()
        assert RepositoryInit().is_repository(tmp_path) is has_git_folder

    def test_an_executable_that_does_not_exist_is_refused_by_name(self, tmp_path: Path) -> None:
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            RepositoryInit("no-such-git-executable").initialise(tmp_path)
        assert "no-such-git-executable" in str(raised.value)

    @needs_posix
    def test_a_git_that_fails_is_reported_with_its_message(self, tmp_path: Path) -> None:
        script = self._fake_git(tmp_path, "echo >&2\necho 'fatal: cannot init here' >&2\nexit 3")
        project = tmp_path / "project"
        project.mkdir()
        with pytest.raises(SERepositoryInitGitFailed) as raised:
            RepositoryInit(str(script)).initialise(project)
        assert "fatal: cannot init here" in str(raised.value)
        assert str(project) in str(raised.value)
        assert "hscaffold init" in str(raised.value)
