from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens, StepKind


class TestEnums:
    def test_the_step_kinds_are_exactly_the_six_of_the_engine_in_order(self) -> None:
        assert [(kind.name, kind.value) for kind in StepKind] == [
            ("RUN_AGENT", "run-agent"),
            ("RUN_COMMAND", "run-command"),
            ("INTEGRATE_HANDOFFS", "integrate-handoffs"),
            ("RUN_GATE", "run-gate"),
            ("STOP_FOR_PERSON", "stop-for-person"),
            ("COMMIT_AND_PUBLISH", "commit-and-publish"),
        ]

    @pytest.mark.parametrize("kind", list(StepKind))
    def test_every_value_is_kebab_case(self, kind: StepKind) -> None:
        assert "_" not in kind.value
        assert kind.value == kind.value.lower()

    def test_the_review_lenses_are_exactly_the_five_of_a_review_in_order(self) -> None:
        assert [(lens.name, lens.value) for lens in ReviewLens] == [
            ("SPECIFICATIONS", "specifications"),
            ("TESTS", "tests"),
            ("SECURITY", "security"),
            ("PERFORMANCE", "performance"),
            ("READABILITY", "readability"),
        ]

    @pytest.mark.parametrize("value", [member.value for member in ReviewLens])
    def test_every_review_lens_value_is_kebab_case(self, value: str) -> None:
        assert "_" not in value
        assert value == value.lower()
