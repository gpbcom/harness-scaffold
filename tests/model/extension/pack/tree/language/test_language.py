from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.tree.language.exception import (
    SETreeLanguageInvalidFunction,
    SETreeLanguageInvalidId,
    SETreeLanguageInvalidModule,
    SETreeLanguageInvalidSuffixes,
)
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage


class TestLanguage:
    def test_defaults(self) -> None:
        for field in ("id", "suffixes", "module", "function"):
            assert TreeLanguage.model_fields[field].is_required()

    def test_full_valid_construction(self) -> None:
        language = TreeLanguage.model_validate(
            {"id": "  my-lang2  ", "suffixes": (" .A ", ".Bc"), "module": " a.b_c ", "function": " load_it "}
        )

        assert language.id == "my-lang2"
        assert language.suffixes == [".a", ".bc"]
        assert language.module == "a.b_c"
        assert language.function == "load_it"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SETreeLanguageInvalidId),
            ("suffixes", SETreeLanguageInvalidSuffixes),
            ("module", SETreeLanguageInvalidModule),
            ("function", SETreeLanguageInvalidFunction),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"id": "lang", "suffixes": [".l"], "module": "mod", "function": "fn"}
        data[field] = None

        with pytest.raises(exception):
            TreeLanguage.model_validate(data)

    def test_a_suffix_in_upper_case_is_stored_in_lower_case(self) -> None:
        language = TreeLanguage(id="lang", suffixes=[".PY"], module="mod", function="fn")

        assert language.suffixes == [".py"]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SETreeLanguageInvalidId),
            ("id", "   ", SETreeLanguageInvalidId),
            ("id", "Python", SETreeLanguageInvalidId),
            ("id", "my_lang", SETreeLanguageInvalidId),
            ("id", "-lang", SETreeLanguageInvalidId),
            ("id", "my--lang", SETreeLanguageInvalidId),
            ("id", 5, SETreeLanguageInvalidId),
            ("id", True, SETreeLanguageInvalidId),
            ("suffixes", [], SETreeLanguageInvalidSuffixes),
            ("suffixes", ["py"], SETreeLanguageInvalidSuffixes),
            ("suffixes", [""], SETreeLanguageInvalidSuffixes),
            ("suffixes", ["."], SETreeLanguageInvalidSuffixes),
            ("suffixes", [".py", ".PY"], SETreeLanguageInvalidSuffixes),
            ("suffixes", [".py", ".py"], SETreeLanguageInvalidSuffixes),
            ("suffixes", ".py", SETreeLanguageInvalidSuffixes),
            ("suffixes", [5], SETreeLanguageInvalidSuffixes),
            ("suffixes", [True], SETreeLanguageInvalidSuffixes),
            ("suffixes", True, SETreeLanguageInvalidSuffixes),
            ("module", "", SETreeLanguageInvalidModule),
            ("module", "   ", SETreeLanguageInvalidModule),
            ("module", "tree-sitter-python", SETreeLanguageInvalidModule),
            ("module", "tree sitter", SETreeLanguageInvalidModule),
            ("module", "a..b", SETreeLanguageInvalidModule),
            ("module", 5, SETreeLanguageInvalidModule),
            ("module", True, SETreeLanguageInvalidModule),
            ("function", "", SETreeLanguageInvalidFunction),
            ("function", "   ", SETreeLanguageInvalidFunction),
            ("function", "1fn", SETreeLanguageInvalidFunction),
            ("function", "a.b", SETreeLanguageInvalidFunction),
            ("function", "a b", SETreeLanguageInvalidFunction),
            ("function", 5, SETreeLanguageInvalidFunction),
            ("function", True, SETreeLanguageInvalidFunction),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"id": "lang", "suffixes": [".l"], "module": "mod", "function": "fn"}
        data[field] = value

        with pytest.raises(exception):
            TreeLanguage.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TreeLanguage.model_validate(
                {"id": "lang", "suffixes": [".l"], "module": "mod", "function": "fn", "colour": "red"}
            )

    def test_the_model_is_frozen(self) -> None:
        language = TreeLanguage(id="lang", suffixes=[".l"], module="mod", function="fn")

        with pytest.raises(ValidationError):
            language.id = "other"

    def test_round_trip(self) -> None:
        language = TreeLanguage(id="lang", suffixes=[".l", ".m"], module="a.b_c", function="fn")

        assert TreeLanguage.model_validate(language.model_dump()) == language
        assert TreeLanguage.model_validate_json(language.model_dump_json()) == language
