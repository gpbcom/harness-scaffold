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
    a_company,
    a_personal_file,
    a_project_override,
    a_repository,
    branches,
    printed,
    propose,
    pull_requests,
)


class TestProposalRefusal:
    def _nothing_was_pushed(self, root: Path, built: List[StandInHost]) -> None:
        assert branches(root.parent / "origin.git") == ["develop"]
        assert branches(root) == ["develop"]
        assert pull_requests(built) == []

    @pytest.mark.parametrize("level", [OverrideLevel.COMPANY, OverrideLevel.ENGINE])
    @pytest.mark.parametrize(
        ("name", "control"),
        [(".claude/settings.json", "settings.json"), (".claude/hooks/guard.sh", "hooks")],
    )
    def test_an_override_that_removes_a_control_is_refused_with_the_control_named(
        self,
        tmp_path: Path,
        home: Path,
        built: List[StandInHost],
        local_source: Callable[[str], LocalSource],
        level: OverrideLevel,
        name: str,
        control: str,
    ) -> None:
        company = a_company(tmp_path, local_source("company"))
        root = a_repository(tmp_path, company)
        override = a_project_override(root, name, "{}\n")

        code, probe = propose(root, home, override, level, built, yes=True)

        assert code == ExitCode.FAILURE
        assert control in printed(probe)
        assert branches(company.folder) == ["develop", "main"]
        self._nothing_was_pushed(root, built)

    @pytest.mark.parametrize(
        ("name", "level"),
        [("notes.md", OverrideLevel.PROJECT), ("agents/reviewer.md", OverrideLevel.COMPANY)],
    )
    def test_a_personal_file_with_no_path_at_the_level_names_the_path_and_the_level(
        self,
        tmp_path: Path,
        home: Path,
        built: List[StandInHost],
        local_source: Callable[[str], LocalSource],
        name: str,
        level: OverrideLevel,
    ) -> None:
        root = a_repository(tmp_path, a_company(tmp_path, local_source("company")))

        code, probe = propose(root, home, a_personal_file(home, name), level, built, yes=True)

        assert code == ExitCode.FAILURE
        assert name in printed(probe)
        assert level.value in printed(probe)
        assert str(tmp_path) not in "".join(probe.output.getvalue().split())
        self._nothing_was_pushed(root, built)

    def test_a_project_override_proposed_to_the_project_is_refused(
        self, tmp_path: Path, home: Path, built: List[StandInHost]
    ) -> None:
        root = a_repository(tmp_path)
        override = a_project_override(root, "rule/style.md", "Text.\n")

        code, probe = propose(root, home, override, OverrideLevel.PROJECT, built, yes=True)

        assert code == ExitCode.FAILURE
        assert "rule/style.md" in printed(probe)
        assert OverrideLevel.PROJECT.value in printed(probe)
        self._nothing_was_pushed(root, built)

    def test_a_key_the_company_locked_proposed_to_the_project_is_to_be_proposed_to_the_company(
        self, tmp_path: Path, home: Path, built: List[StandInHost], local_source: Callable[[str], LocalSource]
    ) -> None:
        root = a_repository(tmp_path, a_company(tmp_path, local_source("company"), locked=["rules"]))
        variant = a_personal_file(home, "rules.yaml", "rules: []\n")

        code, probe = propose(root, home, variant, OverrideLevel.PROJECT, built, yes=True)

        assert code == ExitCode.FAILURE
        assert "--to company" in printed(probe)
        self._nothing_was_pushed(root, built)
