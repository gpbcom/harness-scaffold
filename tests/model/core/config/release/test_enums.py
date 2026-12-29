from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.release.enums import ArtefactKind


class TestEnums:
    def test_artefact_kind_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in ArtefactKind] == [
            ("ARCHIVE", "archive"),
            ("BINARY", "binary"),
            ("IMAGE", "image"),
            ("PACKAGE", "package"),
        ]

    def test_artefact_kind_is_a_str_enum(self) -> None:
        assert issubclass(ArtefactKind, StrEnum)

    def test_artefact_kind_values_are_kebab_case_and_unique(self) -> None:
        values = [member.value for member in ArtefactKind]

        assert all(value == value.lower() and "_" not in value for value in values)
        assert len(values) == len(set(values))
