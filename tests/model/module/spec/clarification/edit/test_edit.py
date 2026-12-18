from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.edit.exception import (
    SEClarificationEditInvalidAfter,
    SEClarificationEditInvalidBefore,
    SEClarificationEditInvalidLine,
    SEClarificationEditInvalidPage,
    SEClarificationEditUnchanged,
    SEInvalidClarificationEditException,
)


def an_edit(**changes: JsonValue) -> ClarificationEdit:
    data: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "before": "  old text", "after": "  new text"}
    data.update(changes)
    return ClarificationEdit.model_validate(data)


class TestClarificationEdit:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ClarificationEdit.model_validate({})

    @pytest.mark.parametrize("field", ["page", "line", "before", "after"])
    def test_no_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "before": "old", "after": "new"}
        del data[field]
        with pytest.raises(ValidationError):
            ClarificationEdit.model_validate(data)

    def test_full_valid_construction(self) -> None:
        edit = ClarificationEdit(page="a/b.md", line=3, before="  old", after="new\nlines")
        assert (edit.page, edit.line, edit.before, edit.after) == ("a/b.md", 3, "  old", "new\nlines")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("page", SEClarificationEditInvalidPage),
            ("line", SEClarificationEditInvalidLine),
            ("before", SEClarificationEditInvalidBefore),
            ("after", SEClarificationEditInvalidAfter),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_edit(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("page", "", SEClarificationEditInvalidPage),
            ("page", "   ", SEClarificationEditInvalidPage),
            ("page", 3, SEClarificationEditInvalidPage),
            ("page", "a\\b.md", SEClarificationEditInvalidPage),
            ("page", "/a/b.md", SEClarificationEditInvalidPage),
            ("page", "C:/a/b.md", SEClarificationEditInvalidPage),
            ("page", "a/../b.md", SEClarificationEditInvalidPage),
            ("page", "../b.md", SEClarificationEditInvalidPage),
            ("page", "a/./b.md", SEClarificationEditInvalidPage),
            ("page", "a//b.md", SEClarificationEditInvalidPage),
            ("line", 0, SEClarificationEditInvalidLine),
            ("line", -1, SEClarificationEditInvalidLine),
            ("line", True, SEClarificationEditInvalidLine),
            ("line", "3", SEClarificationEditInvalidLine),
            ("line", "three", SEClarificationEditInvalidLine),
            ("before", 7, SEClarificationEditInvalidBefore),
            ("before", "one\ntwo", SEClarificationEditInvalidBefore),
            ("before", "one\rtwo", SEClarificationEditInvalidBefore),
            ("after", 7, SEClarificationEditInvalidAfter),
            ("after", "one\rtwo", SEClarificationEditInvalidAfter),
            ("after", "one\r\ntwo", SEClarificationEditInvalidAfter),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_edit(**{field: bad})

    def test_the_line_minimum_is_one(self) -> None:
        assert ClarificationEdit.LINE_MIN == 1
        assert an_edit(line=1).line == 1

    def test_the_page_is_stripped(self) -> None:
        assert an_edit(page=" a/b.md ").page == "a/b.md"

    def test_before_and_after_are_kept_exactly(self) -> None:
        edit = an_edit(before="   indented ", after="\t trailing  ")
        assert (edit.before, edit.after) == ("   indented ", "\t trailing  ")

    def test_before_may_be_empty(self) -> None:
        assert an_edit(before="", after="added").before == ""

    def test_after_may_be_empty(self) -> None:
        assert an_edit(after="").after == ""

    def test_after_may_hold_line_feeds(self) -> None:
        assert an_edit(after="one\ntwo\n").after == "one\ntwo\n"

    @pytest.mark.parametrize(("before", "after"), [("same", "same"), ("", ""), ("  same ", "  same ")])
    def test_an_edit_that_changes_nothing_is_refused(self, before: str, after: str) -> None:
        with pytest.raises(SEClarificationEditUnchanged):
            an_edit(before=before, after=after)

    def test_an_edit_that_only_changes_spaces_is_kept(self) -> None:
        assert an_edit(before="text", after="text ").after == "text "

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_edit(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_edit().line = 4

    @pytest.mark.parametrize(
        "exception",
        [
            SEClarificationEditInvalidAfter,
            SEClarificationEditInvalidBefore,
            SEClarificationEditInvalidLine,
            SEClarificationEditInvalidPage,
            SEClarificationEditUnchanged,
        ],
    )
    def test_each_edit_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidClarificationEditException)
        assert issubclass(SEInvalidClarificationEditException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        edit = an_edit(before="  old ", after="new\nline")
        assert ClarificationEdit.model_validate(edit.model_dump(by_alias=True)) == edit
        assert ClarificationEdit.model_validate_json(edit.model_dump_json(by_alias=True)) == edit
