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
from hscaffold.core.git.process.process import GitProcess
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from tests.core.git.recording_git import RecordingGit
from tests.module.rule.pack.backlog.helpers import a_config, write


@pytest.mark.skipif(sys.platform == "win32", reason="The recording Git is a script with a shebang")
@pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")
class TestRuleBacklogGit:
    def test_the_files_are_listed_through_git_with_their_utf8_names(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        for name in ("LC_ALL", "LANGUAGE", "GIT_TERMINAL_PROMPT"):
            monkeypatch.delenv(name, raising=False)
        root = tmp_path / "project"
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, check=True, capture_output=True)
        write(root, "café.py", "print('café')\n")
        subprocess.run(["git", "add", "café.py"], cwd=root, check=True, capture_output=True)
        write(root, "ünïcode.md", "# Untracked\n")
        recording = RecordingGit(tmp_path / "recording")
        backlog = RuleBacklogFile(root, git=GitProcess(executable=str(recording.install())))
        files = asyncio.run(backlog.project_files(a_config()))
        assert files == ["café.py", "ünïcode.md"]
        calls = recording.calls()
        assert [call["arguments"] for call in calls] == [
            ["-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
        ]
        assert calls[0]["LC_ALL"] == "C"
