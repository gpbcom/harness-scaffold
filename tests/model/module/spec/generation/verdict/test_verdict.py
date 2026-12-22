from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.verdict.exception import (
    SEGenerationVerdictInconsistent,
    SEGenerationVerdictInvalidAccepted,
    SEGenerationVerdictInvalidPath,
    SEGenerationVerdictInvalidUnsourced,
    SEInvalidGenerationVerdictException,
)
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict


def a_verdict(**changes: JsonValue) -> GenerationVerdict:
    data: Dict[str, JsonValue] = {"path": "docs/specs/d3.md", "accepted": True}
    data.update(changes)
    return GenerationVerdict.model_validate(data)


class TestGenerationVerdict:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            GenerationVerdict.model_validate({})
        assert a_verdict().unsourced == []

    @pytest.mark.parametrize("field", ["path", "accepted"])
    def test_no_required_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"path": "a/b.md", "accepted": True}
        del data[field]
        with pytest.raises(ValidationError):
            GenerationVerdict.model_validate(data)

    def test_full_valid_construction(self) -> None:
        verdict = GenerationVerdict(path="a/b.md", accepted=False, unsourced=["Ships in May."])
        assert (verdict.path, verdict.accepted, verdict.unsourced) == ("a/b.md", False, ["Ships in May."])

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("path", SEGenerationVerdictInvalidPath), ("accepted", SEGenerationVerdictInvalidAccepted)],
    )
    def test_none_is_refused_for_a_required_field(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        assert a_verdict(unsourced=None).unsourced == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEGenerationVerdictInvalidPath),
            ("path", "   ", SEGenerationVerdictInvalidPath),
            ("path", 3, SEGenerationVerdictInvalidPath),
            ("path", True, SEGenerationVerdictInvalidPath),
            ("path", "/a/b.md", SEGenerationVerdictInvalidPath),
            ("path", "a\\b.md", SEGenerationVerdictInvalidPath),
            ("path", "C:/a/b.md", SEGenerationVerdictInvalidPath),
            ("path", "a/../b.md", SEGenerationVerdictInvalidPath),
            ("path", "../b.md", SEGenerationVerdictInvalidPath),
            ("path", "a/./b.md", SEGenerationVerdictInvalidPath),
            ("accepted", "yes", SEGenerationVerdictInvalidAccepted),
            ("accepted", 1, SEGenerationVerdictInvalidAccepted),
            ("accepted", 0, SEGenerationVerdictInvalidAccepted),
            ("accepted", "true", SEGenerationVerdictInvalidAccepted),
            ("unsourced", "one", SEGenerationVerdictInvalidUnsourced),
            ("unsourced", True, SEGenerationVerdictInvalidUnsourced),
            ("unsourced", 3, SEGenerationVerdictInvalidUnsourced),
            ("unsourced", [""], SEGenerationVerdictInvalidUnsourced),
            ("unsourced", ["   "], SEGenerationVerdictInvalidUnsourced),
            ("unsourced", ["One.", 3], SEGenerationVerdictInvalidUnsourced),
            ("unsourced", [True], SEGenerationVerdictInvalidUnsourced),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_verdict(accepted=False, **{field: bad}) if field != "accepted" else a_verdict(**{field: bad})

    def test_the_text_fields_are_stripped(self) -> None:
        verdict = a_verdict(path=" a/b.md ", accepted=False, unsourced=["  Ships in May.  "])
        assert (verdict.path, verdict.unsourced) == ("a/b.md", ["Ships in May."])

    def test_an_accepted_page_with_unsourced_statements_is_refused(self) -> None:
        with pytest.raises(SEGenerationVerdictInconsistent):
            a_verdict(accepted=True, unsourced=["Ships in May."])

    def test_a_refused_page_may_list_unsourced_statements(self) -> None:
        assert a_verdict(accepted=False, unsourced=["Ships in May."]).unsourced == ["Ships in May."]

    def test_a_refused_page_may_list_none(self) -> None:
        assert a_verdict(accepted=False).accepted is False

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_verdict().accepted = False

    @pytest.mark.parametrize(
        "exception",
        [
            SEGenerationVerdictInconsistent,
            SEGenerationVerdictInvalidAccepted,
            SEGenerationVerdictInvalidPath,
            SEGenerationVerdictInvalidUnsourced,
        ],
    )
    def test_each_verdict_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidGenerationVerdictException)
        assert issubclass(SEInvalidGenerationVerdictException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        verdict = a_verdict(accepted=False, unsourced=["Ships in May."])
        dumped = verdict.model_dump(by_alias=True)
        assert GenerationVerdict.model_validate(dumped) == verdict
        assert GenerationVerdict.model_validate_json(verdict.model_dump_json(by_alias=True)) == verdict
