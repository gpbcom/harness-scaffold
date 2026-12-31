from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins
from hscaffold.module.lifecycle.company.update.update import CompanyUpdate
from hscaffold.module.lifecycle.doctor.company.company import CompanyVersionCheck
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import (
    a_project,
    checkouts,
    contents,
    engine_source,
    extending_project,
    publish,
    signing_world,
)


class TestCompanyVersionCheck:
    @pytest.fixture
    def local_source(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
        return signing_world(tmp_path, monkeypatch)

    def _checks(self, root: Path) -> List[DoctorCheck]:
        source = engine_source(root)
        update = CompanyUpdate(root, source=source, pins=CompanyPins(root, source=source))
        config = HarnessConfigFile().load(root / "harness.yaml")
        return run(CompanyVersionCheck(root, update=update).checks(config))

    def _assert_one_warning(self, checks: List[DoctorCheck]) -> str:
        assert len(checks) == 1
        check = checks[0]
        assert (check.section, check.status) == (CheckSection.PROJECT_SCOPE, CheckStatus.WARN)
        assert check.subject == CompanyVersionCheck.SUBJECT
        return f"{check.detail} {check.fix}"

    def test_a_project_that_extends_nothing_has_no_line(self, tmp_path: Path) -> None:
        root = a_project(tmp_path / "project")
        assert self._checks(root) == []

    def test_a_newer_version_is_one_warning_that_names_the_update_command(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        root = extending_project(tmp_path / "project", company)
        publish(company, "1.1.0")
        before = contents(root)
        text = self._assert_one_warning(self._checks(root))
        assert company.url in text
        assert "1.0.0" in text
        assert "1.1.0" in text
        assert "hscaffold company update" in text
        assert contents(root) == before
        assert checkouts(root) == []

    def test_an_up_to_date_project_has_no_line(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        root = extending_project(tmp_path / "project", company)
        assert self._checks(root) == []

    def test_an_unreachable_source_is_one_warning_and_never_raises(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        root = extending_project(tmp_path / "project", company)
        company.folder.rename(tmp_path / "moved")
        self._assert_one_warning(self._checks(root))
