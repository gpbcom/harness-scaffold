from __future__ import annotations

# Standard library imports
from logging import ERROR
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepKindUnknown
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.engine.orchestrator.pack.kind.registry import StepKindRegistry
from hscaffold.model.engine.orchestrator.pack.enums import StepKind

KINDS_IN_ORDER: List[StepKind] = [
    StepKind.RUN_AGENT,
    StepKind.RUN_COMMAND,
    StepKind.INTEGRATE_HANDOFFS,
    StepKind.RUN_GATE,
    StepKind.STOP_FOR_PERSON,
    StepKind.COMMIT_AND_PUBLISH,
]
VALUES: List[str] = [
    "run-agent",
    "run-command",
    "integrate-handoffs",
    "run-gate",
    "stop-for-person",
    "commit-and-publish",
]


class TestStepKindRegistry:
    def test_the_step_kinds_are_the_six_kinds_in_their_order(self) -> None:
        kinds = StepKindRegistry().step_kinds()
        assert kinds == KINDS_IN_ORDER
        assert kinds == list(StepKindRegistry.KINDS)
        assert [kind.value for kind in kinds] == VALUES

    def test_changing_the_returned_list_leaves_the_next_call_unchanged(self) -> None:
        registry = StepKindRegistry()
        first = registry.step_kinds()
        first.clear()
        assert registry.step_kinds() == KINDS_IN_ORDER
        assert registry.step_kinds() is not registry.step_kinds()

    @pytest.mark.parametrize(("name", "kind"), list(zip(VALUES, KINDS_IN_ORDER, strict=True)))
    def test_a_known_value_is_required_as_its_member(self, name: str, kind: StepKind) -> None:
        assert StepKindRegistry().require(name) is kind

    def test_an_unknown_kind_is_refused_with_its_name_and_every_known_value(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        with pytest.raises(SEWorkflowPackStepKindUnknown) as caught:
            StepKindRegistry().require("deploy")
        message = str(caught.value)
        assert "'deploy'" in message
        for value in VALUES:
            assert value in message
        assert any(record.levelno == ERROR for record in caplog.records)

    def test_a_performer_without_perform_cannot_be_created(self) -> None:
        class SilentPerformer(StepPerformer):
            pass

        with pytest.raises(TypeError, match="perform"):
            SilentPerformer()  # type: ignore[abstract]
