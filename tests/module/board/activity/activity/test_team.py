from __future__ import annotations

# Standard library imports
from datetime import timedelta
from typing import Callable

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.board.activity.activity.helpers import TeamProject


class TestTeamScreen:
    def test_each_person_is_listed_in_the_order_of_the_team_with_their_roles(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        code = project.show()

        assert code is ExitCode.SUCCESS
        people = [line for line in project.lines() if line.startswith(("ana  ", "ben  ", "chi  "))]
        assert people == [
            "ana  Ana Martin  lead, developer",
            "ben  Ben Roux  developer",
            "chi  Chi Okafor  release-manager, reviewer",
        ]
        assert "3 people, 4 claims" in project.lines()[0]

    def test_a_running_ticket_shows_its_state_age_and_worktree(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()

        project.show()

        block = project.block("ana")
        assert "  running T1.01 Repository  claimed 2 days  worktree ../T1.01-tree" in block

    def test_a_ticket_in_review_shows_its_pull_request_and_checks(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        project.show()

        assert "  review T1.02 Settings  claimed 1 day  PR #212  checks: passed" in project.block("ana")

    def test_the_tickets_of_one_person_are_listed_in_board_order(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        project.show()

        assert [line.split()[1] for line in project.block("ana")] == ["T1.01", "T1.02", "T1.03"]

    def test_a_person_with_no_claim_says_nothing_is_claimed(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()

        project.show()

        assert project.block("chi") == ["  nothing claimed"]

    def test_the_unclaimed_ticket_the_rule_allows_is_given_with_the_command_that_claims_it(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        project.show()

        lines = project.lines()
        following = lines[lines.index("Unclaimed, may start") + 1]
        assert following == "  T2.01  Claim with: hscaffold claim take T2.01"

    def test_a_waiting_plan_and_push_show_their_author_and_who_may_approve(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()

        project.show()

        lines = project.lines()
        assert "waiting Waiting for an approval" in lines
        assert "  plan  T1.03  by ana  who may approve: lead (ana)" in lines
        assert "  push  T1.02  by ana  who may approve: lead, reviewer (ana, chi)" in lines

    def test_an_idle_claim_says_idle_and_how_long_is_left(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()

        project.show()

        assert project.block("ben") == ["  idle T1.04 Checks  claimed 6 days  released in 1 day"]

    def test_a_claim_of_an_account_that_is_no_person_is_shown_as_unknown(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()
        project.claims([project.record("T1.04", "octo-cat", timedelta(hours=2))])

        code = project.show()

        assert code is ExitCode.SUCCESS
        assert "unknown (octo-cat)  T1.04 Checks  claimed 2 h" in project.lines()

    def test_no_claim_at_all_says_how_to_claim(self, make_project: Callable[..., TeamProject]) -> None:
        project = make_project()
        project.claims([])

        code = project.show()

        assert code is ExitCode.SUCCESS
        assert "No claims yet. Claim a ticket with: hscaffold claim take <ID>" in project.lines()

    def test_a_synced_screen_is_live_and_changes_no_tracked_file(
        self, make_project: Callable[..., TeamProject]
    ) -> None:
        project = make_project()
        for ticket, column in project.COLUMNS.items():
            project.tool.add_card(ticket, column)

        code = project.show(sync=True)

        assert code is ExitCode.SUCCESS
        assert "list_items" in project.tool.calls
        assert ", live, 3 people" in project.output()
