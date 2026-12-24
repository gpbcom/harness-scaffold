from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts


class TestHolding:
    def _task(self, files: List[str]) -> PlanTask:
        return PlanTask(
            id="K01",
            title="Task K01",
            agent="doc-writer",
            depends_on=[],
            files=files,
            brief="Do the work of K01.",
            done_when="The work of K01 is done.",
        )

    def _plan(self, tickets: Path, ticket_id: str, files: List[str]) -> TicketPlanFile:
        folder = tickets / ticket_id
        folder.mkdir(parents=True)
        plan = TicketPlanFile(folder)
        plan.write(f"Plan of {ticket_id}", [self._task(files)])
        return plan

    def test_the_files_of_two_other_plans_are_given_under_their_tickets(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.02", ["src/b.py", "src/a.py"])
        self._plan(tmp_path, "T1.03", ["docs/c.md"])
        held = PlannerFacts(tmp_path, tmp_path).held("T1.01")
        assert held == [
            TicketHolding(ticket="T1.02", files=["src/a.py", "src/b.py"]),
            TicketHolding(ticket="T1.03", files=["docs/c.md"]),
        ]

    def test_the_ticket_asked_about_is_left_out(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.01", ["src/a.py"])
        self._plan(tmp_path, "T1.02", ["src/b.py"])
        assert [item.ticket for item in PlannerFacts(tmp_path, tmp_path).held("T1.01")] == ["T1.02"]

    def test_a_ticket_whose_push_is_approved_is_no_longer_open(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path, "T1.02", ["src/a.py"])
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace("\n", f"\n\n{TicketPlanFile.PUSH_PREFIX} 🟢 Approved\n", 1), encoding="utf-8")
        assert plan.push() == "APPROVED"
        assert PlannerFacts(tmp_path, tmp_path).held("T1.01") == []

    def test_a_ticket_whose_push_awaits_review_is_still_open(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path, "T1.02", ["src/a.py"])
        text = plan.path.read_text(encoding="utf-8")
        awaiting = f"\n\n{TicketPlanFile.PUSH_PREFIX} 🟡 Awaiting code review\n"
        plan.path.write_text(text.replace("\n", awaiting, 1), encoding="utf-8")
        assert plan.push() == "AWAITING CODE REVIEW"
        assert [item.ticket for item in PlannerFacts(tmp_path, tmp_path).held("T1.01")] == ["T1.02"]

    def test_a_plan_that_cannot_be_read_is_skipped(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.02", ["src/a.py"])
        broken = tmp_path / "T1.03"
        broken.mkdir()
        (broken / "PLAN.md").write_text("**Plan:** 🟢 Approved\n\nNo json block here.\n", encoding="utf-8")
        assert [item.ticket for item in PlannerFacts(tmp_path, tmp_path).held("T1.01")] == ["T1.02"]

    def test_a_folder_with_no_plan_is_not_open(self, tmp_path: Path) -> None:
        (tmp_path / "T1.02").mkdir()
        assert PlannerFacts(tmp_path, tmp_path).held("T1.01") == []

    def test_holders_name_each_ticket_with_the_shared_files(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.02", ["src/b.py", "src/a.py", "src/z.py"])
        self._plan(tmp_path, "T1.03", ["src/a.py"])
        holders = PlannerFacts(tmp_path, tmp_path).holders("T1.01", ["src/a.py", "src/b.py", "src/other.py"])
        assert holders == ["T1.02 (src/a.py, src/b.py)", "T1.03 (src/a.py)"]

    def test_holders_are_empty_when_no_file_is_shared(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.02", ["src/a.py"])
        assert PlannerFacts(tmp_path, tmp_path).holders("T1.01", ["src/other.py"]) == []

    def test_the_ticket_asked_about_is_not_its_own_holder(self, tmp_path: Path) -> None:
        self._plan(tmp_path, "T1.01", ["src/a.py"])
        assert PlannerFacts(tmp_path, tmp_path).holders("T1.01", ["src/a.py"]) == []

    def test_no_tickets_folder_gives_nothing(self, tmp_path: Path) -> None:
        facts = PlannerFacts(tmp_path, tmp_path / "missing")
        assert facts.held("T1.01") == []
        assert facts.holders("T1.01", ["src/a.py"]) == []
