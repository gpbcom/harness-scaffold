from __future__ import annotations

import shutil
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.adoption.ticket.enums import CardCheck
from hscaffold.module.adoption.ticket.view.view import CarryView
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.adoption.ticket.carry.carry.helpers import (
    APPROVAL_ROW,
    APPROVED,
    AWAITING,
    BACKUP_ID,
    CARRIED,
    CODE_FILE,
    CODE_REVIEW,
    MERGED,
    MOMENT,
    OPEN_TICKETS,
    PERSON,
    PUSH_APPROVED,
    SKIPPED,
    STOPPED,
    TASK_IDS,
    a_carry,
    a_repository,
    contents,
    run,
    run_git,
    said,
    snapshot,
    state_file,
    ticket_folder,
    ticking_clock,
    title_of,
)
from tests.module.adoption.ticket.carry.stand_in_board import StandInBoard

NOT_TOUCHED = (".git/", ".hscaffold/", "docs/tickets/")


def a_board() -> StandInBoard:
    cards = [ticket for ticket in OPEN_TICKETS if ticket != APPROVED] + [STOPPED]
    return StandInBoard(
        [
            BoardItem(roadmap_id=ticket, kind=BoardItemKind.TICKET, title=title_of(ticket), column=TicketState.READY)
            for ticket in cards
        ]
    )


class TestTicketCarry:
    @pytest.fixture(autouse=True)
    def a_person(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_repository(tmp_path)

    @pytest.mark.parametrize(
        ("ticket", "approved", "push"),
        [
            (AWAITING, False, "-"),
            (APPROVED, True, "-"),
            (STOPPED, True, "-"),
            (CODE_REVIEW, True, "AWAITING CODE REVIEW"),
            (PUSH_APPROVED, True, "APPROVED"),
        ],
    )
    def test_the_engine_reads_each_carried_plan_in_the_state_it_had(
        self, root: Path, ticket: str, approved: bool, push: str
    ) -> None:
        carry, _ = a_carry(root)

        run(carry)

        plan = TicketPlanFile(ticket_folder(root, ticket))
        assert carry.exit_code == ExitCode.SUCCESS
        assert plan.approved() is approved
        assert plan.current()
        assert plan.push() == push
        assert [task.id for task in plan.tasks()] == TASK_IDS

    @pytest.mark.parametrize(
        ("ticket", "integrated"),
        [(STOPPED, TASK_IDS[:3]), (CODE_REVIEW, TASK_IDS), (PUSH_APPROVED, TASK_IDS)],
    )
    def test_a_ticket_that_has_run_gets_its_journal(self, root: Path, ticket: str, integrated: List[str]) -> None:
        carry, _ = a_carry(root)

        run(carry)

        journal = JournalRecorder(root.resolve() / ".git", ticket).journal()
        assert journal is not None
        assert journal.integrated_ids() == integrated

    @pytest.mark.parametrize("ticket", [AWAITING, APPROVED, *SKIPPED])
    def test_a_ticket_that_has_not_run_gets_no_journal(self, root: Path, ticket: str) -> None:
        carry, _ = a_carry(root)

        run(carry)

        assert JournalRecorder(root.resolve() / ".git", ticket).journal() is None

    @pytest.mark.parametrize("ticket", SKIPPED)
    def test_a_ticket_with_nothing_to_carry_is_left_as_it_is(self, root: Path, ticket: str) -> None:
        before = snapshot(ticket_folder(root, ticket))
        carry, _ = a_carry(root)

        run(carry)

        assert snapshot(ticket_folder(root, ticket)) == before

    def test_an_approved_plan_stays_approved_and_no_approval_is_asked(self, root: Path) -> None:
        carry, probe = a_carry(root)

        run(carry)

        progress = (ticket_folder(root, APPROVED) / "PROGRESS.md").read_text(encoding="utf-8")
        assert TicketPlanFile(ticket_folder(root, APPROVED)).approved()
        assert APPROVAL_ROW in progress
        assert "approve the plan" not in said(probe).lower()
        assert "[y/n]" not in said(probe).lower()

    def test_a_stopped_ticket_runs_only_the_two_tasks_left(self, root: Path) -> None:
        carry, _ = a_carry(root)

        run(carry)

        journal = JournalRecorder(root.resolve() / ".git", STOPPED).journal()
        assert journal is not None
        waves = [[task.id for task in wave] for wave in TicketPlanFile(ticket_folder(root, STOPPED)).waves()]
        assert JournalResumePlanner().remaining_waves(journal, waves) == [["K04"], ["K05"]]

    def test_no_file_outside_the_ticket_folders_changes(self, root: Path) -> None:
        before = contents(root, NOT_TOUCHED)
        carry, _ = a_carry(root)

        run(carry)

        assert contents(root, NOT_TOUCHED) == before

    @pytest.mark.skipif(not shutil.which("git"), reason="git is not installed")
    def test_git_shows_the_same_status_and_diff_for_the_code(self, root: Path) -> None:
        before = (run_git(root, "status", "--porcelain", "--", "src"), run_git(root, "diff", "--", "src"))
        carry, _ = a_carry(root)

        run(carry)

        after = (run_git(root, "status", "--porcelain", "--", "src"), run_git(root, "diff", "--", "src"))
        assert CODE_FILE in before[0]
        assert after == before

    def test_the_board_keeps_its_cards_and_columns_and_lists_the_unmatched(self, root: Path) -> None:
        board = a_board()
        items = list(board.items)
        carry, probe = a_carry(root, board=board)

        run(carry)

        assert board.items == items
        assert board.refused == []
        assert carry.preview is not None
        assert carry.preview.cards_checked
        cards = {ticket.ticket: ticket.card for ticket in carry.preview.tickets}
        assert cards[APPROVED] == CardCheck.MISSING
        assert cards[STOPPED] == CardCheck.SEVERAL
        assert cards[AWAITING] == CardCheck.FOUND
        assert " ".join(CarryView.UNMATCHED_LINE.format(ticket=APPROVED, card="no").split()) in said(probe)
        assert " ".join(CarryView.UNMATCHED_LINE.format(ticket=STOPPED, card="more than one").split()) in said(probe)

    def test_the_carried_ticket_folders_and_run_states_are_backed_up(self, root: Path) -> None:
        folders = {ticket: contents(ticket_folder(root, ticket)) for ticket in CARRIED}
        states = {ticket: state_file(root, ticket) for ticket in CARRIED}
        saved = {ticket: path.read_bytes() for ticket, path in states.items() if path.is_file()}
        carry, _ = a_carry(root)

        run(carry)

        assert carry.report is not None
        assert carry.report.backup_folder is not None
        assert carry.report.backup_folder.endswith(BACKUP_ID)
        backup = root / carry.report.backup_folder
        assert {ticket: contents(backup / "docs" / "tickets" / ticket) for ticket in CARRIED} == folders
        assert {ticket: (backup / ".git" / "erp" / ticket / "state.json").read_bytes() for ticket in saved} == saved

    def test_each_carried_ticket_gets_one_event_with_the_time_and_the_person(self, root: Path) -> None:
        carry, _ = a_carry(root)
        event = carry.EVENT.format(source="bootstrap", person=PERSON)

        run(carry)

        for ticket in CARRIED:
            progress = TicketProgressFile(ticket_folder(root, ticket))
            assert progress.events() == [event]
            assert progress.moments(event) == [MOMENT]

    def test_the_report_names_the_tickets_and_the_time_it_took(self, root: Path) -> None:
        carry, _ = a_carry(root, clock=ticking_clock())

        run(carry)

        assert carry.report is not None
        assert carry.report.carried == CARRIED
        assert carry.report.skipped == SKIPPED
        assert carry.report.duration_ms > 0

    @pytest.mark.parametrize(
        ("closed", "column"),
        [(True, TicketState.READY), (False, TicketState.DONE)],
        ids=["issue-closed", "done-column"],
    )
    def test_a_ticket_the_board_shows_as_done_is_neither_shown_nor_written(
        self, root: Path, closed: bool, column: TicketState
    ) -> None:
        board = StandInBoard(
            [
                BoardItem(
                    roadmap_id=PUSH_APPROVED,
                    kind=BoardItemKind.TICKET,
                    title=title_of(PUSH_APPROVED),
                    column=column,
                    closed=closed,
                )
            ]
        )
        folder = snapshot(ticket_folder(root, PUSH_APPROVED))
        state = state_file(root, PUSH_APPROVED).read_bytes()
        carry, probe = a_carry(root, board=board)

        run(carry)

        assert carry.preview is not None
        assert PUSH_APPROVED not in [ticket.ticket for ticket in carry.preview.tickets]
        assert PUSH_APPROVED not in said(probe)
        assert carry.report is not None
        assert carry.report.carried == [ticket for ticket in CARRIED if ticket != PUSH_APPROVED]
        assert snapshot(ticket_folder(root, PUSH_APPROVED)) == folder
        assert state_file(root, PUSH_APPROVED).read_bytes() == state
        assert JournalRecorder(root.resolve() / ".git", PUSH_APPROVED).journal() is None
        assert board.refused == []

    @pytest.mark.skipif(not shutil.which("git"), reason="git is not installed")
    def test_a_ticket_merged_on_develop_is_neither_shown_nor_written_nor_listed(self, root: Path) -> None:
        folder = snapshot(ticket_folder(root, MERGED))
        state = state_file(root, MERGED).read_bytes()
        carry, probe = a_carry(root)

        run(carry)

        assert carry.preview is not None
        assert MERGED not in [ticket.ticket for ticket in carry.preview.tickets]
        assert MERGED not in said(probe)
        assert carry.report is not None
        assert carry.report.carried == CARRIED
        assert carry.report.skipped == SKIPPED
        assert snapshot(ticket_folder(root, MERGED)) == folder
        assert state_file(root, MERGED).read_bytes() == state
        assert JournalRecorder(root.resolve() / ".git", MERGED).journal() is None

    def test_a_second_run_changes_no_file(self, root: Path) -> None:
        first, _ = a_carry(root)
        run(first)
        before = snapshot(root)
        second, probe = a_carry(root)

        run(second)

        assert snapshot(root) == before
        assert second.exit_code == ExitCode.SUCCESS
        assert second.report is None
        assert " ".join(CarryView.NOTHING_LINE.split()) in said(probe)
