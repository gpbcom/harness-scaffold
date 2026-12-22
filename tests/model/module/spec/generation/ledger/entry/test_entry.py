from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.entry.exception import (
    SEGenerationEntryInvalidDigest,
    SEGenerationEntryInvalidItemId,
    SEGenerationEntryInvalidPath,
    SEGenerationEntryInvalidSpecId,
    SEInvalidGenerationEntryException,
)

DIGEST = "b" * 64


def an_entry(**changes: JsonValue) -> GenerationEntry:
    data: Dict[str, JsonValue] = {
        "item-id": "TT-02.1",
        "spec-id": "D3",
        "path": "docs/specs/06-decisions/d3.md",
    }
    data.update(changes)
    return GenerationEntry.model_validate(data)


class TestGenerationEntry:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            GenerationEntry.model_validate({})
        assert an_entry().digest is None

    @pytest.mark.parametrize("field", ["item-id", "spec-id", "path"])
    def test_no_required_field_has_a_default(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"item-id": "TT-02.1", "spec-id": "D3", "path": "a/b.md"}
        del data[field]
        with pytest.raises(ValidationError):
            GenerationEntry.model_validate(data)

    def test_full_valid_construction(self) -> None:
        entry = GenerationEntry(item_id="TT-05", spec_id="Q1", path="docs/q1.md", digest=DIGEST)
        assert (entry.item_id, entry.spec_id, entry.path, entry.digest) == ("TT-05", "Q1", "docs/q1.md", DIGEST)

    def test_the_kebab_case_keys_are_accepted(self) -> None:
        entry = an_entry()
        assert (entry.item_id, entry.spec_id) == ("TT-02.1", "D3")

    def test_the_snake_case_names_are_accepted(self) -> None:
        entry = GenerationEntry.model_validate({"item_id": "TT-02.1", "spec_id": "D3", "path": "a.md"})
        assert (entry.item_id, entry.spec_id) == ("TT-02.1", "D3")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("item-id", SEGenerationEntryInvalidItemId),
            ("spec-id", SEGenerationEntryInvalidSpecId),
            ("path", SEGenerationEntryInvalidPath),
        ],
    )
    def test_none_is_refused_for_a_required_field(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: None})

    def test_none_becomes_the_default(self) -> None:
        assert an_entry(digest=None).digest is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("item-id", "", SEGenerationEntryInvalidItemId),
            ("item-id", "   ", SEGenerationEntryInvalidItemId),
            ("item-id", "TT 02", SEGenerationEntryInvalidItemId),
            ("item-id", 3, SEGenerationEntryInvalidItemId),
            ("item-id", True, SEGenerationEntryInvalidItemId),
            ("spec-id", "", SEGenerationEntryInvalidSpecId),
            ("spec-id", "D 3", SEGenerationEntryInvalidSpecId),
            ("spec-id", 3, SEGenerationEntryInvalidSpecId),
            ("spec-id", True, SEGenerationEntryInvalidSpecId),
            ("path", "", SEGenerationEntryInvalidPath),
            ("path", "   ", SEGenerationEntryInvalidPath),
            ("path", 3, SEGenerationEntryInvalidPath),
            ("path", True, SEGenerationEntryInvalidPath),
            ("path", "/a/b.md", SEGenerationEntryInvalidPath),
            ("path", "a\\b.md", SEGenerationEntryInvalidPath),
            ("path", "C:/a/b.md", SEGenerationEntryInvalidPath),
            ("path", "a/../b.md", SEGenerationEntryInvalidPath),
            ("path", "../b.md", SEGenerationEntryInvalidPath),
            ("path", "a/./b.md", SEGenerationEntryInvalidPath),
            ("path", ".", SEGenerationEntryInvalidPath),
            ("digest", "", SEGenerationEntryInvalidDigest),
            ("digest", "b" * 63, SEGenerationEntryInvalidDigest),
            ("digest", "B" * 64, SEGenerationEntryInvalidDigest),
            ("digest", "z" * 64, SEGenerationEntryInvalidDigest),
            ("digest", 3, SEGenerationEntryInvalidDigest),
            ("digest", True, SEGenerationEntryInvalidDigest),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: bad})

    def test_the_text_fields_are_stripped(self) -> None:
        entry = an_entry(**{"item-id": " TT-02.1 ", "spec-id": " D3 ", "path": " a/b.md ", "digest": f" {DIGEST} "})
        assert (entry.item_id, entry.spec_id, entry.path, entry.digest) == ("TT-02.1", "D3", "a/b.md", DIGEST)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_entry(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_entry().digest = DIGEST

    @pytest.mark.parametrize(
        "exception",
        [
            SEGenerationEntryInvalidDigest,
            SEGenerationEntryInvalidItemId,
            SEGenerationEntryInvalidPath,
            SEGenerationEntryInvalidSpecId,
        ],
    )
    def test_each_entry_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidGenerationEntryException)
        assert issubclass(SEInvalidGenerationEntryException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        entry = an_entry(digest=DIGEST)
        dumped = entry.model_dump(by_alias=True)
        assert "spec-id" in dumped
        assert GenerationEntry.model_validate(dumped) == entry
        assert GenerationEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry
