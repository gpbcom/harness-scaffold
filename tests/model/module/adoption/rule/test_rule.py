from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.exception import (
    SEExtractedRuleInvalidConflictsWith,
    SEExtractedRuleInvalidDecidedBy,
    SEExtractedRuleInvalidEnforced,
    SEExtractedRuleInvalidEnforcers,
    SEExtractedRuleInvalidId,
    SEExtractedRuleInvalidLanguage,
    SEExtractedRuleInvalidOrigin,
    SEExtractedRuleInvalidOriginalStatement,
    SEExtractedRuleInvalidSources,
    SEExtractedRuleInvalidStatement,
    SEExtractedRuleInvalidStatus,
)
from hscaffold.model.module.adoption.rule.rule import ExtractedRule

TOKEN = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
SOURCE: Dict[str, JsonValue] = {"kind": "ci", "path": "ci.yml", "line_start": 3, "read_by": "ci"}


class TestExtractedRule:
    def valid(self) -> Dict[str, JsonValue]:
        return {
            "id": "AR-07",
            "statement": "Lines are at most 120 characters.",
            "origin": "linter",
            "sources": [dict(SOURCE)],
        }

    def test_defaults(self) -> None:
        rule = ExtractedRule.model_validate(self.valid())

        assert rule.id == "AR-07"
        assert rule.statement == "Lines are at most 120 characters."
        assert rule.original_statement is None
        assert rule.origin == ExtractedRuleOrigin.LINTER
        assert rule.status == ExtractedRuleStatus.EXTRACTED
        assert len(rule.sources) == 1
        assert rule.enforcers == []
        assert rule.enforced is False
        assert rule.language is None
        assert rule.conflicts_with == []
        assert rule.decided_by is None
        assert ExtractedRule.ID_PATTERN == r"AR-\d{2,}"

    def test_full_valid_construction(self) -> None:
        rule = ExtractedRule.model_validate(
            {
                "id": "AR-12",
                "statement": "  Lines are at most 120 characters.  ",
                "original-statement": " Keep lines short. ",
                "origin": "linter",
                "status": "edited",
                "sources": [dict(SOURCE), {**SOURCE, "path": "pyproject.toml"}],
                "enforcers": ["ruff line-length"],
                "enforced": True,
                "language": "python",
                "conflicts-with": ["AR-09"],
                "decided-by": "A. Maintainer",
            }
        )

        assert rule.statement == "Lines are at most 120 characters."
        assert rule.original_statement == "Keep lines short."
        assert rule.status == ExtractedRuleStatus.EDITED
        assert len(rule.sources) == 2
        assert rule.enforcers == ["ruff line-length"]
        assert rule.enforced is True
        assert rule.language == "python"
        assert rule.conflicts_with == ["AR-09"]
        assert rule.decided_by == "A. Maintainer"

    def test_python_names_are_accepted_too(self) -> None:
        data = self.valid()
        data["conflicts_with"] = ["AR-01"]
        data["decided_by"] = "A. Maintainer"

        rule = ExtractedRule.model_validate(data)

        assert rule.conflicts_with == ["AR-01"]
        assert rule.decided_by == "A. Maintainer"

    @pytest.mark.parametrize(
        "field",
        ["original-statement", "status", "enforcers", "enforced", "language", "conflicts-with", "decided-by"],
    )
    def test_none_becomes_the_default(self, field: str) -> None:
        data = self.valid()
        reference = ExtractedRule.model_validate(data)
        data[field] = None

        assert ExtractedRule.model_validate(data) == reference

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEExtractedRuleInvalidId),
            ("id", "AR-7", SEExtractedRuleInvalidId),
            ("id", "ar-07", SEExtractedRuleInvalidId),
            ("id", "AR-07x", SEExtractedRuleInvalidId),
            ("id", 7, SEExtractedRuleInvalidId),
            ("id", True, SEExtractedRuleInvalidId),
            ("id", None, SEExtractedRuleInvalidId),
            ("statement", "", SEExtractedRuleInvalidStatement),
            ("statement", "   ", SEExtractedRuleInvalidStatement),
            ("statement", 5, SEExtractedRuleInvalidStatement),
            ("statement", True, SEExtractedRuleInvalidStatement),
            ("statement", None, SEExtractedRuleInvalidStatement),
            ("statement", f"Use {TOKEN} to publish.", SEExtractedRuleInvalidStatement),
            ("original-statement", "", SEExtractedRuleInvalidOriginalStatement),
            ("original-statement", 5, SEExtractedRuleInvalidOriginalStatement),
            ("original-statement", f"Use {TOKEN} to publish.", SEExtractedRuleInvalidOriginalStatement),
            ("origin", "unknown", SEExtractedRuleInvalidOrigin),
            ("origin", "", SEExtractedRuleInvalidOrigin),
            ("origin", 5, SEExtractedRuleInvalidOrigin),
            ("origin", None, SEExtractedRuleInvalidOrigin),
            ("status", "unknown", SEExtractedRuleInvalidStatus),
            ("status", "", SEExtractedRuleInvalidStatus),
            ("status", 5, SEExtractedRuleInvalidStatus),
            ("sources", [], SEExtractedRuleInvalidSources),
            ("sources", None, SEExtractedRuleInvalidSources),
            ("sources", "ci.yml", SEExtractedRuleInvalidSources),
            ("enforcers", "ruff", SEExtractedRuleInvalidEnforcers),
            ("enforcers", [""], SEExtractedRuleInvalidEnforcers),
            ("enforcers", [5], SEExtractedRuleInvalidEnforcers),
            ("enforced", "yes", SEExtractedRuleInvalidEnforced),
            ("enforced", 1, SEExtractedRuleInvalidEnforced),
            ("enforced", True, SEExtractedRuleInvalidEnforced),
            ("language", "", SEExtractedRuleInvalidLanguage),
            ("language", 5, SEExtractedRuleInvalidLanguage),
            ("conflicts-with", "AR-09", SEExtractedRuleInvalidConflictsWith),
            ("conflicts-with", ["nope"], SEExtractedRuleInvalidConflictsWith),
            ("conflicts-with", ["AR-9"], SEExtractedRuleInvalidConflictsWith),
            ("conflicts-with", [5], SEExtractedRuleInvalidConflictsWith),
            ("conflicts-with", ["AR-07"], SEExtractedRuleInvalidConflictsWith),
            ("decided-by", "", SEExtractedRuleInvalidDecidedBy),
            ("decided-by", 5, SEExtractedRuleInvalidDecidedBy),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception):
            ExtractedRule.model_validate(data)

    @pytest.mark.parametrize("value", [[], None])
    def test_a_rule_with_no_source_is_refused_naming_sources(self, value: JsonValue) -> None:
        data = self.valid()
        data["sources"] = value

        with pytest.raises(SEExtractedRuleInvalidSources, match="sources"):
            ExtractedRule.model_validate(data)

    def test_a_missing_sources_key_is_a_validation_error_naming_it(self) -> None:
        data = self.valid()
        del data["sources"]

        with pytest.raises(ValidationError, match="sources"):
            ExtractedRule.model_validate(data)

    @pytest.mark.parametrize("key", ["id", "statement", "origin"])
    def test_a_missing_required_key_is_a_validation_error_naming_it(self, key: str) -> None:
        data = self.valid()
        del data[key]

        with pytest.raises(ValidationError, match=key):
            ExtractedRule.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("statement", SEExtractedRuleInvalidStatement),
            ("original-statement", SEExtractedRuleInvalidOriginalStatement),
        ],
    )
    def test_a_refused_secret_is_never_quoted(self, field: str, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = f"Use {TOKEN} to publish."

        with pytest.raises(exception) as caught:
            ExtractedRule.model_validate(data)

        assert TOKEN not in str(caught.value)

    def test_an_enforced_rule_with_no_enforcer_is_refused(self) -> None:
        data = self.valid()
        data["enforced"] = True

        with pytest.raises(SEExtractedRuleInvalidEnforced, match="enforced"):
            ExtractedRule.model_validate(data)

    def test_an_enforced_rule_with_an_enforcer_is_accepted(self) -> None:
        data = self.valid()
        data["enforced"] = True
        data["enforcers"] = ["ruff line-length"]

        assert ExtractedRule.model_validate(data).enforced is True

    def test_a_rule_in_conflict_with_itself_is_refused(self) -> None:
        data = self.valid()
        data["conflicts-with"] = ["AR-09", "AR-07"]

        with pytest.raises(SEExtractedRuleInvalidConflictsWith, match="conflicts-with"):
            ExtractedRule.model_validate(data)

    @pytest.mark.parametrize("value", ["AR-01", "AR-99", "AR-100", "AR-12345"])
    def test_an_id_of_the_pattern_is_accepted(self, value: str) -> None:
        data = self.valid()
        data["id"] = value

        assert ExtractedRule.model_validate(data).id == value

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ExtractedRule.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        rule = ExtractedRule.model_validate(self.valid())

        with pytest.raises(ValidationError):
            rule.statement = "Another."

    def test_round_trip(self) -> None:
        rule = ExtractedRule.model_validate(
            {**self.valid(), "conflicts-with": ["AR-09"], "decided-by": "A. Maintainer", "enforcers": ["ruff"]}
        )

        written = rule.model_dump(by_alias=True)

        assert "conflicts-with" in written
        assert "decided-by" in written
        assert "original-statement" in written
        assert ExtractedRule.model_validate(written) == rule
        assert ExtractedRule.model_validate(rule.model_dump()) == rule
        assert ExtractedRule.model_validate_json(rule.model_dump_json(by_alias=True)) == rule
        assert "conflicts-with" in rule.model_dump_json()
