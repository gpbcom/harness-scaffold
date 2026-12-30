from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.module.ticket.start.enums import StartPlace
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.group.run.helpers import a_project, merge
from tests.module.ticket.run.helpers import a_config, a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestGroupRunForce:
    FILES: Dict[str, List[str]] = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}

    def _project(
        self, tmp_path: Path, prerequisites: Optional[Dict[str, List[str]]] = None
    ) -> Tuple[Path, StandInWorkerAdapter]:
        root, tasks = a_project(tmp_path, self.FILES, prerequisites)
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language, so the done check of a run needs no tool")
        return root, StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)

    def _forced(
        self, root: Path, adapter: StandInWorkerAdapter, refs: List[str], rule: Optional[StartRule] = None
    ) -> TicketGroupRun:
        rule = rule if rule else StartRule(root, a_config(["python"]), limit=a_limit())
        run = TicketGroupRun(root, refs, console=a_console(), adapter=adapter, limit=a_limit(), rule=rule, force=True)
        asyncio.run(run.execute())
        return run

    @pytest.mark.parametrize("refs", [["T1.02", "T1.03"], ["T1.02"]], ids=["a-group", "one-ticket"])
    def test_a_ticket_held_by_a_missing_prerequisite_starts_and_its_progress_logs_it(
        self, tmp_path: Path, refs: List[str]
    ) -> None:
        root, adapter = self._project(tmp_path, {"T1.02": ["T1.01"]})
        run = self._forced(root, adapter, refs)
        assert "T1.02" in run.started
        assert run.forced == ["T1.02"]
        assert run.places["T1.02"] is StartPlace.CHECKOUT
        assert "T1.02" not in run.held
        reason = StartRule.PREREQUISITE_REASON.format(ticket="T1.01")
        progress = (root / "docs" / "tickets" / "T1.02" / "PROGRESS.md").read_text(encoding="utf-8")
        assert StartRule.FORCED_EVENT.format(reason=reason) in progress

    def test_a_forced_start_in_a_group_is_printed_with_the_number_of_reasons(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root, adapter = self._project(tmp_path, {"T1.02": ["T1.01"]})
        self._forced(root, adapter, ["T1.02", "T1.03"])
        printed = " ".join(capsys.readouterr().out.split())
        assert TicketGroupRun.FORCED_LINE.format(ticket="T1.02", count=1) in printed

    @pytest.mark.parametrize("refs", [["T1.01", "T1.02"], ["T1.01"]], ids=["a-group", "one-ticket"])
    def test_a_done_ticket_is_still_left_out(self, tmp_path: Path, refs: List[str]) -> None:
        root, adapter = self._project(tmp_path)
        merge(root, "T1.01")
        run = self._forced(root, adapter, refs)
        assert run.left_out == ["T1.01"]
        assert "T1.01" not in run.started
        assert run.forced == []

    @pytest.mark.parametrize("refs", [["T1.01", "T1.02"], ["T1.01"]], ids=["a-group", "one-ticket"])
    def test_a_ticket_refused_by_the_assignee_condition_never_starts(self, tmp_path: Path, refs: List[str]) -> None:
        root, adapter = self._project(tmp_path)
        rule = StartRule(root, a_config(["python"]), limit=a_limit(), assignee=StartAssignee(["T1.02"]))
        run = self._forced(root, adapter, refs, rule)
        assert "T1.01" not in run.started
        assert "T1.01" not in run.forced
        assert StartAssignee.REASON.format(ticket="T1.01") in run.held["T1.01"]

    def test_a_ticket_without_an_approved_plan_stays_held(self, tmp_path: Path) -> None:
        root, tasks = a_project(tmp_path, self.FILES, {"T1.02": ["T1.01"]}, unapproved=["T1.03"])
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = self._forced(root, adapter, ["T1.02", "T1.03"])
        assert run.started == ["T1.02"]
        assert run.forced == ["T1.02"]
        assert StartRule.PLAN_REASON.format(ticket="T1.03") in run.held["T1.03"]
        assert not (root / "docs" / "tickets" / "T1.03" / "PROGRESS.md").exists()

    def test_a_machine_over_its_limits_is_waited_for_and_nothing_is_forced(self, tmp_path: Path) -> None:
        root, adapter = self._project(tmp_path, {"T1.02": ["T1.01"]})
        meter = MachineMeter(cpu_reader=lambda: 100.0, memory_reader=lambda: (100, 1000))
        limit = LimitGate(meter, OrchestratorConfig())
        run = TicketGroupRun(root, ["T1.02", "T1.03"], console=a_console(), adapter=adapter, limit=limit, force=True)
        with pytest.raises(asyncio.TimeoutError):
            asyncio.run(asyncio.wait_for(run.execute(), 2.0))
        assert run.started == []
        assert run.forced == []
        assert run.held["T1.02"] == [StartRule.LIMIT_REASON]
        assert not (root / "docs" / "tickets" / "T1.02" / "PROGRESS.md").exists()
