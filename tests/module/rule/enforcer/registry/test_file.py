from __future__ import annotations

import json
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.exception import SERuleRegistryUnreadableError


class TestEnforcementRegistryFile:
    @staticmethod
    def registry() -> EnforcementRegistry:
        return EnforcementRegistry(
            rules=[
                RuleEnforcement(
                    rule_id="RULE-10",
                    enforcers=[Enforcer(kind=EnforcerKind.TEST, path="tests/b.py", what="b is checked")],
                ),
                RuleEnforcement(
                    rule_id="RULE-2",
                    enforcers=[
                        Enforcer(kind=EnforcerKind.HOOK, path="hooks/a.py", what="a is checked"),
                        Enforcer(kind=EnforcerKind.AGENT, path="agents/r.md", what="r reads"),
                    ],
                ),
            ]
        )

    def test_invalid_json_is_refused_with_the_line(self) -> None:
        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            EnforcementRegistryFile().parse('{\n  "rules": nope\n}', "enforcement.json")

        assert "not valid JSON at line 2" in caught.value.cause
        assert "enforcement.json" in caught.value.cause
        assert caught.value.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize(
        "text",
        [
            "[]",
            '{"rules": []}',
            '{"rules": {"RULE-4": {}}}',
            '{"rules": {"RULE-4": [{"kind": "test", "path": "a.py"}]}}',
            '{"rules": {"RULE-4": ["a.py"]}}',
        ],
    )
    def test_a_wrong_shape_is_refused(self, text: str) -> None:
        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            EnforcementRegistryFile().parse(text, "enforcement.json")

        assert caught.value.EXIT_CODE == ExitCode.USAGE

    def test_a_wrong_shape_names_the_rule(self) -> None:
        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            EnforcementRegistryFile().parse('{"rules": {"RULE-4": [{"kind": "test", "path": "a.py"}]}}', "r.json")

        assert "RULE-4" in caught.value.cause

    def test_an_invalid_rule_id_is_refused(self) -> None:
        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            EnforcementRegistryFile().parse('{"rules": {"nope": []}}', "r.json")

        assert "nope" in caught.value.cause

    def test_an_unknown_kind_names_the_rule_and_the_kind(self) -> None:
        text = '{"rules": {"RULE-4": [{"kind": "magic", "path": "a.py", "what": "x"}]}}'

        with pytest.raises(SERuleRegistryUnreadableError) as caught:
            EnforcementRegistryFile().parse(text, "r.json")

        assert "RULE-4" in caught.value.cause
        assert "magic" in caught.value.cause

    def test_a_missing_file_loads_as_an_empty_registry(self, tmp_path: Path) -> None:
        registry = EnforcementRegistryFile().load(tmp_path / "missing.json")

        assert registry == EnforcementRegistry()
        assert registry.rule_ids == []

    def test_load_reads_what_save_wrote(self, tmp_path: Path) -> None:
        path = tmp_path / "rules" / "enforcement.json"
        registry_file = EnforcementRegistryFile()

        registry_file.save(path, self.registry())

        loaded = registry_file.load(path)
        assert {entry.rule_id: entry.enforcers for entry in loaded.rules} == {
            entry.rule_id: entry.enforcers for entry in self.registry().rules
        }

    def test_load_refuses_a_file_of_invalid_json(self, tmp_path: Path) -> None:
        path = tmp_path / "enforcement.json"
        path.write_text("{not json", encoding="utf-8")

        with pytest.raises(SERuleRegistryUnreadableError):
            EnforcementRegistryFile().load(path)

    def test_render_sorts_the_rule_ids_by_number(self) -> None:
        text = EnforcementRegistryFile().render(self.registry())

        assert list(json.loads(text)["rules"]) == ["RULE-2", "RULE-10"]

    def test_render_keeps_the_enforcers_in_the_order_added(self) -> None:
        text = EnforcementRegistryFile().render(self.registry())

        assert [item["kind"] for item in json.loads(text)["rules"]["RULE-2"]] == ["hook", "agent"]

    def test_render_indents_by_two_spaces_and_ends_with_a_newline(self) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(
                    rule_id="RULE-1",
                    enforcers=[Enforcer(kind=EnforcerKind.TEST, path="tests/a.py", what="a is é")],
                )
            ]
        )

        text = EnforcementRegistryFile().render(registry)

        assert text == (
            "{\n"
            '  "rules": {\n'
            '    "RULE-1": [\n'
            "      {\n"
            '        "kind": "test",\n'
            '        "path": "tests/a.py",\n'
            '        "what": "a is é"\n'
            "      }\n"
            "    ]\n"
            "  }\n"
            "}\n"
        )

    def test_render_of_an_empty_registry_ends_with_a_newline(self) -> None:
        text = EnforcementRegistryFile().render(EnforcementRegistry())

        assert json.loads(text) == {"rules": {}}
        assert text.endswith("\n")

    def test_save_returns_false_and_keeps_the_bytes_the_second_time(self, tmp_path: Path) -> None:
        path = tmp_path / "enforcement.json"
        registry_file = EnforcementRegistryFile()

        first = registry_file.save(path, self.registry())
        before = path.read_bytes()
        second = registry_file.save(path, self.registry())

        assert first is True
        assert second is False
        assert path.read_bytes() == before
