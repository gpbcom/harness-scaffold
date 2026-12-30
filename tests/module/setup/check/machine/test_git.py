from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.module.setup.check.machine.machine import MachineCheck
from tests.core.git.recording_git import RecordingGit
from tests.module.lifecycle.tty import TtyProbe


@pytest.mark.skipif(sys.platform == "win32", reason="The recording Git is a script with a shebang")
@pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")
class TestMachineCheckGit:
    def test_the_version_is_read_through_the_git_command(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in ("LC_ALL", "LANGUAGE", "GIT_TERMINAL_PROMPT"):
            monkeypatch.delenv(name, raising=False)
        recording = RecordingGit(tmp_path / "recording")
        script = recording.install()
        check = MachineCheck(tmp_path, TtyProbe(interactive=True), environment={"PATH": str(script.parent)})
        results = asyncio.run(check.check())
        calls = recording.calls()
        assert [call["arguments"] for call in calls] == [["-c", "core.quotepath=false", "--version"]]
        assert calls[0]["LC_ALL"] == "C"
        assert calls[0]["GIT_TERMINAL_PROMPT"] == "0"
        git = next(result for result in results if result.name == "Git")
        assert git.status == CheckStatus.OK
        assert git.detail.startswith("git version")
