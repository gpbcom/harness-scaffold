from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.start.rule.rule.helpers import (
    OTHER,
    TICKET,
    a_row,
    a_rule,
    begin_journal,
    judge,
    start_journal,
    write_plan,
)


class TestStartRuleLock:
    def test_an_open_ticket_outside_the_group_on_the_same_file_holds_the_ticket(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/own.py"], approved=False)
        verdict = judge(a_rule(root), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/own.py", ticket=OTHER)]

    def test_a_group_ticket_not_started_does_not_hold(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/own.py"], approved=False)
        verdict = judge(a_rule(root), a_row(), group=[TICKET, OTHER])
        assert verdict.state == StartState.READY

    def test_a_group_ticket_running_holds(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/own.py"], approved=False)
        verdict = judge(a_rule(root), a_row(), group=[TICKET, OTHER], running={OTHER})
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/own.py", ticket=OTHER)]

    def test_a_group_ticket_with_a_run_journal_holds(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/own.py"], approved=False)
        begin_journal(root, OTHER)
        verdict = judge(a_rule(root), a_row(), group=[TICKET, OTHER])
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/own.py", ticket=OTHER)]

    def test_a_started_group_ticket_in_running_holds(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/own.py"], approved=False)
        start_journal(root, OTHER)
        verdict = judge(a_rule(root), a_row(), group=[TICKET, OTHER], running={OTHER})
        assert verdict.state == StartState.HELD

    def test_a_folder_entry_holds_every_file_below_it(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/"], approved=False)
        verdict = judge(a_rule(root), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/own.py", ticket=OTHER)]

    def test_a_ticket_on_other_files_does_not_hold(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/other.py"], approved=False)
        assert judge(a_rule(root), a_row()).state == StartState.READY

    @pytest.mark.parametrize(
        ("own", "held", "expected"),
        [
            (["src/a.py"], ["src/a.py"], [("src/a.py", "src/a.py")]),
            (["src/a.py"], ["src/b.py"], []),
            (["src/a.py", "src/b.py"], ["src/"], [("src/a.py", "src/"), ("src/b.py", "src/")]),
            (["src/"], ["src/a.py", "docs/b.md"], [("src/", "src/a.py")]),
            (["src/"], ["src/"], [("src/", "src/")]),
            (["src/a.py", "src/a.py"], ["src/a.py"], [("src/a.py", "src/a.py")]),
            (["srcs/a.py"], ["src/"], []),
        ],
    )
    def test_shared_returns_the_overlapping_pairs_sorted_once(
        self, root: Path, own: List[str], held: List[str], expected: List[Tuple[str, str]]
    ) -> None:
        assert a_rule(root).shared(own, held) == expected
