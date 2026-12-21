from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.group.planning.helpers import (
    a_console,
    init_repository,
    merge_ticket,
    write_plan,
)

TICKETS: Dict[str, List[str]] = {"T1.01": [], "T1.02": [], "T1.03": []}
MISSING_LINK = "See [the page](docs/missing-page.md)."


class TestTicketGroupApproval:
    def _approve(self, root: Path, answers: str, refs: List[str]) -> Tuple[TicketGroupApproval, ExitCode, str]:
        console, stream = a_console(answers)
        flow = TicketGroupApproval(root, console=console)
        code = run(flow.approve(refs))
        return flow, code, stream.getvalue()

    def _approved(self, root: Path, ticket_id: str) -> bool:
        return TicketPlanFile(root / "docs" / "tickets" / ticket_id).approved()

    def _project(self, root: Path) -> None:
        init_repository(root, TICKETS)

    @pytest.mark.parametrize("answer", ["yes\n", "y\n", "YES\n", "Y\n"])
    def test_the_passing_awaiting_plans_are_approved_after_a_yes(self, tmp_path: Path, answer: str) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        write_plan(tmp_path, "T1.02")
        flow, code, output = self._approve(tmp_path, answer, ["T1.01", "T1.02"])
        assert code == ExitCode.SUCCESS
        assert sorted(flow.approved) == ["T1.01", "T1.02"]
        assert flow.refused == {}
        assert "Approve the plans of" in output
        assert self._approved(tmp_path, "T1.01")
        assert self._approved(tmp_path, "T1.02")

    @pytest.mark.parametrize("answers", ["no\n", "\n", "maybe\n", ""])
    def test_any_other_answer_or_the_end_of_input_approves_nothing(self, tmp_path: Path, answers: str) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        flow, code, _ = self._approve(tmp_path, answers, ["T1.01"])
        assert code == ExitCode.SUCCESS
        assert flow.approved == []
        assert not self._approved(tmp_path, "T1.01")

    def test_the_question_is_asked_once_for_all_the_passing_plans(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        for ticket_id in TICKETS:
            write_plan(tmp_path, ticket_id)
        flow, _, output = self._approve(tmp_path, "yes\nno\n", ["P1"])
        assert sorted(flow.approved) == sorted(TICKETS)
        assert output.count("Approve the plans of") == 1

    def test_a_stale_plan_is_refused_with_its_problem_and_the_others_still_approved(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        write_plan(tmp_path, "T1.02", stale=True)
        flow, code, output = self._approve(tmp_path, "yes\n", ["T1.01", "T1.02"])
        assert code == ExitCode.FAILURE
        assert flow.refused == {"T1.02": TicketGroupApproval.STALE_PROBLEM}
        assert flow.approved == ["T1.01"]
        assert TicketGroupApproval.STALE_PROBLEM in output
        assert not self._approved(tmp_path, "T1.02")

    def test_a_plan_whose_brief_links_a_missing_file_is_refused_naming_the_path(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01", brief=MISSING_LINK)
        flow, code, _ = self._approve(tmp_path, "yes\n", ["T1.01"])
        assert code == ExitCode.FAILURE
        assert "docs/missing-page.md" in flow.refused["T1.01"]
        assert flow.approved == []
        assert not self._approved(tmp_path, "T1.01")

    def test_a_ticket_without_a_plan_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        flow, code, _ = self._approve(tmp_path, "yes\n", ["T1.01"])
        assert code == ExitCode.FAILURE
        assert flow.refused == {"T1.01": TicketGroupApproval.NO_PLAN_PROBLEM}
        assert flow.approved == []

    def test_an_approved_plan_is_kept_and_a_second_call_approves_nothing(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        self._approve(tmp_path, "yes\n", ["T1.01"])
        before = (tmp_path / "docs" / "tickets" / "T1.01" / "PLAN.md").read_bytes()
        flow, code, output = self._approve(tmp_path, "yes\n", ["T1.01"])
        assert code == ExitCode.SUCCESS
        assert flow.kept == ["T1.01"]
        assert flow.approved == []
        assert "Approve the plans of" not in output
        assert (tmp_path / "docs" / "tickets" / "T1.01" / "PLAN.md").read_bytes() == before

    def test_a_done_ticket_is_left_out_and_not_approved(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        write_plan(tmp_path, "T1.02")
        merge_ticket(tmp_path, "T1.02")
        flow, code, _ = self._approve(tmp_path, "yes\n", ["T1.01", "T1.02"])
        assert code == ExitCode.SUCCESS
        assert flow.left_out == ["T1.02"]
        assert flow.approved == ["T1.01"]
        assert not self._approved(tmp_path, "T1.02")

    def test_problem_is_none_for_a_plan_that_passes_its_check(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        console, _ = a_console()
        assert TicketGroupApproval(tmp_path, console=console).problem("T1.01") is None

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            ("none", TicketGroupApproval.NO_PLAN_PROBLEM),
            ("stale", TicketGroupApproval.STALE_PROBLEM),
            ("link", "docs/missing-page.md"),
        ],
    )
    def test_problem_says_what_fails_the_check(self, tmp_path: Path, kind: str, expected: str) -> None:
        self._project(tmp_path)
        if kind == "stale":
            write_plan(tmp_path, "T1.01", stale=True)
        if kind == "link":
            write_plan(tmp_path, "T1.01", brief=MISSING_LINK)
        console, _ = a_console()
        problem = TicketGroupApproval(tmp_path, console=console).problem("T1.01")
        assert problem is not None
        assert expected in problem
