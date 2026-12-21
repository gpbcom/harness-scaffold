from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.instruction.extraction.exception import (
    SEInstructionExtractionInvalidContext,
    SEInstructionExtractionInvalidFilesRead,
    SEInstructionExtractionInvalidGaps,
    SEInstructionExtractionInvalidRules,
    SEInvalidInstructionExtractionException,
)
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource

SOURCE: Dict[str, JsonValue] = {
    "kind": "ai-instruction",
    "path": "CLAUDE.md",
    "line-start": 1,
    "read-by": "claude-code",
}
CONTEXT: Dict[str, JsonValue] = {
    "kind": "ai-instruction",
    "path": "CLAUDE.md",
    "line-start": 9,
    "read-by": "claude-code",
}
GAP: Dict[str, JsonValue] = {"path": "AGENT.md", "reason": "unreadable"}


def a_rule() -> Dict[str, JsonValue]:
    return {
        "id": "AR-01",
        "statement": "Never commit secrets.",
        "origin": "instruction",
        "sources": [dict(SOURCE)],
    }


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "files-read": ["CLAUDE.md"],
        "rules": [a_rule()],
        "context": [dict(CONTEXT)],
        "gaps": [dict(GAP)],
    }
    data.update(changes)
    return data


class TestInstructionExtraction:
    def test_defaults(self) -> None:
        extraction = InstructionExtraction()
        assert extraction.files_read == []
        assert extraction.rules == []
        assert extraction.context == []
        assert extraction.gaps == []

    def test_full_valid_construction(self) -> None:
        extraction = InstructionExtraction.model_validate(a_data())
        assert extraction.files_read == ["CLAUDE.md"]
        assert isinstance(extraction.rules[0], ExtractedRule)
        assert extraction.rules[0].id == "AR-01"
        assert extraction.rules[0].origin is ExtractedRuleOrigin.INSTRUCTION
        assert extraction.rules[0].sources[0].kind is RuleSourceKind.AI_INSTRUCTION
        assert isinstance(extraction.context[0], RuleSource)
        assert extraction.context[0].line_start == 9
        assert isinstance(extraction.gaps[0], InstructionGap)
        assert extraction.gaps[0].reason is InstructionGapReason.UNREADABLE

    def test_full_construction_from_models(self) -> None:
        rule = ExtractedRule.model_validate(a_rule())
        context = RuleSource.model_validate(CONTEXT)
        gap = InstructionGap.model_validate(GAP)
        extraction = InstructionExtraction(files_read=["a/b.md"], rules=[rule], context=[context], gaps=[gap])
        assert extraction.rules == [rule]
        assert extraction.context == [context]
        assert extraction.gaps == [gap]

    @pytest.mark.parametrize("field", ["files_read", "rules", "context", "gaps"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(InstructionExtraction.model_validate({field: None}), field) == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("files-read", "CLAUDE.md", SEInstructionExtractionInvalidFilesRead),
            ("files-read", [3], SEInstructionExtractionInvalidFilesRead),
            ("files-read", [""], SEInstructionExtractionInvalidFilesRead),
            ("files-read", ["/etc/CLAUDE.md"], SEInstructionExtractionInvalidFilesRead),
            ("files-read", ["../CLAUDE.md"], SEInstructionExtractionInvalidFilesRead),
            ("files-read", ["."], SEInstructionExtractionInvalidFilesRead),
            ("rules", "AR-01", SEInstructionExtractionInvalidRules),
            ("rules", {"id": "AR-01"}, SEInstructionExtractionInvalidRules),
            ("rules", [3], SEInstructionExtractionInvalidRules),
            ("context", "CLAUDE.md", SEInstructionExtractionInvalidContext),
            ("context", {"path": "CLAUDE.md"}, SEInstructionExtractionInvalidContext),
            ("context", [3], SEInstructionExtractionInvalidContext),
            ("gaps", "AGENT.md", SEInstructionExtractionInvalidGaps),
            ("gaps", {"path": "AGENT.md"}, SEInstructionExtractionInvalidGaps),
            ("gaps", [3], SEInstructionExtractionInvalidGaps),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            InstructionExtraction.model_validate(a_data(**{field: bad}))

    def test_an_absolute_files_read_entry_is_refused(self) -> None:
        with pytest.raises(SEInstructionExtractionInvalidFilesRead):
            InstructionExtraction(files_read=["/home/me/CLAUDE.md"])

    def test_a_files_read_entry_is_stripped(self) -> None:
        assert InstructionExtraction(files_read=[" CLAUDE.md "]).files_read == ["CLAUDE.md"]

    def test_a_tuple_is_accepted_as_a_list(self) -> None:
        assert InstructionExtraction.model_validate({"files-read": ("CLAUDE.md",)}).files_read == ["CLAUDE.md"]

    def test_the_keys_are_in_kebab_case(self) -> None:
        extraction = InstructionExtraction.model_validate(a_data())
        assert "files-read" in extraction.model_dump(by_alias=True)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            InstructionExtraction().files_read = ["a.md"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            InstructionExtraction.model_validate({"colour": "red"})

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SEInstructionExtractionInvalidContext,
            SEInstructionExtractionInvalidFilesRead,
            SEInstructionExtractionInvalidGaps,
            SEInstructionExtractionInvalidRules,
        ):
            assert issubclass(exception, SEInvalidInstructionExtractionException)
        assert issubclass(SEInvalidInstructionExtractionException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        extraction = InstructionExtraction.model_validate(a_data())
        assert InstructionExtraction.model_validate(extraction.model_dump(by_alias=True)) == extraction
        assert InstructionExtraction.model_validate_json(extraction.model_dump_json(by_alias=True)) == extraction
