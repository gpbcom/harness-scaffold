from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.install.rendering.exception import (
    SEInvalidRenderedRuleFilesException,
    SERenderedRuleFilesInvalidTexts,
)
from hscaffold.model.module.adoption.install.rendering.rendering import RenderedRuleFiles


class TestRenderedRuleFiles:
    def valid(self) -> Dict[str, JsonValue]:
        return {"texts": {".harness/rules/index.md": "# Rules\n"}}

    def test_defaults(self) -> None:
        assert RenderedRuleFiles().texts == []

    def test_full_valid_construction(self) -> None:
        files = RenderedRuleFiles.model_validate({"texts": {" rules/index.md ": "# Rules\n\n"}})

        assert files.texts == [TextEntry(key="rules/index.md", value="# Rules\n\n")]

    def test_a_mapping_is_read_into_entries_in_its_order(self) -> None:
        files = RenderedRuleFiles.model_validate({"texts": {"b.md": "b", "a.md": "a"}})

        assert [entry.key for entry in files.texts] == ["b.md", "a.md"]

    @pytest.mark.parametrize(
        "texts",
        [[TextEntry(key="a.md", value="# A\n")], [{"key": "a.md", "value": "# A\n"}]],
    )
    def test_a_list_of_entries_or_of_their_mappings_is_accepted(self, texts: JsonValue) -> None:
        files = RenderedRuleFiles.model_validate({"texts": texts})

        assert files.texts == [TextEntry(key="a.md", value="# A\n")]

    def test_none_becomes_the_default(self) -> None:
        assert RenderedRuleFiles.model_validate({"texts": None}).texts == []

    @pytest.mark.parametrize(
        "value",
        [
            5,
            True,
            "rules/index.md",
            ["rules/index.md"],
            {"": "text"},
            {"/etc/index.md": "text"},
            {"../index.md": "text"},
            {"rules\\index.md": "text"},
            {".": "text"},
            {"index.md": ""},
            {"index.md": "  \n"},
            {"index.md": 5},
            {"index.md": None},
            {"index.md": "a", " index.md ": "b"},
            [{"key": "index.md"}],
            [{"key": "../index.md", "value": "a"}],
            [{"key": "index.md", "value": "  "}],
            [{"key": "index.md", "value": "a"}, {"key": "index.md", "value": "b"}],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERenderedRuleFilesInvalidTexts) as caught:
            RenderedRuleFiles.model_validate({"texts": value})

        assert isinstance(caught.value, SEInvalidRenderedRuleFilesException)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RenderedRuleFiles.model_validate(data)

    def test_round_trip(self) -> None:
        files = RenderedRuleFiles.model_validate(self.valid())

        written = files.model_dump()

        assert written == self.valid()
        assert RenderedRuleFiles.model_validate(written) == files
        assert RenderedRuleFiles.model_validate_json(files.model_dump_json()) == files
