from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.ticket.view.view import CarryView
from tests.module.adoption.ticket.carry.carry.helpers import (
    ALL_TICKETS,
    OPEN_TICKETS,
    STAGES,
    STOPPED,
    a_carry,
    a_repository,
    age,
    forget_develop,
    run,
    said,
    snapshot,
    state_file,
)

COMMANDS = {
    "T1.01": "hscaffold ticket plan T1.01",
    "T1.02": "hscaffold ticket approve T1.02",
    "T1.03": "hscaffold ticket run T1.03",
    "T1.04": "hscaffold ticket run T1.04",
    "T1.05": "hscaffold ticket diff T1.05",
    "T1.06": "hscaffold ticket run T1.06",
    "T1.07": "none, the pull request merges as it is",
}


class TestTicketCarryPreview:
    @pytest.fixture(autouse=True)
    def a_person(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_repository(tmp_path)

    @pytest.mark.parametrize("live", [False, True])
    def test_a_dry_run_writes_nothing_even_while_a_run_is_live(self, root: Path, live: bool) -> None:
        if live:
            age(state_file(root, STOPPED), 60)
        before = snapshot(root)
        carry, _ = a_carry(root, options=AdoptOptions(dry_run=True))

        run(carry)

        assert carry.exit_code == ExitCode.SUCCESS
        assert carry.report is None
        assert snapshot(root) == before
        assert carry.preview is not None
        assert [run_.ticket for run_ in carry.preview.live_runs] == ([STOPPED] if live else [])

    def test_a_dry_run_shows_one_line_per_open_ticket(self, root: Path) -> None:
        carry, probe = a_carry(root, options=AdoptOptions(dry_run=True))

        run(carry)

        for ticket in OPEN_TICKETS:
            line = CarryView.TICKET_LINE.format(
                ticket=ticket, before=STAGES[ticket], after=STAGES[ticket], next_command=COMMANDS[ticket]
            )
            assert said(probe).count(" ".join(line.split())) == 1

    def test_with_no_board_and_no_host_the_cards_and_pull_requests_are_not_checked(self, root: Path) -> None:
        carry, probe = a_carry(root, options=AdoptOptions(dry_run=True))
        line = CarryView.CHECK_LINE.format(card=CarryView.NOT_CHECKED, pull_request=CarryView.NOT_CHECKED)

        run(carry)

        assert carry.preview is not None
        assert not carry.preview.cards_checked
        assert not carry.preview.pull_requests_checked
        assert said(probe).count(" ".join(line.split())) == len(OPEN_TICKETS)

    @pytest.mark.skipif(not shutil.which("git"), reason="git is not installed")
    def test_a_ticket_no_check_can_settle_is_listed_as_not_checked_and_carried_by_nothing(self, root: Path) -> None:
        forget_develop(root)
        before = snapshot(root)
        carry, probe = a_carry(root)

        run(carry)

        for ticket in ALL_TICKETS:
            line = carry.NOT_CHECKED_LINE.format(ticket=ticket)
            assert said(probe).count(" ".join(line.split())) == 1
        assert carry.exit_code == ExitCode.SUCCESS
        assert carry.report is not None
        assert carry.report.carried == []
        assert carry.report.skipped == ALL_TICKETS
        assert carry.report.backup_folder is None
        assert snapshot(root) == before

    def test_a_declined_confirmation_writes_nothing(self, root: Path) -> None:
        before = snapshot(root)
        carry, probe = a_carry(root, options=AdoptOptions(), answers="n\n", interactive=True)

        run(carry)

        assert carry.QUESTION in said(probe)
        assert carry.exit_code == ExitCode.SUCCESS
        assert carry.report is None
        assert snapshot(root) == before

    def test_an_unattended_run_without_yes_writes_nothing_and_fails(self, root: Path) -> None:
        before = snapshot(root)
        carry, _ = a_carry(root, options=AdoptOptions())

        run(carry)

        assert carry.exit_code == ExitCode.FAILURE
        assert carry.report is None
        assert snapshot(root) == before
