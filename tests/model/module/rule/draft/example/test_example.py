from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.draft.example.example import RuleDraftExample
from hscaffold.model.module.rule.draft.example.exception import (
    SEInvalidRuleDraftExampleException,
    SERuleDraftExampleInvalidName,
    SERuleDraftExampleInvalidText,
)


def an_example_data() -> Dict[str, JsonValue]:
    return {"name": "src/app/Main.java", "text": "class Main {}\n"}


class TestRuleDraftExample:
    def test_defaults(self) -> None:
        example = RuleDraftExample.model_validate(an_example_data())

        assert example.name == "src/app/Main.java"
        assert example.text == "class Main {}\n"

    def test_full_valid_construction(self) -> None:
        example = RuleDraftExample.model_validate({"name": "  a/b/c.py  ", "text": "  x = 1\r\n\r\n  "})

        assert example.name == "a/b/c.py"
        assert example.text == "  x = 1\r\n\r\n  "

    def test_none_becomes_the_default(self) -> None:
        for field, exception in (("name", SERuleDraftExampleInvalidName), ("text", SERuleDraftExampleInvalidText)):
            data = an_example_data()
            data[field] = None

            with pytest.raises(exception):
                RuleDraftExample.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SERuleDraftExampleInvalidName),
            ("name", 5, SERuleDraftExampleInvalidName),
            ("name", "", SERuleDraftExampleInvalidName),
            ("name", "   ", SERuleDraftExampleInvalidName),
            ("name", "/etc/a.py", SERuleDraftExampleInvalidName),
            ("name", "\\a.py", SERuleDraftExampleInvalidName),
            ("name", "C:/a.py", SERuleDraftExampleInvalidName),
            ("name", "C:\\a.py", SERuleDraftExampleInvalidName),
            ("name", "a/", SERuleDraftExampleInvalidName),
            ("name", "a\\", SERuleDraftExampleInvalidName),
            ("name", "a//b.py", SERuleDraftExampleInvalidName),
            ("name", "./a.py", SERuleDraftExampleInvalidName),
            ("name", "a/./b.py", SERuleDraftExampleInvalidName),
            ("name", "../a.py", SERuleDraftExampleInvalidName),
            ("name", "a/../b.py", SERuleDraftExampleInvalidName),
            ("text", None, SERuleDraftExampleInvalidText),
            ("text", 5, SERuleDraftExampleInvalidText),
            ("text", "", SERuleDraftExampleInvalidText),
            ("text", " \n\t ", SERuleDraftExampleInvalidText),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = an_example_data()
        data[field] = value

        with pytest.raises(exception):
            RuleDraftExample.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SERuleDraftExampleInvalidName), ("text", SERuleDraftExampleInvalidText)],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        data = an_example_data()
        del data[field]

        with pytest.raises(exception):
            RuleDraftExample.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SERuleDraftExampleInvalidName, SERuleDraftExampleInvalidText],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleDraftExampleException)
        assert issubclass(SEInvalidRuleDraftExampleException, SEInvalidModelException)

    def test_a_backslash_in_the_name_becomes_a_slash(self) -> None:
        example = RuleDraftExample.model_validate({"name": "src\\app\\Main.java", "text": "x"})

        assert example.name == "src/app/Main.java"

    def test_the_text_keeps_its_spaces_and_line_ends(self) -> None:
        text = "\n  indented\r\n\ttabbed  \n\n"

        assert RuleDraftExample.model_validate({"name": "a.py", "text": text}).text == text

    def test_rejects_unknown_keys(self) -> None:
        data = an_example_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RuleDraftExample.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        example = RuleDraftExample.model_validate(an_example_data())

        with pytest.raises(ValidationError):
            example.name = "other.py"

    def test_round_trip(self) -> None:
        example = RuleDraftExample.model_validate(an_example_data())

        assert RuleDraftExample.model_validate(example.model_dump()) == example
        assert RuleDraftExample.model_validate_json(example.model_dump_json()) == example
