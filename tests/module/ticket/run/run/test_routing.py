from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolUnavailableError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.run import TicketRun
from tests.module.ticket.run.helpers import TICKET, a_limit, a_ready_repository, a_task, git, worktrees
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool


class TestTicketRunRouting:
    def _plan(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
            a_task("K03", agent="doc-writer", depends_on=["K02"], files=["docs/new.md"]),
        ]

    def _journal_path(self, root: Path) -> Path:
        common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        return JournalRecorder(common, TICKET).location()

    def test_the_reviewer_runs_on_the_second_tool_and_every_worker_on_the_first(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        first = StandInFirstTool(tmp_path / "first", root, tasks)
        second = StandInSecondTool(tmp_path / "second", root, tasks)
        routing = StandInFirstTool.routing(first, second, {"reviewer": "codex"})
        run = TicketRun(root, TICKET, limit=a_limit(), routing=routing)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        assert first.served() == [("K01", "mid"), ("K02", "mid"), ("K03", "light"), (TICKET, "mid")]
        assert second.served() == [(TICKET, "strong")]
        assert [line["agent"] for line in second.runs() if line["event"] == "start"] == ["reviewer"]

    def test_a_routed_tool_that_is_not_installed_is_refused_before_any_worktree_or_agent(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        first = StandInFirstTool(tmp_path / "first", root, tasks)
        missing = str(tmp_path / "no-such-tool")
        second = StandInSecondTool(tmp_path / "second", root, tasks, executable=missing)
        routing = StandInFirstTool.routing(first, second, {"reviewer": "codex"})
        run = TicketRun(root, TICKET, limit=a_limit(), routing=routing)
        before = worktrees(root)

        with pytest.raises(SERoutingToolUnavailableError) as caught:
            asyncio.run(run.initialize())

        assert caught.value.kind == "reviewer"
        assert caught.value.tool == "codex"
        assert isinstance(caught.value, SEError)
        assert worktrees(root) == before
        assert first.requests == []
        assert second.requests == []

    def test_with_an_adapter_and_no_routing_every_agent_runs_on_it_and_no_tool_is_recorded(
        self, tmp_path: Path
    ) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        adapter = StandInFirstTool(tmp_path / "first", root, tasks)
        run = TicketRun(root, TICKET, adapter=adapter, limit=a_limit())

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        assert run.routing is None
        assert [task_id for task_id, _ in adapter.served()] == ["K01", "K02", "K03", TICKET, TICKET]
        journal = json.loads(self._journal_path(root).read_text(encoding="utf-8"))
        assert [task["id"] for task in journal["tasks"]] == ["K01", "K02", "K03"]
        assert all("tool" not in task for task in journal["tasks"])
