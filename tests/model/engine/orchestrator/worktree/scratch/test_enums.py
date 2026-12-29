from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind


class TestEnums:
    def test_the_scratch_kinds_are_the_three_kinds_of_area(self) -> None:
        assert set(ScratchKind) == {ScratchKind.EMPTY, ScratchKind.IN_PLACE, ScratchKind.WORKTREE}

    @pytest.mark.parametrize(
        ("kind", "value"),
        [
            (ScratchKind.EMPTY, "empty"),
            (ScratchKind.IN_PLACE, "in-place"),
            (ScratchKind.WORKTREE, "worktree"),
        ],
    )
    def test_each_scratch_kind_has_a_kebab_case_value(self, kind: ScratchKind, value: str) -> None:
        assert kind.value == value
        assert ScratchKind(value) is kind

    def test_the_scratch_kind_values_are_unique(self) -> None:
        values = [member.value for member in ScratchKind.__members__.values()]

        assert len(values) == len(set(values))
