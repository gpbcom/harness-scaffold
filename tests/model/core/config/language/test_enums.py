from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.language.enums import LanguageCommand


class TestEnums:
    def test_language_command_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in LanguageCommand] == [
            ("INSTALL", "install"),
            ("FORMAT", "format"),
            ("LINT", "lint"),
            ("TYPECHECK", "typecheck"),
            ("TEST", "test"),
        ]

    def test_language_command_is_a_str_enum(self) -> None:
        assert issubclass(LanguageCommand, StrEnum)

    def test_language_command_values_are_unique(self) -> None:
        values = [member.value for member in LanguageCommand]
        assert len(values) == len(set(values))
