from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.module.board.branch.enums import BranchLocation, BranchReason, BranchVerdictKind
from hscaffold.module.board.branch.exception import SEBranchRepositoryMissing
from hscaffold.module.board.branch.survey.survey import BranchSurvey
from tests.module.board.branch.survey.conftest import Git
from tests.module.board.branch.survey.stand_in_host import StandInHost


class TestBranchSurvey:
    def _snapshot(self, repository: Path, git: Git) -> Tuple[str, str, str]:
        return (
            git(repository, "for-each-ref", "refs/heads"),
            git(repository, "status", "--porcelain"),
            git(repository, "rev-parse", "HEAD"),
        )

    def test_a_local_a_remote_and_a_both_branch_get_their_location(
        self, repository: Path, origin: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        git(repository, "branch", "feature/both")
        git(repository, "branch", "feature/remote")
        git(repository, "push", "-q", "origin", "feature/both", "feature/remote")
        git(repository, "branch", "-D", "feature/remote")
        git(repository, "branch", "feature/local")
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        locations = {verdict.branch: verdict.location for verdict in report.verdicts}
        assert locations["feature/both"] == BranchLocation.BOTH
        assert locations["feature/remote"] == BranchLocation.REMOTE
        assert locations["feature/local"] == BranchLocation.LOCAL
        assert locations["main"] == BranchLocation.BOTH
        assert report.remote == "origin"

    def test_the_verdicts_are_sorted_by_branch_name_with_one_per_name(
        self, repository: Path, origin: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        for name in ("feature/z", "feature/a", "bugfix/m"):
            git(repository, "branch", name)
        git(repository, "push", "-q", "origin", "feature/a")
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        names = [verdict.branch for verdict in report.verdicts]
        assert names == sorted(names)
        assert len(names) == len(set(names))

    def test_plain_git_read_with_success_adds_the_no_pull_request_note(
        self, repository: Path, origin: Path, config: HarnessConfig, plain: PlainGitAdapter
    ) -> None:
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        assert report.notes == [BranchSurvey.NO_PULL_REQUEST]

    def test_a_host_branch_whose_commit_is_not_here_is_live_and_not_comparable(
        self, repository: Path, origin: Path, config: HarnessConfig, git: Git
    ) -> None:
        unknown = GitBranch(name="feature/elsewhere", commit="1234567890abcdef1234567890abcdef12345678")
        host = StandInHost(config.git, [unknown], repository)
        report = asyncio.run(BranchSurvey(repository, config, host).survey())
        verdict = next(item for item in report.verdicts if item.branch == "feature/elsewhere")
        assert verdict.location == BranchLocation.REMOTE
        assert verdict.verdict == BranchVerdictKind.LIVE
        assert verdict.reason == BranchReason.NOT_COMPARABLE

    def test_a_branch_the_host_already_deleted_is_judged_on_its_local_copy(
        self, repository: Path, origin: Path, config: HarnessConfig, git: Git
    ) -> None:
        git(repository, "branch", "feature/gone")
        git(repository, "push", "-q", "origin", "feature/gone")
        git(origin, "branch", "-D", "feature/gone")
        host = StandInHost(config.git, [], repository)
        report = asyncio.run(BranchSurvey(repository, config, host).survey())
        verdict = next(item for item in report.verdicts if item.branch == "feature/gone")
        assert verdict.location == BranchLocation.LOCAL

    def test_a_survey_changes_no_local_branch_and_no_file(
        self, repository: Path, origin: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        git(repository, "branch", "feature/local")
        (repository / "notes.txt").write_text("untracked\n", encoding="utf-8")
        before = self._snapshot(repository, git)
        asyncio.run(BranchSurvey(repository, config, plain).survey())
        assert self._snapshot(repository, git) == before
        assert (repository / "notes.txt").read_text(encoding="utf-8") == "untracked\n"

    @pytest.mark.parametrize("name", ["missing", "plain-folder"])
    def test_a_folder_that_is_no_repository_is_refused(self, tmp_path: Path, config: HarnessConfig, name: str) -> None:
        folder = tmp_path / name
        if name == "plain-folder":
            folder.mkdir()
        host = StandInHost(config.git, [], tmp_path)
        with pytest.raises(SEBranchRepositoryMissing):
            asyncio.run(BranchSurvey(folder, config, host).survey())
