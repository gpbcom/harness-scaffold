from __future__ import annotations

# Standard library imports
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.pack.finding.exception import (
    SEInvalidPackWordFindingException,
    SEPackWordFindingInvalidLine,
    SEPackWordFindingInvalidPack,
    SEPackWordFindingInvalidWord,
)
from hscaffold.model.engine.orchestrator.pack.finding.finding import PackWordFinding


def valid_fields() -> Dict[str, Union[str, int, bool, None]]:
    return {"pack": "ticket-plan", "line": 12, "word": "claude"}


FIELD_EXCEPTIONS = [
    ("pack", SEPackWordFindingInvalidPack),
    ("line", SEPackWordFindingInvalidLine),
    ("word", SEPackWordFindingInvalidWord),
]


class TestPackWordFinding:
    def test_defaults(self) -> None:
        finding = PackWordFinding.model_validate(valid_fields())

        assert finding.pack == "ticket-plan"
        assert finding.line == 12
        assert finding.word == "claude"

    def test_full_valid_construction(self) -> None:
        finding = PackWordFinding(pack="agent-review", line=PackWordFinding.LINE_MIN, word="opus")

        assert finding.pack == "agent-review"
        assert finding.line == 1
        assert finding.word == "opus"

    @pytest.mark.parametrize(("field", "exception"), FIELD_EXCEPTIONS)
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidPackWordFindingException]) -> None:
        fields = valid_fields()
        fields[field] = None

        with pytest.raises(exception):
            PackWordFinding.model_validate(fields)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEPackWordFindingInvalidPack),
            ("pack", "   ", SEPackWordFindingInvalidPack),
            ("pack", 7, SEPackWordFindingInvalidPack),
            ("pack", True, SEPackWordFindingInvalidPack),
            ("line", 0, SEPackWordFindingInvalidLine),
            ("line", -1, SEPackWordFindingInvalidLine),
            ("line", True, SEPackWordFindingInvalidLine),
            ("line", False, SEPackWordFindingInvalidLine),
            ("line", "12", SEPackWordFindingInvalidLine),
            ("line", 1.5, SEPackWordFindingInvalidLine),
            ("line", "", SEPackWordFindingInvalidLine),
            ("word", "", SEPackWordFindingInvalidWord),
            ("word", "  \t ", SEPackWordFindingInvalidWord),
            ("word", 7, SEPackWordFindingInvalidWord),
            ("word", True, SEPackWordFindingInvalidWord),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, float, bool], exception: Type[SEInvalidPackWordFindingException]
    ) -> None:
        with pytest.raises(exception):
            PackWordFinding.model_validate({**valid_fields(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackWordFinding.model_validate({**valid_fields(), "column": 3})

    def test_round_trip(self) -> None:
        finding = PackWordFinding.model_validate(valid_fields())

        assert PackWordFinding.model_validate(finding.model_dump()) == finding
        assert PackWordFinding.model_validate_json(finding.model_dump_json()) == finding

    @pytest.mark.parametrize("field", ["pack", "line", "word"])
    def test_a_field_left_out_is_refused(self, field: str) -> None:
        fields = valid_fields()
        del fields[field]

        with pytest.raises(ValidationError):
            PackWordFinding.model_validate(fields)

    def test_the_pack_and_the_word_are_stripped_and_the_word_is_lowered(self) -> None:
        finding = PackWordFinding(pack="  Ticket-Plan \n", line=3, word="  Claude-Code\t")

        assert finding.pack == "Ticket-Plan"
        assert finding.word == "claude-code"

    @pytest.mark.parametrize(("field", "value"), [("pack", "other"), ("line", 2), ("word", "other")])
    def test_a_finding_is_frozen(self, field: str, value: Union[str, int]) -> None:
        finding = PackWordFinding.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            setattr(finding, field, value)
