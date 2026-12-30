from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.review.fix.fix import ReviewFixRound
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.run import TicketRun
from tests.module.ticket.done.check.helpers import CLEAN, TICKET_ID, a_done_check, a_project
from tests.module.ticket.run.helpers import a_config, a_limit, a_task
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool

FEATURE = "src/feature.py"
FEATURE_TEST = "tests/test_feature.py"


class TestReviewFixRoundRouting:
    def _kinds(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="implementer", files=[FEATURE]),
            a_task("K02", agent="doc-writer", files=[FEATURE_TEST]),
        ]

    def _finding(self, file: str) -> ReviewFinding:
        return ReviewFinding.model_validate({"severity": "blocking", "file": file, "text": "It is wrong."})

    def test_each_fixer_runs_on_the_tool_of_the_kind_of_its_task(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        plan = TicketPlanFile(TicketFlow(root).folder(TICKET_ID))
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
        planned = plan.tasks()
        first_steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {FEATURE: CLEAN}}, {"write": {FEATURE: "x = 2\n"}}]
        }
        second_steps: Dict[str, List[Dict[str, JsonValue]]] = {"K02": [{"write": {FEATURE_TEST: "# fixed\n"}}]}
        first = StandInFirstTool(tmp_path / "first", root, planned, first_steps)
        second = StandInSecondTool(tmp_path / "second", root, planned, second_steps)
        config = root / "harness.yaml"
        with_language = config.read_text(encoding="utf-8")
        HarnessConfigFile().write(a_config(), config)  # No language: the done check of the run needs no tool.
        run = TicketRun(root, TICKET_ID, adapter=first, limit=a_limit())
        asyncio.run(run.execute())
        config.write_text(with_language, encoding="utf-8")
        assert run.recorder is not None
        assert run.load is not None
        tasks = self._kinds()
        integration = TicketIntegration(root, TICKET_ID, tasks, run.recorder, run.progress, first)
        routing = StandInFirstTool.routing(first, second, {"doc-writer": "codex"})
        fix_round = ReviewFixRound(
            root, TICKET_ID, tasks, first, run.load, integration, a_done_check(root), routing=routing
        )
        before = len(first.requests)

        fixed = asyncio.run(fix_round.fix([self._finding(FEATURE), self._finding(FEATURE_TEST)]))

        assert fixed == ["K01", "K02"]
        assert first.served()[before:] == [("K01", "mid")]
        assert second.served() == [("K02", "light")]
        assert (root / FEATURE_TEST).read_text(encoding="utf-8") == "# fixed\n"
