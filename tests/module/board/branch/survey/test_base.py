from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.branch.exception import SEBranchBaseMissing
from hscaffold.module.board.branch.survey.survey import BranchSurvey
from tests.module.board.branch.survey.conftest import Git


class TestBranchSurveyBase:
    def test_the_base_is_the_development_branch_of_the_remote_before_the_local_one(
        self, repository: Path, origin: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        git(repository, "checkout", "-q", "develop")
        (repository / "d.txt").write_text("d\n", encoding="utf-8")
        git(repository, "add", "d.txt")
        git(repository, "commit", "-q", "-m", "Develop")
        git(repository, "push", "-q", "origin", "develop")
        git(repository, "reset", "-q", "--hard", "HEAD~1")
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        assert report.base == "develop"
        assert report.base_reference == "origin/develop"
        assert BranchSurvey.NO_DEVELOPMENT.format(development="develop", main="main") not in report.notes

    def test_without_a_remote_the_base_is_the_local_development_branch(
        self, repository: Path, config: HarnessConfig, plain: PlainGitAdapter
    ) -> None:
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        assert report.base == "develop"
        assert report.base_reference == "develop"

    def test_without_a_development_branch_the_base_is_main_with_a_note(
        self, repository: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        git(repository, "branch", "-D", "develop")
        report = asyncio.run(BranchSurvey(repository, config, plain).survey())
        assert report.base == "main"
        assert BranchSurvey.NO_DEVELOPMENT.format(development="develop", main="main") in report.notes

    def test_without_main_or_development_the_survey_is_refused(
        self, repository: Path, config: HarnessConfig, plain: PlainGitAdapter, git: Git
    ) -> None:
        git(repository, "branch", "-M", "trunk")
        git(repository, "branch", "-D", "develop")
        with pytest.raises(SEBranchBaseMissing):
            asyncio.run(BranchSurvey(repository, config, plain).survey())
