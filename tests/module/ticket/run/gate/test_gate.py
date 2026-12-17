from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import (
    SETicketPlanMissing,
    SETicketPlanNotApproved,
    SETicketPlanUnreadable,
    SETicketToolMissing,
)
from hscaffold.module.ticket.run.exception import SETicketRunPathMissing
from hscaffold.module.ticket.run.gate.gate import TicketRunGate
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan

MARKER = "marker.txt"


def a_ran_script(root: Path) -> str:
    return f"open({str(root / MARKER)!r}, 'w').write('ran')"


class TestTicketRunGate:
    def _gate(self, root: Path, adapter: AiToolAdapter) -> TicketRunGate:
        return TicketRunGate(root, adapter=adapter)

    def _snapshot(self, root: Path) -> List[str]:
        return sorted(f"{path}:{path.read_bytes().hex()}" for path in root.rglob("*") if path.is_file())

    def _adapter(self, root: Path) -> StandInAiToolAdapter:
        return StandInAiToolAdapter(script=a_ran_script(root))

    def _briefed(self, brief: str) -> List[PlanTask]:
        return [a_task("K01", brief=brief), a_task("K02", depends_on=["K01"])]

    def _page(self, root: Path, relative: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Page\n", encoding="utf-8")

    def test_an_approved_plan_with_its_paths_and_its_tool_gives_the_adapter(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, self._briefed("Do the work."))
        adapter = self._adapter(tmp_path)
        assert asyncio.run(self._gate(tmp_path, adapter).check(TICKET)) is adapter

    def test_a_plan_not_approved_is_refused_and_no_file_is_changed(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, self._briefed("Do the work."), approved=False)
        before = self._snapshot(tmp_path)
        with pytest.raises(SETicketPlanNotApproved) as caught:
            asyncio.run(self._gate(tmp_path, self._adapter(tmp_path)).check(TICKET))
        assert "not approved" in str(caught.value)
        assert self._snapshot(tmp_path) == before

    def test_a_missing_plan_is_refused(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, self._briefed("Do the work."))
        (tmp_path / "docs" / "tickets" / TICKET / "PLAN.md").unlink()
        with pytest.raises(SETicketPlanMissing) as caught:
            asyncio.run(self._gate(tmp_path, self._adapter(tmp_path)).check(TICKET))
        assert "PLAN.md" in str(caught.value)

    def test_two_tasks_of_one_wave_owning_one_file_are_refused_and_the_adapter_ran_nothing(
        self, tmp_path: Path
    ) -> None:
        tasks = [a_task("K01", files=["src/shared.py"]), a_task("K02", files=["src/other.py"])]
        plan = write_approved_plan(tmp_path, tasks)
        plan.path.write_text(
            plan.path.read_text(encoding="utf-8").replace("src/other.py", "src/shared.py"), encoding="utf-8"
        )
        with pytest.raises(SETicketPlanUnreadable) as caught:
            asyncio.run(self._gate(tmp_path, self._adapter(tmp_path)).check(TICKET))
        assert "src/shared.py" in str(caught.value)
        assert not (tmp_path / MARKER).exists()

    def test_a_brief_that_links_a_page_not_in_the_tree_is_refused_with_its_task_and_its_path(
        self, tmp_path: Path
    ) -> None:
        write_approved_plan(tmp_path, self._briefed("Read [the page](docs/specs/missing.md)."))
        with pytest.raises(SETicketRunPathMissing) as caught:
            asyncio.run(self._gate(tmp_path, self._adapter(tmp_path)).check(TICKET))
        message = str(caught.value)
        assert "K01" in message
        assert "docs/specs/missing.md" in message

    def test_missing_paths_gives_one_text_per_task_and_path(self, tmp_path: Path) -> None:
        tasks = self._briefed("Read [a](docs/a.md) and [b](docs/b.md).")
        write_approved_plan(tmp_path, tasks)
        gate = self._gate(tmp_path, self._adapter(tmp_path))
        assert sorted(gate.missing_paths(TICKET, tasks)) == ["K01: docs/a.md", "K01: docs/b.md"]

    def test_a_linked_page_in_the_tree_passes(self, tmp_path: Path) -> None:
        tasks = self._briefed("Read [the page](docs/specs/page.md).")
        write_approved_plan(tmp_path, tasks)
        self._page(tmp_path, "docs/specs/page.md")
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    def test_a_linked_page_that_another_task_creates_passes(self, tmp_path: Path) -> None:
        tasks = [
            a_task("K01", files=["docs/specs/new.md"]),
            a_task("K02", depends_on=["K01"], brief="Read [the page](docs/specs/new.md)."),
        ]
        write_approved_plan(tmp_path, tasks)
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    def test_a_linked_page_below_a_folder_that_a_task_owns_passes(self, tmp_path: Path) -> None:
        tasks = [
            a_task("K01", files=["docs/specs/new"]),
            a_task("K02", depends_on=["K01"], brief="Read [the page](docs/specs/new/page.md)."),
        ]
        write_approved_plan(tmp_path, tasks)
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    def test_a_link_written_relative_to_the_folder_of_the_ticket_passes(self, tmp_path: Path) -> None:
        tasks = self._briefed("Read [the notes](NOTES.md).")
        write_approved_plan(tmp_path, tasks)
        self._page(tmp_path, f"docs/tickets/{TICKET}/NOTES.md")
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    def test_a_link_with_a_fragment_passes_when_its_page_exists(self, tmp_path: Path) -> None:
        tasks = self._briefed("Read [the rule](docs/specs/page.md#the-rule).")
        write_approved_plan(tmp_path, tasks)
        self._page(tmp_path, "docs/specs/page.md")
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    @pytest.mark.parametrize("target", ["https://example.com/page", "http://example.com/a.md", "mailto:a@b.c", "#top"])
    def test_a_web_address_a_mail_link_and_a_bare_fragment_pass(self, tmp_path: Path, target: str) -> None:
        tasks = self._briefed(f"Read [it]({target}).")
        write_approved_plan(tmp_path, tasks)
        assert self._gate(tmp_path, self._adapter(tmp_path)).missing_paths(TICKET, tasks) == []

    def test_a_tool_that_is_not_installed_is_refused_and_names_the_tool(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, self._briefed("Do the work."))
        adapter = StandInAiToolAdapter(executable="no-such-tool-for-the-gate")
        with pytest.raises(SETicketToolMissing) as caught:
            asyncio.run(self._gate(tmp_path, adapter).check(TICKET))
        assert "no-such-tool-for-the-gate" in str(caught.value) or "stand-in" in str(caught.value)

    def test_a_tool_with_no_headless_mode_is_refused_and_says_so(self, tmp_path: Path) -> None:
        write_approved_plan(tmp_path, self._briefed("Do the work."))
        adapter = StandInAiToolAdapter(with_headless=False)
        with pytest.raises(SETicketToolMissing) as caught:
            asyncio.run(self._gate(tmp_path, adapter).check(TICKET))
        assert "headless" in str(caught.value)
