from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.page.exception import (
    SEInvalidRulePageException,
    SERulePageInvalidCheck,
    SERulePageInvalidId,
    SERulePageInvalidRule,
    SERulePageInvalidTitle,
    SERulePageInvalidWhy,
)
from hscaffold.model.module.rule.page.page import RulePage


def _data() -> Dict[str, JsonValue]:
    return {"id": "TKT-1", "title": "Tests come first", "rule": "Write them.", "why": "Because.", "check": "Run them."}


class TestRulePage:
    def test_defaults(self) -> None:
        page = RulePage.model_validate(_data())

        assert page.id == "TKT-1"
        assert page.title == "Tests come first"
        assert page.rule == "Write them."
        assert page.why == "Because."
        assert page.check == "Run them."

    def test_full_valid_construction(self) -> None:
        page = RulePage(id=" TKT-22 ", title=" Big rule. ", rule=" R\r\nS ", why=" W ", check=" C\n")

        assert page.id == "TKT-22"
        assert page.title == "Big rule"
        assert page.rule == "R\nS"
        assert page.why == "W"
        assert page.check == "C"

    def test_none_becomes_the_default(self) -> None:
        data = _data()
        data["title"] = None

        with pytest.raises(SERulePageInvalidTitle):
            RulePage.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "tkt-1", SERulePageInvalidId),
            ("id", "TKT-0", SERulePageInvalidId),
            ("id", "", SERulePageInvalidId),
            ("id", 5, SERulePageInvalidId),
            ("id", True, SERulePageInvalidId),
            ("title", "", SERulePageInvalidTitle),
            ("title", ".", SERulePageInvalidTitle),
            ("title", "Two\nlines", SERulePageInvalidTitle),
            ("title", 5, SERulePageInvalidTitle),
            ("title", True, SERulePageInvalidTitle),
            ("rule", "", SERulePageInvalidRule),
            ("rule", "  \r\n ", SERulePageInvalidRule),
            ("rule", 5, SERulePageInvalidRule),
            ("rule", True, SERulePageInvalidRule),
            ("why", "", SERulePageInvalidWhy),
            ("why", " \n ", SERulePageInvalidWhy),
            ("why", ["a"], SERulePageInvalidWhy),
            ("why", True, SERulePageInvalidWhy),
            ("check", "", SERulePageInvalidCheck),
            ("check", "\r", SERulePageInvalidCheck),
            ("check", 5, SERulePageInvalidCheck),
            ("check", True, SERulePageInvalidCheck),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            RulePage.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERulePageInvalidCheck,
            SERulePageInvalidId,
            SERulePageInvalidRule,
            SERulePageInvalidTitle,
            SERulePageInvalidWhy,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRulePageException)
        assert issubclass(SEInvalidRulePageException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RulePage.model_validate(data)

    def test_a_missing_required_field_is_refused(self) -> None:
        data = _data()
        del data["why"]

        with pytest.raises(ValidationError):
            RulePage.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        page = RulePage.model_validate(_data())

        with pytest.raises(ValidationError):
            page.rule = "Other"

    def test_round_trip(self) -> None:
        page = RulePage.model_validate(_data())

        assert RulePage.model_validate(page.model_dump()) == page
        assert RulePage.model_validate_json(page.model_dump_json()) == page

    def test_the_title_loses_one_trailing_full_stop(self) -> None:
        data = _data()
        data["title"] = "Tests come first."

        assert RulePage.model_validate(data).title == "Tests come first"

    def test_the_markdown_parts_turn_crlf_and_cr_into_lf(self) -> None:
        page = RulePage(id="TKT-1", title="A", rule="a\r\nb", why="c\rd", check="e\r\nf")

        assert page.rule == "a\nb"
        assert page.why == "c\nd"
        assert page.check == "e\nf"

    def test_the_anchor_is_the_lowercase_id(self) -> None:
        assert RulePage.model_validate(_data()).anchor == "tkt-1"

    def test_the_id_pattern_is_pinned(self) -> None:
        assert RulePage.ID_PATTERN == r"^[A-Z][A-Z0-9]*-[1-9][0-9]*$"
