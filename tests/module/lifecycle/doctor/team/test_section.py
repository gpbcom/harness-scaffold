from __future__ import annotations

import asyncio
import logging
from typing import Type

import pytest

from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, install, snapshot
from tests.module.lifecycle.doctor.team.helpers import (
    ACCOUNTS,
    SECRET,
    a_login,
    a_team_doctor,
    line_of,
    team_yaml,
)
from tests.module.lifecycle.doctor.team.people_host import PeopleHost


def _project(roots: ScopeRoots, team: str = "") -> str:
    text = HARNESS_YAML + team
    (roots.project / "harness.yaml").write_text(text, encoding="utf-8")
    install(roots.project, AiToolScope.PROJECT)
    return text


def _ana() -> Type[PeopleHost]:
    return PeopleHost.build(ACCOUNTS, current=a_login("ana-martin"))


class TestTeamSection:
    def test_the_report_has_a_team_section_after_the_git_host_listing_both_people_with_their_roles(
        self, roots: ScopeRoots
    ) -> None:
        _project(roots, team_yaml())
        doctor, probe = a_team_doctor(roots, _ana())
        asyncio.run(doctor.doctor())
        output = probe.output.getvalue()
        assert output.index("Git host") < output.index("Team")
        team = output[output.index("Team") :]
        assert "Ana Martin, roles lead, developer" in team
        assert "Ben Ortiz, roles developer" in team

    def test_the_exit_code_is_success_when_both_people_match(self, roots: ScopeRoots) -> None:
        _project(roots, team_yaml())
        doctor, _ = a_team_doctor(roots, _ana())
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS

    def test_a_valid_token_of_an_account_in_no_entry_is_said_and_fails(self, roots: ScopeRoots) -> None:
        _project(roots, team_yaml())
        host = PeopleHost.build(ACCOUNTS, current=a_login("stranger"))
        doctor, probe = a_team_doctor(roots, host)
        assert asyncio.run(doctor.doctor()) == ExitCode.FAILURE
        assert "the account stranger is in no active entry of team.people" in probe.output.getvalue()

    def test_doctor_records_team_me_while_diagnose_writes_nothing(self, roots: ScopeRoots) -> None:
        _project(roots, team_yaml())
        before = snapshot(roots.home)
        doctor, _ = a_team_doctor(roots, _ana())
        asyncio.run(doctor.diagnose())
        assert snapshot(roots.home) == before
        assert PersonalSettingsFile(home=roots.home).read().team.me is None
        asyncio.run(doctor.doctor())
        assert PersonalSettingsFile(home=roots.home).read().team.me == "ana"

    def test_a_harness_yaml_with_no_team_has_no_team_section(self, roots: ScopeRoots) -> None:
        _project(roots)
        doctor, probe = a_team_doctor(roots, _ana())
        diagnostic = asyncio.run(doctor.diagnose())
        assert CheckSection.TEAM not in {check.section for check in diagnostic.checks}
        asyncio.run(doctor.doctor())
        assert "Team" not in probe.output.getvalue()

    @pytest.mark.parametrize(("drift_only", "git_host"), [(True, True), (False, False)])
    def test_drift_only_and_no_git_host_give_no_team_section(
        self, roots: ScopeRoots, drift_only: bool, git_host: bool
    ) -> None:
        _project(roots, team_yaml())
        doctor, _ = a_team_doctor(roots, _ana(), drift_only=drift_only, git_host=git_host)
        diagnostic = asyncio.run(doctor.diagnose())
        assert CheckSection.TEAM not in {check.section for check in diagnostic.checks}

    def test_a_person_with_an_unknown_role_is_a_usage_error_with_the_line(self, roots: ScopeRoots) -> None:
        bad = ("ana", "Ana Martin", "ana-martin", ("lead", "ghost"), True)
        text = _project(roots, team_yaml((bad,)))
        doctor, _ = a_team_doctor(roots, _ana())
        diagnostic = asyncio.run(doctor.diagnose())
        assert diagnostic.exit_code == ExitCode.USAGE
        assert diagnostic.usage_error is not None
        assert "ghost" in diagnostic.usage_error
        assert str(line_of(text, "roles: [lead, ghost]")) in diagnostic.usage_error

    def test_no_token_is_in_the_report_or_a_log_record(
        self, roots: ScopeRoots, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", SECRET)
        _project(roots, team_yaml())
        doctor, probe = a_team_doctor(roots, PeopleHost.build(ACCOUNTS, current=a_login("stranger")))
        with caplog.at_level(logging.DEBUG):
            asyncio.run(doctor.doctor())
        assert SECRET not in probe.output.getvalue()
        assert SECRET not in caplog.text
