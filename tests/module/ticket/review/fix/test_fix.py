from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.owner import TaskFindings
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.review.exception import SETicketReviewFixFailed
from hscaffold.module.ticket.review.fix.fix import ReviewFixRound
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.run import TicketRun
from tests.module.ticket.done.check.helpers import CLEAN, PLANTED, TICKET_ID, a_done_check, a_project, git
from tests.module.ticket.run.helpers import a_config, a_limit, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

FEATURE = "src/feature.py"
FIXED = "x = 2\n"


def a_finding(file: Optional[str], text: str = "The feature is wrong.") -> ReviewFinding:
    """Build one blocking finding."""
    data: Dict[str, JsonValue] = {"severity": "blocking", "text": text}
    if file is not None:
        data["file"] = file
    return ReviewFinding.model_validate(data)


class TestReviewFixRound:
    def _setup(
        self, tmp_path: Path, steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None
    ) -> Tuple[Path, StandInWorkerAdapter, Callable[[List[PlanTask]], ReviewFixRound]]:
        root = a_project(tmp_path)
        plan = TicketPlanFile(TicketFlow(root).folder(TICKET_ID))
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        tasks = plan.tasks()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        config = root / "harness.yaml"
        with_language = config.read_text(encoding="utf-8")
        HarnessConfigFile().write(a_config(), config)  # No language: the done check of the run needs no tool.
        run = TicketRun(root, TICKET_ID, adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        config.write_text(with_language, encoding="utf-8")
        assert run.recorder is not None
        assert run.load is not None
        integration = TicketIntegration(root, TICKET_ID, tasks, run.recorder, run.progress, adapter)
        done = a_done_check(root)
        load = run.load

        def build(given: List[PlanTask]) -> ReviewFixRound:
            return ReviewFixRound(root, TICKET_ID, given, adapter, load, integration, done)

        return root, adapter, build

    def _fixing_steps(self, text: str) -> Dict[str, List[Dict[str, JsonValue]]]:
        return {"K01": [{"write": {FEATURE: CLEAN}}, {"write": {FEATURE: text}}]}

    def _shared_tasks(self) -> List[PlanTask]:
        return [
            a_task("K01", files=["src/other.py", "src/shared.py"]),
            a_task("K02", files=["src/shared.py"]),
            a_task("K03", files=["src/third.py"]),
        ]

    def test_a_finding_is_owned_by_the_first_task_in_plan_order_whose_files_hold_its_file(self, tmp_path: Path) -> None:
        _, _, build = self._setup(tmp_path)
        fix_round = build(self._shared_tasks())
        first = a_finding("src/shared.py", "First.")
        second = a_finding("src/third.py", "Second.")
        assert fix_round.owners([first, second]) == [
            TaskFindings(task_id="K01", findings=[first]),
            TaskFindings(task_id="K03", findings=[second]),
        ]

    def test_the_owners_are_listed_in_plan_order_whatever_the_order_of_the_findings(self, tmp_path: Path) -> None:
        _, _, build = self._setup(tmp_path)
        fix_round = build(self._shared_tasks())
        findings = [a_finding("src/third.py", "First."), a_finding("src/shared.py", "Second.")]
        assert [item.task_id for item in fix_round.owners(findings)] == ["K01", "K03"]

    def test_the_findings_of_one_owner_are_grouped(self, tmp_path: Path) -> None:
        root, _, build = self._setup(tmp_path)
        fix_round = build(TicketPlanFile(TicketFlow(root).folder(TICKET_ID)).tasks())
        findings = [a_finding(FEATURE, "One."), a_finding(FEATURE, "Two.")]
        assert fix_round.owners(findings) == [TaskFindings(task_id="K01", findings=findings)]

    @pytest.mark.parametrize("file", [None, "src/unowned.py"])
    def test_a_finding_with_no_file_or_no_owner_is_left_out_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, file: Optional[str]
    ) -> None:
        root, _, build = self._setup(tmp_path)
        fix_round = build(TicketPlanFile(TicketFlow(root).folder(TICKET_ID)).tasks())
        with caplog.at_level(logging.WARNING):
            owners = fix_round.owners([a_finding(file)])
        assert owners == []
        assert [record for record in caplog.records if record.levelno == logging.WARNING]

    def test_only_the_owning_task_runs_once_with_the_text_of_the_finding(self, tmp_path: Path) -> None:
        root, adapter, build = self._setup(tmp_path, self._fixing_steps(FIXED))
        fix_round = build(TicketPlanFile(TicketFlow(root).folder(TICKET_ID)).tasks())
        before = len(adapter.requests)
        fixed = asyncio.run(fix_round.fix([a_finding(FEATURE, "Rename the variable.")]))
        assert fixed == ["K01"]
        added = adapter.requests[before:]
        assert [request.task_id for request in added] == ["K01"]
        assert "Fix these blocking review findings, and only them:" in added[0].prompt
        assert "Rename the variable." in added[0].prompt

    def test_the_fixed_file_is_in_the_working_tree_and_nothing_is_committed(self, tmp_path: Path) -> None:
        root, _, build = self._setup(tmp_path, self._fixing_steps(FIXED))
        fix_round = build(TicketPlanFile(TicketFlow(root).folder(TICKET_ID)).tasks())
        head = git(root, "rev-parse", "HEAD")
        asyncio.run(fix_round.fix([a_finding(FEATURE)]))
        assert (root / FEATURE).read_text(encoding="utf-8") == FIXED
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "diff", "--cached", "--name-only").strip() == ""

    def test_a_failing_done_check_raises_the_fix_failure(self, tmp_path: Path) -> None:
        root, _, build = self._setup(tmp_path, self._fixing_steps(PLANTED))
        fix_round = build(TicketPlanFile(TicketFlow(root).folder(TICKET_ID)).tasks())
        with pytest.raises(SETicketReviewFixFailed):
            asyncio.run(fix_round.fix([a_finding(FEATURE)]))

    def test_the_instruction_names_the_findings(self) -> None:
        assert "{findings}" in ReviewFixRound.INSTRUCTION
