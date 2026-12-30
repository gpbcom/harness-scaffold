from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.exception import (
    SEInvalidRunJournalException,
    SERunJournalDuplicateTask,
    SERunJournalInvalidEvents,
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


def an_event(kind: str, minute: int = 0) -> JournalEvent:
    return JournalEvent.model_validate({"time": f"2026-12-03T09:{minute:02d}:00Z", "kind": kind})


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

    @pytest.mark.parametrize("changes", [{}, {"events": []}, {"events": None}])
    def test_a_journal_without_events_dumps_with_no_events_key(self, changes: Dict[str, JsonValue]) -> None:
        data = raw(**changes)

        journal = RunJournal.model_validate(data)

        assert journal.events == []
        assert journal.model_dump(mode="json", by_alias=True) == raw()
        assert "events" not in journal.model_dump()
        assert '"events"' not in journal.model_dump_json()

    def test_a_journal_with_events_round_trips(self) -> None:
        events = [an_event("launch"), an_event("stop", 1)]
        journal = RunJournal.model_validate(raw(events=[item.model_dump(mode="json") for item in events]))

        dumped = journal.model_dump(mode="json", by_alias=True)

        assert [item["kind"] for item in dumped["events"]] == ["launch", "stop"]
        assert RunJournal.model_validate(dumped) == journal
        assert RunJournal.model_validate_json(journal.model_dump_json()) == journal
        assert journal.events == events

    def test_events_are_accepted_as_models(self) -> None:
        event = an_event("start")

        assert RunJournal.model_validate({**raw(), "events": [event]}).events == [event]

    @pytest.mark.parametrize(
        "value",
        [
            "start",
            5,
            True,
            {"time": "2026-12-03T09:12:00Z", "kind": "start"},
            ["start"],
            [5],
            [None],
            [{"kind": "start"}],
            [{"time": "2026-12-03T09:12:00", "kind": "start"}],
            [{"time": "2026-12-03T09:12:00Z", "kind": "pause"}],
            [{"time": "2026-12-03T09:12:00Z", "kind": "start", "colour": "red"}],
        ],
    )
    def test_bad_events_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SERunJournalInvalidEvents) as raised:
            RunJournal.model_validate(raw(events=value))
        assert isinstance(raised.value, SEInvalidRunJournalException)

    def test_with_task_keeps_the_events(self) -> None:
        journal = a_journal().with_event(an_event("start"))

        replaced = journal.with_task(a_task("K02", "integrated"))

        assert replaced.events == [an_event("start")]

    def test_with_event_appends_one_event_and_leaves_the_original_unchanged(self) -> None:
        journal = a_journal("integrated", "pending").with_event(an_event("start"))

        appended = journal.with_event(an_event("stop", 1))

        assert appended is not journal
        assert appended.events == [an_event("start"), an_event("stop", 1)]
        assert journal.events == [an_event("start")]
        assert appended.ticket == journal.ticket
        assert appended.plan_digest == journal.plan_digest
        assert appended.own_files == journal.own_files
        assert appended.tasks == journal.tasks

    @pytest.mark.parametrize(
        ("kinds", "expected"),
        [
            ([JournalEventKind.STOP], 1),
            ([JournalEventKind.START], 2),
            ([JournalEventKind.START, JournalEventKind.LAUNCH], 3),
            ([JournalEventKind.STOP, JournalEventKind.START], 2),
            ([JournalEventKind.END], None),
            ([], None),
        ],
    )
    def test_last_event_gives_the_last_event_in_list_order_of_the_given_kinds(
        self, kinds: List[JournalEventKind], expected: Optional[int]
    ) -> None:
        events = [an_event("start", 30), an_event("stop", 20), an_event("start", 10), an_event("launch", 5)]
        journal = a_journal()
        for event in events:
            journal = journal.with_event(event)

        assert journal.last_event(kinds) == (None if expected is None else events[expected])

    def test_last_event_of_a_journal_without_events_is_none(self) -> None:
        assert a_journal().last_event(list(JournalEventKind)) is None
