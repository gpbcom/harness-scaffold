from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.module.setup.generation.raw.file.exception import (
    SEInvalidRawFileException,
    SERawFileInvalidKind,
    SERawFileInvalidPath,
    SERawFileInvalidTemplate,
    SERawFileInvalidText,
    SERawFileInvalidTool,
)
from hscaffold.model.module.setup.generation.raw.file.file import RawFile


def a_raw_file() -> Dict[str, JsonValue]:
    return {
        "path": ".claude/rules/tickets.md",
        "text": "# Rules\n",
        "tool": "claude-code",
        "template": "rule/tickets",
        "kind": "rule",
    }


class TestRawFile:
    def test_defaults(self) -> None:
        raw = RawFile.model_validate(a_raw_file())

        assert raw.path == ".claude/rules/tickets.md"
        assert raw.text == "# Rules\n"
        assert raw.tool == "claude-code"
        assert raw.template == "rule/tickets"
        assert raw.kind == ManagedFileKind.RULE

    def test_full_valid_construction(self) -> None:
        raw = RawFile.model_validate(
            {
                "path": " .github/workflows/ci.yml ",
                "text": "  on: push\r\n\n",
                "tool": " github ",
                "template": " pipeline/ci ",
                "kind": ManagedFileKind.CI,
            }
        )

        assert raw.path == ".github/workflows/ci.yml"
        assert raw.text == "  on: push\r\n\n"
        assert raw.tool == "github"
        assert raw.template == "pipeline/ci"
        assert raw.kind == ManagedFileKind.CI

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("path", SERawFileInvalidPath),
            ("text", SERawFileInvalidText),
            ("tool", SERawFileInvalidTool),
            ("template", SERawFileInvalidTemplate),
            ("kind", SERawFileInvalidKind),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_raw_file()
        data[field] = None

        with pytest.raises(exception):
            RawFile.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SERawFileInvalidPath),
            ("path", "   ", SERawFileInvalidPath),
            ("path", "/etc/passwd", SERawFileInvalidPath),
            ("path", "rules\\tickets.md", SERawFileInvalidPath),
            ("path", 5, SERawFileInvalidPath),
            ("text", 5, SERawFileInvalidText),
            ("text", ["# Rules"], SERawFileInvalidText),
            ("tool", "", SERawFileInvalidTool),
            ("tool", "  ", SERawFileInvalidTool),
            ("tool", 5, SERawFileInvalidTool),
            ("template", "", SERawFileInvalidTemplate),
            ("template", "  ", SERawFileInvalidTemplate),
            ("template", True, SERawFileInvalidTemplate),
            ("kind", "", SERawFileInvalidKind),
            ("kind", "poem", SERawFileInvalidKind),
            ("kind", 5, SERawFileInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_raw_file()
        data[field] = value

        with pytest.raises(exception):
            RawFile.model_validate(data)

    def test_an_empty_text_is_accepted(self) -> None:
        data = a_raw_file()
        data["text"] = ""

        assert RawFile.model_validate(data).text == ""

    @pytest.mark.parametrize(
        "exception",
        [
            SERawFileInvalidKind,
            SERawFileInvalidPath,
            SERawFileInvalidTemplate,
            SERawFileInvalidText,
            SERawFileInvalidTool,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRawFileException)
        assert issubclass(SEInvalidRawFileException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_raw_file()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RawFile.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        raw = RawFile.model_validate(a_raw_file())

        with pytest.raises(ValidationError):
            raw.text = "other"

    def test_round_trip(self) -> None:
        raw = RawFile.model_validate(a_raw_file())

        assert RawFile.model_validate(raw.model_dump()) == raw
        assert RawFile.model_validate_json(raw.model_dump_json()) == raw
