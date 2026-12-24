from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.skill.command.enums import CommandKind


class TestEnums:
    def test_the_command_kind_is_a_string_enum(self) -> None:
        assert issubclass(CommandKind, StrEnum)

    def test_the_command_kind_has_exactly_its_two_members(self) -> None:
        assert [kind.name for kind in CommandKind] == ["PERSON", "TERMINAL"]

    @pytest.mark.parametrize(("member", "value"), [(CommandKind.PERSON, "person"), (CommandKind.TERMINAL, "terminal")])
    def test_each_command_kind_has_its_value(self, member: CommandKind, value: str) -> None:
        assert member.value == value
        assert CommandKind(value) is member

    def test_an_unknown_command_kind_is_refused(self) -> None:
        with pytest.raises(ValueError, match="robot"):
            CommandKind("robot")
