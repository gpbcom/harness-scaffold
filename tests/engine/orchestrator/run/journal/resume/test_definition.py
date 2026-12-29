from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalPlanInvalid
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal


class TestJournalResumeDefinition:
    OTHER_DEFINITION: ClassVar[str] = "sha256:" + "f" * 64
    BRIEF: ClassVar[str] = "Write `Widget` in the engine.\n\n```python\nwidget = Widget()\n```\n\nThen `run` it."

    def _task(self, task_id: str = "K01") -> Dict[str, JsonValue]:
        return {
            "id": task_id,
            "title": "The widget",
            "agent": "implementer",
            "depends-on": ["K00"],
            "files": ["src/a.py", "src/b.py"],
            "brief": self.BRIEF,
            "done-when": "The tests pass.",
            "interface": "class Widget",
            "covers": ["REQ-T06-30"],
        }

    def _journal(self, entries: List[Dict[str, JsonValue]]) -> RunJournal:
        return RunJournal.model_validate(
            {"ticket": "T9.99", "plan-digest": self.OTHER_DEFINITION, "own-files": ["src/a.py"], "tasks": entries}
        )

    def _entry(self, task_id: str, state: JournalTaskState, definition: Optional[str]) -> Dict[str, JsonValue]:
        entry: Dict[str, JsonValue] = {"id": task_id, "digest": self.OTHER_DEFINITION, "state": state.value}
        if state == JournalTaskState.INTEGRATED:
            entry["handoff"] = f"pending/{task_id}.patch"
        if definition is not None:
            entry["definition"] = definition
        return entry

    @pytest.mark.parametrize(
        ("brief", "quoted"),
        [
            (BRIEF, ["Widget", "widget = Widget()", "run"]),
            ("No code at all.", []),
            ("```\n`inside` the fence\n```", ["`inside` the fence"]),
            ("An ` empty ` span and ` ` another.\n\n```\n\n```", ["empty"]),
        ],
        ids=["spans-and-fence-in-order", "no-code", "backticks-inside-a-fence", "empty-ones-left-out"],
    )
    def test_the_quoted_code_is_each_fence_and_inline_span_in_order(self, brief: str, quoted: List[str]) -> None:
        assert JournalResumePlanner().quoted_code(brief) == quoted

    def test_the_definition_is_the_digest_of_the_material_fields_and_the_quoted_code(self) -> None:
        planner = JournalResumePlanner()
        task = self._task()

        assert planner.definition(task) == planner.digest(
            {
                "agent": "implementer",
                "depends-on": ["K00"],
                "done-when": "The tests pass.",
                "files": ["src/a.py", "src/b.py"],
                "interface": "class Widget",
                "code": ["Widget", "widget = Widget()", "run"],
            }
        )

    def test_a_missing_field_digests_as_null_and_a_brief_that_is_no_string_quotes_nothing(self) -> None:
        planner = JournalResumePlanner()

        assert planner.definition({"id": "K01", "brief": 5}) == planner.digest(
            {"agent": None, "depends-on": None, "done-when": None, "files": None, "interface": None, "code": []}
        )

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("title", "The same widget, reworded"),
            ("brief", BRIEF.replace("in the engine", "inside the engine, please")),
            ("covers", ["REQ-T06-05"]),
            ("note", "A key that is not material."),
        ],
        ids=["title", "prose-of-the-brief", "covers", "any-other-key"],
    )
    def test_a_wording_change_leaves_the_definition_unchanged(self, key: str, value: JsonValue) -> None:
        planner = JournalResumePlanner()

        assert planner.definition({**self._task(), key: value}) == planner.definition(self._task())

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("agent", "test-writer"),
            ("files", ["src/a.py"]),
            ("files", ["src/b.py", "src/a.py"]),
            ("interface", "class Gadget"),
            ("depends-on", []),
            ("done-when", "The tests and the checks pass."),
            ("brief", BRIEF.replace("widget = Widget()", "widget = Widget(1)")),
            ("brief", BRIEF.replace("`run`", "`stop`")),
        ],
        ids=["agent", "files", "files-order", "interface", "depends-on", "done-when", "fenced-code", "inline-code"],
    )
    def test_a_material_change_changes_the_definition(self, key: str, value: JsonValue) -> None:
        planner = JournalResumePlanner()

        assert planner.definition({**self._task(), key: value}) != planner.definition(self._task())

    def test_the_key_order_of_a_task_does_not_count(self) -> None:
        planner = JournalResumePlanner()
        reordered = dict(reversed(list(self._task().items())))

        assert planner.definition(reordered) == planner.definition(self._task())

    def test_the_changed_definitions_are_the_integrated_tasks_that_differ_in_plan_order(self) -> None:
        planner = JournalResumePlanner()
        tasks = [self._task("K05"), self._task("K02"), self._task("K03"), self._task("K04"), self._task("K01")]
        journal = self._journal(
            [
                self._entry("K01", JournalTaskState.INTEGRATED, self.OTHER_DEFINITION),
                self._entry("K02", JournalTaskState.INTEGRATED, planner.definition(self._task("K02"))),
                self._entry("K03", JournalTaskState.PENDING, self.OTHER_DEFINITION),
                self._entry("K04", JournalTaskState.INTEGRATED, None),
                self._entry("K05", JournalTaskState.INTEGRATED, self.OTHER_DEFINITION),
            ]
        )

        assert planner.changed_definitions(journal, tasks) == ["K05", "K01"]

    def test_the_changed_definitions_of_a_plan_with_a_bad_id_are_refused(self) -> None:
        journal = self._journal([self._entry("K01", JournalTaskState.PENDING, None)])

        with pytest.raises(SEJournalPlanInvalid):
            JournalResumePlanner().changed_definitions(journal, [{"title": "No id."}])

    def test_the_undefined_ids_are_the_integrated_tasks_with_no_definition_in_journal_order(self) -> None:
        journal = self._journal(
            [
                self._entry("K03", JournalTaskState.INTEGRATED, None),
                self._entry("K02", JournalTaskState.PENDING, None),
                self._entry("K04", JournalTaskState.INTEGRATED, self.OTHER_DEFINITION),
                self._entry("K01", JournalTaskState.INTEGRATED, None),
            ]
        )

        assert JournalResumePlanner().undefined_ids(journal) == ["K03", "K01"]
