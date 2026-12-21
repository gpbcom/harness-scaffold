from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind

KINDS = [("CONTEXT", "context"), ("RULE", "rule")]


class TestEnums:
    @pytest.mark.parametrize(("name", "value"), KINDS)
    def test_each_instruction_kind_has_its_value(self, name: str, value: str) -> None:
        assert InstructionKind[name].value == value
        assert InstructionKind(value) is InstructionKind[name]

    def test_the_enum_holds_exactly_the_pinned_members(self) -> None:
        assert len(InstructionKind) == len(KINDS)

    def test_every_value_is_unique_kebab_case(self) -> None:
        values = [member.value for member in InstructionKind]

        assert len(set(values)) == len(values)
        assert all("_" not in value and value == value.lower() for value in values)

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="storage-engine"):
            InstructionKind("storage-engine")
