from __future__ import annotations

# Standard library imports
import asyncio
import shutil
from pathlib import Path
from typing import Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnreachableError
from hscaffold.model.module.board.branch.enums import BranchLocation, BranchVerdictKind
from hscaffold.module.board.branch.survey.survey import BranchSurvey
from tests.module.board.branch.survey.conftest import Git
from tests.module.board.branch.survey.stand_in_host import StandInHost

LOCAL_ONLY = {"develop", "feature/local", "main"}


class TestBranchSurveyRemote:
    def _degradation(self) -> Degradation:
        return Degradation(operation="list_branches", reason="The host is off.", instead="Read Git.")

    def _error(self) -> SEGitHostError:
        return SEGitHostUnreachableError("plain", "list_branches", "The host did not answer.", "Try again.")

    def _check_local_only(self, repository: Path, config: HarnessConfig, host: StandInHost) -> None:
        report = asyncio.run(BranchSurvey(repository, config, host).survey())
        assert report.remote is None
        assert report.notes == [BranchSurvey.NOT_READ.format(remote="origin")]
        assert {verdict.branch for verdict in report.verdicts} == LOCAL_ONLY
        assert {verdict.location for verdict in report.verdicts} == {BranchLocation.LOCAL}

    def test_without_a_remote_only_the_local_branches_are_judged_and_the_host_is_not_asked(
        self, repository: Path, config: HarnessConfig, git: Git
    ) -> None:
        git(repository, "branch", "feature/local")
        host = StandInHost(config.git, self._degradation(), repository)
        report = asyncio.run(BranchSurvey(repository, config, host).survey())
        assert report.remote is None
        assert report.notes == []
        assert {verdict.branch for verdict in report.verdicts} == LOCAL_ONLY
        assert host.asked == 0

    def test_an_unreachable_remote_leaves_the_local_branches_alone_with_the_not_read_note(
        self, repository: Path, origin: Path, config: HarnessConfig, git: Git
    ) -> None:
        git(repository, "branch", "feature/local")
        shutil.rmtree(origin)
        host = StandInHost(config.git, [], repository)
        self._check_local_only(repository, config, host)

    @pytest.mark.parametrize("kind", ["error", "degradation"])
    def test_a_host_that_raises_or_degrades_leaves_the_local_branches_alone_with_the_not_read_note(
        self, repository: Path, origin: Path, config: HarnessConfig, git: Git, kind: str
    ) -> None:
        git(repository, "branch", "feature/local")
        outcome: Union[SEGitHostError, Degradation] = self._error() if kind == "error" else self._degradation()
        host = StandInHost(config.git, outcome, repository)
        self._check_local_only(repository, config, host)

    def test_a_shallow_clone_gives_the_shallow_note_and_leaves_an_incomparable_branch_live(
        self, tmp_path: Path, repository: Path, origin: Path, config: HarnessConfig, git: Git
    ) -> None:
        git(repository, "checkout", "-q", "-b", "feature/x", "main")
        (repository / "x.txt").write_text("x\n", encoding="utf-8")
        git(repository, "add", "x.txt")
        git(repository, "commit", "-q", "-m", "Feature")
        git(repository, "push", "-q", "origin", "feature/x")
        git(repository, "checkout", "-q", "develop")
        (repository / "d.txt").write_text("d\n", encoding="utf-8")
        git(repository, "add", "d.txt")
        git(repository, "commit", "-q", "-m", "Develop")
        git(repository, "push", "-q", "origin", "develop")
        clone = tmp_path / "shallow"
        git(tmp_path, "clone", "-q", "--depth", "1", "--no-single-branch", origin.as_uri(), str(clone))
        git(clone, "branch", "develop", "origin/develop")
        git(clone, "branch", "feature/x", "origin/feature/x")
        host = StandInHost(config.git, [], clone)
        report = asyncio.run(BranchSurvey(clone, config, host).survey())
        verdict = next(item for item in report.verdicts if item.branch == "feature/x")
        assert BranchSurvey.SHALLOW in report.notes
        assert verdict.verdict == BranchVerdictKind.LIVE
