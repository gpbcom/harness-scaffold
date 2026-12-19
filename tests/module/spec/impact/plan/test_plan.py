from __future__ import annotations

import json
import logging
from typing import ClassVar, Dict, List, Optional

import pytest

from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.plan.plan import PlanCitations
from hscaffold.module.spec.impact.search.search import IdSearch


class TestPlanCitations:
    PATH: ClassVar[str] = "docs/tickets/T3.35/PLAN.md"

    def _citations(self) -> PlanCitations:
        return PlanCitations(IdSearch(["UC-F4-10", "E-F4-02"]))

    def _task(self, task_id: str, **fields: str) -> Dict[str, str]:
        task = {"id": task_id, "title": f"Task {task_id}", "brief": "Nothing to cite.", "done_when": "Done."}
        task.update(fields)
        return task

    def _plan(self, tasks: List[Dict[str, str]], block: Optional[str] = None) -> str:
        view = "\n".join(f"- {task['id']}: {task['brief']} {task['done_when']}" for task in tasks)
        block = block if block is not None else json.dumps(tasks, indent=2)
        return f"**Plan:** Draft\n\n# Plan of T3.35\n\n{view}\n\n```json\n{block}\n```\n"

    def _line_of(self, text: str, needle: str, occurrence: int = -1) -> int:
        lines = [number for number, line in enumerate(text.split("\n"), 1) if needle in line]
        return lines[occurrence]

    def test_an_id_in_the_brief_of_a_task_gives_one_citation_of_that_task(self) -> None:
        text = self._plan([self._task("K01"), self._task("K02", brief="Follows UC-F4-10 step 2.")])
        found = self._citations().of_plan(self.PATH, text)
        assert found is not None
        assert len(found) == 1
        assert found[0].kind == SpecCitationKind.TASK
        assert found[0].task == "K02"
        assert found[0].path == self.PATH
        assert found[0].line == self._line_of(text, "UC-F4-10")
        assert found[0].ids == ["UC-F4-10"]

    def test_an_id_in_two_fields_of_one_task_gives_two_citations(self) -> None:
        text = self._plan([self._task("K02", brief="Follows UC-F4-10.", done_when="UC-F4-10 is listed.")])
        found = self._citations().of_plan(self.PATH, text)
        assert found is not None
        assert [citation.task for citation in found] == ["K02", "K02"]
        assert found[0].line < found[1].line

    def test_an_id_in_two_tasks_gives_one_citation_for_each(self) -> None:
        text = self._plan([self._task("K01", brief="See E-F4-02."), self._task("K02", brief="See E-F4-02.")])
        found = self._citations().of_plan(self.PATH, text)
        assert found is not None
        assert [citation.task for citation in found] == ["K01", "K02"]

    def test_the_rendered_view_above_the_block_is_not_listed(self) -> None:
        text = self._plan([self._task("K02", brief="Follows UC-F4-10.")])
        found = self._citations().of_plan(self.PATH, text)
        assert found is not None
        assert len(found) == 1
        assert found[0].line == self._line_of(text, "UC-F4-10", -1)
        assert found[0].line != self._line_of(text, "UC-F4-10", 0)

    def test_the_id_key_written_last_still_names_the_task(self) -> None:
        task = self._task("K07", brief="Follows UC-F4-10.")
        reordered = {key: task[key] for key in ("title", "brief", "done_when", "id")}
        block = json.dumps([reordered], indent=2)
        found = self._citations().of_plan(self.PATH, self._plan([task], block))
        assert found is not None
        assert [citation.task for citation in found] == ["K07"]

    def test_a_compact_block_gives_one_citation_per_task_with_that_line(self) -> None:
        tasks = [self._task("K01", brief="See E-F4-02."), self._task("K02", brief="See UC-F4-10."), self._task("K03")]
        text = self._plan(tasks, json.dumps(tasks))
        found = self._citations().of_plan(self.PATH, text)
        assert found is not None
        assert [citation.task for citation in found] == ["K01", "K02"]
        assert {citation.line for citation in found} == {self._line_of(text, '"id"')}

    def test_a_plan_without_an_asked_id_gives_an_empty_list(self) -> None:
        text = self._plan([self._task("K01"), self._task("K02")])
        assert self._citations().of_plan(self.PATH, text) == []

    @pytest.mark.parametrize(
        "text",
        [
            "**Plan:** Draft\n\n# Plan\n\nNo block here, UC-F4-10.\n",
            "# Plan\n\n```json\n{not json\n```\n",
            '# Plan\n\n```json\n{"id": "K01", "brief": "UC-F4-10"}\n```\n',
            '# Plan\n\n```json\n["K01", "UC-F4-10"]\n```\n',
            '# Plan\n\n```json\n[{"title": "UC-F4-10"}]\n```\n',
            '# Plan\n\n```json\n[{"id": 1, "brief": "UC-F4-10"}]\n```\n',
        ],
        ids=["no-block", "not-json", "object", "item-not-object", "no-id", "id-not-text"],
    )
    def test_an_unreadable_block_gives_none_and_one_warning_naming_the_path(
        self, text: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            found = self._citations().of_plan(self.PATH, text)
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert found is None
        assert len(warnings) == 1
        assert self.PATH in warnings[0].getMessage()
