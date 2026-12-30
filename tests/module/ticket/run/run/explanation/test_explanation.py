from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolUnavailableError
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.explanation.exception import SETicketExplanationLinkBroken
from hscaffold.module.ticket.explanation.explanation import TicketExplanation
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunDoneFailed
from hscaffold.module.ticket.run.run import TicketRun
from tests.module.ticket.run.helpers import TICKET, a_limit, a_ready_repository, a_task, a_ticket_run, git
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool

DOCUMENTS = ("REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md")


class TestRunExplanation:
    def _plan(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
        ]

    def _folder(self, root: Path) -> Path:
        return root / "docs" / "tickets" / TICKET

    def _linking_steps(self, target: str) -> Dict[str, List[Dict[str, JsonValue]]]:
        answer: Dict[str, JsonValue] = {
            "explain": f"# Explanation of the ticket\n\nSee [the application]({target}).\n",
            "implementation": f"# Implementation of the ticket\n\nSee [line 1]({target}#L1).\n",
        }
        return {"explain": [{"answer": answer}, {"answer": answer}]}

    def _agents(self, runs: List[Dict[str, JsonValue]]) -> List[str]:
        return [str(line["agent"]) for line in runs if line["event"] == "start"]

    def test_a_complete_run_writes_the_three_documents_and_every_link_in_them_resolves(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, self._linking_steps("../../../src/app.py"))

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        folder = self._folder(root)
        links: List[str] = []
        for name in DOCUMENTS:
            text = (folder / name).read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if "://" not in target and not target.startswith("#"):
                    assert (folder / target.split("#")[0]).exists(), f"{name}: {target}"
                    links.append(target)
        assert "../../../src/app.py" in links

    def test_the_explainer_is_started_once_after_the_reviewer(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        agents = self._agents(adapter.runs())
        assert agents.count("explainer") == 1
        assert agents.index("explainer") > agents.index("reviewer")

    def test_the_done_check_runs_again_after_the_documents(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        events = TicketProgressFile(self._folder(root)).events()
        after = events[events.index(TicketExplanation.EVENT) + 1 :]
        assert any(event.startswith("Done check:") for event in after)

    def test_the_push_line_awaits_the_code_review_and_nothing_is_committed(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        head = git(root, "rev-parse", "HEAD")
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert TicketPlanFile(self._folder(root)).push() == "AWAITING CODE REVIEW"
        assert (self._folder(root) / "EXPLAIN.md").is_file()
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "diff", "--cached", "--name-only") == ""

    def test_a_link_broken_twice_stops_the_run_and_the_push_line_is_not_written(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks, self._linking_steps("missing.py"))

        with pytest.raises(SETicketExplanationLinkBroken):
            asyncio.run(run.execute())

        plan = TicketPlanFile(self._folder(root))
        assert self._agents(adapter.runs()).count("explainer") == 2
        assert plan.push_awaiting_line() not in plan.path.read_text(encoding="utf-8")
        assert not (self._folder(root) / "EXPLAIN.md").exists()
        assert not (self._folder(root) / "IMPLEMENTATION.md").exists()
        assert run.exit_code != ExitCode.SUCCESS

    def test_a_done_check_that_fails_after_the_documents_stops_the_run_with_no_push_line(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        branch = git(root, "branch", "--show-current")
        git(root, "checkout", "-q", "-b", "develop")
        (root / "src" / "new.py").write_text("value = 'from develop'\n", encoding="utf-8")
        git(root, "add", "src/new.py")
        git(root, "commit", "-q", "-m", "Add the same file on the development branch")
        git(root, "checkout", "-q", branch)
        git(root, "init", "-q", "--bare", str(tmp_path / "remote"))
        git(root, "remote", "add", "origin", str(tmp_path / "remote"))
        git(root, "push", "-q", "origin", "develop")
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        with pytest.raises(SETicketRunDoneFailed):
            asyncio.run(run.execute())

        plan = TicketPlanFile(self._folder(root))
        assert (self._folder(root) / "EXPLAIN.md").is_file()
        assert plan.push_awaiting_line() not in plan.path.read_text(encoding="utf-8")
        assert run.exit_code != ExitCode.SUCCESS

    def test_a_routed_explainer_that_is_not_installed_is_refused_before_any_agent(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        first = StandInFirstTool(tmp_path / "first", root, tasks)
        second = StandInSecondTool(tmp_path / "second", root, tasks, executable=str(tmp_path / "no-such-tool"))
        routing = StandInFirstTool.routing(first, second, {"explainer": "codex"})
        run = TicketRun(root, TICKET, limit=a_limit(), routing=routing)

        with pytest.raises(SERoutingToolUnavailableError) as caught:
            asyncio.run(run.initialize())

        assert caught.value.kind == "explainer"
        assert first.requests == []
        assert second.requests == []
