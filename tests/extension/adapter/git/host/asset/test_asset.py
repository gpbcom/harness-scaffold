from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from tests.extension.adapter.git.host.asset.stand_in import RecordingGitHost


class TestAsset:
    ASSETS: List[Path] = [Path("dist/tool-1.0.0.tar.gz"), Path("build/tool-1.0.0-py3-none-any.whl")]
    FILES_BY_HAND: Degradation = Degradation(
        operation="create_release",
        reason="fake attaches no file to a release.",
        instead="Attach tool-1.0.0.tar.gz, tool-1.0.0-py3-none-any.whl to the release v1.0.0 by hand.",
    )
    NO_RELEASE: Degradation = Degradation(
        operation="create_release", reason="The host has no release.", instead="Tag the commit by hand."
    )

    def _warnings(self, caplog: pytest.LogCaptureFixture) -> List[logging.LogRecord]:
        return [record for record in caplog.records if record.levelno == logging.WARNING]

    def test_an_agent_is_refused_a_release_with_files_and_nothing_is_called(
        self, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = RecordingGitHost(git_config, GitCaller.AGENT)
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(host.create_release("v1.0.0", "notes", self.ASSETS))
        assert host.created == []
        assert self._warnings(caplog) == []

    @pytest.mark.parametrize("assets", [None, []])
    @pytest.mark.parametrize("answer", [None, NO_RELEASE])
    def test_without_files_only_the_release_is_created_and_its_answer_is_returned(
        self, git_config: GitConfig, assets: List[Path], answer: Degradation, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = RecordingGitHost(git_config, answer=answer)
        assert asyncio.run(host.create_release("v1.0.0", "notes", assets)) is answer
        assert host.created == [("v1.0.0", "notes")]
        assert self._warnings(caplog) == []

    def test_a_host_that_attaches_no_file_names_the_files_and_the_tag(
        self, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = RecordingGitHost(git_config)
        assert asyncio.run(host.create_release("v1.0.0", "notes", self.ASSETS)) == self.FILES_BY_HAND
        assert host.created == [("v1.0.0", "notes")]
        assert len(self._warnings(caplog)) == 1

    def test_the_files_may_be_given_as_any_sequence(self, git_config: GitConfig) -> None:
        host = RecordingGitHost(git_config)
        assert asyncio.run(host.create_release("v1.0.0", "notes", assets=tuple(self.ASSETS))) == self.FILES_BY_HAND

    def test_the_release_degradation_is_returned_before_the_attachment_one(
        self, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        host = RecordingGitHost(git_config, answer=self.NO_RELEASE)
        assert asyncio.run(host.create_release("v1.0.0", "notes", self.ASSETS)) is self.NO_RELEASE
        assert len(self._warnings(caplog)) == 1

    def test_listing_the_files_of_a_release_degrades_by_default(self, git_config: GitConfig) -> None:
        host = RecordingGitHost(git_config, GitCaller.AGENT)
        assert asyncio.run(host.release_assets("v1.0.0")) == Degradation(
            operation="release_assets",
            reason="fake lists no file of a release.",
            instead="Check the files of the release v1.0.0 on the host.",
        )

    def test_an_agent_may_ask_for_a_secret_and_the_answer_degrades_by_default(self, git_config: GitConfig) -> None:
        host = RecordingGitHost(git_config, GitCaller.AGENT)
        assert asyncio.run(host.secret_exists("PYPI_TOKEN")) == Degradation(
            operation="secret_exists",
            reason="fake cannot say whether the secret PYPI_TOKEN exists.",
            instead="Check that the secret PYPI_TOKEN exists on the host.",
        )

    @pytest.mark.parametrize(
        ("operation", "reason"),
        [
            ("create_release", "Fake Host attaches no file to a release."),
            ("release_assets", "Fake Host lists no file of a release."),
            ("secret_exists", "Fake Host cannot say whether the secret PYPI_TOKEN exists."),
        ],
    )
    def test_a_degradation_calls_the_host_by_its_display_name(
        self, git_config: GitConfig, operation: str, reason: str, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        host = RecordingGitHost(git_config)
        monkeypatch.setattr(host, "DISPLAY_NAME", "Fake Host")
        calls = {
            "create_release": lambda: host.create_release("v1.0.0", "notes", self.ASSETS),
            "release_assets": lambda: host.release_assets("v1.0.0"),
            "secret_exists": lambda: host.secret_exists("PYPI_TOKEN"),
        }
        degradation = asyncio.run(calls[operation]())
        assert isinstance(degradation, Degradation)
        assert degradation.reason == reason

    def test_the_two_reads_add_no_operation(self) -> None:
        declared = {
            *GitHostAdapter.OPERATIONS,
            *GitHostAdapter.RESERVED_OPERATIONS,
            *(name for names in GitHostAdapter.CAPABILITY_OPERATIONS.values() for name in names),
        }
        assert len(GitHostAdapter.OPERATIONS) == 29
        assert GitHostAdapter.RESERVED_OPERATIONS == (
            "merge_pull_request",
            "set_branch_protection",
            "start_workflow",
            "create_release",
        )
        assert declared.isdisjoint({"release_assets", "secret_exists"})
