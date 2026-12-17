from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.exception import (
    SEInvalidSpecFindingException,
    SESpecFindingInvalidCheck,
    SESpecFindingInvalidLine,
    SESpecFindingInvalidMessage,
    SESpecFindingInvalidPage,
)
from hscaffold.model.module.spec.check.finding.finding import SpecFinding


def a_finding(**changes: JsonValue) -> SpecFinding:
    data: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "check": "links", "message": "A broken link."}
    data.update(changes)
    return SpecFinding.model_validate(data)


class TestSpecFinding:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            SpecFinding.model_validate({})

    @pytest.mark.parametrize("field", ["page", "line", "check", "message"])
    def test_no_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "check": "links", "message": "A broken link."}
        del data[field]
        with pytest.raises(ValidationError):
            SpecFinding.model_validate(data)

    def test_full_valid_construction(self) -> None:
        finding = SpecFinding(page="a/b.md", line=3, check=SpecCheckName.LINKS, message="A broken link.")
        assert (finding.page, finding.line, finding.check, finding.message) == (
            "a/b.md",
            3,
            SpecCheckName.LINKS,
            "A broken link.",
        )

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("page", SESpecFindingInvalidPage),
            ("line", SESpecFindingInvalidLine),
            ("check", SESpecFindingInvalidCheck),
            ("message", SESpecFindingInvalidMessage),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("page", "", SESpecFindingInvalidPage),
            ("page", "   ", SESpecFindingInvalidPage),
            ("page", 3, SESpecFindingInvalidPage),
            ("page", "a\\b.md", SESpecFindingInvalidPage),
            ("page", "/a/b.md", SESpecFindingInvalidPage),
            ("page", "C:/a/b.md", SESpecFindingInvalidPage),
            ("page", "a/../b.md", SESpecFindingInvalidPage),
            ("page", "../b.md", SESpecFindingInvalidPage),
            ("page", "a/./b.md", SESpecFindingInvalidPage),
            ("page", "a//b.md", SESpecFindingInvalidPage),
            ("line", 0, SESpecFindingInvalidLine),
            ("line", -1, SESpecFindingInvalidLine),
            ("line", True, SESpecFindingInvalidLine),
            ("line", "3", SESpecFindingInvalidLine),
            ("line", "three", SESpecFindingInvalidLine),
            ("check", "unknown", SESpecFindingInvalidCheck),
            ("check", "", SESpecFindingInvalidCheck),
            ("check", 3, SESpecFindingInvalidCheck),
            ("message", "", SESpecFindingInvalidMessage),
            ("message", "   ", SESpecFindingInvalidMessage),
            ("message", "one\ntwo", SESpecFindingInvalidMessage),
            ("message", "one\rtwo", SESpecFindingInvalidMessage),
            ("message", 7, SESpecFindingInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    def test_the_line_minimum_is_one(self) -> None:
        assert SpecFinding.LINE_MIN == 1
        assert a_finding(line=1).line == 1

    def test_the_page_and_the_message_are_stripped(self) -> None:
        finding = a_finding(page=" a/b.md ", message="  A message.  ")
        assert (finding.page, finding.message) == ("a/b.md", "A message.")

    @pytest.mark.parametrize("check", ["flowcharts", "ids", "links", "navigation", "sections"])
    def test_a_check_is_accepted_as_its_value(self, check: str) -> None:
        assert a_finding(check=check).check == SpecCheckName(check)

    def test_a_check_is_accepted_as_the_enum_member(self) -> None:
        assert a_finding(check=SpecCheckName.IDS).check is SpecCheckName.IDS

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().line = 4

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecFindingInvalidCheck,
            SESpecFindingInvalidLine,
            SESpecFindingInvalidMessage,
            SESpecFindingInvalidPage,
        ],
    )
    def test_each_finding_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecFindingException)
        assert issubclass(SEInvalidSpecFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_finding()
        assert SpecFinding.model_validate(finding.model_dump(by_alias=True)) == finding
        assert SpecFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
