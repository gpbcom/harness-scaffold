from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.exception import (
    SEDiagnosticManifestsInvalidPath,
    SEInvalidDiagnosticManifestsException,
)
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.manifest import DiagnosticManifests


class TestDiagnosticManifests:
    def test_defaults(self) -> None:
        manifests = DiagnosticManifests()

        assert manifests.project is None
        assert manifests.global_ is None
        assert manifests.model_dump() == {}

    def test_full_valid_construction(self) -> None:
        manifests = DiagnosticManifests.model_validate({"project": "p.json", "global": "g.json"})

        assert manifests.project == "p.json"
        assert manifests.global_ == "g.json"
        assert DiagnosticManifests.model_validate({"project": "p.json", "global_": "g.json"}) == manifests

    @pytest.mark.parametrize("field", ["project", "global"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert DiagnosticManifests.model_validate({field: None}) == DiagnosticManifests()

    @pytest.mark.parametrize("field", ["project", "global"])
    @pytest.mark.parametrize("value", ["", "  ", 3, True, ["p.json"]])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(SEDiagnosticManifestsInvalidPath) as caught:
            DiagnosticManifests.model_validate({field: value})

        assert isinstance(caught.value, SEInvalidDiagnosticManifestsException)

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        base: Type[SEInvalidModelException] = SEInvalidDiagnosticManifestsException

        assert issubclass(SEDiagnosticManifestsInvalidPath, base)
        assert issubclass(base, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DiagnosticManifests.model_validate({"user": "u.json"})

    def test_the_model_is_frozen(self) -> None:
        manifests = DiagnosticManifests(project="p.json")

        with pytest.raises(ValidationError):
            manifests.project = "other.json"

    @pytest.mark.parametrize(
        "written",
        [{}, {"project": "p.json"}, {"global": "g.json"}, {"project": "p.json", "global": "g.json"}],
    )
    def test_round_trip(self, written: Dict[str, str]) -> None:
        manifests = DiagnosticManifests.model_validate(written)

        assert manifests.model_dump() == written
        assert manifests.model_dump(mode="json", by_alias=True) == written
        assert DiagnosticManifests.model_validate(manifests.model_dump()) == manifests
        assert DiagnosticManifests.model_validate_json(manifests.model_dump_json()) == manifests
