from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile


class TestRegistryKinds:
    @staticmethod
    def registry(enforcers: List[Dict[str, JsonValue]]) -> EnforcementRegistry:
        parsed = [Enforcer.model_validate(item) for item in enforcers]
        return EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=parsed)])

    @staticmethod
    def items(text: str) -> List[Dict[str, JsonValue]]:
        loaded = json.loads(text)
        return loaded["rules"]["RULE-1"]  # type: ignore[no-any-return]

    def test_an_enforcer_with_neither_keeps_its_three_keys(self) -> None:
        registry = self.registry([{"kind": "test", "path": "tests/a.py", "what": "a is checked"}])

        items = self.items(EnforcementRegistryFile().render(registry))

        assert list(items[0]) == ["kind", "path", "what"]

    def test_the_text_of_an_enforcer_with_neither_is_the_text_of_today(self) -> None:
        registry = self.registry([{"kind": "test", "path": "tests/a.py", "what": "a is checked"}])
        wanted = {"rules": {"RULE-1": [{"kind": "test", "path": "tests/a.py", "what": "a is checked"}]}}

        assert EnforcementRegistryFile().render(registry) == json.dumps(wanted, indent=2, ensure_ascii=False) + "\n"

    def test_a_command_follows_the_what_with_kebab_case_keys_and_no_none(self) -> None:
        registry = self.registry(
            [
                {
                    "kind": "command",
                    "what": "Lint.",
                    "command": {"line": "ruff check {file}", "output": "line", "file-pattern": "^(?P<file>.+):"},
                }
            ]
        )

        items = self.items(EnforcementRegistryFile().render(registry))

        assert list(items[0]) == ["kind", "path", "what", "command"]
        assert items[0]["command"] == {
            "line": "ruff check {file}",
            "output": "line",
            "file-pattern": "^(?P<file>.+):",
        }

    def test_a_pattern_follows_the_what_with_its_three_keys(self) -> None:
        registry = self.registry(
            [{"kind": "pattern", "what": "No print.", "pattern": {"expression": "print\\(", "presence": "required"}}]
        )

        items = self.items(EnforcementRegistryFile().render(registry))

        assert list(items[0]) == ["kind", "path", "what", "pattern"]
        assert items[0]["pattern"] == {"expression": "print\\(", "presence": "required", "target": "text"}

    def test_a_json_command_names_its_file_key(self) -> None:
        registry = self.registry(
            [
                {
                    "kind": "test",
                    "path": "tests/a.py",
                    "what": "a is checked",
                    "command": {"line": "pytest {file}", "output": "json", "file-key": "path"},
                }
            ]
        )

        items = self.items(EnforcementRegistryFile().render(registry))

        command = items[0]["command"]
        assert isinstance(command, dict)
        assert list(command) == ["line", "output", "file-key"]

    def test_a_saved_registry_with_a_command_a_pattern_and_a_test_command_loads_equal(self, tmp_path: Path) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(
                    rule_id="RULE-1",
                    enforcers=[
                        Enforcer.model_validate(
                            {
                                "kind": "command",
                                "what": "Lint.",
                                "command": {
                                    "line": "ruff check {file}",
                                    "output": "line",
                                    "file-pattern": "^(?P<file>.+):",
                                },
                            }
                        ),
                        Enforcer.model_validate(
                            {
                                "kind": "pattern",
                                "what": "No print.",
                                "pattern": {"expression": "print\\(", "target": "path"},
                            }
                        ),
                        Enforcer.model_validate(
                            {
                                "kind": "test",
                                "path": "tests/a.py",
                                "what": "a is checked",
                                "command": {"line": "pytest {file}", "output": "json", "file-key": "path"},
                            }
                        ),
                    ],
                )
            ]
        )
        file = EnforcementRegistryFile()
        path = tmp_path / "enforcement.json"

        file.save(path, registry)

        assert file.load(path) == registry
