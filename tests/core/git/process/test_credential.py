from __future__ import annotations

# Standard library imports
import asyncio
import os
import shutil
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from tests.core.git.process.credential_server import CredentialServer


@pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed.")
class TestGitProcessCredential:
    TIMEOUT_S = 10

    @pytest.fixture
    def server_url(self, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("no_proxy", "127.0.0.1")
        monkeypatch.delenv("GIT_ASKPASS", raising=False)
        monkeypatch.delenv("SSH_ASKPASS", raising=False)
        server = CredentialServer()
        yield server.start()
        server.stop()

    def _failure_of_listing(self, url: str, cwd: Path) -> SEGitError:
        with pytest.raises(SEGitError) as caught:
            asyncio.run(asyncio.wait_for(GitProcess().call(["ls-remote", url], cwd), self.TIMEOUT_S))
        return caught.value

    def test_a_call_that_needs_a_credential_fails_at_once_and_quotes_git(self, server_url: str, tmp_path: Path) -> None:
        cause = self._failure_of_listing(server_url, tmp_path).cause
        assert "fatal:" in cause
        assert "terminal prompts disabled" in cause or "could not read Username" in cause

    def test_a_call_that_needs_a_credential_names_the_credential_to_set(self, server_url: str, tmp_path: Path) -> None:
        failure = self._failure_of_listing(server_url, tmp_path)
        assert any(marker in failure.cause for marker in GitProcess.CREDENTIAL_MARKERS)
        assert failure.action == GitProcess.CREDENTIAL_ACTION

    def test_another_failure_keeps_the_usual_action(self, sample_repository: Path) -> None:
        with pytest.raises(SEGitError) as caught:
            asyncio.run(GitProcess().call(["rev-parse", "--verify", "no-such-ref-xyz"], sample_repository))
        assert caught.value.action == GitProcess.ACTION
