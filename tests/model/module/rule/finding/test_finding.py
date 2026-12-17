from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.exception import (
    SEInvalidRuleFindingException,
    SERuleFindingInvalidFile,
    SERuleFindingInvalidKind,
    SERuleFindingInvalidLine,
    SERuleFindingInvalidRuleId,
    SERuleFindingInvalidSubject,
)
from hscaffold.model.module.rule.finding.finding import RuleFinding


class TestRuleFinding:
    def test_defaults(self) -> None:
        finding = RuleFinding(kind=FindingKind.UNENFORCED)

        assert finding.kind == FindingKind.UNENFORCED
        assert finding.rule_id is None
        assert finding.subject is None
        assert finding.file is None
        assert finding.line is None

    def test_full_valid_construction(self) -> None:
        finding = RuleFinding.model_validate(
            {
                "kind": "path-not-found",
                "rule_id": " RULE-3 ",
                "subject": " tests/gone.py ",
                "file": "docs\\rules\\index.md",
                "line": 12,
            }
        )

        assert finding.kind == FindingKind.PATH_NOT_FOUND
        assert finding.rule_id == "RULE-3"
        assert finding.subject == "tests/gone.py"
        assert finding.file == "docs/rules/index.md"
        assert finding.line == 12

    def test_none_becomes_the_default(self) -> None:
        finding = RuleFinding.model_validate(
            {"kind": "unenforced", "rule_id": None, "subject": None, "file": None, "line": None}
        )

        assert finding.rule_id is None
        assert finding.subject is None
        assert finding.file is None
        assert finding.line is None

    def test_line_min_is_one(self) -> None:
        assert RuleFinding.LINE_MIN == 1
        assert RuleFinding(kind=FindingKind.UNENFORCED, line=1).line == 1

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "nope", SERuleFindingInvalidKind),
            ("kind", 5, SERuleFindingInvalidKind),
            ("kind", True, SERuleFindingInvalidKind),
            ("kind", None, SERuleFindingInvalidKind),
            ("kind", "", SERuleFindingInvalidKind),
            ("rule_id", 5, SERuleFindingInvalidRuleId),
            ("rule_id", True, SERuleFindingInvalidRuleId),
            ("rule_id", "", SERuleFindingInvalidRuleId),
            ("rule_id", "   ", SERuleFindingInvalidRuleId),
            ("subject", 5, SERuleFindingInvalidSubject),
            ("subject", True, SERuleFindingInvalidSubject),
            ("subject", "", SERuleFindingInvalidSubject),
            ("subject", "   ", SERuleFindingInvalidSubject),
            ("file", 5, SERuleFindingInvalidFile),
            ("file", True, SERuleFindingInvalidFile),
            ("file", "", SERuleFindingInvalidFile),
            ("file", "   ", SERuleFindingInvalidFile),
            ("line", True, SERuleFindingInvalidLine),
            ("line", 0, SERuleFindingInvalidLine),
            ("line", -3, SERuleFindingInvalidLine),
            ("line", "3", SERuleFindingInvalidLine),
            ("line", 1.5, SERuleFindingInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"kind": "unenforced"}
        data[field] = value

        with pytest.raises(exception):
            RuleFinding.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleFindingInvalidFile,
            SERuleFindingInvalidKind,
            SERuleFindingInvalidLine,
            SERuleFindingInvalidRuleId,
            SERuleFindingInvalidSubject,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleFindingException)
        assert issubclass(SEInvalidRuleFindingException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleFinding.model_validate({"kind": "unenforced", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        finding = RuleFinding(kind=FindingKind.UNENFORCED)

        with pytest.raises(ValidationError):
            finding.line = 2

    def test_round_trip(self) -> None:
        finding = RuleFinding(
            kind=FindingKind.READING_ONLY, rule_id="RULE-4", subject="agent", file="docs/index.md", line=7
        )

        assert RuleFinding.model_validate(finding.model_dump()) == finding
        assert RuleFinding.model_validate_json(finding.model_dump_json()) == finding
