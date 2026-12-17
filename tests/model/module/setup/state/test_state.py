from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.state.exception import (
    SEInvalidSetupStateException,
    SESetupStateDuplicateId,
    SESetupStateDuplicateOrder,
    SESetupStateInvalidConfigHash,
    SESetupStateInvalidEngineVersion,
    SESetupStateInvalidSteps,
    SESetupStateUnknownStep,
)
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.step import SetupStep


class TestSetupState:
    HASH: ClassVar[str] = "sha256:" + "a" * 64

    def a_step(self, step_id: str, order: int, state: str = "pending") -> SetupStep:
        return SetupStep.model_validate(
            {"id": step_id, "title": f"Step {step_id}", "order": order, "state": state, "files": []}
        )

    def a_state(self, *steps: SetupStep) -> SetupState:
        return SetupState.model_validate({"config-hash": self.HASH, "engine-version": "1.0.0", "steps": list(steps)})

    def base_data(self) -> Dict[str, JsonValue]:
        return {
            "config-hash": self.HASH,
            "engine-version": "1.0.0",
            "steps": [{"id": "module:a", "title": "Step a", "order": 1, "state": "pending", "files": []}],
        }

    def test_defaults(self) -> None:
        state = SetupState.model_validate(self.base_data())

        assert state.config_hash == self.HASH
        assert state.engine_version == "1.0.0"
        assert [step.id for step in state.steps] == ["module:a"]
        assert SetupState.CONFIG_HASH_PREFIX == "sha256:"
        assert SetupState.CONFIG_HASH_HEX_LENGTH == 64

    def test_full_valid_construction(self) -> None:
        steps = [self.a_step("module:b", 2, "done"), self.a_step("module:a", 1, "failed")]
        state = SetupState.model_validate({"config-hash": self.HASH, "engine-version": "  1.2.3 ", "steps": steps})

        assert state.engine_version == "1.2.3"
        assert state.steps == steps

    @pytest.mark.parametrize(
        ("key", "exception"),
        [
            ("config-hash", SESetupStateInvalidConfigHash),
            ("engine-version", SESetupStateInvalidEngineVersion),
            ("steps", SESetupStateInvalidSteps),
        ],
    )
    def test_none_becomes_the_default(self, key: str, exception: Type[Exception]) -> None:
        data = self.base_data()
        data[key] = None

        with pytest.raises(exception):
            SetupState.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("config-hash", "a" * 64, SESetupStateInvalidConfigHash),
            ("config-hash", "sha256:" + "A" * 64, SESetupStateInvalidConfigHash),
            ("config-hash", "sha256:" + "a" * 63, SESetupStateInvalidConfigHash),
            ("config-hash", "sha256:" + "a" * 65, SESetupStateInvalidConfigHash),
            ("config-hash", "sha256:" + "g" * 64, SESetupStateInvalidConfigHash),
            ("config-hash", "", SESetupStateInvalidConfigHash),
            ("config-hash", 5, SESetupStateInvalidConfigHash),
            ("engine-version", "", SESetupStateInvalidEngineVersion),
            ("engine-version", "   ", SESetupStateInvalidEngineVersion),
            ("engine-version", 5, SESetupStateInvalidEngineVersion),
            ("steps", [], SESetupStateInvalidSteps),
            ("steps", "module:a", SESetupStateInvalidSteps),
            ("steps", {"id": "module:a"}, SESetupStateInvalidSteps),
            ("steps", 5, SESetupStateInvalidSteps),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.base_data()
        data[key] = value

        with pytest.raises(exception):
            SetupState.model_validate(data)

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidSetupStateException, SEInvalidModelException)
        for exception in (
            SESetupStateDuplicateId,
            SESetupStateDuplicateOrder,
            SESetupStateInvalidConfigHash,
            SESetupStateInvalidEngineVersion,
            SESetupStateInvalidSteps,
            SESetupStateUnknownStep,
        ):
            assert issubclass(exception, SEInvalidSetupStateException)

    def test_duplicate_ids_are_refused(self) -> None:
        with pytest.raises(SESetupStateDuplicateId):
            self.a_state(self.a_step("module:a", 1), self.a_step("module:a", 2))

    def test_duplicate_orders_are_refused(self) -> None:
        with pytest.raises(SESetupStateDuplicateOrder):
            self.a_state(self.a_step("module:a", 1), self.a_step("module:b", 1))

    def test_rejects_unknown_keys(self) -> None:
        data = self.base_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            SetupState.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        state = self.a_state(self.a_step("module:a", 1))

        with pytest.raises(ValidationError):
            state.engine_version = "2"

    def test_round_trip(self) -> None:
        state = self.a_state(self.a_step("module:a", 1, "done"), self.a_step("module:b", 2))

        dumped = state.model_dump()
        assert "config-hash" in dumped
        assert "engine-version" in dumped
        assert SetupState.model_validate(dumped) == state
        assert SetupState.model_validate_json(state.model_dump_json()) == state

    def test_ordered_steps_sorts_by_order(self) -> None:
        state = self.a_state(self.a_step("module:c", 3), self.a_step("module:a", 1), self.a_step("module:b", 2))

        assert [step.id for step in state.ordered_steps()] == ["module:a", "module:b", "module:c"]

    def test_step_finds_a_step_or_gives_none(self) -> None:
        state = self.a_state(self.a_step("module:a", 1), self.a_step("module:b", 2))

        found = state.step("module:b")
        assert found is not None
        assert found.order == 2
        assert state.step("missing") is None

    def test_with_step_replaces_a_step_and_leaves_the_original_unchanged(self) -> None:
        state = self.a_state(self.a_step("module:a", 1), self.a_step("module:b", 2))

        updated = state.with_step(self.a_step("module:b", 2, "done"))

        assert updated is not state
        replaced = updated.step("module:b")
        assert replaced is not None
        assert replaced == self.a_step("module:b", 2, "done")
        assert state.step("module:b") == self.a_step("module:b", 2)
        assert updated.step("module:a") == state.step("module:a")
        assert updated.config_hash == state.config_hash
        assert updated.engine_version == state.engine_version
        assert len(updated.steps) == 2

    def test_with_step_refuses_an_unknown_id(self) -> None:
        state = self.a_state(self.a_step("module:a", 1))

        with pytest.raises(SESetupStateUnknownStep):
            state.with_step(self.a_step("module:zzz", 5))

    def test_steps_to_run_holds_the_unfinished_steps_in_order(self) -> None:
        state = self.a_state(
            self.a_step("module:e", 5, "failed"),
            self.a_step("module:a", 1, "done"),
            self.a_step("module:d", 4, "running"),
            self.a_step("module:b", 2, "skipped"),
            self.a_step("module:c", 3, "pending"),
        )

        assert [step.id for step in state.steps_to_run()] == ["module:c", "module:d", "module:e"]

    def test_first_to_run_gives_the_first_unfinished_step_or_none(self) -> None:
        state = self.a_state(
            self.a_step("module:b", 2, "failed"), self.a_step("module:a", 1, "done"), self.a_step("module:c", 3)
        )
        finished = self.a_state(self.a_step("module:a", 1, "done"), self.a_step("module:b", 2, "skipped"))

        first = state.first_to_run()
        assert first is not None
        assert first.id == "module:b"
        assert finished.first_to_run() is None

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            (["done", "done"], True),
            (["done", "skipped"], True),
            (["skipped"], True),
            (["done", "pending"], False),
            (["done", "running"], False),
            (["failed", "done"], False),
        ],
    )
    def test_is_complete_holds_only_when_every_step_is_finished(self, states: List[str], expected: bool) -> None:
        state = self.a_state(
            *[self.a_step(f"module:s{index}", index, name) for index, name in enumerate(states, start=1)]
        )

        assert state.is_complete() is expected
