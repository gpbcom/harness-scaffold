from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from typing import Dict, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.setup.step.enums import SetupStepKind, SetupStepState
from hscaffold.model.module.setup.step.exception import (
    SEInvalidSetupStepException,
    SESetupStepInvalidEndedAt,
    SESetupStepInvalidFiles,
    SESetupStepInvalidId,
    SESetupStepInvalidOrder,
    SESetupStepInvalidReason,
    SESetupStepInvalidStartedAt,
    SESetupStepInvalidState,
    SESetupStepInvalidTitle,
)
from hscaffold.model.module.setup.step.step import SetupStep

T0 = datetime(2026, 12, 3, 10, 0, tzinfo=UTC)
T1 = datetime(2026, 12, 3, 10, 5, tzinfo=UTC)
NAIVE = datetime(2026, 12, 3, 10, 0)


def a_step(**changes: Union[JsonValue, datetime]) -> Dict[str, Union[JsonValue, datetime]]:
    values: Dict[str, Union[JsonValue, datetime]] = {
        "id": "skeleton:python",
        "title": "Create the Python skeleton",
        "order": 2,
        "state": "pending",
        "files": ["src/app/__init__.py"],
    }
    values.update(changes)
    return values


def a_state(state: SetupStepState) -> SetupStep:
    return SetupStep.model_validate(a_step(state=state.value))


def a_failed_step() -> SetupStep:
    return SetupStep.model_validate(
        a_step(
            state="failed",
            **{"started-at": "2026-12-03T10:00:00Z", "ended-at": "2026-12-03T10:05:00Z"},
            reason="x",
        )
    )


class TestSetupStep:
    def test_defaults(self) -> None:
        assert SetupStep.ORDER_MIN == 1
        required = {name for name, field in SetupStep.model_fields.items() if field.is_required()}
        assert required == {"id", "title", "order", "state", "files"}
        step = SetupStep.model_validate(a_step())
        assert step.started_at is None
        assert step.ended_at is None
        assert step.reason is None

    def test_full_valid_construction(self) -> None:
        step = SetupStep.model_validate(
            a_step(
                id=" harness:claude-code:project ",
                title=" Write the harness ",
                state="failed",
                files=[" a/b.md ", "c.md"],
                **{"started-at": "2026-12-03T10:00:00Z", "ended-at": "2026-12-03T10:05:00+00:00"},
                reason=" disk full ",
            )
        )
        assert step.id == "harness:claude-code:project"
        assert step.title == "Write the harness"
        assert step.order == 2
        assert step.state is SetupStepState.FAILED
        assert step.files == ["a/b.md", "c.md"]
        assert step.started_at == T0
        assert step.ended_at == T1
        assert step.reason == "disk full"

    @pytest.mark.parametrize("field", ["started-at", "ended-at", "reason"])
    def test_none_becomes_the_default(self, field: str) -> None:
        step = SetupStep.model_validate(a_step(**{field: None}))
        assert step.started_at is None
        assert step.ended_at is None
        assert step.reason is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SESetupStepInvalidId),
            ("title", SESetupStepInvalidTitle),
            ("order", SESetupStepInvalidOrder),
            ("state", SESetupStepInvalidState),
            ("files", SESetupStepInvalidFiles),
        ],
    )
    def test_a_required_field_set_to_none_is_refused(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            SetupStep.model_validate(a_step(**{field: None}))

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "unknown:x", SESetupStepInvalidId),
            ("id", "skeleton:", SESetupStepInvalidId),
            ("id", "", SESetupStepInvalidId),
            ("id", "skeleton:a b", SESetupStepInvalidId),
            ("id", "git-init:", SESetupStepInvalidId),
            ("id", 3, SESetupStepInvalidId),
            ("title", "", SESetupStepInvalidTitle),
            ("title", "   ", SESetupStepInvalidTitle),
            ("title", 3, SESetupStepInvalidTitle),
            ("order", 0, SESetupStepInvalidOrder),
            ("order", -1, SESetupStepInvalidOrder),
            ("order", True, SESetupStepInvalidOrder),
            ("order", "1", SESetupStepInvalidOrder),
            ("state", "paused", SESetupStepInvalidState),
            ("state", 1, SESetupStepInvalidState),
            ("files", "a.md", SESetupStepInvalidFiles),
            ("files", ["a\\b.md"], SESetupStepInvalidFiles),
            ("files", ["/etc/a.md"], SESetupStepInvalidFiles),
            ("files", ["C:/a.md"], SESetupStepInvalidFiles),
            ("files", ["a/../b.md"], SESetupStepInvalidFiles),
            ("files", ["./a.md"], SESetupStepInvalidFiles),
            ("files", ["a.md", "a.md"], SESetupStepInvalidFiles),
            ("files", [""], SESetupStepInvalidFiles),
            ("files", ["   "], SESetupStepInvalidFiles),
            ("files", [3], SESetupStepInvalidFiles),
            ("started-at", "2026-12-03T10:00:00", SESetupStepInvalidStartedAt),
            ("started-at", "yesterday", SESetupStepInvalidStartedAt),
            ("started-at", 5, SESetupStepInvalidStartedAt),
            ("ended-at", "2026-12-03T10:00:00", SESetupStepInvalidEndedAt),
            ("ended-at", "yesterday", SESetupStepInvalidEndedAt),
            ("reason", "", SESetupStepInvalidReason),
            ("reason", "   ", SESetupStepInvalidReason),
            ("reason", 3, SESetupStepInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception):
            SetupStep.model_validate(a_step(**{field: value}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SetupStep.model_validate(a_step(token="secret"))

    def test_round_trip(self) -> None:
        step = a_failed_step()
        dumped = step.model_dump(mode="json", by_alias=True, exclude_none=True)
        assert set(dumped) == {"id", "title", "order", "state", "files", "started-at", "ended-at", "reason"}
        assert SetupStep.model_validate(dumped) == step

    def test_every_field_exception_is_an_invalid_setup_step_exception(self) -> None:
        with pytest.raises(SEInvalidSetupStepException):
            SetupStep.model_validate(a_step(order=0))

    def test_a_refused_order_names_the_field_and_the_value(self) -> None:
        with pytest.raises(SESetupStepInvalidOrder) as error:
            SetupStep.model_validate(a_step(order=0))
        assert error.value.cause == "Invalid order: 0."
        assert error.value.action.startswith("Must be")

    @pytest.mark.parametrize("step_id", ["git-init", "skeleton:python", "harness:claude-code:project", " ci "])
    def test_a_well_formed_id_is_accepted(self, step_id: str) -> None:
        assert SetupStep.model_validate(a_step(id=step_id)).id == step_id.strip()

    @pytest.mark.parametrize(
        ("step_id", "kind"),
        [
            ("git-init", SetupStepKind.GIT_INIT),
            ("skeleton:python", SetupStepKind.SKELETON),
            ("harness:claude-code:project", SetupStepKind.HARNESS),
            ("verify", SetupStepKind.VERIFY),
        ],
    )
    def test_the_kind_is_the_part_before_the_first_colon(self, step_id: str, kind: SetupStepKind) -> None:
        assert SetupStep.model_validate(a_step(id=step_id)).kind is kind

    def test_a_state_member_is_accepted(self) -> None:
        assert SetupStep.model_validate(a_step(state=SetupStepState.DONE)).state is SetupStepState.DONE

    def test_an_empty_list_of_files_is_accepted(self) -> None:
        assert SetupStep.model_validate(a_step(files=[])).files == []

    def test_a_naive_started_at_is_refused(self) -> None:
        with pytest.raises(SESetupStepInvalidStartedAt):
            SetupStep.model_validate(a_step(**{"started-at": NAIVE}))

    def test_a_naive_ended_at_is_refused(self) -> None:
        with pytest.raises(SESetupStepInvalidEndedAt):
            SetupStep.model_validate(a_step(**{"ended-at": NAIVE}))

    def test_a_z_string_is_kept_in_utc(self) -> None:
        step = SetupStep.model_validate(a_step(**{"started-at": "2026-12-03T10:00:00Z"}))
        assert step.started_at == T0
        assert step.started_at is not None
        assert step.started_at.utcoffset() == timedelta(0)

    def test_an_offset_is_converted_to_utc(self) -> None:
        step = SetupStep.model_validate(a_step(**{"ended-at": "2026-12-03T12:00:00+02:00"}))
        assert step.ended_at == T0
        assert step.ended_at is not None
        assert step.ended_at.utcoffset() == timedelta(0)

    def test_timestamps_are_written_with_a_trailing_z(self) -> None:
        step = SetupStep.model_validate(a_step(**{"started-at": "2026-12-03T10:00:00Z"}))
        dumped = step.model_dump(mode="json", by_alias=True, exclude_none=True)
        assert dumped["started-at"] == "2026-12-03T10:00:00Z"

    def test_the_kebab_keys_are_read_and_written(self) -> None:
        step = SetupStep.model_validate(a_step(**{"started-at": "2026-12-03T10:00:00Z"}))
        dumped = step.model_dump(mode="json", by_alias=True, exclude_none=True)
        assert "started-at" in dumped
        assert "started_at" not in dumped

    @pytest.mark.parametrize("key", ["started_at", "ended_at"])
    def test_snake_case_keys_are_not_read(self, key: str) -> None:
        with pytest.raises(ValidationError):
            SetupStep.model_validate(a_step(**{key: "2026-12-03T10:00:00Z"}))

    @pytest.mark.parametrize(
        ("state", "needs_run"),
        [
            (SetupStepState.PENDING, True),
            (SetupStepState.RUNNING, True),
            (SetupStepState.FAILED, True),
            (SetupStepState.DONE, False),
            (SetupStepState.SKIPPED, False),
        ],
    )
    def test_needs_run_is_true_for_pending_running_and_failed_only(
        self, state: SetupStepState, needs_run: bool
    ) -> None:
        assert a_state(state).needs_run() is needs_run

    @pytest.mark.parametrize(
        ("state", "finished"),
        [
            (SetupStepState.DONE, True),
            (SetupStepState.SKIPPED, True),
            (SetupStepState.PENDING, False),
            (SetupStepState.RUNNING, False),
            (SetupStepState.FAILED, False),
        ],
    )
    def test_is_finished_is_true_for_done_and_skipped_only(self, state: SetupStepState, finished: bool) -> None:
        assert a_state(state).is_finished() is finished

    def test_a_step_is_frozen(self) -> None:
        step = a_state(SetupStepState.PENDING)
        with pytest.raises(ValidationError):
            step.order = 5

    def test_as_pending_clears_the_times_and_the_reason(self) -> None:
        step = a_failed_step()
        again = step.as_pending()
        assert again.state is SetupStepState.PENDING
        assert again.started_at is None
        assert again.ended_at is None
        assert again.reason is None
        assert (again.id, again.title, again.order, again.files) == (step.id, step.title, step.order, step.files)
        assert step.state is SetupStepState.FAILED
        assert step.reason == "x"

    def test_as_running_sets_the_start_and_clears_the_end_and_the_reason(self) -> None:
        step = a_failed_step()
        running = step.as_running(T1)
        assert running.state is SetupStepState.RUNNING
        assert running.started_at == T1
        assert running.ended_at is None
        assert running.reason is None
        assert step.state is SetupStepState.FAILED
        assert step.started_at == T0

    def test_as_done_sets_the_end_keeps_the_start_and_clears_the_reason(self) -> None:
        running = a_state(SetupStepState.PENDING).as_running(T0)
        done = running.as_done(T1)
        assert done.state is SetupStepState.DONE
        assert done.started_at == T0
        assert done.ended_at == T1
        assert done.reason is None
        assert running.state is SetupStepState.RUNNING
        assert running.ended_at is None

    def test_as_failed_sets_the_end_and_the_reason(self) -> None:
        running = a_state(SetupStepState.PENDING).as_running(T0)
        failed = running.as_failed(T1, "disk full")
        assert failed.state is SetupStepState.FAILED
        assert failed.started_at == T0
        assert failed.ended_at == T1
        assert failed.reason == "disk full"
        assert running.state is SetupStepState.RUNNING

    def test_as_skipped_sets_the_end_and_the_reason(self) -> None:
        skipped = a_state(SetupStepState.PENDING).as_skipped(T1, "already there")
        assert skipped.state is SetupStepState.SKIPPED
        assert skipped.ended_at == T1
        assert skipped.reason == "already there"
        assert skipped.is_finished() is True

    @pytest.mark.parametrize("reason", ["", "   "])
    def test_a_failure_with_an_empty_reason_is_refused(self, reason: str) -> None:
        with pytest.raises(SESetupStepInvalidReason):
            a_state(SetupStepState.RUNNING).as_failed(T1, reason)

    @pytest.mark.parametrize("reason", ["", "   "])
    def test_a_skip_with_an_empty_reason_is_refused(self, reason: str) -> None:
        with pytest.raises(SESetupStepInvalidReason):
            a_state(SetupStepState.RUNNING).as_skipped(T1, reason)

    def test_running_at_a_naive_time_is_refused(self) -> None:
        with pytest.raises(SESetupStepInvalidStartedAt):
            a_state(SetupStepState.PENDING).as_running(NAIVE)

    def test_finishing_at_a_naive_time_is_refused(self) -> None:
        with pytest.raises(SESetupStepInvalidEndedAt):
            a_state(SetupStepState.RUNNING).as_done(NAIVE)

    def test_a_failed_step_runs_again(self) -> None:
        failed = a_failed_step()
        assert failed.needs_run() is True
        assert failed.as_running(T1).state is SetupStepState.RUNNING
