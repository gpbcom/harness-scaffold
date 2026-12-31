from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnreachableError
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from tests.module.lifecycle.doctor.team.helpers import (
    ACCOUNTS,
    ANA,
    BEN,
    a_check,
    a_login,
    line_of,
    of_subject,
    team_yaml,
)
from tests.module.lifecycle.doctor.team.people_host import PeopleHost

PRESENT = "Ana Martin, roles lead, developer, account ana-martin"
FIX = "Correct git-account in team.people of harness.yaml through a pull request."


def _unreachable() -> SEGitHostUnreachableError:
    return SEGitHostUnreachableError(
        "github", "find_account", "The host api.github.com cannot be reached.", "Check the network."
    )


class TestTeamPeople:
    def test_a_person_whose_account_the_host_knows_is_ok_with_name_roles_and_account(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        line = of_subject(asyncio.run(check.checks()), "ana")[0]
        assert line.section == CheckSection.TEAM
        assert line.status == CheckStatus.OK
        assert line.detail.startswith(PRESENT)

    def test_there_is_one_line_per_person_in_the_order_of_the_file(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        subjects = [line.subject for line in asyncio.run(check.checks())]
        assert subjects[:2] == ["ana", "ben"]
        assert all(line.section == CheckSection.TEAM for line in asyncio.run(check.checks()))

    def test_an_account_unknown_to_the_host_is_a_warning_with_the_line_of_git_account(self, tmp_path: Path) -> None:
        host = PeopleHost.build({"ben-ortiz": ACCOUNTS["ben-ortiz"]}, current=a_login("ben-ortiz"))
        check, _, _, text = a_check(tmp_path, host)
        line = of_subject(asyncio.run(check.checks()), "ana")[0]
        number = line_of(text, "git-account: ana-martin")
        assert line.status == CheckStatus.WARN
        assert line.detail == f"{PRESENT}, unknown to the host (harness.yaml, line {number})"
        assert line.fix == FIX

    def test_an_automation_account_is_a_warning_saying_it_is_no_person(self, tmp_path: Path) -> None:
        bot = {"ana-martin": a_login("ana-martin", GitAccountKind.AUTOMATION), "ben-ortiz": ACCOUNTS["ben-ortiz"]}
        check, _, _, text = a_check(tmp_path, PeopleHost.build(bot, current=a_login("ben-ortiz")))
        line = of_subject(asyncio.run(check.checks()), "ana")[0]
        number = line_of(text, "git-account: ana-martin")
        assert line.status == CheckStatus.WARN
        assert line.detail == f"{PRESENT}, an automation and not a person (harness.yaml, line {number})"
        assert line.fix == FIX

    def test_a_degradation_is_an_info_line_saying_the_account_was_not_checked(self, tmp_path: Path) -> None:
        degradation = Degradation(operation="find_account", reason="No lookup.", instead="Say who you are.")
        host = PeopleHost.build({"ana-martin": degradation, "ben-ortiz": ACCOUNTS["ben-ortiz"]})
        check, _, _, _ = a_check(tmp_path, host)
        line = of_subject(asyncio.run(check.checks()), "ana")[0]
        assert line.status == CheckStatus.INFO
        assert line.detail == f"{PRESENT}, account not checked"

    def test_a_host_error_is_an_info_line_saying_the_account_was_not_checked(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(find_error=_unreachable()))
        line = of_subject(asyncio.run(check.checks()), "ana")[0]
        assert line.status == CheckStatus.INFO
        assert line.detail == f"{PRESENT}, account not checked"

    def test_a_host_that_failed_once_is_not_called_again_for_the_other_people(self, tmp_path: Path) -> None:
        text = team_yaml((ANA, BEN, ("cyd", "Cyd Lee", "cyd-lee", ("developer",), True)))
        check, host, _, _ = a_check(tmp_path, PeopleHost.build(find_error=_unreachable()), text)
        lines = asyncio.run(check.checks())
        assert [line for line in host.calls if line.startswith("find_account")] == ["find_account:ana-martin"]
        for subject in ("ben", "cyd"):
            assert of_subject(lines, subject)[0].status == CheckStatus.INFO
            assert of_subject(lines, subject)[0].detail.endswith(", account not checked")

    def test_a_person_who_left_is_an_info_line_and_the_host_is_not_called_for_them(self, tmp_path: Path) -> None:
        left = ("ben", "Ben Ortiz", "ben-ortiz", ("developer",), False)
        check, host, _, _ = a_check(
            tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")), team_yaml((ANA, left))
        )
        line = of_subject(asyncio.run(check.checks()), "ben")[0]
        assert line.status == CheckStatus.INFO
        assert line.detail == "Ben Ortiz, left the project"
        assert "find_account:ben-ortiz" not in host.calls

    def test_an_approver_role_no_active_person_holds_is_a_failure_with_the_line_of_its_kind(
        self, tmp_path: Path
    ) -> None:
        text = team_yaml(release="release-manager")
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")), text)
        line = of_subject(asyncio.run(check.checks()), "team.approvers.release")[0]
        number = line_of(text, "release: [release-manager]")
        assert line.status == CheckStatus.FAIL
        assert line.detail == f"no active person holds the role release-manager (harness.yaml, line {number})"
        assert line.fix == "Give the role to a person, or name another role, through a pull request."

    def test_every_role_held_gives_no_approver_line(self, tmp_path: Path) -> None:
        check, _, _, _ = a_check(tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ana-martin")))
        assert not [line for line in asyncio.run(check.checks()) if line.subject.startswith("team.approvers")]

    @pytest.mark.parametrize("kind", ["plan", "push"])
    def test_a_role_held_only_by_a_person_who_left_is_unheld(self, tmp_path: Path, kind: str) -> None:
        left = ("ana", "Ana Martin", "ana-martin", ("lead", "developer"), False)
        check, _, _, _ = a_check(
            tmp_path, PeopleHost.build(ACCOUNTS, current=a_login("ben-ortiz")), team_yaml((left, BEN))
        )
        assert of_subject(asyncio.run(check.checks()), f"team.approvers.{kind}")[0].status == CheckStatus.FAIL
