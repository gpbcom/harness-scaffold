from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.exception import (
    SEInvalidManagedFileException,
    SEManagedFileInvalidKind,
    SEManagedFileInvalidLayers,
    SEManagedFileInvalidOverride,
    SEManagedFileInvalidPath,
    SEManagedFileInvalidTemplate,
    SEManagedFileInvalidTool,
)
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.override.layer.exception import SEInvalidOverrideLayerException
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer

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
        assert managed.layers is None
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

    def test_a_file_without_layers_is_dumped_as_before(self, values: Values) -> None:
        managed = ManagedFile.model_validate(values)
        expected = {**values, "override": None}
        assert managed.model_dump() == expected
        assert managed.model_dump(mode="json") == expected

    def test_none_for_layers_stays_none_and_is_left_out(self, values: Values) -> None:
        managed = ManagedFile.model_validate({**values, "layers": None})
        assert managed.layers is None
        assert "layers" not in managed.model_dump(mode="json")

    def test_a_list_of_layers_survives_a_round_trip(self, values: Values) -> None:
        layers = [
            {"path": "company/planner.md", "hash": "sha256:" + "a" * 64},
            {"path": "custom/planner.md", "hash": "sha256:" + "b" * 64},
        ]
        managed = ManagedFile.model_validate({**values, "layers": layers})
        assert managed.layers == [OverrideLayer.model_validate(layer) for layer in layers]
        dumped = managed.model_dump(mode="json")
        assert dumped["layers"] == layers
        assert ManagedFile.model_validate(dumped) == managed

    def test_an_override_layer_is_accepted_as_it_is(self, values: Values) -> None:
        layer = OverrideLayer(path="custom/planner.md", hash="sha256:" + "a" * 64)
        assert ManagedFile.model_validate({**values, "layers": [layer]}).layers == [layer]

    @pytest.mark.parametrize("value", ["custom/planner.md", 7, True, {"path": "a.md"}, [1], [None], ["a.md"]])
    def test_bad_layers_are_refused(self, values: Values, value: JsonValue) -> None:
        with pytest.raises(SEManagedFileInvalidLayers):
            ManagedFile.model_validate({**values, "layers": value})

    def test_a_layer_that_leaves_the_scope_root_is_refused(self, values: Values) -> None:
        layer = {"path": "../a.md", "hash": "sha256:" + "a" * 64}
        with pytest.raises((SEManagedFileInvalidLayers, SEInvalidOverrideLayerException)):
            ManagedFile.model_validate({**values, "layers": [layer]})
