from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.override.propose.fake.host import StandInHost
from tests.module.lifecycle.override.propose.helpers import (
    a_branch_name,
    a_company,
    a_project_override,
    a_repository,
    branches,
    git,
    printed,
    propose,
    pull_requests,
)

RULE = "Name every test as a sentence.\n"


class TestCompanyProposal:
    def test_the_pull_request_is_on_the_company_repository_and_the_project_is_unchanged(
        self, tmp_path: Path, home: Path, built: List[StandInHost], local_source: Callable[[str], LocalSource]
    ) -> None:
        company = a_company(tmp_path, local_source("company"))
        root = a_repository(tmp_path, company)
        override = a_project_override(root, "rule/style.md", RULE)
        head_before = git(root, "rev-parse", "HEAD")

        code, _ = propose(root, home, override, OverrideLevel.COMPANY, built, yes=True)

        assert code == ExitCode.SUCCESS
        branch = a_branch_name(RULE, "style")
        [(head, base, _, _)] = pull_requests(built)
        assert (head, base) == (branch, "develop")
        assert git(company.folder, "show", f"{branch}:overrides/rule/style.md") == RULE
        assert branches(tmp_path / "origin.git") == ["develop"]
        assert branches(root) == ["develop"]
        assert git(root, "rev-parse", "HEAD") == head_before
        assert git(root, "status", "--porcelain") == ""
        assert built
        assert all(host.folder != root and not host.folder.exists() for host in built)

    @pytest.mark.parametrize("fail_on", ["push_branch", "open_pull_request"])
    def test_the_temporary_clone_is_removed_after_a_failure(
        self,
        tmp_path: Path,
        home: Path,
        built: List[StandInHost],
        local_source: Callable[[str], LocalSource],
        fail_on: str,
    ) -> None:
        company = a_company(tmp_path, local_source("company"))
        root = a_repository(tmp_path, company)
        override = a_project_override(root, "rule/style.md", RULE)

        code, _ = propose(root, home, override, OverrideLevel.COMPANY, built, yes=True, fail_on=fail_on)

        assert code == ExitCode.FAILURE
        assert built
        assert all(host.folder != root and not host.folder.exists() for host in built)
        assert branches(root) == ["develop"]

    def test_a_project_that_extends_no_company_is_refused(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)
        override = a_project_override(root, "rule/style.md", RULE)

        code, probe = propose(root, home, override, OverrideLevel.COMPANY, built, yes=True)

        assert code == ExitCode.FAILURE
        assert "extends" in printed(probe)
        assert pull_requests(built) == []
        assert branches(tmp_path / "origin.git") == ["develop"]
