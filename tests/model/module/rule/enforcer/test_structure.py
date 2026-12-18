from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enforcer.exception import SEEnforcerMisplacedField, SEEnforcerNoPath
from hscaffold.model.module.rule.enums import EnforcerKind


def _data() -> Dict[str, JsonValue]:
    return {"kind": "structure", "path": "rules/queries/no-print.scm", "what": "Forbids a print call."}


class TestStructure:
    def test_a_structure_enforcer_keeps_its_path_and_has_no_command_or_pattern(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert enforcer.kind is EnforcerKind.STRUCTURE
        assert enforcer.path == "rules/queries/no-print.scm"
        assert enforcer.what == "Forbids a print call."
        assert enforcer.command is None
        assert enforcer.pattern is None

    def test_backslashes_in_the_path_become_forward_slashes(self) -> None:
        data = _data()
        data["path"] = "rules\\queries\\no-print.scm"

        assert Enforcer.model_validate(data).path == "rules/queries/no-print.scm"

    def test_a_structure_enforcer_without_a_path_is_refused(self) -> None:
        data = _data()
        del data["path"]

        with pytest.raises(SEEnforcerNoPath):
            Enforcer.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value"),
        [("command", "ruff check {file}"), ("pattern", "print\\(")],
    )
    def test_a_structure_enforcer_with_a_command_or_a_pattern_is_refused(self, field: str, value: str) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(SEEnforcerMisplacedField):
            Enforcer.model_validate(data)

    def test_a_structure_enforcer_is_provable(self) -> None:
        assert Enforcer.model_validate(_data()).provable is True

    def test_the_structure_kind_is_no_reading_and_needs_a_path(self) -> None:
        assert EnforcerKind.STRUCTURE.is_reading is False
        assert EnforcerKind.STRUCTURE.needs_path is True

    def test_a_structure_enforcer_round_trips(self) -> None:
        enforcer = Enforcer.model_validate(_data())

        assert Enforcer.model_validate(enforcer.model_dump()) == enforcer
        assert Enforcer.model_validate_json(enforcer.model_dump_json()) == enforcer

    def test_a_rule_definition_lists_its_structure_enforcer_as_provable(self) -> None:
        definition = RuleDefinition.model_validate(
            {
                "id": "RULE-1",
                "examples": {"broken": "a.py", "clean": "b.py"},
                "enforcers": [
                    _data(),
                    {"kind": "review", "path": "docs/review.md", "what": "a person reads it"},
                ],
            }
        )

        assert [enforcer.kind for enforcer in definition.provable_enforcers] == [EnforcerKind.STRUCTURE]
