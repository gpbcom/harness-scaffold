from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.review.exception import SETicketReviewFixFailed
from hscaffold.module.ticket.review.fix.fix import ReviewFixRound
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.run import TicketRun
from tests.module.ticket.done.check.helpers import CLEAN, PLANTED, TICKET_ID, a_done_check, a_project
from tests.module.ticket.run.claim.scripted_check import ScriptedClaimCheck
from tests.module.ticket.run.helpers import a_config, a_limit, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

FEATURE = "src/feature.py"
TEST_FILE = "tests/test_feature.py"
FIXED = "x = 2\n"
Steps = Dict[str, List[Dict[str, JsonValue]]]


class TestReviewFixRoundClaim:
    def _setup(
        self, tmp_path: Path, steps: Steps, unrunnable: bool = False
    ) -> Tuple[Path, StandInWorkerAdapter, ReviewFixRound, ScriptedClaimCheck]:
        root = a_project(tmp_path, plan=False)
        tasks: List[PlanTask] = [
            a_task("K01", agent="test-writer", files=[TEST_FILE]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=[FEATURE]),
        ]
        plan = TicketPlanFile(TicketFlow(root).folder(TICKET_ID))
        plan.path.parent.mkdir(parents=True, exist_ok=True)
        plan.write("Sample ticket", tasks)
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8")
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
        check = ScriptedClaimCheck(unrunnable)
        claims = TicketClaims(root, TICKET_ID, tasks, integration, run.load, check=check)
        fix_round = ReviewFixRound(
            root, TICKET_ID, tasks, adapter, run.load, integration, a_done_check(root), claims=claims
        )
        return root, adapter, fix_round, check

    def _finding(self) -> List[ReviewFinding]:
        return [ReviewFinding.model_validate({"severity": "blocking", "file": FEATURE, "text": "It is wrong."})]

    def _steps(
        self,
        fixer: List[Dict[str, JsonValue]],
        owner: Optional[List[Dict[str, JsonValue]]] = None,
        test_text: str = "# K01\n",
    ) -> Steps:
        return {
            "K01": [{"write": {TEST_FILE: test_text}}, *(owner or [])],
            "K02": [{"write": {FEATURE: CLEAN}}, *fixer],
        }

    def _blocked(self, entry: str, write: Optional[Dict[str, JsonValue]] = None) -> Dict[str, JsonValue]:
        return {"write": write or {}, "answer": {"status": "blocked", "blocked-by": [entry]}}

    def _added(self, adapter: StandInWorkerAdapter, before: int) -> List[str]:
        return [request.task_id for request in adapter.requests[before:]]

    def test_a_blocked_fixer_s_proved_claim_reaches_the_owner_then_the_fixer_runs_once_more(
        self, tmp_path: Path
    ) -> None:
        steps = self._steps(
            [self._blocked(f"{TEST_FILE}: the assertion is wrong"), {"write": {FEATURE: FIXED}}],
            [{"write": {TEST_FILE: "# fixed\n"}}],
            test_text="fails\n",
        )
        root, adapter, fix_round, check = self._setup(tmp_path, steps)
        before = len(adapter.requests)

        fixed = asyncio.run(fix_round.fix(self._finding()))

        assert "K02" in fixed
        assert self._added(adapter, before) == ["K02", "K01", "K02"]
        assert check.targets() == [TEST_FILE]
        assert (root / TEST_FILE).read_text(encoding="utf-8") == "# fixed\n"
        assert (root / FEATURE).read_text(encoding="utf-8") == FIXED

    def test_an_unproved_claim_is_given_back_once_with_the_output_and_the_owner_does_not_run(
        self, tmp_path: Path
    ) -> None:
        steps = self._steps(
            [
                self._blocked(f"{TEST_FILE}: the assertion is wrong", {FEATURE: FIXED}),
                {"write": {FEATURE: FIXED}},
            ]
        )
        _, adapter, fix_round, check = self._setup(tmp_path, steps)
        before = len(adapter.requests)

        asyncio.run(fix_round.fix(self._finding()))

        assert self._added(adapter, before) == ["K02", "K02"]
        retry = adapter.requests[-1].prompt
        assert f"the claim on {TEST_FILE} is not proved" in retry
        assert f"{TEST_FILE} passed" in retry
        assert check.targets() == [TEST_FILE, TEST_FILE]

    def test_a_claim_that_stops_raises_the_fix_failure_and_no_other_task_runs(self, tmp_path: Path) -> None:
        steps = self._steps([self._blocked("src/unowned.py: add a function")])
        _, adapter, fix_round, _ = self._setup(tmp_path, steps, unrunnable=True)
        before = len(adapter.requests)

        with pytest.raises(SETicketReviewFixFailed) as raised:
            asyncio.run(fix_round.fix(self._finding()))

        assert "src/unowned.py" in raised.value.cause
        assert self._added(adapter, before) == ["K02"]

    def test_a_fixer_blocked_twice_raises_the_fix_failure(self, tmp_path: Path) -> None:
        blocked = self._blocked(f"{TEST_FILE}: the assertion is wrong")
        steps = self._steps([blocked, blocked], [{"write": {TEST_FILE: "fails again\n"}}], test_text="fails\n")
        _, adapter, fix_round, _ = self._setup(tmp_path, steps)
        before = len(adapter.requests)

        with pytest.raises(SETicketReviewFixFailed):
            asyncio.run(fix_round.fix(self._finding()))

        assert self._added(adapter, before) == ["K02", "K01", "K02"]

    def test_a_forwarded_change_reaches_its_owner_which_runs_once(self, tmp_path: Path) -> None:
        steps = self._steps(
            [{"write": {FEATURE: FIXED, TEST_FILE: "# changed by K02\n"}}], [{"write": {TEST_FILE: "# merged\n"}}]
        )
        root, adapter, fix_round, _ = self._setup(tmp_path, steps)
        before = len(adapter.requests)

        asyncio.run(fix_round.fix(self._finding()))

        assert self._added(adapter, before) == ["K02", "K01"]
        assert TEST_FILE in adapter.requests[-1].prompt
        assert "+# changed by K02" in adapter.requests[-1].prompt
        assert (root / TEST_FILE).read_text(encoding="utf-8") == "# merged\n"

    def test_the_done_check_runs_after_the_owner_of_a_forwarded_change(self, tmp_path: Path) -> None:
        steps = self._steps(
            [{"write": {FEATURE: FIXED, TEST_FILE: "# changed by K02\n"}}], [{"write": {TEST_FILE: PLANTED}}]
        )
        _, adapter, fix_round, _ = self._setup(tmp_path, steps)
        before = len(adapter.requests)

        with pytest.raises(SETicketReviewFixFailed) as raised:
            asyncio.run(fix_round.fix(self._finding()))

        assert "done check" in raised.value.cause
        assert self._added(adapter, before) == ["K02", "K01"]
