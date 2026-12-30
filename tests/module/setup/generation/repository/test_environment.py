from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.setup.generation.repository.init import RepositoryInit
from tests.core.git.recording_git import RecordingGit


@pytest.mark.skipif(sys.platform == "win32", reason="The recording Git is a script with a shebang")
@pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")
class TestRepositoryInitEnvironment:
    def test_git_init_runs_through_the_git_command(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in ("LC_ALL", "LANGUAGE", "GIT_TERMINAL_PROMPT"):
            monkeypatch.delenv(name, raising=False)
        recording = RecordingGit(tmp_path / "recording")
        project = tmp_path / "project"
        project.mkdir()
        repository = RepositoryInit(project, executable=str(recording.install()))
        asyncio.run(repository.execute())
        assert recording.calls() == [
            {
                "arguments": ["-c", "core.quotepath=false", "init"],
                "LC_ALL": "C",
                "LANGUAGE": "C",
                "GIT_TERMINAL_PROMPT": "0",
            }
        ]
        assert repository.created is True
        assert (project / ".git").is_dir()
