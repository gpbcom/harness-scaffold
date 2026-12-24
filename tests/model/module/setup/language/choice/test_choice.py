from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.language.choice.exception import (
    SEInvalidLanguageChoiceException,
    SELanguageChoiceInvalidEntry,
    SELanguageChoiceInvalidId,
    SELanguageChoiceInvalidToolchain,
)


class TestLanguageChoice:
    def test_defaults(self) -> None:
        choice = LanguageChoice(id="python")
        assert choice.toolchain is None

    def test_full_valid_construction(self) -> None:
        choice = LanguageChoice(id=" typescript ", toolchain=" npm ")
        assert choice.id == "typescript"
        assert choice.toolchain == "npm"

    def test_none_becomes_the_default(self) -> None:
        assert LanguageChoice.model_validate({"id": "python", "toolchain": None}).toolchain is None

    @pytest.mark.parametrize("value", ["python", " python ", "c-sharp"])
    def test_a_good_id_is_accepted(self, value: str) -> None:
        assert LanguageChoice(id=value).id == value.strip()

    @pytest.mark.parametrize("value", ["npm", " pnpm ", "uv"])
    def test_a_good_toolchain_is_accepted(self, value: str) -> None:
        assert LanguageChoice(id="x", toolchain=value).toolchain == value.strip()

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("id", "", SELanguageChoiceInvalidId),
            ("id", "  ", SELanguageChoiceInvalidId),
            ("id", None, SELanguageChoiceInvalidId),
            ("id", 5, SELanguageChoiceInvalidId),
            ("id", True, SELanguageChoiceInvalidId),
            ("toolchain", "", SELanguageChoiceInvalidToolchain),
            ("toolchain", "  ", SELanguageChoiceInvalidToolchain),
            ("toolchain", 5, SELanguageChoiceInvalidToolchain),
            ("toolchain", ["npm"], SELanguageChoiceInvalidToolchain),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"id": "python"}
        data[field] = value
        with pytest.raises(error):
            LanguageChoice.model_validate(data)

    def test_a_bad_value_is_an_invalid_language_choice_exception(self) -> None:
        with pytest.raises(SEInvalidLanguageChoiceException):
            LanguageChoice(id="")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LanguageChoice.model_validate({"id": "python", "extra": 1})

    def test_a_bare_string_is_the_id(self) -> None:
        assert LanguageChoice.model_validate("python") == LanguageChoice(id="python")

    @pytest.mark.parametrize("entry", [5, True, 1.5, ["python"], None])
    def test_an_entry_that_is_neither_a_string_nor_a_mapping_is_refused(self, entry: JsonValue) -> None:
        with pytest.raises(SELanguageChoiceInvalidEntry):
            LanguageChoice.model_validate(entry)

    def test_the_config_of_a_default_toolchain_is_written_as_the_id(self) -> None:
        config = LanguageChoice(id="python").to_config()
        assert config == LanguageConfig(id="python")
        assert config.model_dump(mode="json") == "python"

    def test_the_config_of_another_toolchain_is_written_as_a_mapping(self) -> None:
        config = LanguageChoice(id="typescript", toolchain="npm").to_config()
        assert config == LanguageConfig(id="typescript", toolchain="npm")
        assert config.model_dump(mode="json") == {"id": "typescript", "toolchain": "npm"}

    def test_round_trip(self) -> None:
        choice = LanguageChoice(id="typescript", toolchain="npm")
        assert LanguageChoice.model_validate(choice.model_dump()) == choice
        assert LanguageChoice.model_validate_json(choice.model_dump_json()) == choice
        assert LanguageChoice.model_validate(choice.to_config().model_dump(mode="json")) == choice
