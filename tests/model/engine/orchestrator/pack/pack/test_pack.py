from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.exception import (
    SEInvalidWorkflowPackException,
    SEWorkflowPackDuplicateStep,
    SEWorkflowPackInvalidEngine,
    SEWorkflowPackInvalidName,
    SEWorkflowPackInvalidSteps,
    SEWorkflowPackInvalidVersion,
    SEWorkflowPackRemovesControl,
)
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.pack.step.exception import SEWorkflowStepInvalidKind
from hscaffold.model.extension.registry.source.range.range import EngineRange
from tests.model.engine.orchestrator.pack.pack.helpers import default_pack, smallest_pack, smallest_steps


class TestWorkflowPack:
    @pytest.mark.parametrize("field", ["name", "version", "engine", "steps"])
    def test_defaults(self, field: str) -> None:
        data = smallest_pack()
        del data[field]

        assert WorkflowPack.NAME_PATTERN == r"[a-z0-9]+(-[a-z0-9]+)*"
        assert WorkflowPack.VERSION_PATTERN == r"\d+(\.\d+)*"
        with pytest.raises(ValidationError):
            WorkflowPack.model_validate(data)

    def test_full_valid_construction(self) -> None:
        pack = WorkflowPack.model_validate(default_pack())

        assert (pack.name, pack.version, pack.engine) == ("default", "1", ">=0.1")
        assert [step.name for step in pack.steps] == [
            "plan",
            "plan-approval",
            "start-gate",
            "waves",
            "integrate",
            "done-check",
            "review",
            "explain",
            "code-review",
            "finish",
        ]
        assert pack.steps[0].max_turns == 40
        assert pack.steps[3].max_agents == 8

    @pytest.mark.parametrize(
        ("field", "error"),
        [
            ("name", SEWorkflowPackInvalidName),
            ("version", SEWorkflowPackInvalidVersion),
            ("engine", SEWorkflowPackInvalidEngine),
            ("steps", SEWorkflowPackInvalidSteps),
        ],
    )
    def test_none_becomes_the_default(self, field: str, error: Type[SEInvalidWorkflowPackException]) -> None:
        with pytest.raises(error):
            WorkflowPack.model_validate({**smallest_pack(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("name", "", SEWorkflowPackInvalidName),
            ("name", "   ", SEWorkflowPackInvalidName),
            ("name", "Default", SEWorkflowPackInvalidName),
            ("name", "two words", SEWorkflowPackInvalidName),
            ("name", "under_score", SEWorkflowPackInvalidName),
            ("name", "-tiny", SEWorkflowPackInvalidName),
            ("name", "tiny-", SEWorkflowPackInvalidName),
            ("name", 5, SEWorkflowPackInvalidName),
            ("version", "", SEWorkflowPackInvalidVersion),
            ("version", "v1", SEWorkflowPackInvalidVersion),
            ("version", "1.", SEWorkflowPackInvalidVersion),
            ("version", "1.x", SEWorkflowPackInvalidVersion),
            ("version", 1, SEWorkflowPackInvalidVersion),
            ("version", 1.0, SEWorkflowPackInvalidVersion),
            ("version", True, SEWorkflowPackInvalidVersion),
            ("steps", [], SEWorkflowPackInvalidSteps),
            ("steps", {}, SEWorkflowPackInvalidSteps),
            ("steps", "checks", SEWorkflowPackInvalidSteps),
            ("steps", 5, SEWorkflowPackInvalidSteps),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, error: Type[SEInvalidWorkflowPackException]
    ) -> None:
        with pytest.raises(error):
            WorkflowPack.model_validate({**smallest_pack(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            WorkflowPack.model_validate({**smallest_pack(), "colour": "red"})

    def test_round_trip(self) -> None:
        pack = WorkflowPack.model_validate(default_pack())

        dumped: Dict[str, JsonValue] = pack.model_dump(mode="json")

        assert set(dumped) == {"name", "version", "engine", "steps"}
        assert '"max-turns": 40' in pack.model_dump_json(indent=1)
        assert WorkflowPack.model_validate(dumped) == pack

    @pytest.mark.parametrize("value", [5, True, "", "~0.1", ">=0.1,~0.2", "0.1"])
    def test_an_engine_range_that_is_not_one_is_refused_and_quoted(self, value: JsonValue) -> None:
        with pytest.raises(SEWorkflowPackInvalidEngine) as raised:
            WorkflowPack.model_validate({**smallest_pack(), "engine": value})

        assert repr(value) in str(raised.value)

    def test_the_engine_range_is_normalised_and_read(self) -> None:
        pack = WorkflowPack.model_validate({**smallest_pack(), "engine": " >= 0.1 , < 1 "})

        assert pack.engine == ">=0.1,<1"
        assert isinstance(pack.engine_range(), EngineRange)
        assert pack.engine_range().contains("0.1.0")

    def test_the_name_and_version_are_stripped(self) -> None:
        pack = WorkflowPack.model_validate({**smallest_pack(), "name": " tiny ", "version": " 1.2.3 "})

        assert (pack.name, pack.version) == ("tiny", "1.2.3")

    def test_the_kinds_of_the_steps_are_given_in_order(self) -> None:
        pack = WorkflowPack.model_validate(smallest_pack())

        assert pack.kinds() == [StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH]

    def test_two_steps_with_the_same_name_are_refused(self) -> None:
        data = smallest_pack()
        data["steps"] = [{"name": "checks", "kind": "run-gate"}, *smallest_steps()]

        with pytest.raises(SEWorkflowPackDuplicateStep) as raised:
            WorkflowPack.model_validate(data)

        assert "checks" in str(raised.value)

    def test_the_error_of_a_step_is_left_as_it_is(self) -> None:
        data = smallest_pack()
        data["steps"] = [{"name": "checks", "kind": "approve"}]

        with pytest.raises(SEWorkflowStepInvalidKind):
            WorkflowPack.model_validate(data)

    def test_a_pack_cannot_be_changed_after_construction(self) -> None:
        pack = WorkflowPack.model_validate(smallest_pack())

        with pytest.raises(ValidationError):
            pack.name = "other"

    @pytest.mark.parametrize(
        "error",
        [
            SEWorkflowPackDuplicateStep,
            SEWorkflowPackInvalidEngine,
            SEWorkflowPackInvalidName,
            SEWorkflowPackInvalidSteps,
            SEWorkflowPackInvalidVersion,
            SEWorkflowPackRemovesControl,
        ],
    )
    def test_each_exception_is_an_invalid_model_exception(self, error: Type[SEInvalidWorkflowPackException]) -> None:
        assert issubclass(error, SEInvalidWorkflowPackException)
        assert issubclass(SEInvalidWorkflowPackException, SEInvalidModelException)
