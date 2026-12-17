from __future__ import annotations

# Standard library imports
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.exception import (
    SEInvalidRunJournalException,
    SERunJournalDuplicateTask,
    SERunJournalInvalidOwnFiles,
    SERunJournalInvalidPlanDigest,
    SERunJournalInvalidTasks,
    SERunJournalInvalidTicket,
    SERunJournalUnknownTask,
)
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask

PLAN_DIGEST = "sha256:" + "a" * 64


def a_task(task_id: str, state: str = "pending", **extra: JsonValue) -> JournalTask:
    data: Dict[str, JsonValue] = {"id": task_id, "digest": "sha256:" + "b" * 64, "state": state}
    if state in ("handed-off", "integrated"):
        data["handoff"] = f"pending/{task_id}.patch"
    if state == "running":
        data["started"] = "2026-12-03T09:12:00Z"
    data.update(extra)
    return JournalTask.model_validate(data)


def a_journal(*states: str) -> RunJournal:
    states = states or ("pending", "pending", "pending")
    tasks = [a_task(f"K0{index + 1}", state) for index, state in enumerate(states)]
    return RunJournal.model_validate(
        {"ticket": "T5.04", "plan-digest": PLAN_DIGEST, "own-files": ["src/a.py", "src/b.py"], "tasks": tasks}
    )


def raw(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "ticket": "T5.04",
        "plan-digest": PLAN_DIGEST,
        "own-files": ["src/a.py"],
        "tasks": [a_task("K01").model_dump(mode="json", by_alias=True)],
    }
    data.update(changes)
    return data


class TestRunJournal:
    def test_defaults(self) -> None:
        journal = RunJournal.model_validate(raw())
        assert journal.ticket == "T5.04"
        assert journal.tasks[0].state is JournalTaskState.PENDING
        assert journal.tasks[0].started is None
        assert journal.tasks[0].ended is None
        assert journal.tasks[0].handoff is None
        assert RunJournal.PLAN_DIGEST_PREFIX == "sha256:"
        assert RunJournal.PLAN_DIGEST_HEX_LENGTH == 64

    def test_full_valid_construction(self) -> None:
        journal = RunJournal.model_validate(
            {
                "ticket": " T5.04 ",
                "plan-digest": PLAN_DIGEST,
                "own-files": [" src/a.py ", "src/b.py"],
                "tasks": [a_task("K01", "integrated"), a_task("K02", "pending")],
            }
        )
        assert journal.ticket == "T5.04"
        assert journal.plan_digest == PLAN_DIGEST
        assert journal.own_files == ["src/a.py", "src/b.py"]
        assert [task.id for task in journal.tasks] == ["K01", "K02"]

    def test_none_becomes_the_default(self) -> None:
        task = JournalTask.model_validate({"id": "K01", "digest": "sha256:" + "b" * 64, "state": None})
        journal = RunJournal.model_validate(raw(tasks=[task.model_dump(mode="json", by_alias=True)]))
        assert journal.tasks[0].state is JournalTaskState.PENDING

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("ticket", SERunJournalInvalidTicket),
            ("plan-digest", SERunJournalInvalidPlanDigest),
            ("own-files", SERunJournalInvalidOwnFiles),
            ("tasks", SERunJournalInvalidTasks),
        ],
    )
    def test_a_none_required_field_is_refused_with_its_own_exception(self, key: str, exception: type) -> None:
        with pytest.raises(exception):
            RunJournal.model_validate(raw(**{key: None}))

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("ticket", "", SERunJournalInvalidTicket),
            ("ticket", "   ", SERunJournalInvalidTicket),
            ("ticket", 5, SERunJournalInvalidTicket),
            ("ticket", True, SERunJournalInvalidTicket),
            ("ticket", "T5/04", SERunJournalInvalidTicket),
            ("ticket", "T5\\04", SERunJournalInvalidTicket),
            ("ticket", ".", SERunJournalInvalidTicket),
            ("ticket", "..", SERunJournalInvalidTicket),
            ("plan-digest", "", SERunJournalInvalidPlanDigest),
            ("plan-digest", "a" * 64, SERunJournalInvalidPlanDigest),
            ("plan-digest", "sha256:" + "a" * 63, SERunJournalInvalidPlanDigest),
            ("plan-digest", "sha256:" + "A" * 64, SERunJournalInvalidPlanDigest),
            ("plan-digest", "sha256:" + "g" * 64, SERunJournalInvalidPlanDigest),
            ("plan-digest", 12, SERunJournalInvalidPlanDigest),
            ("own-files", [], SERunJournalInvalidOwnFiles),
            ("own-files", "src/a.py", SERunJournalInvalidOwnFiles),
            ("own-files", [""], SERunJournalInvalidOwnFiles),
            ("own-files", [" "], SERunJournalInvalidOwnFiles),
            ("own-files", [3], SERunJournalInvalidOwnFiles),
            ("own-files", ["src/a.py", "src/a.py"], SERunJournalInvalidOwnFiles),
            ("tasks", [], SERunJournalInvalidTasks),
            ("tasks", "K01", SERunJournalInvalidTasks),
            ("tasks", {"id": "K01"}, SERunJournalInvalidTasks),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            RunJournal.model_validate(raw(**{key: value}))
        assert isinstance(raised.value, SEInvalidRunJournalException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RunJournal.model_validate(raw(colour="red"))

    def test_round_trip(self) -> None:
        journal = a_journal("integrated", "handed-off", "pending")
        dumped = journal.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"ticket", "plan-digest", "own-files", "tasks"}
        assert RunJournal.model_validate(dumped) == journal

    def test_a_field_name_with_an_underscore_is_not_a_key(self) -> None:
        with pytest.raises(ValidationError):
            RunJournal.model_validate(raw(plan_digest=PLAN_DIGEST))

    def test_the_model_is_frozen(self) -> None:
        journal = a_journal()
        with pytest.raises(ValidationError):
            journal.ticket = "T5.05"

    def test_two_tasks_with_one_id_are_refused(self) -> None:
        tasks = [a_task("K01"), a_task("K01", "running", started="2026-12-03T09:12:00Z")]
        with pytest.raises(SERunJournalDuplicateTask) as raised:
            RunJournal.model_validate(raw(tasks=[task.model_dump(mode="json", by_alias=True) for task in tasks]))
        assert "K01" in str(raised.value)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_task_finds_a_task(self) -> None:
        found = a_journal().task("K02")
        assert found is not None
        assert found.id == "K02"

    def test_task_returns_none_for_an_unknown_id(self) -> None:
        assert a_journal().task("K99") is None

    def test_with_task_replaces_a_task_and_keeps_the_order(self) -> None:
        journal = a_journal()
        replaced = journal.with_task(a_task("K02", "integrated"))
        assert [task.id for task in replaced.tasks] == ["K01", "K02", "K03"]
        assert [task.state for task in replaced.tasks] == [
            JournalTaskState.PENDING,
            JournalTaskState.INTEGRATED,
            JournalTaskState.PENDING,
        ]
        assert replaced.ticket == journal.ticket
        assert replaced.plan_digest == journal.plan_digest
        assert replaced.own_files == journal.own_files

    def test_with_task_leaves_the_original_journal_unchanged(self) -> None:
        journal = a_journal()
        before = journal.model_dump(mode="json", by_alias=True)
        replaced = journal.with_task(a_task("K01", "integrated"))
        assert replaced is not journal
        assert journal.model_dump(mode="json", by_alias=True) == before
        assert journal.tasks[0].state is JournalTaskState.PENDING

    def test_with_task_with_an_unknown_id_is_refused(self) -> None:
        with pytest.raises(SERunJournalUnknownTask) as raised:
            a_journal().with_task(a_task("K99"))
        assert "K99" in str(raised.value)
        assert isinstance(raised.value, SEInvalidRunJournalException)

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            (("pending", "pending"), []),
            (("integrated", "pending", "integrated"), ["K01", "K03"]),
            (("handed-off", "integrated", "failed", "integrated"), ["K02", "K04"]),
            (("integrated", "integrated"), ["K01", "K02"]),
        ],
    )
    def test_integrated_ids_lists_the_integrated_tasks_in_journal_order(
        self, states: Tuple[str, ...], expected: List[str]
    ) -> None:
        assert a_journal(*states).integrated_ids() == expected

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            (("integrated", "integrated", "integrated"), True),
            (("integrated",), True),
            (("integrated", "handed-off"), False),
            (("integrated", "running"), False),
            (("integrated", "blocked"), False),
            (("integrated", "failed"), False),
            (("pending", "pending"), False),
        ],
    )
    def test_is_finished_is_true_only_when_every_task_is_integrated(
        self, states: Tuple[str, ...], expected: bool
    ) -> None:
        assert a_journal(*states).is_finished() is expected
