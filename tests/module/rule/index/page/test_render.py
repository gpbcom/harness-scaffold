from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.module.rule.index.page.page import RulePageFile


class TestRuleDefinitionRender:
    FULL: Dict[str, JsonValue] = {
        "id": "RULE-1",
        "scope": {"paths": ["src/**"], "languages": ["python"]},
        "severity": "warning",
        "examples": {"broken": "examples/RULE-1/broken.py", "clean": "examples/RULE-1/clean.py"},
        "enforcers": [
            {
                "kind": "command",
                "what": "The linter passes.",
                "command": {"line": "ruff check {file}", "output": "line", "file-pattern": "^(?P<file>.+):\\d+"},
            },
            {"kind": "pattern", "what": "No print.", "pattern": {"expression": "print\\(", "presence": "forbidden"}},
            {"kind": "review", "path": "docs/r.md", "what": "Une revue, très lue."},
            {
                "kind": "test",
                "path": "tests/test_a.py",
                "what": "A test.",
                "command": {"line": "pytest {file}", "output": "json", "file-key": "path"},
            },
        ],
    }

    @staticmethod
    def definition(data: Dict[str, JsonValue]) -> RuleDefinition:
        return RuleDefinition.model_validate(data)

    def rendered(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        loaded = yaml.safe_load(RulePageFile().render_definition(self.definition(data)))
        assert isinstance(loaded, dict)
        return loaded

    def test_the_text_ends_with_one_line_end(self) -> None:
        text = RulePageFile().render_definition(self.definition(self.FULL))

        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    def test_the_keys_come_in_the_order_of_the_rule_file(self) -> None:
        assert list(self.rendered(self.FULL)) == ["id", "scope", "severity", "examples", "enforcers"]

    def test_the_text_holds_its_keys_in_order_too(self) -> None:
        text = RulePageFile().render_definition(self.definition(self.FULL))
        tops = [line.split(":")[0] for line in text.splitlines() if line and not line.startswith((" ", "-"))]

        assert tops == ["id", "scope", "severity", "examples", "enforcers"]

    def test_the_scope_and_the_examples_name_their_keys_in_order(self) -> None:
        loaded = self.rendered(self.FULL)

        assert isinstance(loaded["scope"], dict)
        assert isinstance(loaded["examples"], dict)
        assert list(loaded["scope"]) == ["paths", "languages"]
        assert list(loaded["examples"]) == ["broken", "clean"]

    def test_an_enforcer_without_path_or_command_or_pattern_leaves_them_out(self) -> None:
        data: Dict[str, JsonValue] = {**self.FULL, "enforcers": [{"kind": "agent", "path": "a.md", "what": "Reads."}]}
        enforcers = self.rendered(data)["enforcers"]

        assert isinstance(enforcers, list)
        assert isinstance(enforcers[0], dict)
        assert list(enforcers[0]) == ["kind", "path", "what"]

    def test_an_enforcer_with_no_path_leaves_the_path_out(self) -> None:
        enforcers = self.rendered(self.FULL)["enforcers"]

        assert isinstance(enforcers, list)
        assert isinstance(enforcers[1], dict)
        assert list(enforcers[1]) == ["kind", "what", "pattern"]

    def test_an_enforcer_keeps_its_keys_in_order(self) -> None:
        enforcers = self.rendered(self.FULL)["enforcers"]

        assert isinstance(enforcers, list)
        assert isinstance(enforcers[0], dict)
        assert list(enforcers[0]) == ["kind", "what", "command"]
        assert isinstance(enforcers[3], dict)
        assert list(enforcers[3]) == ["kind", "path", "what", "command"]

    def test_a_command_is_written_with_kebab_case_keys_and_no_none(self) -> None:
        enforcers = self.rendered(self.FULL)["enforcers"]

        assert isinstance(enforcers, list)
        assert isinstance(enforcers[0], dict)
        assert isinstance(enforcers[3], dict)
        assert isinstance(enforcers[0]["command"], dict)
        assert list(enforcers[0]["command"]) == ["line", "output", "file-pattern"]
        assert isinstance(enforcers[3]["command"], dict)
        assert list(enforcers[3]["command"]) == ["line", "output", "file-key"]

    def test_a_pattern_is_written_with_its_three_keys(self) -> None:
        enforcers = self.rendered(self.FULL)["enforcers"]

        assert isinstance(enforcers, list)
        assert isinstance(enforcers[1], dict)
        assert isinstance(enforcers[1]["pattern"], dict)
        assert list(enforcers[1]["pattern"]) == ["expression", "presence", "target"]

    def test_non_ascii_text_is_kept_as_it_is(self) -> None:
        assert "Une revue, très lue." in RulePageFile().render_definition(self.definition(self.FULL))

    @pytest.mark.parametrize("keep", [[2], [1, 2], [0, 1, 2, 3]])
    def test_the_text_written_and_read_gives_an_equal_definition(self, tmp_path: Path, keep: List[int]) -> None:
        enforcers = self.FULL["enforcers"]
        assert isinstance(enforcers, list)
        data: Dict[str, JsonValue] = {**self.FULL, "enforcers": [enforcers[index] for index in keep]}
        definition = self.definition(data)
        pages = RulePageFile()
        path = tmp_path / "RULE-1.yaml"
        path.write_text(pages.render_definition(definition), encoding="utf-8")

        assert pages.read_definition(path) == definition

    def test_the_same_definition_gives_the_same_text(self) -> None:
        definition = self.definition(self.FULL)

        assert RulePageFile().render_definition(definition) == RulePageFile().render_definition(definition)
