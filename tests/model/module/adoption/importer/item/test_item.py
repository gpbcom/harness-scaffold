from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.importer.item.exception import (
    SEImportItemInvalidFile,
    SEImportItemInvalidKind,
    SEImportItemInvalidLine,
    SEImportItemInvalidOwner,
    SEImportItemInvalidReason,
    SEImportItemInvalidSourceId,
    SEImportItemInvalidText,
    SEImportItemInvalidTitle,
    SEImportItemNoReason,
    SEInvalidImportItemException,
)
from hscaffold.model.module.adoption.importer.item.item import ImportItem


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "source-id": "FR3",
        "kind": "br",
        "title": "Users can log in",
        "text": "Users can log in.\nThey use a password.",
        "file": "docs/prd.md",
        "line": 12,
    }
    data.update(changes)
    return data


def an_item(**changes: JsonValue) -> ImportItem:
    return ImportItem.model_validate(a_data(**changes))


class TestImportItem:
    def test_defaults(self) -> None:
        item = an_item()
        assert item.source_id == "FR3"
        assert item.kind == "br"
        assert item.owner is None
        assert item.reason is None
        assert item.line == 12

    @pytest.mark.parametrize("field", ["source-id", "title", "text", "file", "line"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ImportItem.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        item = ImportItem(
            source_id="auth/User login",
            kind="req",
            owner="F2",
            title="User login",
            text="The system SHALL log users in.",
            file="openspec/specs/auth/spec.md",
            line=3,
            reason="Already described.",
        )
        assert item.source_id == "auth/User login"
        assert item.owner == "F2"
        assert item.reason == "Already described."

    def test_it_is_built_from_python_names(self) -> None:
        item = ImportItem(source_id="FR1", kind="br", title="T", text="x", file="a.md", line=1)
        assert item.model_dump(by_alias=True)["source-id"] == "FR1"

    def test_none_becomes_the_default(self) -> None:
        item = an_item(kind="br", owner=None, reason=None)
        assert item.owner is None
        assert item.reason is None

    def test_a_none_kind_with_a_reason_is_kept_as_none(self) -> None:
        assert an_item(kind=None, reason="Fits no page kind.").kind is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("source-id", "", SEImportItemInvalidSourceId),
            ("source-id", "   ", SEImportItemInvalidSourceId),
            ("source-id", "FR\n3", SEImportItemInvalidSourceId),
            ("source-id", 3, SEImportItemInvalidSourceId),
            ("source-id", None, SEImportItemInvalidSourceId),
            ("kind", "", SEImportItemInvalidKind),
            ("kind", 3, SEImportItemInvalidKind),
            ("owner", "", SEImportItemInvalidOwner),
            ("owner", "X1", SEImportItemInvalidOwner),
            ("owner", "F0", SEImportItemInvalidOwner),
            ("owner", "T1", SEImportItemInvalidOwner),
            ("owner", 3, SEImportItemInvalidOwner),
            ("title", "", SEImportItemInvalidTitle),
            ("title", "Two\nlines", SEImportItemInvalidTitle),
            ("title", "Two\rlines", SEImportItemInvalidTitle),
            ("title", 3, SEImportItemInvalidTitle),
            ("text", "", SEImportItemInvalidText),
            ("text", "   ", SEImportItemInvalidText),
            ("text", 3, SEImportItemInvalidText),
            ("file", "", SEImportItemInvalidFile),
            ("file", "/abs/prd.md", SEImportItemInvalidFile),
            ("file", "docs\\prd.md", SEImportItemInvalidFile),
            ("file", "../prd.md", SEImportItemInvalidFile),
            ("file", "docs/../../prd.md", SEImportItemInvalidFile),
            ("file", 3, SEImportItemInvalidFile),
            ("line", 0, SEImportItemInvalidLine),
            ("line", -1, SEImportItemInvalidLine),
            ("line", True, SEImportItemInvalidLine),
            ("line", "3", SEImportItemInvalidLine),
            ("line", None, SEImportItemInvalidLine),
            ("reason", "", SEImportItemInvalidReason),
            ("reason", "Two\nlines", SEImportItemInvalidReason),
            ("reason", 3, SEImportItemInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_item(**{field: bad})

    def test_an_item_without_a_kind_and_without_a_reason_is_refused(self) -> None:
        with pytest.raises(SEImportItemNoReason):
            an_item(kind=None)

    def test_an_item_without_a_kind_and_with_a_blank_reason_is_refused(self) -> None:
        with pytest.raises(SEInvalidImportItemException):
            an_item(kind=None, reason="  ")

    def test_the_kind_is_lower_cased_and_the_owner_upper_cased(self) -> None:
        item = an_item(kind=" BR ", owner=" f2 ")
        assert item.kind == "br"
        assert item.owner == "F2"

    @pytest.mark.parametrize("owner", ["F1", "F12", "T07", "T10"])
    def test_an_owner_is_accepted(self, owner: str) -> None:
        assert an_item(owner=owner).owner == owner

    def test_the_strings_are_stripped(self) -> None:
        item = an_item(**{"source-id": " FR3 ", "title": " Title ", "file": " a.md "})
        assert (item.source_id, item.title, item.file) == ("FR3", "Title", "a.md")

    def test_the_text_may_span_lines(self) -> None:
        assert an_item(text="a\nb").text == "a\nb"

    def test_the_line_minimum_is_one(self) -> None:
        assert ImportItem.LINE_MIN == 1
        assert an_item(line=1).line == 1

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEImportItemInvalidSourceId, match="Invalid source-id"):
            an_item(**{"source-id": ""})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_item().title = "other"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_item(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SEImportItemInvalidFile,
            SEImportItemInvalidKind,
            SEImportItemInvalidLine,
            SEImportItemInvalidOwner,
            SEImportItemInvalidReason,
            SEImportItemInvalidSourceId,
            SEImportItemInvalidText,
            SEImportItemInvalidTitle,
            SEImportItemNoReason,
        ):
            assert issubclass(exception, SEInvalidImportItemException)
        assert issubclass(SEInvalidImportItemException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        item = an_item(owner="F1", reason=None)
        assert ImportItem.model_validate(item.model_dump(by_alias=True)) == item
        assert ImportItem.model_validate_json(item.model_dump_json(by_alias=True)) == item
