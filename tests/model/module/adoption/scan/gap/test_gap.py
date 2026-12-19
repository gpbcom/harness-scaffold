from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.exception import (
    SEInvalidScanGapException,
    SEScanGapInvalidKind,
    SEScanGapInvalidPart,
    SEScanGapInvalidReason,
    SEScanGapInvalidSubject,
)
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "kind": "not-read",
        "part": "file",
        "subject": "secrets/key.pem",
        "reason": "The file is not readable.",
    }
    data.update(changes)
    return data


def a_gap(**changes: JsonValue) -> ScanGap:
    return ScanGap.model_validate(a_data(**changes))


class TestScanGap:
    def test_defaults(self) -> None:
        gap = a_gap()
        assert gap.kind is GapKind.NOT_READ
        assert gap.part is ScanPart.FILE
        assert gap.subject == "secrets/key.pem"
        assert gap.reason == "The file is not readable."

    @pytest.mark.parametrize("field", ["kind", "part", "subject", "reason"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ScanGap.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        gap = ScanGap(
            kind=GapKind.NOT_SCANNED,
            part=ScanPart.GIT_HOST,
            subject="github",
            reason="The adapter was not installed.",
        )
        assert gap.kind is GapKind.NOT_SCANNED
        assert gap.part is ScanPart.GIT_HOST
        assert gap.subject == "github"

    @pytest.mark.parametrize("value", [None])
    @pytest.mark.parametrize("field", ["kind", "part", "subject", "reason"])
    def test_none_is_refused_where_a_key_is_required(self, field: str, value: JsonValue) -> None:
        with pytest.raises((SEInvalidModelException, ValidationError)):
            a_gap(**{field: value})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SEScanGapInvalidKind),
            ("kind", 3, SEScanGapInvalidKind),
            ("part", "unknown", SEScanGapInvalidPart),
            ("part", 3, SEScanGapInvalidPart),
            ("subject", "", SEScanGapInvalidSubject),
            ("subject", "   ", SEScanGapInvalidSubject),
            ("subject", 3, SEScanGapInvalidSubject),
            ("reason", "", SEScanGapInvalidReason),
            ("reason", "   ", SEScanGapInvalidReason),
            ("reason", 3, SEScanGapInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_gap(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEScanGapInvalidReason, match="Invalid reason"):
            a_gap(reason="")

    @pytest.mark.parametrize("part", [part.value for part in ScanPart])
    def test_a_part_is_accepted_as_its_value(self, part: str) -> None:
        assert a_gap(part=part).part == ScanPart(part)

    def test_a_text_is_stripped(self) -> None:
        assert a_gap(subject=" github ", reason=" Not installed. ").subject == "github"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_gap().subject = "other"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_gap(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (SEScanGapInvalidKind, SEScanGapInvalidPart, SEScanGapInvalidSubject, SEScanGapInvalidReason):
            assert issubclass(exception, SEInvalidScanGapException)
        assert issubclass(SEInvalidScanGapException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        gap = a_gap()
        assert ScanGap.model_validate(gap.model_dump(by_alias=True)) == gap
        assert ScanGap.model_validate_json(gap.model_dump_json(by_alias=True)) == gap
