from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.branch.enums import (
    BranchAction,
    BranchLocation,
    BranchReason,
    BranchVerdictKind,
)
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.table.table import BranchTable


class TestBranchTable:
    @pytest.fixture(autouse=True)
    def plain_terminal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("NO_COLOR", "1")
        monkeypatch.setenv("TERM", "dumb")
        monkeypatch.setenv("COLUMNS", "200")

    def _verdict(
        self,
        branch: str = "feature/billing",
        location: BranchLocation = BranchLocation.LOCAL,
        verdict: BranchVerdictKind = BranchVerdictKind.MERGED,
        reason: BranchReason = BranchReason.ANCESTOR,
        action: BranchAction = BranchAction.DELETE,
        worktree: Optional[Path] = None,
        ticket: Optional[str] = None,
    ) -> BranchVerdict:
        return BranchVerdict(
            branch=branch,
            location=location,
            verdict=verdict,
            reason=reason,
            base="develop",
            worktree=worktree,
            ticket=ticket,
            action=action,
        )

    def test_the_headers_and_the_empty_text_are_those_of_the_interface(self) -> None:
        assert BranchTable.HEADERS == ("Branch", "Verdict")
        assert BranchTable.EMPTY == "There is no branch to judge."

    def test_a_merged_branch_is_described_with_its_reason_place_and_action(self) -> None:
        table = BranchTable(TerminalConsole())

        assert table.describe(self._verdict()) == "merged (ancestor), local, deleted by prune after a backup"

    @pytest.mark.parametrize(
        ("location", "place"),
        [
            (BranchLocation.LOCAL, "local"),
            (BranchLocation.REMOTE, "on the host"),
            (BranchLocation.BOTH, "local and on the host"),
        ],
    )
    def test_each_location_is_written_as_its_place(self, location: BranchLocation, place: str) -> None:
        text = BranchTable(TerminalConsole()).describe(self._verdict(location=location))

        assert text == f"merged (ancestor), {place}, deleted by prune after a backup"

    @pytest.mark.parametrize(
        ("kind", "reason", "action", "what_happens"),
        [
            (BranchVerdictKind.KEEP, BranchReason.PROTECTED, BranchAction.NONE, "left alone"),
            (BranchVerdictKind.LIVE, BranchReason.OWN_COMMITS, BranchAction.REBASE, "rebased by prune --rebase-live"),
            (BranchVerdictKind.MERGED, BranchReason.ANCESTOR, BranchAction.DELETE, "deleted by prune after a backup"),
        ],
    )
    def test_each_action_is_written_as_what_happens(
        self, kind: BranchVerdictKind, reason: BranchReason, action: BranchAction, what_happens: str
    ) -> None:
        text = BranchTable(TerminalConsole()).describe(self._verdict(verdict=kind, reason=reason, action=action))

        assert text.endswith(f", {what_happens}")

    def test_a_worktree_and_a_ticket_end_the_description(self) -> None:
        verdict = self._verdict(worktree=Path("../repo-tickets/T6.03"), ticket="T6.03")

        text = BranchTable(TerminalConsole()).describe(verdict)

        assert text == (
            "merged (ancestor), local, deleted by prune after a backup, worktree ../repo-tickets/T6.03, ticket T6.03"
        )

    def test_a_ticket_without_a_worktree_adds_only_the_ticket(self) -> None:
        text = BranchTable(TerminalConsole()).describe(self._verdict(ticket="T6.03"))

        assert text == "merged (ancestor), local, deleted by prune after a backup, ticket T6.03"

    def test_a_worktree_without_a_ticket_adds_only_the_worktree(self) -> None:
        text = BranchTable(TerminalConsole()).describe(self._verdict(worktree=Path("../repo-tickets/T6.03")))

        assert text == "merged (ancestor), local, deleted by prune after a backup, worktree ../repo-tickets/T6.03"

    def test_a_protected_branch_is_kept_and_left_alone(self) -> None:
        verdict = self._verdict(
            branch="main",
            location=BranchLocation.BOTH,
            verdict=BranchVerdictKind.KEEP,
            reason=BranchReason.PROTECTED,
            action=BranchAction.NONE,
        )

        text = BranchTable(TerminalConsole()).describe(verdict)

        assert text == "keep (protected), local and on the host, left alone"

    def test_each_verdict_prints_one_line_in_the_order_given(self, capsys: pytest.CaptureFixture[str]) -> None:
        verdicts: List[BranchVerdict] = [
            self._verdict(
                branch="zeta",
                verdict=BranchVerdictKind.LIVE,
                reason=BranchReason.OWN_COMMITS,
                action=BranchAction.REBASE,
            ),
            self._verdict(branch="alpha"),
            self._verdict(
                branch="main", verdict=BranchVerdictKind.KEEP, reason=BranchReason.PROTECTED, action=BranchAction.NONE
            ),
        ]
        table = BranchTable(TerminalConsole())

        table.show(verdicts)

        lines = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
        assert len(lines) == 3
        for line, verdict in zip(lines, verdicts, strict=True):
            assert line.strip() == f"{verdict.branch}: {table.describe(verdict)}"

    def test_no_verdict_prints_the_empty_text(self, capsys: pytest.CaptureFixture[str]) -> None:
        BranchTable(TerminalConsole()).show([])

        assert BranchTable.EMPTY in capsys.readouterr().out
