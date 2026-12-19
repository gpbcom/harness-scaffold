from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.language.exception import (
    SEInvalidLanguageFindingException,
    SELanguageFindingInvalidConfigFiles,
    SELanguageFindingInvalidFolders,
    SELanguageFindingInvalidId,
    SELanguageFindingInvalidName,
    SELanguageFindingInvalidPackageManager,
)
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"id": "python", "name": "Python", "folders": ["src"]}
    data.update(changes)
    return data


def a_language(**changes: JsonValue) -> LanguageFinding:
    return LanguageFinding.model_validate(a_data(**changes))


class TestLanguageFinding:
    def test_defaults(self) -> None:
        finding = a_language()
        assert finding.id == "python"
        assert finding.name == "Python"
        assert finding.folders == ["src"]
        assert finding.package_manager is None
        assert finding.config_files == []

    @pytest.mark.parametrize("field", ["id", "name", "folders"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            LanguageFinding.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        finding = LanguageFinding(
            id="python",
            name="Python",
            folders=[".", "src"],
            package_manager="uv",
            config_files=["pyproject.toml", "uv.lock"],
        )
        assert finding.folders == [".", "src"]
        assert finding.package_manager == "uv"
        assert finding.config_files == ["pyproject.toml", "uv.lock"]

    def test_a_field_is_read_by_its_kebab_case_alias_and_its_python_name(self) -> None:
        assert a_language(**{"package-manager": "uv"}).package_manager == "uv"
        assert a_language(config_files=["a.toml"]).config_files == ["a.toml"]

    @pytest.mark.parametrize(("field", "default"), [("package-manager", None), ("config-files", [])])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        assert getattr(a_language(**{field: None}), field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SELanguageFindingInvalidId),
            ("id", 3, SELanguageFindingInvalidId),
            ("name", "  ", SELanguageFindingInvalidName),
            ("name", 3, SELanguageFindingInvalidName),
            ("folders", [], SELanguageFindingInvalidFolders),
            ("folders", [""], SELanguageFindingInvalidFolders),
            ("folders", ["src\\app"], SELanguageFindingInvalidFolders),
            ("folders", ["/src"], SELanguageFindingInvalidFolders),
            ("folders", ["../src"], SELanguageFindingInvalidFolders),
            ("folders", "src", SELanguageFindingInvalidFolders),
            ("folders", [3], SELanguageFindingInvalidFolders),
            ("package-manager", "", SELanguageFindingInvalidPackageManager),
            ("package-manager", 3, SELanguageFindingInvalidPackageManager),
            ("config-files", [""], SELanguageFindingInvalidConfigFiles),
            ("config-files", ["a\\b.toml"], SELanguageFindingInvalidConfigFiles),
            ("config-files", ["/a.toml"], SELanguageFindingInvalidConfigFiles),
            ("config-files", ["../a.toml"], SELanguageFindingInvalidConfigFiles),
            ("config-files", "a.toml", SELanguageFindingInvalidConfigFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_language(**{field: bad})

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        changes: Dict[str, JsonValue] = {"config-files": ["../a.toml"]}
        with pytest.raises(SELanguageFindingInvalidConfigFiles, match="Invalid config-files"):
            a_language(**changes)

    def test_a_text_is_stripped(self) -> None:
        finding = a_language(id=" python ", folders=[" src "], **{"package-manager": " uv "})
        assert finding.id == "python"
        assert finding.folders == ["src"]
        assert finding.package_manager == "uv"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_language().name = "Other"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_language(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (SELanguageFindingInvalidId, SELanguageFindingInvalidFolders):
            assert issubclass(exception, SEInvalidLanguageFindingException)
        assert issubclass(SEInvalidLanguageFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        changes: Dict[str, JsonValue] = {"package-manager": "uv", "config-files": ["pyproject.toml"]}
        finding = a_language(**changes)
        dumped = finding.model_dump(by_alias=True)
        assert dumped["package-manager"] == "uv"
        assert LanguageFinding.model_validate(dumped) == finding
        assert LanguageFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
