from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override


def extend(path: str, content: str) -> Override:
    return Override(path=path, mode=OverrideMode.EXTEND, content=content)


class TestOverrideFolderStructured:
    def test_json_extend_merges_nested_objects_key_by_key(self, merge: OverrideFolder) -> None:
        generated = '{"a": {"x": 1, "y": 2}, "b": 1}'
        result = merge.merge_override(generated, extend("c.json", '{"a": {"y": 3, "z": 4}}'))
        assert json.loads(result) == {"a": {"x": 1, "y": 3, "z": 4}, "b": 1}

    def test_json_extend_appends_lists(self, merge: OverrideFolder) -> None:
        result = merge.merge_override('{"l": [1, 2]}', extend("c.json", '{"l": [3]}'))
        assert json.loads(result) == {"l": [1, 2, 3]}

    def test_json_extend_lets_the_override_scalar_replace(self, merge: OverrideFolder) -> None:
        result = merge.merge_override('{"a": 1, "b": {"c": 1}}', extend("c.json", '{"a": 2, "b": 5}'))
        assert json.loads(result) == {"a": 2, "b": 5}

    def test_json_extend_keeps_the_generated_order_with_new_keys_after(self, merge: OverrideFolder) -> None:
        result = merge.merge_override('{"z": 1, "a": 2}', extend("c.json", '{"n": 3, "a": 9, "b": 4}'))
        assert list(json.loads(result)) == ["z", "a", "n", "b"]

    def test_json_extend_dumps_with_indent_two_and_a_final_line_feed(self, merge: OverrideFolder) -> None:
        result = merge.merge_override('{"a": 1}', extend("c.json", '{"b": "caf\u00e9"}'))
        assert result == '{\n  "a": 1,\n  "b": "caf\u00e9"\n}\n'

    def test_yaml_extend_does_the_same_merge(self, merge: OverrideFolder) -> None:
        generated = "z: 1\na:\n  x: 1\n  y: 2\nl:\n  - 1\n"
        override = "a:\n  y: 3\n  w: 4\nl:\n  - 2\nn: 5\n"
        result = merge.merge_override(generated, extend("c.yaml", override))
        assert result == "z: 1\na:\n  x: 1\n  y: 3\n  w: 4\nl:\n- 1\n- 2\nn: 5\n"

    @pytest.mark.parametrize(
        ("generated", "override", "expected"),
        [
            ("", "a: 1\n", "a: 1\n"),
            ("a: 1\n", "", "a: 1\n"),
            ("", "", "{}\n"),
        ],
    )
    def test_an_empty_yaml_document_counts_as_an_empty_mapping(
        self, merge: OverrideFolder, generated: str, override: str, expected: str
    ) -> None:
        assert merge.merge_override(generated, extend("c.yml", override)) == expected

    def test_yaml_extend_keeps_non_ascii_characters(self, merge: OverrideFolder) -> None:
        assert merge.merge_override("a: 1\n", extend("c.yaml", "b: caf\u00e9\n")) == "a: 1\nb: caf\u00e9\n"

    @pytest.mark.parametrize(
        ("path", "content"),
        [("c.json", '{"a": 1}'), ("c.yaml", "a: 1\n"), ("c.yml", "a:\n  - 1\n")],
    )
    def test_replace_on_a_structured_target_returns_the_content_once_it_parses(
        self, merge: OverrideFolder, path: str, content: str
    ) -> None:
        override = Override(path=path, mode=OverrideMode.REPLACE, content=content)
        assert merge.merge_override("{}", override) == content

    @pytest.mark.parametrize(
        ("path", "content", "phrase"),
        [
            ("c.json", "{not json", "is not valid JSON"),
            ("c.yaml", "a: [1\n", "is not valid YAML"),
            ("c.yml", "a: b: c\n", "is not valid YAML"),
        ],
    )
    def test_replace_with_an_invalid_document_is_refused(
        self, merge: OverrideFolder, path: str, content: str, phrase: str
    ) -> None:
        override = Override(path=path, mode=OverrideMode.REPLACE, content=content)
        with pytest.raises(SEOverrideInvalid) as raised:
            merge.merge_override("{}", override)
        assert path in raised.value.cause
        assert phrase in raised.value.cause

    @pytest.mark.parametrize(
        ("path", "generated", "content", "phrase"),
        [
            ("c.json", '{"a": 1}', "{broken", "is not valid JSON"),
            ("c.json", "{broken", '{"a": 1}', "is not valid JSON"),
            ("c.yaml", "a: 1\n", "a: [1\n", "is not valid YAML"),
            ("c.yaml", "a: [1\n", "a: 1\n", "is not valid YAML"),
        ],
    )
    def test_extend_with_an_invalid_document_on_either_side_is_refused(
        self, merge: OverrideFolder, path: str, generated: str, content: str, phrase: str
    ) -> None:
        with pytest.raises(SEOverrideInvalid) as raised:
            merge.merge_override(generated, extend(path, content))
        assert path in raised.value.cause
        assert phrase in raised.value.cause

    @pytest.mark.parametrize(
        ("path", "generated", "content"),
        [
            ("c.json", "[1]", '{"a": 1}'),
            ("c.json", '{"a": 1}', "[1]"),
            ("c.json", '{"a": 1}', "3"),
            ("c.yaml", "- 1\n", "a: 1\n"),
            ("c.yaml", "a: 1\n", "- 1\n"),
            ("c.yml", "a: 1\n", "text\n"),
        ],
    )
    def test_extend_with_a_root_that_is_not_a_mapping_is_refused(
        self, merge: OverrideFolder, path: str, generated: str, content: str
    ) -> None:
        with pytest.raises(SEOverrideInvalid) as raised:
            merge.merge_override(generated, extend(path, content))
        assert path in raised.value.cause
        assert "must be a mapping to extend" in raised.value.cause

    def test_the_inputs_are_not_mutated(self, merge: OverrideFolder) -> None:
        generated = '{"a": {"x": 1}, "l": [1]}'
        override = extend("c.json", '{"a": {"y": 2}, "l": [2]}')
        before = override.model_dump()
        merge.merge_override(generated, override)
        assert generated == '{"a": {"x": 1}, "l": [1]}'
        assert override.model_dump() == before

    @pytest.mark.parametrize(
        ("path", "generated", "content"),
        [("c.json", '{"a": [1], "b": 1}', '{"a": [2]}'), ("c.yaml", "a:\n- 1\nb: 1\n", "a:\n- 2\n")],
    )
    def test_the_same_inputs_give_the_same_bytes_twice(
        self, merge: OverrideFolder, path: str, generated: str, content: str
    ) -> None:
        first = merge.merge_override(generated, extend(path, content))
        second = OverrideFolder(Path(".")).merge_override(generated, extend(path, content))
        assert first == second
