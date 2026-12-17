from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta, timezone
from typing import ClassVar, Dict, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.task.exception import (
    SEInvalidJournalTaskException,
    SEJournalTaskEndedBeforeStarted,
    SEJournalTaskInvalidDigest,
    SEJournalTaskInvalidEnded,
    SEJournalTaskInvalidHandoff,
    SEJournalTaskInvalidId,
    SEJournalTaskInvalidStarted,
    SEJournalTaskInvalidState,
    SEJournalTaskMissingHandoff,
    SEJournalTaskMissingStarted,
)
from hscaffold.model.engine.orchestrator.run.journal.task.task import JournalTask


class TestJournalTask:
    DIGEST: ClassVar[str] = "sha256:" + "a" * 64

    def base_data(self) -> Dict[str, Union[JsonValue, datetime]]:
        return {"id": "K03", "digest": self.DIGEST}

    def test_defaults(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        assert task.id == "K03"
        assert task.digest == self.DIGEST
        assert task.state == JournalTaskState.PENDING
        assert task.started is None
        assert task.ended is None
        assert task.handoff is None
        assert JournalTask.DIGEST_PREFIX == "sha256:"
        assert JournalTask.DIGEST_HEX_LENGTH == 64

    def test_full_valid_construction(self) -> None:
        task = JournalTask.model_validate(
            {
                "id": "  K03 ",
                "digest": self.DIGEST,
                "state": "handed-off",
                "started": "2026-12-03T09:12:00Z",
                "ended": datetime(2026, 12, 3, 9, 30, tzinfo=UTC),
                "handoff": " pending/K03.patch ",
            }
        )

        assert task.id == "K03"
        assert task.state == JournalTaskState.HANDED_OFF
        assert task.started == datetime(2026, 12, 3, 9, 12, tzinfo=UTC)
        assert task.ended == datetime(2026, 12, 3, 9, 30, tzinfo=UTC)
        assert task.handoff == "pending/K03.patch"

    @pytest.mark.parametrize("key", ["state", "started", "ended", "handoff"])
    def test_none_becomes_the_default(self, key: str) -> None:
        data = self.base_data()
        data[key] = None

        task = JournalTask.model_validate(data)

        assert task == JournalTask.model_validate(self.base_data())
        assert task.state == JournalTaskState.PENDING

    @pytest.mark.parametrize(
        ("key", "exception"),
        [("id", SEJournalTaskInvalidId), ("digest", SEJournalTaskInvalidDigest)],
    )
    def test_a_required_field_set_to_none_is_refused(self, key: str, exception: Type[Exception]) -> None:
        data = self.base_data()
        data[key] = None

        with pytest.raises(exception):
            JournalTask.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("id", "", SEJournalTaskInvalidId),
            ("id", "   ", SEJournalTaskInvalidId),
            ("id", 5, SEJournalTaskInvalidId),
            ("digest", "a" * 64, SEJournalTaskInvalidDigest),
            ("digest", "sha256:" + "A" * 64, SEJournalTaskInvalidDigest),
            ("digest", "sha256:" + "a" * 63, SEJournalTaskInvalidDigest),
            ("digest", "sha256:" + "a" * 65, SEJournalTaskInvalidDigest),
            ("digest", "sha256:" + "g" * 64, SEJournalTaskInvalidDigest),
            ("digest", "", SEJournalTaskInvalidDigest),
            ("digest", 5, SEJournalTaskInvalidDigest),
            ("state", "done", SEJournalTaskInvalidState),
            ("state", "handed_off", SEJournalTaskInvalidState),
            ("state", 5, SEJournalTaskInvalidState),
            ("started", "yesterday", SEJournalTaskInvalidStarted),
            ("started", "2026-12-03T09:12:00", SEJournalTaskInvalidStarted),
            ("started", True, SEJournalTaskInvalidStarted),
            ("started", 5, SEJournalTaskInvalidStarted),
            ("started", "", SEJournalTaskInvalidStarted),
            ("ended", "yesterday", SEJournalTaskInvalidEnded),
            ("ended", "2026-12-03T09:12:00", SEJournalTaskInvalidEnded),
            ("ended", False, SEJournalTaskInvalidEnded),
            ("ended", 5.5, SEJournalTaskInvalidEnded),
            ("handoff", "", SEJournalTaskInvalidHandoff),
            ("handoff", "   ", SEJournalTaskInvalidHandoff),
            ("handoff", 5, SEJournalTaskInvalidHandoff),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.base_data()
        data[key] = value

        with pytest.raises(exception):
            JournalTask.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.base_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            JournalTask.model_validate(data)

    def test_round_trip(self) -> None:
        task = JournalTask.model_validate(
            {
                **self.base_data(),
                "state": "handed-off",
                "started": "2026-12-03T09:12:00Z",
                "ended": "2026-12-03T09:30:00Z",
                "handoff": "pending/K03.patch",
            }
        )

        dumped = task.model_dump(mode="json", by_alias=True)

        assert JournalTask.model_validate(dumped) == task
        assert JournalTask.model_validate_json(task.model_dump_json(by_alias=True)) == task

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidJournalTaskException, SEInvalidModelException)
        for exception in (
            SEJournalTaskEndedBeforeStarted,
            SEJournalTaskInvalidDigest,
            SEJournalTaskInvalidEnded,
            SEJournalTaskInvalidHandoff,
            SEJournalTaskInvalidId,
            SEJournalTaskInvalidStarted,
            SEJournalTaskInvalidState,
            SEJournalTaskMissingHandoff,
            SEJournalTaskMissingStarted,
        ):
            assert issubclass(exception, SEInvalidJournalTaskException)

    def test_the_model_is_frozen(self) -> None:
        task = JournalTask.model_validate(self.base_data())

        with pytest.raises(ValidationError):
            task.id = "K04"

    def test_a_timestamp_with_an_offset_is_converted_to_utc(self) -> None:
        task = JournalTask.model_validate(
            {
                **self.base_data(),
                "started": "2026-12-03T11:12:00+02:00",
                "ended": datetime(2026, 12, 3, 12, 0, tzinfo=timezone(timedelta(hours=2))),
            }
        )

        assert task.started == datetime(2026, 12, 3, 9, 12, tzinfo=UTC)
        assert task.ended == datetime(2026, 12, 3, 10, 0, tzinfo=UTC)
        assert task.started is not None
        assert task.started.utcoffset() == timedelta(0)
        assert task.ended is not None
        assert task.ended.utcoffset() == timedelta(0)

    @pytest.mark.parametrize(
        ("key", "exception"),
        [("started", SEJournalTaskInvalidStarted), ("ended", SEJournalTaskInvalidEnded)],
    )
    def test_a_naive_datetime_is_refused(self, key: str, exception: Type[Exception]) -> None:
        data = self.base_data()
        data[key] = datetime(2026, 12, 3, 9, 12)

        with pytest.raises(exception):
            JournalTask.model_validate(data)

    def test_an_ended_earlier_than_started_is_refused(self) -> None:
        with pytest.raises(SEJournalTaskEndedBeforeStarted):
            JournalTask.model_validate(
                {**self.base_data(), "started": "2026-12-03T09:12:00Z", "ended": "2026-12-03T09:11:59Z"}
            )

    def test_an_ended_equal_to_started_is_accepted(self) -> None:
        task = JournalTask.model_validate(
            {**self.base_data(), "started": "2026-12-03T09:12:00Z", "ended": "2026-12-03T09:12:00Z"}
        )

        assert task.started == task.ended

    def test_running_with_no_started_is_refused(self) -> None:
        with pytest.raises(SEJournalTaskMissingStarted):
            JournalTask.model_validate({**self.base_data(), "state": "running"})

    def test_running_with_a_started_is_accepted(self) -> None:
        task = JournalTask.model_validate({**self.base_data(), "state": "running", "started": "2026-12-03T09:12:00Z"})

        assert task.state == JournalTaskState.RUNNING

    @pytest.mark.parametrize("state", ["handed-off", "integrated"])
    def test_handed_off_or_integrated_with_no_handoff_is_refused(self, state: str) -> None:
        with pytest.raises(SEJournalTaskMissingHandoff):
            JournalTask.model_validate({**self.base_data(), "state": state})

    @pytest.mark.parametrize("state", ["handed-off", "integrated"])
    def test_handed_off_or_integrated_with_a_handoff_is_accepted(self, state: str) -> None:
        task = JournalTask.model_validate({**self.base_data(), "state": state, "handoff": "pending/K03.patch"})

        assert task.handoff == "pending/K03.patch"

    def test_the_json_dump_writes_utc_timestamps_with_z_and_kebab_case_keys(self) -> None:
        task = JournalTask.model_validate(
            {
                **self.base_data(),
                "state": "handed-off",
                "started": datetime(2026, 12, 3, 11, 12, tzinfo=timezone(timedelta(hours=2))),
                "ended": "2026-12-03T09:30:00+00:00",
                "handoff": "pending/K03.patch",
            }
        )

        dumped = task.model_dump(mode="json", by_alias=True)

        assert dumped["started"] == "2026-12-03T09:12:00Z"
        assert dumped["ended"] == "2026-12-03T09:30:00Z"
        assert dumped["state"] == "handed-off"
        assert dumped["handoff"] == "pending/K03.patch"
