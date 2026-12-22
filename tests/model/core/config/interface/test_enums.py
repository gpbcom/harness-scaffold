from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind


class TestEnums:
    def test_interface_kind_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in InterfaceKind] == [
            ("DESKTOP", "desktop"),
            ("MOBILE", "mobile"),
            ("WEB", "web"),
        ]

    def test_interface_kind_is_a_str_enum(self) -> None:
        assert issubclass(InterfaceKind, StrEnum)

    def test_interface_kind_values_are_unique(self) -> None:
        values = [member.value for member in InterfaceKind]
        assert len(values) == len(set(values))

    def test_interface_engine_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in InterfaceEngine] == [
            ("BROWSER", "browser"),
            ("ELECTRON", "electron"),
            ("NATIVE", "native"),
            ("TAURI", "tauri"),
        ]

    def test_interface_engine_is_a_str_enum(self) -> None:
        assert issubclass(InterfaceEngine, StrEnum)

    def test_interface_engine_values_are_unique(self) -> None:
        values = [member.value for member in InterfaceEngine]
        assert len(values) == len(set(values))
