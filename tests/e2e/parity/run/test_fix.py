from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from tests.module.ticket.run.helpers import TICKET, a_task, a_ticket_run
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

ProjectMaker = Callable[[List[PlanTask]], Path]


class TestFixParity:
    def _chain(self) -> List[PlanTask]:
        return [a_task("K01"), a_task("K02", depends_on=["K01"])]

    def _blocked(self, own: str, blocking: str) -> Dict[str, JsonValue]:
        return {
            "write": {own: "# first\n"},
            "answer": {"status": "blocked", "blocked-by": [f"{blocking}: add a function"]},
        }

    def _started(self, adapter: StandInWorkerAdapter) -> List[JsonValue]:
        starts = [line for line in adapter.runs() if line["event"] == "start"]
        return [line["task"] for line in starts if line["agent"] not in ("reviewer", "explainer")]

    def _events(self, root: Path) -> List[str]:
        return TicketProgressFile(root / "docs" / "tickets" / TICKET).events()

    @pytest.mark.parametrize("ran", [["K01", "K02"], []], ids=["owner-has-run", "owner-has-not-run"])
    def test_a_blocking_file_is_routed_to_the_task_that_owns_it(self, ran: List[str]) -> None:
        """Proves the parity row of ``TKT-19``."""
        blocker = FixBlocker.model_validate({"source": "K02", "text": "src/k01.py: add a function"})

        routing = FixRouter(self._chain()).route([blocker], ran)

        target = {route.task_id: route.blockers for route in (routing.routes if ran else routing.kept)}
        assert list(target) == ["K01"]
        assert [part.file for part in target["K01"]] == ["src/k01.py"]

    @pytest.mark.parametrize("waves", ["earlier-wave", "same-wave"])
    def test_the_owner_fixes_its_file_before_the_blocked_task_is_retried(
        self, sample_project: ProjectMaker, tmp_path: Path, waves: str
    ) -> None:
        """Proves the parity row of ``TKT-19``."""
        tasks = self._chain() if waves == "earlier-wave" else [a_task("K01"), a_task("K02")]
        root = sample_project(tasks)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {"src/k01.py": "# first\n"}}, {"write": {"src/k01.py": "# fixed\n"}}],
            "K02": [self._blocked("src/k02.py", "src/k01.py"), {}],
        }
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        asyncio.run(run.execute())

        started = self._started(adapter)
        assert started.count("K01") == 2
        assert started.count("K02") == 2
        assert started[2:] == ["K01", "K02"]
        assert (root / "src" / "k01.py").read_text(encoding="utf-8") == "# fixed\n"
        assert any("K01 fixed src/k01.py for K02" in event for event in self._events(root))

    def test_a_blocking_file_no_task_owns_stops_the_run_and_is_named(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-19``."""
        tasks = self._chain()
        root = sample_project(tasks)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {"K02": [self._blocked("src/k02.py", "src/nobody.py")]}
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        with pytest.raises(SETicketRunTaskFailed) as raised:
            asyncio.run(run.execute())

        assert "src/nobody.py" in raised.value.cause

    def test_a_worker_never_changes_the_file_of_another_task(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-19``."""
        tasks = self._chain()
        root = sample_project(tasks)
        intruding: Dict[str, JsonValue] = {"write": {"src/k01.py": "# worked around\n"}}
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {"src/k01.py": "# K01\n"}}, {"answer": {"status": "failed"}}],
            "K02": [intruding],
        }
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(run.execute())

        assert (root / "src" / "k01.py").read_text(encoding="utf-8") == "# K01\n"

    def test_the_rest_of_a_hand_off_is_applied_without_running_its_task_again(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-19``."""
        tasks = self._chain()
        root = sample_project(tasks)
        both: Dict[str, JsonValue] = {"write": {"src/k02.py": "# K02\n", "src/k01.py": "# changed by K02\n"}}
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {"src/k01.py": "# first\n"}}, {"write": {"src/k01.py": "# fixed\n"}}],
            "K02": [both],
        }
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        assert self._started(adapter).count("K02") == 1
        assert (root / "src" / "k02.py").read_text(encoding="utf-8") == "# K02\n"
        assert (root / "src" / "k01.py").read_text(encoding="utf-8") == "# fixed\n"
        assert any("K01 fixed src/k01.py for K02" in event for event in self._events(root))

    @pytest.mark.xfail(strict=True, reason="The engine lacks merging the fixers blocked by each other's files.")
    def test_two_tasks_blocked_by_each_other_s_files_do_not_stop_the_run(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-19``."""
        tasks = [a_task("K01"), a_task("K02")]
        root = sample_project(tasks)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [self._blocked("src/k01.py", "src/k02.py")],
            "K02": [self._blocked("src/k02.py", "src/k01.py")],
        }
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
