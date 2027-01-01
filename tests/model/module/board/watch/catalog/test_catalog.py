from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.catalog.exception import (
    SEBoardWatchCatalogInvalidOwnMarker,
    SEBoardWatchCatalogInvalidProtectedNames,
    SEBoardWatchCatalogInvalidProtectedPaths,
    SEBoardWatchCatalogInvalidReasons,
    SEBoardWatchCatalogInvalidReservedWords,
    SEBoardWatchCatalogMissingReason,
    SEInvalidBoardWatchCatalogException,
)
from hscaffold.model.module.board.watch.catalog.reason.reason import WatchReasonTexts

LIST_FIELDS = [
    ("protected-paths", SEBoardWatchCatalogInvalidProtectedPaths),
    ("protected-names", SEBoardWatchCatalogInvalidProtectedNames),
    ("reserved-words", SEBoardWatchCatalogInvalidReservedWords),
]


def sentences() -> Dict[str, JsonValue]:
    return {reason.value: f"The reason is {reason.value}." for reason in WatchReason}


def a_catalog(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "own-marker": "<!-- board-watch -->",
        "protected-paths": [".github/*", "docs/harness/*"],
        "protected-names": ["CLAUDE.md"],
        "reserved-words": ["merge", "deploy"],
        "reasons": sentences(),
    }
    data.update({name.replace("_", "-"): value for name, value in changes.items()})
    return data


class TestBoardWatchCatalog:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as raised:
            BoardWatchCatalog.model_validate({})
        assert {error["loc"] for error in raised.value.errors()} == {
            ("own-marker",),
            ("protected-paths",),
            ("protected-names",),
            ("reserved-words",),
            ("reasons",),
        }

    def test_full_valid_construction(self) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog())
        assert catalog.own_marker == "<!-- board-watch -->"
        assert catalog.protected_paths == [".github/*", "docs/harness/*"]
        assert catalog.protected_names == ["CLAUDE.md"]
        assert catalog.reserved_words == ["merge", "deploy"]
        assert catalog.reasons == WatchReasonTexts.model_validate(sentences())

    def test_the_fields_are_also_taken_by_their_python_names(self) -> None:
        data = {name.replace("-", "_"): value for name, value in a_catalog().items()}
        assert BoardWatchCatalog.model_validate(data) == BoardWatchCatalog.model_validate(a_catalog())

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("own-marker", SEBoardWatchCatalogInvalidOwnMarker),
            ("reasons", SEBoardWatchCatalogInvalidReasons),
            *LIST_FIELDS,
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardWatchCatalog.model_validate({**a_catalog(), field: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["marker"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEBoardWatchCatalogInvalidOwnMarker):
            BoardWatchCatalog.model_validate(a_catalog(own_marker=value))

    @pytest.mark.parametrize("value", [[], "merge", 5, True, {}, [""], ["  "], [5], [True], [None]])
    @pytest.mark.parametrize(("field", "exception"), LIST_FIELDS)
    def test_a_bad_list_raises_the_exception_of_its_field(
        self, field: str, exception: Type[SEInvalidModelException], value: JsonValue
    ) -> None:
        with pytest.raises(exception):
            BoardWatchCatalog.model_validate({**a_catalog(), field: value})

    def test_a_watch_reason_texts_instance_is_taken(self) -> None:
        texts = WatchReasonTexts.model_validate(sentences())
        catalog = BoardWatchCatalog.model_validate({**a_catalog(), "reasons": texts})
        assert catalog == BoardWatchCatalog.model_validate(a_catalog())

    def test_the_sentences_are_stored_stripped(self) -> None:
        reasons = {**sentences(), "draft": "  It is a draft.  "}
        catalog = BoardWatchCatalog.model_validate(a_catalog(reasons=reasons))
        assert catalog.reason(WatchReason.DRAFT) == "It is a draft."

    @pytest.mark.parametrize("value", ["draft", 5, True, ["draft"]])
    def test_reasons_that_are_no_mapping_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEBoardWatchCatalogInvalidReasons):
            BoardWatchCatalog.model_validate(a_catalog(reasons=value))

    @pytest.mark.parametrize("sentence", ["", "   ", None, 5, True, ["A sentence."]])
    def test_a_reason_without_a_sentence_is_refused(self, sentence: JsonValue) -> None:
        with pytest.raises(SEBoardWatchCatalogInvalidReasons):
            BoardWatchCatalog.model_validate(a_catalog(reasons={**sentences(), "draft": sentence}))

    def test_an_unknown_reason_is_refused(self) -> None:
        with pytest.raises(SEBoardWatchCatalogInvalidReasons):
            BoardWatchCatalog.model_validate(a_catalog(reasons={**sentences(), "bored": "It is bored."}))

    @pytest.mark.parametrize("missing", list(WatchReason))
    def test_a_catalogue_missing_one_reason_is_refused(self, missing: WatchReason) -> None:
        reasons = sentences()
        del reasons[missing.value]
        with pytest.raises(SEBoardWatchCatalogMissingReason, match=missing.value):
            BoardWatchCatalog.model_validate(a_catalog(reasons=reasons))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            BoardWatchCatalog.model_validate({**a_catalog(), "schedule": "hourly"})

    def test_round_trip(self) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog())
        assert BoardWatchCatalog.model_validate(catalog.model_dump()) == catalog
        dumped = catalog.model_dump(by_alias=True, mode="json")
        assert set(dumped) == set(a_catalog())
        assert BoardWatchCatalog.model_validate(dumped) == catalog

    def test_a_dump_gives_back_the_mapping_it_was_read_from(self) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog())
        assert catalog.model_dump(mode="json", by_alias=True) == a_catalog()

    def test_a_dump_writes_the_reasons_in_the_order_of_watch_reason(self) -> None:
        reasons = dict(reversed(list(sentences().items())))
        catalog = BoardWatchCatalog.model_validate(a_catalog(reasons=reasons))
        dumped = catalog.model_dump(mode="json", by_alias=True)
        assert list(dumped["reasons"]) == [reason.value for reason in WatchReason]

    @pytest.mark.parametrize("key", list(WatchReason))
    def test_the_sentence_of_a_reason_is_given(self, key: WatchReason) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog())
        assert catalog.reason(key) == f"The reason is {key.value}."

    def test_reserved_words_are_stored_in_lower_case(self) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog(reserved_words=["Merge", " DEPLOY "]))
        assert catalog.reserved_words == ["merge", "deploy"]

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardWatchCatalogInvalidOwnMarker,
            SEBoardWatchCatalogInvalidProtectedNames,
            SEBoardWatchCatalogInvalidProtectedPaths,
            SEBoardWatchCatalogInvalidReasons,
            SEBoardWatchCatalogInvalidReservedWords,
            SEBoardWatchCatalogMissingReason,
        ],
    )
    def test_every_exception_is_a_catalog_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardWatchCatalogException)
        assert issubclass(SEInvalidBoardWatchCatalogException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        catalog = BoardWatchCatalog.model_validate(a_catalog())
        with pytest.raises(ValidationError):
            catalog.own_marker = "other"
