from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.exceptions import (
    SEInvalidManagedFileException,
    SEManagedFileInvalidKind,
    SEManagedFileInvalidOverride,
    SEManagedFileInvalidPath,
    SEManagedFileInvalidTemplate,
    SEManagedFileInvalidTool,
)
from hscaffold.models.managed.managed_files.managed_file import ManagedFile

Values = Dict[str, Union[str, int, bool, None]]


class TestManagedFile:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "path": ".claude/agents/planner.md",
            "tool": "claude-code",
            "kind": "agent",
            "template": "agents/planner.md.j2",
        }

    def test_defaults(self, values: Values) -> None:
        managed = ManagedFile.model_validate(values)
        assert managed.override is None
        for field in ("path", "tool", "kind", "template"):
            assert ManagedFile.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        managed = ManagedFile.model_validate(
            {
                "path": ".claude/agents/planner.md",
                "tool": "claude-code",
                "kind": "agent",
                "template": "agents/planner.md.j2",
                "override": "custom/planner.md",
            }
        )
        assert managed.path == ".claude/agents/planner.md"
        assert managed.tool == "claude-code"
        assert managed.kind is ManagedFileKind.AGENT
        assert managed.template == "agents/planner.md.j2"
        assert managed.override == "custom/planner.md"

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["override"] = None
        assert ManagedFile.model_validate(values).override is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("path", SEManagedFileInvalidPath),
            ("tool", SEManagedFileInvalidTool),
            ("kind", SEManagedFileInvalidKind),
            ("template", SEManagedFileInvalidTemplate),
        ],
    )
    def test_none_for_a_required_field_is_refused(
        self, values: Values, field: str, exception: Type[SEInvalidManagedFileException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            ManagedFile.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "../x", SEManagedFileInvalidPath),
            ("path", "a/../x", SEManagedFileInvalidPath),
            ("path", "/etc/x", SEManagedFileInvalidPath),
            ("path", "a\\b", SEManagedFileInvalidPath),
            ("path", "C:/x", SEManagedFileInvalidPath),
            ("path", "a//b", SEManagedFileInvalidPath),
            ("path", "a/./b", SEManagedFileInvalidPath),
            ("path", "", SEManagedFileInvalidPath),
            ("path", "   ", SEManagedFileInvalidPath),
            ("path", True, SEManagedFileInvalidPath),
            ("path", 7, SEManagedFileInvalidPath),
            ("tool", "", SEManagedFileInvalidTool),
            ("tool", "   ", SEManagedFileInvalidTool),
            ("tool", True, SEManagedFileInvalidTool),
            ("tool", 7, SEManagedFileInvalidTool),
            ("kind", "storage", SEManagedFileInvalidKind),
            ("kind", "", SEManagedFileInvalidKind),
            ("kind", True, SEManagedFileInvalidKind),
            ("kind", 7, SEManagedFileInvalidKind),
            ("template", "", SEManagedFileInvalidTemplate),
            ("template", "   ", SEManagedFileInvalidTemplate),
            ("template", True, SEManagedFileInvalidTemplate),
            ("template", 7, SEManagedFileInvalidTemplate),
            ("override", "../x", SEManagedFileInvalidOverride),
            ("override", "/etc/x", SEManagedFileInvalidOverride),
            ("override", "a\\b", SEManagedFileInvalidOverride),
            ("override", "C:/x", SEManagedFileInvalidOverride),
            ("override", "", SEManagedFileInvalidOverride),
            ("override", True, SEManagedFileInvalidOverride),
            ("override", 7, SEManagedFileInvalidOverride),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidManagedFileException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ManagedFile.model_validate(values)

    def test_the_error_names_the_field_and_the_value(self, values: Values) -> None:
        values["path"] = "../x"
        with pytest.raises(SEManagedFileInvalidPath) as caught:
            ManagedFile.model_validate(values)
        assert caught.value.cause == "Invalid path: '../x'."
        assert caught.value.action.startswith("Must be")

    def test_strings_are_stripped(self) -> None:
        managed = ManagedFile.model_validate(
            {
                "path": "  a/b.md ",
                "tool": " claude-code ",
                "kind": " agent ",
                "template": " t.j2 ",
                "override": " c/d.md ",
            }
        )
        assert managed.path == "a/b.md"
        assert managed.tool == "claude-code"
        assert managed.kind is ManagedFileKind.AGENT
        assert managed.template == "t.j2"
        assert managed.override == "c/d.md"

    def test_a_kind_value_string_becomes_the_member(self, values: Values) -> None:
        values["kind"] = "skill"
        assert ManagedFile.model_validate(values).kind is ManagedFileKind.SKILL

    def test_a_kind_member_is_accepted(self, values: Values) -> None:
        values["kind"] = ManagedFileKind.HOOK
        assert ManagedFile.model_validate(values).kind is ManagedFileKind.HOOK

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ManagedFile.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["override"] = "custom/planner.md"
        managed = ManagedFile.model_validate(values)
        assert ManagedFile.model_validate(managed.model_dump(mode="json")) == managed
