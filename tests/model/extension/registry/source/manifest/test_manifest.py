from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.layer.base.exception import SEInvalidPackBaseException
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.manifest.exception import (
    SEInvalidPackManifestException,
    SEPackManifestInvalidEngine,
    SEPackManifestInvalidExtends,
    SEPackManifestInvalidHomepage,
    SEPackManifestInvalidKind,
    SEPackManifestInvalidLicence,
    SEPackManifestInvalidName,
)
from hscaffold.model.extension.registry.source.manifest.manifest import PackManifest
from hscaffold.model.extension.registry.source.range.range import EngineRange


def _data() -> Dict[str, JsonValue]:
    return {"kind": "workflow", "name": "scrum-flow", "engine": ">=0.4,<0.6"}


class TestPackManifest:
    def test_defaults(self) -> None:
        assert PackManifest.FILE_NAME == "hscaffold-pack.yaml"
        assert PackManifest.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"
        with pytest.raises(ValidationError):
            PackManifest.model_validate({})

    def test_full_valid_construction(self) -> None:
        manifest = PackManifest(kind=PackKind.RULE, name="house-rules", engine=">=0.4,<0.6")

        assert manifest.kind is PackKind.RULE
        assert manifest.name == "house-rules"
        assert manifest.engine == ">=0.4,<0.6"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEPackManifestInvalidKind),
            ("name", SEPackManifestInvalidName),
            ("engine", SEPackManifestInvalidEngine),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = None

        with pytest.raises(exception):
            PackManifest.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", 5, SEPackManifestInvalidKind),
            ("kind", "", SEPackManifestInvalidKind),
            ("name", 5, SEPackManifestInvalidName),
            ("name", "", SEPackManifestInvalidName),
            ("engine", 5, SEPackManifestInvalidEngine),
            ("engine", "", SEPackManifestInvalidEngine),
            ("extends", 5, SEPackManifestInvalidExtends),
            ("extends", True, SEPackManifestInvalidExtends),
            ("extends", "", SEPackManifestInvalidExtends),
            ("extends", "default", SEPackManifestInvalidExtends),
            ("extends", "@>=1,<2", SEPackManifestInvalidExtends),
            ("extends", "default@", SEPackManifestInvalidExtends),
            ("extends", "default@latest", SEPackManifestInvalidExtends),
            ("extends", "default@1.4.0", SEPackManifestInvalidExtends),
            ("extends", "Default@>=1,<2", SEPackManifestInvalidExtends),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = _data()
        data[field] = value

        with pytest.raises(exception):
            PackManifest.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = _data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PackManifest.model_validate(data)

    def test_round_trip(self) -> None:
        manifest = PackManifest.model_validate(_data())

        dumped = manifest.model_dump(mode="json")

        assert dumped == _data()
        assert PackManifest.model_validate(dumped) == manifest

    @pytest.mark.parametrize("name", ["scrum", "scrum-flow", "pack-2", "a1-b2-c3"])
    def test_a_kebab_case_name_is_accepted(self, name: str) -> None:
        data = _data()
        data["name"] = name

        assert PackManifest.model_validate(data).name == name

    @pytest.mark.parametrize("name", ["Scrum", "scrum_flow", "-scrum", "scrum-", "scrum--flow", "scrum flow", "a/b"])
    def test_a_name_that_is_not_kebab_case_is_refused(self, name: str) -> None:
        data = _data()
        data["name"] = name

        with pytest.raises(SEPackManifestInvalidName):
            PackManifest.model_validate(data)

    def test_a_kind_given_as_a_value_or_a_member_is_the_same(self) -> None:
        by_value = PackManifest.model_validate({**_data(), "kind": "agent"})
        by_member = PackManifest.model_validate({**_data(), "kind": PackKind.AGENT})

        assert by_value.kind is PackKind.AGENT
        assert by_value == by_member

    def test_an_unknown_kind_is_refused(self) -> None:
        with pytest.raises(SEPackManifestInvalidKind):
            PackManifest.model_validate({**_data(), "kind": "adapter"})

    @pytest.mark.parametrize("engine", ["0.4", ">=", ">=x", ">=0.4,", "=>0.4"])
    def test_an_invalid_engine_range_is_refused(self, engine: str) -> None:
        with pytest.raises(SEPackManifestInvalidEngine):
            PackManifest.model_validate({**_data(), "engine": engine})

    def test_the_engine_is_kept_as_the_engine_range_normalises_it(self) -> None:
        manifest = PackManifest.model_validate({**_data(), "engine": ">= 0.4, <0.6"})

        assert manifest.engine == ">=0.4,<0.6"

    def test_engine_range_returns_the_range_of_the_engine(self) -> None:
        engine_range = PackManifest.model_validate(_data()).engine_range()

        assert engine_range == EngineRange(text=">=0.4,<0.6")
        assert engine_range.contains("0.5.3") is True

    def test_the_exceptions_are_invalid_model_exceptions(self) -> None:
        for exception in (SEPackManifestInvalidEngine, SEPackManifestInvalidKind, SEPackManifestInvalidName):
            assert issubclass(exception, SEInvalidPackManifestException)
        assert issubclass(SEInvalidPackManifestException, SEInvalidModelException)

    def test_a_manifest_cannot_be_changed_after_construction(self) -> None:
        manifest = PackManifest.model_validate(_data())

        with pytest.raises(ValidationError):
            manifest.name = "other"

    def test_a_manifest_without_a_licence_or_a_homepage_holds_none(self) -> None:
        manifest = PackManifest.model_validate(_data())

        assert manifest.licence is None
        assert manifest.homepage is None

    @pytest.mark.parametrize("field", ["licence", "homepage"])
    def test_none_for_an_optional_field_stays_none(self, field: str) -> None:
        manifest = PackManifest.model_validate({**_data(), field: None})

        assert getattr(manifest, field) is None

    @pytest.mark.parametrize(
        "licence", ["MIT", "Apache-2.0", "MIT OR Apache-2.0", "proprietary https://example.org/terms"]
    )
    def test_an_spdx_or_proprietary_licence_is_kept(self, licence: str) -> None:
        assert PackManifest.model_validate({**_data(), "licence": licence}).licence == licence

    def test_the_licence_is_stripped(self) -> None:
        assert PackManifest.model_validate({**_data(), "licence": "  MIT "}).licence == "MIT"

    @pytest.mark.parametrize("homepage", ["https://example.org/scrum-flow", "http://example.org"])
    def test_an_http_homepage_is_kept(self, homepage: str) -> None:
        assert PackManifest.model_validate({**_data(), "homepage": homepage}).homepage == homepage

    def test_a_manifest_with_a_licence_and_a_homepage_round_trips(self) -> None:
        data = {**_data(), "licence": "MIT", "homepage": "https://example.org/scrum-flow"}

        manifest = PackManifest.model_validate(data)

        assert manifest.model_dump(mode="json") == data
        assert PackManifest.model_validate(manifest.model_dump(mode="json")) == manifest

    @pytest.mark.parametrize(
        "licence",
        ["", "   ", 5, "proprietary", "proprietary ftp://example.org/terms", "not stated", "GPL 3 or later"],
    )
    def test_a_bad_licence_is_refused(self, licence: JsonValue) -> None:
        with pytest.raises(SEPackManifestInvalidLicence):
            PackManifest.model_validate({**_data(), "licence": licence})

    @pytest.mark.parametrize(
        "homepage",
        ["", 5, "example.org", "ftp://example.org", "https://exa mple.org", "https://user:token@example.org"],
    )
    def test_a_bad_homepage_is_refused(self, homepage: JsonValue) -> None:
        with pytest.raises(SEPackManifestInvalidHomepage):
            PackManifest.model_validate({**_data(), "homepage": homepage})

    @pytest.mark.parametrize("exception", [SEPackManifestInvalidHomepage, SEPackManifestInvalidLicence])
    def test_the_licence_and_homepage_exceptions_are_manifest_exceptions(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPackManifestException)

    def test_a_manifest_that_extends_nothing_holds_no_base(self) -> None:
        manifest = PackManifest.model_validate(_data())

        assert manifest.extends is None
        assert manifest.base() is None
        assert "extends" not in manifest.model_dump()

    def test_none_for_extends_stays_none(self) -> None:
        manifest = PackManifest.model_validate({**_data(), "extends": None})

        assert manifest.extends is None
        assert "extends" not in manifest.model_dump(mode="json")

    @pytest.mark.parametrize("extends", ["default@>=1,<2", "default@>= 1, <2", " default@>=1 , <2 "])
    def test_extends_is_kept_normalised(self, extends: str) -> None:
        manifest = PackManifest.model_validate({**_data(), "extends": extends})

        assert manifest.extends == "default@>=1,<2"

    def test_base_parses_the_name_and_the_range_of_extends(self) -> None:
        base = PackManifest.model_validate({**_data(), "extends": "default@>=1,<2"}).base()

        assert base is not None
        assert base.name == "default"
        assert base.range == ">=1,<2"
        assert base.contains("1.4.0") is True
        assert base.contains("2.0.0") is False

    def test_a_manifest_that_extends_a_base_round_trips(self) -> None:
        data = {**_data(), "extends": "default@>=1,<2"}

        manifest = PackManifest.model_validate(data)

        assert manifest.model_dump(mode="json") == data
        assert PackManifest.model_validate(manifest.model_dump(mode="json")) == manifest

    def test_an_invalid_extends_keeps_the_error_of_the_base_as_its_cause(self) -> None:
        with pytest.raises(SEPackManifestInvalidExtends) as caught:
            PackManifest.model_validate({**_data(), "extends": "default"})

        assert isinstance(caught.value.__cause__, SEInvalidPackBaseException)

    def test_the_extends_exception_is_a_manifest_exception(self) -> None:
        assert issubclass(SEPackManifestInvalidExtends, SEInvalidPackManifestException)
