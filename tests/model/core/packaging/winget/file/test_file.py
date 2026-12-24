from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.winget.file.exception import (
    SEInvalidWingetFileException,
    SEWingetFileInvalidName,
    SEWingetFileInvalidText,
)
from hscaffold.model.core.packaging.winget.file.file import WingetFile


class TestWingetFile:
    DATA: Dict[str, str] = {
        "name": "Gpbcom.HarnessScaffold.installer.yaml",
        "text": '# schema\nPackageVersion: "1.2.3"\n',
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidWingetFileException]] = {
        "name": SEWingetFileInvalidName,
        "text": SEWingetFileInvalidText,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in WingetFile.model_fields.values())
        with pytest.raises(ValidationError):
            WingetFile.model_validate({})

    def test_full_valid_construction(self) -> None:
        file = WingetFile.model_validate({**self.DATA, "name": f"  {self.DATA['name']}\n"})

        assert file.name == self.DATA["name"]
        assert file.text == self.DATA["text"]

    @pytest.mark.parametrize("text", ["  a: 1  ", "\n\na: 1\n\n", "\ta: 1\r\n"])
    def test_the_text_is_kept_byte_for_byte(self, text: str) -> None:
        assert WingetFile.model_validate({**self.DATA, "text": text}).text == text

    @pytest.mark.parametrize("field", ["name", "text"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            WingetFile.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("name", ""),
            ("name", "   "),
            ("name", "manifest.yml"),
            ("name", "manifest.yaml.bak"),
            ("name", "winget/manifest.yaml"),
            ("name", "winget\\manifest.yaml"),
            ("name", 1),
            ("name", True),
            ("text", ""),
            ("text", 1),
            ("text", True),
            ("text", ["a: 1"]),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            WingetFile.model_validate({**self.DATA, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            WingetFile.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        file = WingetFile.model_validate(self.DATA)

        dumped = yaml.safe_load(yaml.safe_dump(file.model_dump(mode="json"), sort_keys=False))

        assert dumped == self.DATA
        assert WingetFile.model_validate(dumped) == file

    def test_a_file_cannot_be_changed(self) -> None:
        file = WingetFile.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            file.text = "a: 2\n"
