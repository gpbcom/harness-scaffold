from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.marketplace.manifest.exception import (
    SEInvalidPluginManifestException,
    SEPluginManifestInvalidDescription,
    SEPluginManifestInvalidHomepage,
    SEPluginManifestInvalidLicense,
    SEPluginManifestInvalidName,
    SEPluginManifestInvalidRepository,
    SEPluginManifestInvalidVersion,
)
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest


class TestPluginManifest:
    DATA: Dict[str, str] = {
        "name": "hscaffold",
        "version": "1.2.3",
        "description": "Installs the engine.",
        "homepage": "https://github.com/gpbcom/harness-scaffold",
        "repository": "https://github.com/gpbcom/harness-scaffold",
        "license": "Apache-2.0",
    }
    EXCEPTIONS: Dict[str, Type[SEInvalidPluginManifestException]] = {
        "name": SEPluginManifestInvalidName,
        "version": SEPluginManifestInvalidVersion,
        "description": SEPluginManifestInvalidDescription,
        "homepage": SEPluginManifestInvalidHomepage,
        "repository": SEPluginManifestInvalidRepository,
        "license": SEPluginManifestInvalidLicense,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in PluginManifest.model_fields.values())
        with pytest.raises(ValidationError):
            PluginManifest.model_validate({})

    def test_full_valid_construction(self) -> None:
        manifest = PluginManifest.model_validate({field: f"  {value}\n" for field, value in self.DATA.items()})

        assert manifest.model_dump() == self.DATA

    def test_the_dump_has_exactly_the_keys_the_marketplaces_document(self) -> None:
        dumped = PluginManifest.model_validate(self.DATA).model_dump()

        assert set(dumped) == {"name", "version", "description", "homepage", "repository", "license"}

    @pytest.mark.parametrize("field", ["name", "version", "description", "homepage", "repository", "license"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            PluginManifest.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["name", "version", "description", "homepage", "repository", "license"])
    @pytest.mark.parametrize("value", ["", "   ", 1, True, ["hscaffold"]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            PluginManifest.model_validate({**self.DATA, field: value})

    @pytest.mark.parametrize("value", ["Hscaffold", "h_scaffold", "h scaffold", "-h", "h-", "h--s"])
    def test_a_name_that_is_not_kebab_case_is_refused(self, value: str) -> None:
        with pytest.raises(SEPluginManifestInvalidName):
            PluginManifest.model_validate({**self.DATA, "name": value})

    @pytest.mark.parametrize("field", ["homepage", "repository"])
    @pytest.mark.parametrize(
        "value",
        ["http://github.com/gpbcom", "github.com/gpbcom", "git@github.com:gpbcom/x.git"],
    )
    def test_an_address_without_https_is_refused(self, field: str, value: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            PluginManifest.model_validate({**self.DATA, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            PluginManifest.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        manifest = PluginManifest.model_validate(self.DATA)

        dumped = json.loads(json.dumps(manifest.model_dump()))

        assert dumped == self.DATA
        assert PluginManifest.model_validate(dumped) == manifest

    def test_a_manifest_cannot_be_changed(self) -> None:
        manifest = PluginManifest.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            manifest.version = "9.9.9"
