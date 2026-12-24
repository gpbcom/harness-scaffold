from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.homebrew.archive.archive import HomebrewArchive
from hscaffold.model.core.packaging.homebrew.archive.exception import (
    SEHomebrewArchiveInvalidName,
    SEHomebrewArchiveInvalidPlatform,
    SEHomebrewArchiveInvalidSha256,
    SEInvalidHomebrewArchiveException,
)


class TestHomebrewArchive:
    DATA: Dict[str, str] = {
        "platform": "linux-x86_64",
        "name": "hscaffold-1.2.3-linux-x86_64.tar.gz",
        "sha256": "0123456789abcdef" * 4,
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidHomebrewArchiveException]] = {
        "platform": SEHomebrewArchiveInvalidPlatform,
        "name": SEHomebrewArchiveInvalidName,
        "sha256": SEHomebrewArchiveInvalidSha256,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in HomebrewArchive.model_fields.values())
        with pytest.raises(ValidationError):
            HomebrewArchive.model_validate({})

    def test_full_valid_construction(self) -> None:
        archive = HomebrewArchive.model_validate({key: f"  {value}\n" for key, value in self.DATA.items()})

        assert archive.platform == self.DATA["platform"]
        assert archive.name == self.DATA["name"]
        assert archive.sha256 == self.DATA["sha256"]

    @pytest.mark.parametrize("field", ["platform", "name", "sha256"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            HomebrewArchive.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("platform", ""),
            ("platform", "   "),
            ("platform", "linux x86_64"),
            ("platform", "linux\tx86_64"),
            ("platform", "linux\nx86_64"),
            ("platform", 1),
            ("platform", True),
            ("name", ""),
            ("name", "   "),
            ("name", "hscaffold-1.2.3-windows-x86_64.zip"),
            ("name", "hscaffold.tar.gz.sig"),
            ("name", "dist/hscaffold.tar.gz"),
            ("name", "dist\\hscaffold.tar.gz"),
            ("name", 1),
            ("name", True),
            ("sha256", ""),
            ("sha256", "a" * 63),
            ("sha256", "a" * 65),
            ("sha256", "A" * 64),
            ("sha256", "z" * 64),
            ("sha256", 1),
            ("sha256", True),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            HomebrewArchive.model_validate({**self.DATA, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            HomebrewArchive.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        archive = HomebrewArchive.model_validate(self.DATA)

        dumped = yaml.safe_load(yaml.safe_dump(archive.model_dump(mode="json"), sort_keys=False))

        assert dumped == self.DATA
        assert HomebrewArchive.model_validate(dumped) == archive

    def test_an_archive_cannot_be_changed(self) -> None:
        archive = HomebrewArchive.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            archive.name = "other.tar.gz"
