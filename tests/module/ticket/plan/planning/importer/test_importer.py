from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.module.ticket.exception import SETicketPlanInvalid
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.plan.planning.helpers import (
    HARNESS_YAML,
    TICKET,
    a_task,
    adapter,
    an_answer,
    planning,
    project,
    prompts,
)


class TestPlanningImporters:
    CHANGED: ClassVar[str] = "sample.core.greet"
    INSIDE: ClassVar[str] = "src/sample/user.py"
    OUTSIDE: ClassVar[str] = "src/other/user.py"
    IMPORT: ClassVar[str] = "from sample.core import greet\n"

    def _project(self, root: Path, importer: str, harness_yaml: Optional[str] = None) -> Path:
        folder = project(root)
        pages = {"src/sample/core.py": "def greet() -> None:\n    return None\n", importer: self.IMPORT}
        if harness_yaml is not None:
            pages["harness.yaml"] = harness_yaml
        for name, text in pages.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return folder

    def _answer(self, owned: Optional[List[str]] = None) -> str:
        changing: Dict[str, JsonValue] = a_task(
            "K02", "implementer", ["K01"], ["src/sample/core.py", *(owned if owned else [])]
        )
        changing["changes"] = [self.CHANGED]
        return an_answer([a_task("K01", "test-writer", files=["tests/test_sample.py"]), changing])

    def _problem(self) -> str:
        return (
            f"{self.INSIDE} imports {self.CHANGED}, which task K02 changes, and no task owns it: "
            "give it to a task, inside the ticket's areas."
        )

    def test_an_unowned_importer_inside_the_areas_is_sent_back_with_the_file_as_the_problem(
        self, tmp_path: Path
    ) -> None:
        self._project(tmp_path, self.INSIDE)
        answers = [self._answer(), self._answer([self.INSIDE])]
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", answers))
        run(flow.plan(TICKET))
        first, second = prompts(tmp_path, "log", "planner")
        assert self._problem() not in first
        assert self._problem() in second

    def test_a_second_answer_that_owns_the_importer_writes_the_plan(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, self.INSIDE)
        answers = [self._answer(), self._answer([self.INSIDE])]
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", answers))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert len(prompts(tmp_path, "log", "planner")) == 2
        assert self.INSIDE in TicketPlanFile(folder).tasks()[1].files

    def test_two_answers_leaving_the_importer_unowned_are_refused_and_write_no_plan(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, self.INSIDE)
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", [self._answer()]))
        with pytest.raises(SETicketPlanInvalid) as refused:
            run(flow.plan(TICKET))
        assert self._problem() in refused.value.cause
        assert len(prompts(tmp_path, "log", "planner")) == 2
        assert not (folder / "PLAN.md").exists()

    def test_an_unowned_importer_outside_the_areas_is_a_warning_shown_after_the_plan(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, self.OUTSIDE)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [self._answer()]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        badge = flow.console.theme.badge(LineKind.WARNING, flow.console.probe.is_plain())
        shown = " ".join(stream.getvalue().split())
        warning = (
            f"{badge} {self.OUTSIDE} imports {self.CHANGED}, which task K02 changes, and no task owns it: "
            "it is outside the ticket's areas, so the plan is not refused."
        )
        assert warning in shown
        assert shown.index(f"Plan of {TICKET}") < shown.index(warning)
        assert len(prompts(tmp_path, "log", "planner")) == 1
        assert TicketPlanFile(folder).exists()

    def test_the_planner_facts_list_the_importers_of_the_names_of_the_areas(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, self.INSIDE)
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", [self._answer([self.INSIDE])]))
        run(flow.plan(TICKET))
        facts = (folder / "tests-evidences" / "planner-facts.md").read_text(encoding="utf-8")
        assert "## Importers" in facts
        section = facts.split("## Importers", 1)[1]
        assert f"`{self.CHANGED}`" in section
        assert f"`{self.INSIDE}`" in section

    def test_a_language_that_lists_no_importers_is_warned_and_refuses_nothing(self, tmp_path: Path) -> None:
        typescript = HARNESS_YAML.replace("languages: [python]", "languages: [typescript]")
        folder = self._project(tmp_path, self.INSIDE, typescript)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [self._answer()]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        badge = flow.console.theme.badge(LineKind.WARNING, flow.console.probe.is_plain())
        shown = " ".join(stream.getvalue().split())
        assert (
            f"{badge} The typescript pack cannot list the importers of a name, "
            "so the plan check refuses nothing for its files."
        ) in shown
        assert len(prompts(tmp_path, "log", "planner")) == 1
        assert TicketPlanFile(folder).exists()
