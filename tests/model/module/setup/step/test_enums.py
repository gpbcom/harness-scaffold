from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.setup.step.enums import SetupStepKind, SetupStepState


class TestEnums:
    def test_the_kinds_have_their_values(self) -> None:
        assert SetupStepKind.CI.value == "ci"
        assert SetupStepKind.GIT_INIT.value == "git-init"
        assert SetupStepKind.HARNESS.value == "harness"
        assert SetupStepKind.MODULE.value == "module"
        assert SetupStepKind.SKELETON.value == "skeleton"
        assert SetupStepKind.VERIFY.value == "verify"

    def test_the_states_have_their_values(self) -> None:
        assert SetupStepState.DONE.value == "done"
        assert SetupStepState.FAILED.value == "failed"
        assert SetupStepState.PENDING.value == "pending"
        assert SetupStepState.RUNNING.value == "running"
        assert SetupStepState.SKIPPED.value == "skipped"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [kind.name for kind in SetupStepKind] == ["CI", "GIT_INIT", "HARNESS", "MODULE", "SKELETON", "VERIFY"]
        assert [state.name for state in SetupStepState] == ["DONE", "FAILED", "PENDING", "RUNNING", "SKIPPED"]

    @pytest.mark.parametrize("enum", [SetupStepKind, SetupStepState])
    def test_the_members_are_sorted_by_name(self, enum: Union[Type[SetupStepKind], Type[SetupStepState]]) -> None:
        names: List[str] = [member.name for member in enum]
        assert names == sorted(names)

    @pytest.mark.parametrize("enum", [SetupStepKind, SetupStepState])
    def test_no_value_holds_an_underscore(self, enum: Union[Type[SetupStepKind], Type[SetupStepState]]) -> None:
        assert all("_" not in member.value for member in enum)

    def test_a_kind_value_finds_its_member(self) -> None:
        assert SetupStepKind("git-init") is SetupStepKind.GIT_INIT

    def test_a_state_value_finds_its_member(self) -> None:
        assert SetupStepState("skipped") is SetupStepState.SKIPPED

    @pytest.mark.parametrize("enum", [SetupStepKind, SetupStepState])
    def test_an_unknown_value_is_refused(self, enum: Union[Type[SetupStepKind], Type[SetupStepState]]) -> None:
        with pytest.raises(ValueError, match="git_init"):
            enum("git_init")
