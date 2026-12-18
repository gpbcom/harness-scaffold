from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.exception import (
    SEClarificationFindingInvalidCheck,
    SEClarificationFindingInvalidFinding,
    SEClarificationFindingInvalidLine,
    SEClarificationFindingInvalidOptions,
    SEClarificationFindingInvalidPage,
    SEClarificationFindingInvalidRecommended,
    SEInvalidClarificationFindingException,
)
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption


def some_options() -> List[JsonValue]:
    return [{"label": "Within 5 seconds"}, {"label": "Within 10 seconds"}]


def a_finding(**changes: JsonValue) -> ClarificationFinding:
    data: Dict[str, JsonValue] = {
        "check": "wording",
        "page": "a/b.md",
        "line": 3,
        "finding": "A vague word.",
        "options": some_options(),
    }
    data.update(changes)
    return ClarificationFinding.model_validate(data)


class TestClarificationFinding:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ClarificationFinding.model_validate({})
        assert a_finding().recommended == 1

    @pytest.mark.parametrize("field", ["check", "page", "line", "finding", "options"])
    def test_no_required_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {
            "check": "wording",
            "page": "a/b.md",
            "line": 3,
            "finding": "A vague word.",
            "options": some_options(),
        }
        del data[field]
        with pytest.raises(ValidationError):
            ClarificationFinding.model_validate(data)

    def test_full_valid_construction(self) -> None:
        finding = ClarificationFinding(
            check=ClarificationCheck.GLOSSARY,
            page="a/b.md",
            line=3,
            finding="A vague word.",
            options=[ClarificationOption(label="One"), ClarificationOption(label="Two")],
            recommended=1,
        )
        assert (finding.check, finding.page, finding.line, finding.finding, finding.recommended) == (
            ClarificationCheck.GLOSSARY,
            "a/b.md",
            3,
            "A vague word.",
            1,
        )
        assert [option.label for option in finding.options] == ["One", "Two"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("check", SEClarificationFindingInvalidCheck),
            ("page", SEClarificationFindingInvalidPage),
            ("line", SEClarificationFindingInvalidLine),
            ("finding", SEClarificationFindingInvalidFinding),
            ("options", SEClarificationFindingInvalidOptions),
        ],
    )
    def test_none_is_refused_for_a_required_field(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        assert a_finding(recommended=None).recommended == 1

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("check", "unknown", SEClarificationFindingInvalidCheck),
            ("check", "", SEClarificationFindingInvalidCheck),
            ("check", 3, SEClarificationFindingInvalidCheck),
            ("page", "", SEClarificationFindingInvalidPage),
            ("page", "   ", SEClarificationFindingInvalidPage),
            ("page", 3, SEClarificationFindingInvalidPage),
            ("page", "a\\b.md", SEClarificationFindingInvalidPage),
            ("page", "/a/b.md", SEClarificationFindingInvalidPage),
            ("page", "C:/a/b.md", SEClarificationFindingInvalidPage),
            ("page", "a/../b.md", SEClarificationFindingInvalidPage),
            ("page", "../b.md", SEClarificationFindingInvalidPage),
            ("page", "a/./b.md", SEClarificationFindingInvalidPage),
            ("page", "a//b.md", SEClarificationFindingInvalidPage),
            ("line", 0, SEClarificationFindingInvalidLine),
            ("line", -1, SEClarificationFindingInvalidLine),
            ("line", True, SEClarificationFindingInvalidLine),
            ("line", "3", SEClarificationFindingInvalidLine),
            ("finding", "", SEClarificationFindingInvalidFinding),
            ("finding", "   ", SEClarificationFindingInvalidFinding),
            ("finding", "one\ntwo", SEClarificationFindingInvalidFinding),
            ("finding", "one\rtwo", SEClarificationFindingInvalidFinding),
            ("finding", 7, SEClarificationFindingInvalidFinding),
            ("options", [], SEClarificationFindingInvalidOptions),
            ("options", [{"label": "Only one"}], SEClarificationFindingInvalidOptions),
            ("options", "One, Two", SEClarificationFindingInvalidOptions),
            ("options", [{"label": "One"}, 3], SEClarificationFindingInvalidOptions),
            ("options", [{"label": "One"}, {"label": ""}], SEClarificationFindingInvalidOptions),
            ("recommended", 2, SEClarificationFindingInvalidRecommended),
            ("recommended", 0, SEClarificationFindingInvalidRecommended),
            ("recommended", True, SEClarificationFindingInvalidRecommended),
            ("recommended", "1", SEClarificationFindingInvalidRecommended),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    def test_fewer_than_two_options_are_refused(self) -> None:
        assert ClarificationFinding.OPTIONS_MIN == 2
        with pytest.raises(SEClarificationFindingInvalidOptions):
            a_finding(options=[{"label": "Only one"}])

    def test_a_recommended_option_that_is_not_the_first_is_refused(self) -> None:
        assert ClarificationFinding.RECOMMENDED == 1
        with pytest.raises(SEClarificationFindingInvalidRecommended):
            a_finding(recommended=2)

    def test_the_line_minimum_is_one(self) -> None:
        assert ClarificationFinding.LINE_MIN == 1
        assert a_finding(line=1).line == 1

    def test_the_text_fields_are_stripped(self) -> None:
        finding = a_finding(page=" a/b.md ", finding="  A vague word.  ")
        assert (finding.page, finding.finding) == ("a/b.md", "A vague word.")

    @pytest.mark.parametrize("check", ["contradiction", "data-model", "drift", "glossary", "measure", "wording"])
    def test_a_check_is_accepted_as_its_value(self, check: str) -> None:
        assert a_finding(check=check).check == ClarificationCheck(check)

    def test_a_check_is_accepted_as_the_enum_member(self) -> None:
        assert a_finding(check=ClarificationCheck.DRIFT).check is ClarificationCheck.DRIFT

    def test_options_are_accepted_as_instances(self) -> None:
        options: List[JsonValue] = [ClarificationOption(label="One"), ClarificationOption(label="Two")]  # type: ignore[list-item]
        assert [option.label for option in a_finding(options=options).options] == ["One", "Two"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().line = 4

    @pytest.mark.parametrize(
        "exception",
        [
            SEClarificationFindingInvalidCheck,
            SEClarificationFindingInvalidFinding,
            SEClarificationFindingInvalidLine,
            SEClarificationFindingInvalidOptions,
            SEClarificationFindingInvalidPage,
            SEClarificationFindingInvalidRecommended,
        ],
    )
    def test_each_finding_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidClarificationFindingException)
        assert issubclass(SEInvalidClarificationFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_finding()
        assert ClarificationFinding.model_validate(finding.model_dump(by_alias=True)) == finding
        assert ClarificationFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
