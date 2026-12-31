from __future__ import annotations

# Standard library imports
import io
import json
import re
from datetime import UTC, datetime
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, MergeStatus, RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.table.table import WatchTablePrinter


class TestWatchTablePrinter:
    BODY_SHA = "b51e" * 16

    @pytest.fixture
    def stream(self) -> io.StringIO:
        return io.StringIO()

    @pytest.fixture
    def printer(self, stream: io.StringIO) -> WatchTablePrinter:
        probe = ModeProbe(environment={}, stdout=stream, stdin=io.StringIO(), plain=True)
        return WatchTablePrinter(TerminalConsole(probe))

    def _comment(self, comment_id: str, outcome: CommentOutcome, reason: str = "asks a question") -> WatchedComment:
        return WatchedComment.model_validate(
            {
                "id": comment_id,
                "author": "ana-martin",
                "allowed": True,
                "body-sha": self.BODY_SHA,
                "verdict": None if outcome is CommentOutcome.PENDING else CommentVerdict.NOT_SIMPLE,
                "reason": reason,
                "outcome": outcome,
            }
        )

    def _watch(
        self,
        number: int,
        ticket: Optional[str] = None,
        comments: Optional[List[WatchedComment]] = None,
        fix_round: Optional[FixRound] = None,
        read_at: datetime = datetime(2026, 12, 29, 9, 0, 12, tzinfo=UTC),
    ) -> PullRequestWatch:
        return PullRequestWatch.model_validate(
            {
                "number": number,
                "url": f"https://github.com/acme/shop/pull/{number}",
                "ticket": ticket,
                "head": "feature/tickets",
                "base": "develop",
                "head-sha": "9f2c41a",
                "draft": False,
                "automerge": True,
                "checks": CheckState.FAILURE,
                "review": ReviewState.CHANGES_REQUESTED,
                "merge": MergeStatus.WAITS_FOR_CHECKS,
                "comments": comments or [],
                "round": fix_round,
                "read-at": read_at,
            }
        )

    def _three_watches(self) -> List[PullRequestWatch]:
        comments = [
            self._comment("1", CommentOutcome.REPORTED),
            self._comment("2", CommentOutcome.PENDING),
            self._comment("3", CommentOutcome.FIXED),
            self._comment("4", CommentOutcome.PENDING),
        ]
        fix_round = FixRound(id="T6.03-r1", comments=["3"], gate=RoundGate.PLAN_APPROVAL)
        return [
            self._watch(105, "T9.32"),
            self._watch(7, "T6.03", comments, fix_round),
            self._watch(12, "T6.04"),
        ]

    def _line_of(self, lines: List[str], number: int) -> str:
        return next(line for line in lines if re.match(rf"#{number}(?!\d)", line))

    def _position(self, lines: List[str], text: str) -> int:
        return next(index for index, line in enumerate(lines) if text in line)

    def test_the_missing_ticket_is_written_as_a_dash(self) -> None:
        assert WatchTablePrinter.NO_TICKET == "-"

    def test_the_watches_follow_the_header_sorted_by_number(self, printer: WatchTablePrinter) -> None:
        lines = printer.lines(WatchTable(watches=self._three_watches()))

        assert not lines[0].startswith("#")
        assert [line.split()[0] for line in lines[1:4]] == ["#7", "#12", "#105"]

    def test_a_watch_line_shows_the_ticket_and_the_three_statuses(self, printer: WatchTablePrinter) -> None:
        line = self._line_of(printer.lines(WatchTable(watches=self._three_watches())), 12)

        for value in ("T6.04", "failure", "changes-requested", "waits-for-checks"):
            assert value in line

    def test_a_watch_without_a_ticket_shows_a_dash(self, printer: WatchTablePrinter) -> None:
        line = self._line_of(printer.lines(WatchTable(watches=[self._watch(7)])), 7)

        assert re.search(r"(?<![\w-])-(?![\w-])", line)

    def test_the_comments_are_counted_by_outcome_in_the_order_of_the_outcomes(self, printer: WatchTablePrinter) -> None:
        line = self._line_of(printer.lines(WatchTable(watches=self._three_watches())), 7)

        assert line.index("1 fixed") < line.index("2 pending") < line.index("1 reported")
        assert "answered" not in line

    def test_a_watch_line_shows_the_gate_of_its_round(self, printer: WatchTablePrinter) -> None:
        lines = printer.lines(WatchTable(watches=self._three_watches()))

        assert "plan-approval" in self._line_of(lines, 7)
        assert "plan-approval" not in self._line_of(lines, 12)

    def test_the_sections_follow_the_watches_in_the_order_of_the_interface(self, printer: WatchTablePrinter) -> None:
        table = WatchTable.model_validate(
            {
                "watches": self._three_watches(),
                "closed": [3],
                "held": ["The start rule holds T6.04."],
                "set-aside": ["9.json.set-aside"],
                "reachable": False,
            }
        )

        lines = printer.lines(table)

        positions = [
            self._position(lines, "#105"),
            lines.index("#3 merged or closed"),
            lines.index("#7 T6.03-r1 waits at plan-approval"),
            lines.index("#7 comment 1 by ana-martin: asks a question"),
            self._position(lines, "The start rule holds T6.04."),
            self._position(lines, "9.json.set-aside"),
            self._position(lines, "2026-12-29T09:00:12"),
        ]
        assert positions == sorted(positions)

    def test_only_a_reported_comment_is_listed_and_never_its_body_hash(self, printer: WatchTablePrinter) -> None:
        lines = printer.lines(WatchTable(watches=self._three_watches()))

        assert [line for line in lines if " comment " in line and line.startswith("#")] == [
            "#7 comment 1 by ana-martin: asks a question"
        ]
        assert self.BODY_SHA not in "\n".join(lines)

    def test_an_unreachable_host_is_said_before_the_last_read_time_of_each_watch(
        self, printer: WatchTablePrinter
    ) -> None:
        watches = [
            self._watch(7, read_at=datetime(2026, 12, 29, 9, 0, 12, tzinfo=UTC)),
            self._watch(12, read_at=datetime(2026, 12, 30, 11, 30, 45, tzinfo=UTC)),
        ]

        reached = printer.lines(WatchTable(watches=watches))
        unreached = printer.lines(WatchTable(watches=watches, reachable=False))

        assert unreached[: len(reached)] == reached
        added = unreached[len(reached) :]
        assert "host" in added[0]
        for read_at in ("2026-12-29T09:00:12", "2026-12-30T11:30:45"):
            assert read_at in "\n".join(added[1:])
            assert read_at not in "\n".join(reached)

    def test_the_lines_are_plain_and_do_not_depend_on_the_order_of_the_watches(
        self, printer: WatchTablePrinter
    ) -> None:
        watches = self._three_watches()

        first = printer.lines(WatchTable(watches=watches, reachable=False))
        second = printer.lines(WatchTable(watches=list(reversed(watches)), reachable=False))

        assert first == second
        assert "\x1b" not in "\n".join(first)

    def test_the_table_is_printed_line_by_line_through_the_console(
        self, printer: WatchTablePrinter, stream: io.StringIO
    ) -> None:
        table = WatchTable(watches=self._three_watches(), closed=[3])

        printer.print_table(table)

        assert stream.getvalue().splitlines() == printer.lines(table)

    def test_the_json_is_the_model_with_kebab_keys(self, printer: WatchTablePrinter, stream: io.StringIO) -> None:
        table = WatchTable.model_validate({"watches": self._three_watches(), "set-aside": ["9.json.set-aside"]})

        printer.print_json(table)

        printed = json.loads(stream.getvalue())
        assert printed == json.loads(table.model_dump_json(by_alias=True))
        assert printed["set-aside"] == ["9.json.set-aside"]
        for key in ("head-sha", "failed-checks", "read-at"):
            assert key in printed["watches"][0]
