from __future__ import annotations

import io
from datetime import UTC, datetime
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage
from hscaffold.model.module.adoption.ticket.live.live import LiveRun
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview
from hscaffold.model.module.adoption.ticket.report.report import CarryReport
from hscaffold.module.adoption.ticket.view.view import CarryView


class TestCarryView:
    PULL_REQUEST = "https://example.test/acme/api/pull/7"
    BACKUP_FOLDER = ".hscaffold/adoption/backups/2027-01-01T10-15-02Z"

    def _view(self) -> Tuple[CarryView, io.StringIO]:
        out = io.StringIO()
        probe = ModeProbe(environment={}, stdout=out, stdin=io.StringIO())
        return CarryView(TerminalConsole(probe)), out

    def _ticket(
        self,
        number: str = "T1.01",
        stage: CarryStage = CarryStage.APPROVED,
        card: CardCheck = CardCheck.FOUND,
        pull_request: Optional[str] = None,
        carried: bool = False,
    ) -> CarriedTicket:
        return CarriedTicket(
            ticket=number,
            source=CarrySource.ERP,
            stage=stage,
            title=f"Ticket {number}",
            folder=f"docs/tickets/{number}",
            next_command=f"hscaffold ticket run {number}",
            card=card,
            pull_request=pull_request,
            carried=carried,
        )

    def _live(self, number: str, run: str) -> LiveRun:
        return LiveRun(ticket=number, source=CarrySource.ERP, run=run, changed=datetime(2027, 1, 1, 10, tzinfo=UTC))

    def _preview_lines(self, preview: CarryPreview, source: CarrySource = CarrySource.ERP) -> List[str]:
        view, out = self._view()
        view.show_preview(source, preview)
        return out.getvalue().splitlines()

    def _position(self, lines: List[str], expected: str) -> int:
        found = [number for number, line in enumerate(lines) if line.endswith(expected)]
        assert len(found) == 1, f"{expected!r} is written {len(found)} times in {lines!r}."
        return found[0]

    def _ticket_line(self, ticket: CarriedTicket) -> str:
        return CarryView.TICKET_LINE.format(
            ticket=ticket.ticket,
            before=ticket.stage.value,
            after=ticket.stage.value,
            next_command=ticket.next_command,
        )

    def test_the_lines_are_those_of_the_screen(self) -> None:
        assert CarryView.TITLE == "♻️ hscaffold adopt --tickets  ·  from the {source} harness"
        assert CarryView.COUNT_LINE == "  {count} open tickets ({carry} to carry over)"
        assert CarryView.TICKET_LINE == "  {ticket:<8} {before:<20} -> {after:<20} {next_command}"
        assert CarryView.CHECK_LINE == "      card: {card}  pull request: {pull_request}"
        assert CarryView.NOT_CHECKED == "not checked"
        assert CarryView.UNMATCHED_LINE == (
            "  ⚠️ {ticket} has {card} card: decide which one it is. No card is created or closed."
        )
        assert CarryView.LIVE_LINE == "  ⚠️ live run {run} of {ticket}: wait for it to end, or stop it."
        assert CarryView.NOTHING_LINE == (
            "Nothing to carry over: every open ticket is carried over already or has nothing to carry."
        )
        assert CarryView.REPORT_LINE == (
            "Carried {carried} tickets over in {seconds:.1f} s ({skipped} left as they were). Backups: {backup_folder}"
        )

    @pytest.mark.parametrize("source", [CarrySource.BOOTSTRAP, CarrySource.ERP])
    def test_the_title_names_the_source_and_a_blank_line_precedes_the_count(self, source: CarrySource) -> None:
        lines = self._preview_lines(CarryPreview(), source)
        title = self._position(lines, CarryView.TITLE.format(source=source.value))
        assert lines[title + 1] == ""
        assert lines[title + 2].endswith(CarryView.COUNT_LINE.format(count=0, carry=0))

    def test_the_count_line_counts_the_open_tickets_and_those_to_carry(self) -> None:
        tickets = [
            self._ticket("T1.01", CarryStage.APPROVED),
            self._ticket("T1.02", CarryStage.NOT_PLANNED),
            self._ticket("T1.03", CarryStage.PULL_REQUEST),
            self._ticket("T1.04", CarryStage.STOPPED, carried=True),
            self._ticket("T1.05", CarryStage.CODE_REVIEW),
        ]
        lines = self._preview_lines(CarryPreview(tickets=tickets))
        self._position(lines, CarryView.COUNT_LINE.format(count=5, carry=2))

    @pytest.mark.parametrize("stage", list(CarryStage))
    def test_each_ticket_line_holds_the_stage_twice_and_the_next_command(self, stage: CarryStage) -> None:
        ticket = self._ticket(stage=stage)
        lines = self._preview_lines(CarryPreview(tickets=[ticket]))
        line = lines[self._position(lines, self._ticket_line(ticket))]
        assert ticket.ticket in line
        assert line.count(stage.value) == 2
        assert ticket.next_command in line

    def test_every_ticket_has_its_line_then_its_check_line_in_order(self) -> None:
        tickets = [self._ticket("T1.01"), self._ticket("T1.02", CarryStage.STOPPED)]
        lines = self._preview_lines(CarryPreview(tickets=tickets))
        positions = [self._position(lines, self._ticket_line(ticket)) for ticket in tickets]
        assert positions == sorted(positions)
        for position in positions:
            assert "card:" in lines[position + 1]
            assert "pull request:" in lines[position + 1]

    def test_with_no_network_every_ticket_shows_not_checked(self) -> None:
        tickets = [
            self._ticket("T1.01", card=CardCheck.FOUND, pull_request=self.PULL_REQUEST),
            self._ticket("T1.02", card=CardCheck.MISSING),
        ]
        lines = self._preview_lines(CarryPreview(tickets=tickets, cards_checked=False, pull_requests_checked=False))
        expected = CarryView.CHECK_LINE.format(card="not checked", pull_request="not checked")
        for ticket in tickets:
            assert lines[self._position(lines, self._ticket_line(ticket)) + 1].endswith(expected)

    @pytest.mark.parametrize(
        ("cards_checked", "pull_requests_checked", "pull_request", "card_text", "pull_request_text"),
        [
            (True, True, PULL_REQUEST, "found", PULL_REQUEST),
            (True, True, None, "found", "none"),
            (True, False, PULL_REQUEST, "found", "not checked"),
            (False, True, None, "not checked", "none"),
        ],
    )
    def test_the_check_line_gives_what_was_checked(
        self,
        cards_checked: bool,
        pull_requests_checked: bool,
        pull_request: Optional[str],
        card_text: str,
        pull_request_text: str,
    ) -> None:
        ticket = self._ticket(card=CardCheck.FOUND, pull_request=pull_request)
        preview = CarryPreview(
            tickets=[ticket], cards_checked=cards_checked, pull_requests_checked=pull_requests_checked
        )
        lines = self._preview_lines(preview)
        expected = CarryView.CHECK_LINE.format(card=card_text, pull_request=pull_request_text)
        assert lines[self._position(lines, self._ticket_line(ticket)) + 1].endswith(expected)

    @pytest.mark.parametrize(("card", "text"), [(CardCheck.MISSING, "no"), (CardCheck.SEVERAL, "more than one")])
    def test_a_ticket_without_exactly_one_card_is_left_to_the_person(self, card: CardCheck, text: str) -> None:
        preview = CarryPreview(tickets=[self._ticket(card=card)], cards_checked=True)
        view, out = self._view()
        view.show_unmatched(preview)
        lines = out.getvalue().splitlines()
        assert len(lines) == 1
        assert lines[0].endswith(CarryView.UNMATCHED_LINE.format(ticket="T1.01", card=text))

    @pytest.mark.parametrize(
        ("card", "cards_checked"),
        [
            (CardCheck.FOUND, True),
            (CardCheck.NOT_CHECKED, True),
            (CardCheck.MISSING, False),
            (CardCheck.SEVERAL, False),
        ],
    )
    def test_no_card_warning_is_written_otherwise(self, card: CardCheck, cards_checked: bool) -> None:
        preview = CarryPreview(tickets=[self._ticket(card=card)], cards_checked=cards_checked)
        view, out = self._view()
        view.show_unmatched(preview)
        assert out.getvalue() == ""

    def test_each_live_run_has_a_line_naming_the_run_and_the_ticket(self) -> None:
        runs = [self._live("T1.01", ".claude/state/run-a"), self._live("T1.02", ".claude/state/run-b")]
        view, out = self._view()
        view.show_live(runs)
        lines = out.getvalue().splitlines()
        assert len(lines) == 2
        for line, run in zip(lines, runs, strict=True):
            assert line.endswith(CarryView.LIVE_LINE.format(run=run.run, ticket=run.ticket))

    def test_no_live_run_writes_nothing(self) -> None:
        view, out = self._view()
        view.show_live([])
        assert out.getvalue() == ""

    def test_the_preview_ends_with_the_live_runs_then_the_unmatched_cards_and_writes_nothing_else(self) -> None:
        ticket = self._ticket(card=CardCheck.MISSING)
        run = self._live("T1.01", ".claude/state/run-a")
        lines = self._preview_lines(CarryPreview(tickets=[ticket], live_runs=[run], cards_checked=True))
        check = self._position(lines, self._ticket_line(ticket)) + 1
        live = self._position(lines, CarryView.LIVE_LINE.format(run=run.run, ticket=run.ticket))
        unmatched = self._position(lines, CarryView.UNMATCHED_LINE.format(ticket=ticket.ticket, card="no"))
        assert check < live < unmatched
        assert len([line for line in lines if line]) == 6

    def test_when_there_is_nothing_to_carry_one_line_says_so(self) -> None:
        view, out = self._view()
        view.show_nothing()
        lines = out.getvalue().splitlines()
        assert len(lines) == 1
        assert lines[0].endswith(CarryView.NOTHING_LINE)

    @pytest.mark.parametrize(
        ("backup_folder", "expected_folder"),
        [(BACKUP_FOLDER, BACKUP_FOLDER), (None, "none")],
    )
    def test_the_report_gives_the_counts_the_seconds_and_the_backup_folder(
        self, backup_folder: Optional[str], expected_folder: str
    ) -> None:
        report = CarryReport(
            carried=["T1.01", "T1.02"], skipped=["T1.03"], backup_folder=backup_folder, duration_ms=12340
        )
        view, out = self._view()
        view.show_report(report)
        lines = out.getvalue().splitlines()
        assert len(lines) == 1
        assert lines[0].endswith(f"Carried 2 tickets over in 12.3 s (1 left as they were). Backups: {expected_folder}")
