from __future__ import annotations

import datetime
import re
from typing import Dict, List, Union

import pytest
import yaml
from pydantic import JsonValue

from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.schema.field.field import YamlFields


class TestYamlFields:
    PATH = "cells[0].score"

    def test_a_mapping_with_its_keys_is_returned(self) -> None:
        value: JsonValue = {"id": "plans", "title": "Plans", "part": "matrix"}

        assert YamlFields().mapping(value, self.PATH, ("id", "title"), ("part",)) == value

    def test_an_optional_key_of_a_mapping_may_be_left_out(self) -> None:
        assert YamlFields().mapping({"id": "plans"}, self.PATH, ("id",), ("part",)) == {"id": "plans"}

    @pytest.mark.parametrize("value", [None, "plans", 3, ["id"]])
    def test_a_value_that_is_no_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().mapping(value, self.PATH, ("id",))

    def test_a_mapping_at_the_root_is_named_benchmark(self) -> None:
        with pytest.raises(ValueError, match="benchmark"):
            YamlFields().mapping(None, "", ("id",))

    @pytest.mark.parametrize(
        ("value", "key"), [({"id": "plans", "colour": "blue"}, "colour"), ({"part": "matrix"}, "id")]
    )
    def test_an_unknown_or_a_missing_key_is_refused(self, value: Dict[str, JsonValue], key: str) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)) as error:
            YamlFields().mapping(value, self.PATH, ("id",), ("part",))

        assert key in str(error.value)

    @pytest.mark.parametrize("value", [[], ["a", 1]])
    def test_a_list_is_returned(self, value: List[JsonValue]) -> None:
        assert YamlFields().items(value, self.PATH) == value

    @pytest.mark.parametrize("value", [None, "a", 3, {"id": "a"}])
    def test_a_value_that_is_no_list_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().items(value, self.PATH)

    def test_a_text_is_returned_stripped(self) -> None:
        assert YamlFields().text("  A task graph.\n", self.PATH) == "A task graph."

    @pytest.mark.parametrize("value", ["", "   ", None, 3, True, ["a"]])
    def test_an_empty_or_non_string_text_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().text(value, self.PATH)

    def test_texts_are_returned_stripped_in_their_order(self) -> None:
        assert YamlFields().texts([" second ", "first"], self.PATH) == ["second", "first"]

    @pytest.mark.parametrize("value", [None, "a", [], [""], ["a", "  "], ["a", 2]])
    def test_texts_that_are_no_list_of_texts_or_are_empty_are_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().texts(value, self.PATH)

    def test_an_optional_text_is_returned_stripped(self) -> None:
        assert YamlFields().optional_text({"value": " 12 minutes "}, "value", "cells[0]") == "12 minutes"

    def test_an_absent_optional_text_is_none(self) -> None:
        assert YamlFields().optional_text({}, "value", "cells[0]") is None

    @pytest.mark.parametrize("value", ["", None, 12])
    def test_an_optional_text_that_is_no_text_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape("cells[0].value")):
            YamlFields().optional_text({"value": value}, "value", "cells[0]")

    @pytest.mark.parametrize(
        ("row", "default", "expected"),
        [
            ({}, False, False),
            ({}, True, True),
            ({"vendor": True}, False, True),
            ({"vendor": False}, True, False),
        ],
    )
    def test_a_flag_is_its_boolean_or_its_default(
        self, row: Dict[str, JsonValue], default: bool, expected: bool
    ) -> None:
        assert YamlFields().flag(row, "vendor", "cells[0]", default) is expected

    @pytest.mark.parametrize("value", [None, "yes", 0, 1])
    def test_a_flag_that_is_no_boolean_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape("cells[0].vendor")):
            YamlFields().flag({"vendor": value}, "vendor", "cells[0]", False)

    @pytest.mark.parametrize("value", [datetime.date(2026, 1, 31), yaml.safe_load("2026-01-31")])
    def test_a_date_given_as_such_or_written_in_yaml_is_returned(self, value: datetime.date) -> None:
        assert YamlFields().date(value, self.PATH) == datetime.date(2026, 1, 31)

    @pytest.mark.parametrize("value", [None, "2026-01-31", 20260131, datetime.datetime(2026, 1, 31, 12, 0)])
    def test_a_bad_date_is_refused(self, value: Union[JsonValue, datetime.date]) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().date(value, self.PATH)

    def test_a_known_id_is_returned(self) -> None:
        assert YamlFields().known("bmad", ["harness-scaffold", "bmad"], self.PATH) == "bmad"

    @pytest.mark.parametrize("value", ["unknown", "", None, 3])
    def test_an_unknown_id_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().known(value, ["bmad"], self.PATH)

    def test_an_unused_id_is_returned(self) -> None:
        assert YamlFields().unused("plans", ["tokens"], self.PATH) == "plans"

    def test_a_used_id_is_refused(self) -> None:
        with pytest.raises(ValueError, match=re.escape(self.PATH)):
            YamlFields().unused("plans", ["tokens", "plans"], self.PATH)

    def test_sources_are_read_with_no_read_date_and_no_vendor_by_default(self) -> None:
        row: Dict[str, JsonValue] = {"sources": [{"url": " https://example.org/a "}, {"url": "http://example.org/b"}]}

        assert YamlFields().sources(row, "cells[0]") == [
            Source(url="https://example.org/a", read=None, vendor=False),
            Source(url="http://example.org/b", read=None, vendor=False),
        ]

    def test_a_source_keeps_its_read_date_and_its_vendor_flag(self) -> None:
        row: Dict[str, JsonValue] = yaml.safe_load(
            "sources: [{url: 'https://example.org/a', read: 2026-12-01, vendor: true}]"
        )
        day = datetime.date(2026, 12, 1)

        assert YamlFields().sources(row, "cells[0]") == [Source(url="https://example.org/a", read=day, vendor=True)]

    def test_a_row_without_sources_has_none(self) -> None:
        assert YamlFields().sources({}, "cells[0]") == []

    @pytest.mark.parametrize(
        ("sources", "path"),
        [
            ("https://example.org", "cells[0].sources"),
            (["https://example.org"], "cells[0].sources[0]"),
            ([{}], "cells[0].sources[0]"),
            ([{"url": "https://example.org", "colour": "blue"}], "cells[0].sources[0]"),
            ([{"url": ""}], "cells[0].sources[0].url"),
            ([{"url": "ftp://example.org"}], "cells[0].sources[0].url"),
            ([{"url": "example.org"}], "cells[0].sources[0].url"),
            ([{"url": "https://example.org", "read": "2026-12-01"}], "cells[0].sources[0].read"),
            ([{"url": "https://example.org", "vendor": "yes"}], "cells[0].sources[0].vendor"),
        ],
    )
    def test_a_source_that_breaks_the_format_is_refused(self, sources: JsonValue, path: str) -> None:
        with pytest.raises(ValueError, match=re.escape(path)):
            YamlFields().sources({"sources": sources}, "cells[0]")
