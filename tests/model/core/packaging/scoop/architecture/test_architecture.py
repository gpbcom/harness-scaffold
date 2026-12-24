from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.packaging.scoop.architecture.architecture import ScoopArchitecture
from hscaffold.model.core.packaging.scoop.architecture.exception import (
    SEInvalidScoopArchitectureException,
    SEScoopArchitectureInvalidX64,
)
from hscaffold.model.core.packaging.scoop.installer.installer import ScoopInstaller

INSTALLER = {
    "url": "https://example.org/archive/hscaffold-1.2.3-windows-x86_64.zip",
    "hash": "0123456789abcdef" * 4,
    "extract_dir": "hscaffold-1.2.3-windows-x86_64",
}

VALID = {"64bit": INSTALLER}


class TestScoopArchitecture:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ScoopArchitecture.model_validate({})

    @pytest.mark.parametrize("installer", [INSTALLER, "model"])
    def test_full_valid_construction(self, installer: JsonValue) -> None:
        given = ScoopInstaller.model_validate(INSTALLER) if installer == "model" else installer
        architecture = ScoopArchitecture.model_validate({"64bit": given})
        assert architecture.x64 == ScoopInstaller.model_validate(INSTALLER)

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEScoopArchitectureInvalidX64):
            ScoopArchitecture.model_validate({"64bit": None})

    @pytest.mark.parametrize("value", ["", "64bit", 3, True, [], [INSTALLER]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEScoopArchitectureInvalidX64) as raised:
            ScoopArchitecture.model_validate({"64bit": value})
        assert isinstance(raised.value, SEInvalidScoopArchitectureException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScoopArchitecture.model_validate({**VALID, "arm64": INSTALLER})

    def test_round_trip(self) -> None:
        architecture = ScoopArchitecture.model_validate(VALID)
        dumped = architecture.model_dump(by_alias=True)
        assert dumped == VALID
        assert ScoopArchitecture.model_validate(dumped) == architecture

    def test_the_model_is_frozen(self) -> None:
        architecture = ScoopArchitecture.model_validate(VALID)
        with pytest.raises(ValidationError):
            architecture.x64 = ScoopInstaller.model_validate(INSTALLER)
