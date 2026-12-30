from __future__ import annotations

# Standard library imports
import asyncio
import os
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess


class TestGitCommandLocale:
    def _set_locale(self, monkeypatch: pytest.MonkeyPatch, locale: str, language: str) -> None:
        for name in ("LANG", "LC_ALL", "LC_MESSAGES"):
            monkeypatch.setenv(name, locale)
        monkeypatch.setenv("LANGUAGE", language)

    def _cause_of_an_unknown_reference(self, repository: Path, environment: Dict[str, str]) -> str:
        with pytest.raises(SEGitError) as caught:
            asyncio.run(GitProcess().call(["rev-parse", "--verify", "no-such-ref-xyz"], repository, environment))
        return caught.value.cause

    def test_a_translated_locale_gives_the_same_cause_as_the_c_locale(
        self, sample_repository: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._set_locale(monkeypatch, "C", "C")
        expected = self._cause_of_an_unknown_reference(sample_repository, {})
        self._set_locale(monkeypatch, "fr_FR.UTF-8", "fr")
        translated = self._cause_of_an_unknown_reference(sample_repository, {"LC_ALL": "fr_FR.UTF-8"})
        assert translated == expected
        assert "fatal:" in translated

    def test_the_fixed_variables_win_over_the_process_and_the_caller(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._set_locale(monkeypatch, "fr_FR.UTF-8", "fr")
        monkeypatch.setenv("GIT_TERMINAL_PROMPT", "1")
        caller = {"LC_ALL": "fr_FR.UTF-8", "LANGUAGE": "fr", "GIT_TERMINAL_PROMPT": "1"}
        command = GitCommandFactory("git", ["status"], tmp_path, GitProcess.GIT_TIMEOUT_S, caller).create()
        environment = command._environment()
        assert environment["LC_ALL"] == "C"
        assert environment["LANGUAGE"] == "C"
        assert environment["GIT_TERMINAL_PROMPT"] == "0"

    def test_a_call_leaves_the_environment_of_the_caller_and_the_process_unchanged(
        self, sample_repository: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._set_locale(monkeypatch, "fr_FR.UTF-8", "fr")
        monkeypatch.setenv("GIT_TERMINAL_PROMPT", "1")
        caller = {"LC_ALL": "fr_FR.UTF-8", "GIT_TERMINAL_PROMPT": "1"}
        given = dict(caller)
        before = dict(os.environ)
        asyncio.run(GitProcess().call(["rev-parse", "HEAD"], sample_repository, caller))
        assert dict(os.environ) == before
        assert caller == given

    def test_git_has_no_standard_input(self, sample_repository: Path) -> None:
        output = asyncio.run(GitProcess().call(["hash-object", "--stdin"], sample_repository))
        assert output.strip() == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"

    def test_a_non_ascii_file_name_keeps_its_utf_8_bytes(self, sample_repository: Path) -> None:
        name = "café-ü.txt"
        (sample_repository / name).write_text("x\n", encoding="utf-8")
        asyncio.run(GitProcess().call(["add", name], sample_repository))
        output = asyncio.run(GitProcess().call_bytes(["ls-files", "-z"], sample_repository))
        assert name.encode("utf-8") in output.split(b"\0")
