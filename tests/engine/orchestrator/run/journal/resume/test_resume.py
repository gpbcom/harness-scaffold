from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Sequence

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalPlanChanged,
    SEJournalPlanInvalid,
    SEJournalUnknownTask,
)
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal

PENDING = JournalTaskState.PENDING
RUNNING = JournalTaskState.RUNNING
BLOCKED = JournalTaskState.BLOCKED
HANDED_OFF = JournalTaskState.HANDED_OFF
INTEGRATED = JournalTaskState.INTEGRATED
FAILED = JournalTaskState.FAILED


def a_plan(*briefs: str) -> List[Dict[str, JsonValue]]:
    return [{"id": f"K{index}", "brief": brief, "files": ["a.py"]} for index, brief in enumerate(briefs, start=1)]


def a_journal(
    plan: Sequence[Dict[str, JsonValue]],
    states: Optional[Sequence[JournalTaskState]] = None,
) -> RunJournal:
    digests = JournalResumePlanner().task_digests(plan)
    chosen = list(states) if states else [PENDING] * len(plan)
    tasks: List[Dict[str, JsonValue]] = []
    for entry, state in zip(digests, chosen, strict=True):
        task_id = entry.id
        task: Dict[str, JsonValue] = {"id": task_id, "digest": entry.digest, "state": state.value}
        if state == RUNNING:
            task["started"] = "2026-12-03T09:12:00Z"
        if state in (HANDED_OFF, INTEGRATED):
            task["handoff"] = f"pending/{task_id}.patch"
        tasks.append(task)
    return RunJournal.model_validate(
        {
            "ticket": "T9.99",
            "plan-digest": JournalResumePlanner().plan_digest(plan),
            "own-files": ["src/a.py"],
            "tasks": tasks,
        }
    )


class TestJournalResumePlanner:
    def test_the_integrated_tasks_and_the_waves_they_empty_are_dropped(self) -> None:
        journal = a_journal(a_plan("a", "b", "c", "d"), [INTEGRATED, INTEGRATED, PENDING, INTEGRATED])
        waves = [["K1", "K2"], ["K3", "K4"]]
        assert JournalResumePlanner().remaining_waves(journal, waves) == [["K3"]]

    def test_the_first_wave_emptied_is_dropped_whole(self) -> None:
        journal = a_journal(a_plan("a", "b", "c"), [INTEGRATED, PENDING, PENDING])
        assert JournalResumePlanner().remaining_waves(journal, [["K1"], ["K2", "K3"]]) == [["K2", "K3"]]

    @pytest.mark.parametrize("state", [RUNNING, FAILED, BLOCKED, HANDED_OFF, PENDING])
    def test_a_task_that_is_not_integrated_is_kept(self, state: JournalTaskState) -> None:
        journal = a_journal(a_plan("a", "b"), [INTEGRATED, state])
        assert JournalResumePlanner().remaining_waves(journal, [["K1"], ["K2"]]) == [["K2"]]

    def test_a_finished_journal_has_no_remaining_wave(self) -> None:
        journal = a_journal(a_plan("a", "b"), [INTEGRATED, INTEGRATED])
        assert JournalResumePlanner().remaining_waves(journal, [["K1"], ["K2"]]) == []

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            ([PENDING, PENDING, PENDING], 0),
            ([INTEGRATED, PENDING, PENDING], 1),
            ([INTEGRATED, HANDED_OFF, PENDING], 1),
            ([INTEGRATED, INTEGRATED, INTEGRATED], None),
        ],
    )
    def test_the_first_wave_with_work_left_is_found(
        self, states: List[JournalTaskState], expected: Optional[int]
    ) -> None:
        journal = a_journal(a_plan("a", "b", "c"), states)
        assert JournalResumePlanner().first_wave_with_work(journal, [["K1"], ["K2"], ["K3"]]) == expected

    def test_an_unknown_id_is_refused_by_remaining_waves(self) -> None:
        journal = a_journal(a_plan("a"))
        with pytest.raises(SEJournalUnknownTask):
            JournalResumePlanner().remaining_waves(journal, [["K1", "K9"]])

    def test_an_unknown_id_is_refused_by_first_wave_with_work(self) -> None:
        journal = a_journal(a_plan("a"))
        with pytest.raises(SEJournalUnknownTask):
            JournalResumePlanner().first_wave_with_work(journal, [["K9"]])

    def test_only_the_handed_off_tasks_are_listed_with_their_patch(self) -> None:
        journal = a_journal(a_plan("a", "b", "c", "d"), [INTEGRATED, HANDED_OFF, RUNNING, HANDED_OFF])
        pending = JournalResumePlanner().pending_handoffs(journal)
        assert [(task.id, task.handoff) for task in pending] == [
            ("K2", "pending/K2.patch"),
            ("K4", "pending/K4.patch"),
        ]

    def test_no_handed_off_task_gives_no_pending_hand_off(self) -> None:
        journal = a_journal(a_plan("a", "b"), [INTEGRATED, PENDING])
        assert JournalResumePlanner().pending_handoffs(journal) == []

    def test_the_same_plan_with_another_key_order_has_no_changed_task(self) -> None:
        plan = a_plan("a", "b")
        journal = a_journal(plan)
        reordered: List[Dict[str, JsonValue]] = [dict(reversed(list(task.items()))) for task in plan]
        assert JournalResumePlanner().changed_tasks(journal, reordered) == []

    def test_the_changed_task_comes_first_then_the_added_then_the_removed(self) -> None:
        journal = a_journal(a_plan("a", "b", "c"))
        new_plan: List[Dict[str, JsonValue]] = [
            {"id": "K2", "brief": "changed", "files": ["a.py"]},
            {"id": "K3", "brief": "c", "files": ["a.py"]},
            {"id": "K4", "brief": "new", "files": ["a.py"]},
        ]
        assert JournalResumePlanner().changed_tasks(journal, new_plan) == ["K2", "K4", "K1"]

    def test_the_moved_ids_are_named_when_only_the_order_changed(self) -> None:
        plan = a_plan("a", "b", "c")
        journal = a_journal(plan)
        assert JournalResumePlanner().changed_tasks(journal, [plan[1], plan[0], plan[2]]) == ["K2", "K1"]

    def test_the_same_plan_passes_the_check(self) -> None:
        plan = a_plan("a", "b")
        JournalResumePlanner().check_plan(a_journal(plan), plan)

    def test_a_changed_plan_is_refused_naming_each_changed_task(self) -> None:
        journal = a_journal(a_plan("a", "b", "c"))
        with pytest.raises(SEJournalPlanChanged) as raised:
            JournalResumePlanner().check_plan(journal, a_plan("a", "other", "other"))
        assert raised.value.task_ids == ["K2", "K3"]
        assert "K2" in str(raised.value)
        assert "K3" in str(raised.value)

    def test_a_reordered_plan_is_refused_naming_the_moved_tasks(self) -> None:
        plan = a_plan("a", "b")
        journal = a_journal(plan)
        with pytest.raises(SEJournalPlanChanged) as raised:
            JournalResumePlanner().check_plan(journal, [plan[1], plan[0]])
        assert raised.value.task_ids == ["K2", "K1"]
        assert "K1" in str(raised.value)

    def test_a_plan_task_with_no_id_is_refused_by_changed_tasks(self) -> None:
        journal = a_journal(a_plan("a"))
        with pytest.raises(SEJournalPlanInvalid):
            JournalResumePlanner().changed_tasks(journal, [{"brief": "a"}])

    def test_a_plan_task_with_no_id_is_refused_by_the_check(self) -> None:
        journal = a_journal(a_plan("a"))
        with pytest.raises(SEJournalPlanInvalid):
            JournalResumePlanner().check_plan(journal, [{"brief": "a"}])
