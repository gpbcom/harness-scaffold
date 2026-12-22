from __future__ import annotations

import io
import re
from datetime import UTC, datetime, timedelta
from typing import Dict, List, Tuple, Union

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.board.claim.conflict.conflict import ClaimConflict
from hscaffold.module.board.claim.conflict.conflict import ClaimConflictScreen

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
BOX_DRAWING = re.compile("[\u2500-\u257f]")


ValueT = Union[str, int, bool, None, datetime, List[str]]


def a_conflict(**changes: ValueT) -> ClaimConflict:
    values: Dict[str, ValueT] = {
        "ticket": "T6.09",
        "title": "Claim a ticket",
        "holder_id": "ana",
        "holder_name": "Ana Martin",
        "holder_account": "ana-m",
        "since": NOW - timedelta(days=2),
        "state": "Running",
        "pull_request": "#212",
        "last_activity_at": NOW - timedelta(hours=3),
        "idle_days": 7,
        "can_take_over": False,
        "ready": ["T6.14", "T6.15"],
    }
    values.update(changes)
    return ClaimConflict.model_validate(values)


def shown(conflict: ClaimConflict) -> str:
    return shown_with_code(conflict)[0]


def shown_with_code(conflict: ClaimConflict) -> Tuple[str, ExitCode]:
    stream = io.StringIO()
    probe = ModeProbe(
        environment={"TERM": "xterm-256color", "COLUMNS": "120", "NO_COLOR": "1"},
        stdout=stream,
        stdin=io.StringIO(),
        plain=True,
    )
    code = ClaimConflictScreen(TerminalConsole(probe=probe)).show(conflict, NOW)
    return stream.getvalue(), code


def line_with(output: str, text: str) -> str:
    lines: List[str] = [line for line in output.splitlines() if text in line]
    assert lines, f"no line holds {text!r} in:\n{output}"
    return lines[0]


class TestClaimConflictScreen:
    def test_done_state_names_the_holder_and_since(self) -> None:
        output = shown(a_conflict())
        assert "T6.09 is claimed by ana (Ana Martin), since 2 days ago." in output

    def test_the_first_line_opens_with_the_word_refused(self) -> None:
        first = shown(a_conflict()).splitlines()[0]
        assert "refused" in first
        assert "T6.09 Claim a ticket" in first

    def test_the_exit_code_is_a_failure(self) -> None:
        assert shown_with_code(a_conflict())[1] == ExitCode.FAILURE

    def test_state_pull_request_and_last_activity_are_shown(self) -> None:
        output = shown(a_conflict())
        assert "Running" in line_with(output, "State")
        assert "#212" in line_with(output, "Pull request")
        assert "3 hours ago" in line_with(output, "Last activity")

    def test_the_release_line_gives_the_idle_days(self) -> None:
        output = shown(a_conflict())
        assert "the claim is released after 7 days with no activity" in output

    def test_idle_days_zero_says_the_claim_is_never_released_by_time(self) -> None:
        output = shown(a_conflict(idle_days=0))
        assert "the claim is never released by time" in output
        assert "released after" not in output

    def test_options_one_and_two_list_the_ready_tickets_and_the_handover(self) -> None:
        output = shown(a_conflict())
        one = line_with(output, "take another ticket")
        assert "T6.14" in one
        assert "T6.15" in one
        assert "to hand it over" in output
        assert "hscaffold claim handover T6.09 --to" in output

    def test_option_three_is_absent_without_the_right_to_take_over(self) -> None:
        output = shown(a_conflict(can_take_over=False))
        assert "take it over" not in output
        assert "--take-over" not in output

    def test_option_three_is_shown_for_a_person_who_can_take_over(self) -> None:
        output = shown(a_conflict(can_take_over=True))
        assert "take it over (lead only)" in output
        assert "hscaffold claim take T6.09 --take-over" in output

    @pytest.mark.parametrize("field", ["since", "state", "pull_request", "last_activity_at"])
    def test_an_unreadable_value_prints_unknown(self, field: str) -> None:
        output = shown(a_conflict(**{field: None}))
        assert "unknown" in output

    def test_a_partial_conflict_prints_unknown_for_state_and_pull_request(self) -> None:
        output = shown(a_conflict(state=None, pull_request=None))
        assert "unknown" in line_with(output, "State")
        assert "unknown" in line_with(output, "Pull request")

    def test_a_holder_outside_the_team_is_named_by_account(self) -> None:
        output = shown(a_conflict(holder_id=None, holder_name="Octo Cat", holder_account="octo-cat"))
        assert "T6.09 is claimed by octo-cat, who is in no person of team.people." in output

    def test_the_last_line_says_nothing_was_changed(self) -> None:
        last = shown(a_conflict()).strip().splitlines()[-1]
        assert "claim conflict" in last
        assert "Nothing was changed" in last

    def test_plain_output_has_no_box_drawing_and_no_colour_codes(self) -> None:
        output = shown(a_conflict(can_take_over=True))
        assert not BOX_DRAWING.search(output)
        assert "\x1b" not in output

    def test_no_email_is_ever_printed(self) -> None:
        output = shown(a_conflict(can_take_over=True))
        assert "@" not in output
        assert not re.search(r"\S+@\S+\.\S+", output)

    def test_the_screen_runs_with_its_logger_given_as_none(self) -> None:
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=io.StringIO(), stdin=io.StringIO(), plain=True)
        screen = ClaimConflictScreen(TerminalConsole(probe=probe), None)
        assert screen.show(a_conflict(), NOW) == ExitCode.FAILURE
