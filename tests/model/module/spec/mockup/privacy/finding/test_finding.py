from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.exception import (
    SEInvalidPrivacyFindingException,
    SEPrivacyFindingInvalidKind,
    SEPrivacyFindingInvalidText,
)
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding

VALID: Dict[str, JsonValue] = {"kind": "email", "text": "ada@gmail.com"}


def a_finding(**changes: JsonValue) -> PrivacyFinding:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return PrivacyFinding.model_validate(data)


class TestPrivacyFinding:
    @pytest.mark.parametrize("field", ["kind", "text"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}

        with pytest.raises(ValidationError):
            PrivacyFinding.model_validate(values)

    def test_full_valid_construction(self) -> None:
        finding = PrivacyFinding(kind=PrivacyKind.PHONE, text="+33 6 12 34 56 78")

        assert finding.kind is PrivacyKind.PHONE
        assert finding.text == "+33 6 12 34 56 78"

    @pytest.mark.parametrize("kind", ["card", "email", "phone"])
    def test_a_kind_is_accepted_as_its_value(self, kind: str) -> None:
        assert a_finding(kind=kind).kind == PrivacyKind(kind)

    @pytest.mark.parametrize("field", ["kind", "text"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(SEInvalidPrivacyFindingException):
            a_finding(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", "unknown", SEPrivacyFindingInvalidKind),
            ("kind", "", SEPrivacyFindingInvalidKind),
            ("kind", 3, SEPrivacyFindingInvalidKind),
            ("text", "", SEPrivacyFindingInvalidText),
            ("text", "   ", SEPrivacyFindingInvalidText),
            ("text", 3, SEPrivacyFindingInvalidText),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    def test_the_text_is_stripped(self) -> None:
        assert a_finding(text="  ada@gmail.com  ").text == "ada@gmail.com"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().text = "x"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText):
            assert issubclass(exception, SEInvalidPrivacyFindingException)
        assert issubclass(SEInvalidPrivacyFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_finding()

        assert PrivacyFinding.model_validate(finding.model_dump()) == finding
        assert PrivacyFinding.model_validate_json(finding.model_dump_json()) == finding
