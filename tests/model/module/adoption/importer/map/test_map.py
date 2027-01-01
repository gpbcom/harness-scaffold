from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.map.exception import (
    SEImportMapInvalidAliases,
    SEImportMapInvalidChanges,
    SEImportMapInvalidPages,
    SEImportMapInvalidSource,
    SEImportMapUnknownPage,
    SEInvalidImportMapException,
)
from hscaffold.model.module.adoption.importer.map.map import ImportMap

PAGE_PATH = "docs/specs/02-functional/f01-a/business-rules/br-f1-04-rule.md"


def a_change() -> ImportedChange:
    return ImportedChange(name="c", file="openspec/changes/c", added=["a/One"])


def a_map(**changes: JsonValue) -> ImportMap:
    data: Dict[str, JsonValue] = {
        "source": "bmad",
        "aliases": {"FR3": "BR-F1-04"},
        "pages": {"BR-F1-04": PAGE_PATH},
    }
    data.update(changes)
    return ImportMap.model_validate(data)


class TestImportMap:
    def test_defaults(self) -> None:
        import_map = ImportMap.model_validate({"source": "openspec"})
        assert import_map.source is ImportSource.OPENSPEC
        assert import_map.aliases == []
        assert import_map.pages == []
        assert import_map.changes == []

    def test_a_missing_source_is_located_at_its_key(self) -> None:
        with pytest.raises(ValidationError) as caught:
            ImportMap.model_validate({})
        assert caught.value.errors()[0]["loc"] == ("source",)

    def test_full_valid_construction(self) -> None:
        change = a_change()
        import_map = ImportMap.model_validate(
            {
                "source": ImportSource.BMAD,
                "aliases": {"FR3": "BR-F1-04"},
                "pages": {"BR-F1-04": PAGE_PATH},
                "changes": [change],
            }
        )
        assert import_map.aliases == [TextEntry(key="FR3", value="BR-F1-04")]
        assert import_map.pages == [TextEntry(key="BR-F1-04", value=PAGE_PATH)]
        assert import_map.changes == [change]

    def test_a_mapping_is_read_into_entries_in_its_order(self) -> None:
        import_map = a_map(aliases={"FR9": "BR-F1-04", "FR3": "BR-F1-04"})
        assert [entry.key for entry in import_map.aliases] == ["FR9", "FR3"]

    def test_the_keys_and_values_of_a_mapping_are_stripped(self) -> None:
        import_map = a_map(aliases={" FR3 ": " BR-F1-04 "})
        assert import_map.aliases == [TextEntry(key="FR3", value="BR-F1-04")]

    @pytest.mark.parametrize(
        "aliases",
        [[TextEntry(key="FR3", value="BR-F1-04")], [{"key": "FR3", "value": "BR-F1-04"}]],
    )
    def test_a_list_of_entries_or_of_their_mappings_is_accepted(self, aliases: JsonValue) -> None:
        import_map = ImportMap.model_validate(
            {"source": "bmad", "aliases": aliases, "pages": [TextEntry(key="BR-F1-04", value=PAGE_PATH)]}
        )
        assert import_map == a_map()

    @pytest.mark.parametrize("field", ["aliases", "pages"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(ImportMap.model_validate({"source": "bmad", field: None}), field) == []

    def test_none_becomes_an_empty_list_of_changes(self) -> None:
        assert ImportMap.model_validate({"source": "bmad", "changes": None}).changes == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("source", "unknown", SEImportMapInvalidSource),
            ("source", 3, SEImportMapInvalidSource),
            ("aliases", "FR3", SEImportMapInvalidAliases),
            ("aliases", {"FR3": 3}, SEImportMapInvalidAliases),
            ("aliases", {"": "BR-F1-04"}, SEImportMapInvalidAliases),
            ("aliases", {"FR3": ""}, SEImportMapInvalidAliases),
            ("pages", "page", SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": 3}, SEImportMapInvalidPages),
            ("pages", {"": PAGE_PATH}, SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": ""}, SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": "/abs/page.md"}, SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": "docs\\page.md"}, SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": "../page.md"}, SEImportMapInvalidPages),
            ("aliases", 3, SEImportMapInvalidAliases),
            ("aliases", [3], SEImportMapInvalidAliases),
            ("aliases", [{"key": "FR3"}], SEImportMapInvalidAliases),
            ("aliases", {"FR3": "BR-F1-04", " FR3 ": "BR-F1-04"}, SEImportMapInvalidAliases),
            (
                "aliases",
                [{"key": "FR3", "value": "BR-F1-04"}, {"key": "FR3", "value": "BR-F1-04"}],
                SEImportMapInvalidAliases,
            ),
            ("pages", [3], SEImportMapInvalidPages),
            ("pages", [{"key": "BR-F1-04", "value": "../page.md"}], SEImportMapInvalidPages),
            ("pages", {"BR-F1-04": PAGE_PATH, " BR-F1-04 ": PAGE_PATH}, SEImportMapInvalidPages),
            (
                "pages",
                [{"key": "BR-F1-04", "value": PAGE_PATH}, {"key": "BR-F1-04", "value": PAGE_PATH}],
                SEImportMapInvalidPages,
            ),
            ("changes", "change", SEImportMapInvalidChanges),
            ("changes", [3], SEImportMapInvalidChanges),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_map(**{field: bad})

    def test_an_alias_to_a_page_that_is_not_in_pages_is_refused(self) -> None:
        with pytest.raises(SEImportMapUnknownPage):
            a_map(aliases={"FR3": "BR-F1-99"})

    def test_an_alias_with_no_pages_at_all_is_refused(self) -> None:
        with pytest.raises(SEImportMapUnknownPage):
            a_map(pages={})

    def test_a_page_with_no_alias_is_accepted(self) -> None:
        assert a_map(aliases={}).aliases == []

    def test_page_of_gives_the_page_that_took_the_source_id(self) -> None:
        assert a_map().page_of("FR3") == "BR-F1-04"

    def test_page_of_gives_none_for_a_source_id_not_imported(self) -> None:
        assert a_map().page_of("FR9") is None

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_map().source = ImportSource.OPENSPEC

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_map(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        exceptions: List[Type[SEInvalidImportMapException]] = [
            SEImportMapInvalidAliases,
            SEImportMapInvalidChanges,
            SEImportMapInvalidPages,
            SEImportMapInvalidSource,
            SEImportMapUnknownPage,
        ]
        for exception in exceptions:
            assert issubclass(exception, SEInvalidImportMapException)
        assert issubclass(SEInvalidImportMapException, SEInvalidModelException)

    def test_the_import_map_file_of_today_is_read_and_dumped_back_unchanged(self) -> None:
        written = {
            "source": "bmad",
            "aliases": {"FR9": "BR-F1-04", "FR3": "BR-F1-04"},
            "pages": {"BR-F1-04": PAGE_PATH},
            "changes": [{"name": "c", "file": "openspec/changes/c", "added": ["a/One"], "modified": [], "removed": []}],
        }
        import_map = ImportMap.model_validate(written)
        compact = json.dumps(written, separators=(",", ":"))
        assert json.dumps(import_map.model_dump(by_alias=True, mode="json"), separators=(",", ":")) == compact
        assert import_map.model_dump_json(by_alias=True) == compact
        assert import_map.model_dump()["aliases"] == written["aliases"]

    def test_round_trip(self) -> None:
        import_map = a_map(changes=[a_change().model_dump(by_alias=True)])
        assert ImportMap.model_validate(import_map.model_dump(by_alias=True)) == import_map
        assert ImportMap.model_validate_json(import_map.model_dump_json(by_alias=True)) == import_map
