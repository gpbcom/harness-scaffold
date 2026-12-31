from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnreachableError
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.module.lifecycle.doctor.team.team import TeamCheck
from tests.module.lifecycle.doctor.team.helpers import ACCOUNTS, ANA, a_check, a_login, of_subject, team_yaml
from tests.module.lifecycle.doctor.team.people_host import PeopleHost


def _you(check: TeamCheck) -> List[DoctorCheck]:
    return of_subject(asyncio.run(check.checks()), "you")


class TestTeamUser:
    def test_an_account_of_a_person_is_ok_naming_the_login_the_id_and_the_roles(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.OK]
        assert lines[0].detail == "account ana-martin is ana, roles lead, developer"

    def test_a_team_me_that_is_another_id_adds_a_warning_with_the_fix(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        assert settings.record_me("ben") is True
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.OK, CheckStatus.WARN]
        assert lines[1].detail == "team.me is ben, but the account ana-martin is ana"
        assert lines[1].fix == "Run: hscaffold whoami --set ana"

    def test_a_team_me_equal_to_the_found_id_adds_no_warning(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        settings.record_me("ana")
        assert [line.status for line in _you(check)] == [CheckStatus.OK]

    def test_an_account_in_no_entry_of_the_team_is_a_failure_with_the_fix(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("stranger")))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.FAIL]
        assert lines[0].detail == "the account stranger is in no active entry of team.people"
        assert lines[0].fix == ("Ask the team lead to add it to team.people of harness.yaml through a pull request.")

    def test_an_account_of_a_person_who_left_is_a_failure(self, tmp_path: Path) -> None:
        left = ("ben", "Ben Ortiz", "ben-ortiz", ("developer",), False)
        check, _, _, _ = a_check(
            tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ben-ortiz")), team_yaml((ANA, left))
        )
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.FAIL]
        assert lines[0].detail == "the account ben-ortiz is in no active entry of team.people"

    def test_an_automation_account_is_an_info_line_never_an_assignee(self, tmp_path: Path) -> None:
        bot = a_login("ci-bot", GitAccountKind.AUTOMATION)
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=bot))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.INFO]
        assert lines[0].detail == "the account ci-bot is an automation, never an assignee"

    def test_a_degradation_is_an_info_line_saying_the_account_was_not_read(self, tmp_path: Path) -> None:
        degradation = Degradation(operation="current_account", reason="No lookup.", instead="Say who you are.")
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=degradation))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.INFO]
        assert lines[0].detail == "account not read"

    def test_a_host_error_is_an_info_line_with_its_cause_and_its_action(self, tmp_path: Path) -> None:
        error = SEGitHostUnreachableError(
            "github", "current_account", "The host api.github.com cannot be reached.", "Check the network."
        )
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=error))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.INFO]
        assert lines[0].detail == "account not read: The host api.github.com cannot be reached."
        assert lines[0].fix == "Check the network."

    def test_a_host_with_no_accounts_and_a_person_stated_is_ok(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(with_accounts=False))
        settings.record_me("ben")
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.OK]
        assert lines[0].detail == "you said you are ben, roles developer"

    def test_a_host_with_no_accounts_and_nobody_stated_is_a_warning_with_the_fix(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(with_accounts=False))
        lines = _you(check)
        assert [line.status for line in lines] == [CheckStatus.WARN]
        assert lines[0].detail == "not stated: the Git host has no account"
        assert lines[0].fix == "Run: hscaffold whoami --set <handle>, an id of team.people."

    def test_settings_that_cannot_be_used_are_a_warning_with_a_cause_and_an_action(self, tmp_path: Path) -> None:
        check, _, settings, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        settings.path().parent.mkdir(parents=True, exist_ok=True)
        settings.path().write_text("team: [unclosed\n", encoding="utf-8")
        lines = _you(check)
        assert CheckStatus.WARN in [line.status for line in lines]
        warning = next(line for line in lines if line.status == CheckStatus.WARN)
        assert warning.detail
        assert warning.fix

    def test_the_user_lines_come_after_the_people_and_the_approvers(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(
            tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")), team_yaml(release="release-manager")
        )
        subjects = [line.subject for line in asyncio.run(check.checks())]
        assert subjects == ["ana", "ben", "team.approvers.release", "you"]
