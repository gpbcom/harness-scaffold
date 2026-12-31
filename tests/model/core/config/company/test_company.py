from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.core.config.company.exception import (
    SECompanyConfigInvalidLocked,
    SECompanyConfigInvalidName,
    SECompanyConfigInvalidOverrides,
    SECompanyConfigInvalidSettings,
    SECompanyConfigInvalidSource,
    SEInvalidCompanyConfigException,
)


class TestCompanyConfig:
    SOURCE: ClassVar[str] = "https://example.com/acme/company.git@v1.2.0"
    SHARED: ClassVar[List[str]] = ["board", "orchestrator", "packs", "qa", "release", "rules", "specs"]

    def minimal(self) -> Dict[str, JsonValue]:
        return {"source": self.SOURCE, "name": "acme"}

    def test_defaults(self) -> None:
        company = CompanyConfig.model_validate(self.minimal())

        assert company.settings == {}
        assert company.locked == []
        assert company.overrides is None

    def test_full_valid_construction(self) -> None:
        data = self.minimal()
        data["name"] = "  acme  "
        data["settings"] = {"orchestrator": {"max-agents": 6}}
        data["locked"] = ["orchestrator.max-agents"]
        data["overrides"] = ".hscaffold/packs/acme/overrides"

        company = CompanyConfig.model_validate(data)

        assert company.source == self.SOURCE
        assert company.name == "acme"
        assert company.settings == {"orchestrator": {"max-agents": 6}}
        assert company.locked == ["orchestrator.max-agents"]
        assert company.overrides == ".hscaffold/packs/acme/overrides"

    @pytest.mark.parametrize(("field", "default"), [("settings", {}), ("locked", []), ("overrides", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = self.minimal()
        data[field] = None

        company = CompanyConfig.model_validate(data)

        assert company.model_dump(mode="json")[field] == default

    @pytest.mark.parametrize(
        ("field", "value", "error_type"),
        [
            ("source", None, SECompanyConfigInvalidSource),
            ("source", 5, SECompanyConfigInvalidSource),
            ("source", "https://example.com/acme/company.git", SECompanyConfigInvalidSource),
            ("source", "https://example.com/acme/company.git@latest", SECompanyConfigInvalidSource),
            ("name", None, SECompanyConfigInvalidName),
            ("name", "   ", SECompanyConfigInvalidName),
            ("name", 5, SECompanyConfigInvalidName),
            ("settings", ["rules"], SECompanyConfigInvalidSettings),
            ("locked", "rules", SECompanyConfigInvalidLocked),
            ("locked", [""], SECompanyConfigInvalidLocked),
            ("locked", [5], SECompanyConfigInvalidLocked),
            ("locked", ["rules."], SECompanyConfigInvalidLocked),
            ("locked", [".rules"], SECompanyConfigInvalidLocked),
            ("locked", ["rules..packs"], SECompanyConfigInvalidLocked),
            ("locked", ["project"], SECompanyConfigInvalidLocked),
            ("locked", ["tickets.plan-approval"], SECompanyConfigInvalidLocked),
            ("locked", ["rules.packs", "rules.packs"], SECompanyConfigInvalidLocked),
            ("overrides", "/etc/overrides", SECompanyConfigInvalidOverrides),
            ("overrides", "../overrides", SECompanyConfigInvalidOverrides),
            ("overrides", "packs/../../overrides", SECompanyConfigInvalidOverrides),
            ("overrides", 5, SECompanyConfigInvalidOverrides),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, error_type: Type[SEInvalidCompanyConfigException]
    ) -> None:
        data = self.minimal()
        data[field] = value

        with pytest.raises(error_type):
            CompanyConfig.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.minimal()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            CompanyConfig.model_validate(data)

    def test_round_trip(self) -> None:
        data = self.minimal()
        data["settings"] = {"rules": {"id-prefix": "TKT"}}
        data["locked"] = ["rules.id-prefix"]
        data["overrides"] = "packs/acme/overrides"
        company = CompanyConfig.model_validate(data)

        dumped = yaml.safe_load(yaml.safe_dump(company.model_dump(mode="json")))

        assert CompanyConfig.model_validate(dumped) == company

    @pytest.mark.parametrize("key", SHARED)
    def test_each_shared_key_is_accepted(self, key: str) -> None:
        data = self.minimal()
        data["settings"] = {key: {}}
        data["locked"] = [key]

        company = CompanyConfig.model_validate(data)

        assert company.settings == {key: {}}
        assert company.locked == [key]

    @pytest.mark.parametrize("key", ["project", "team", "tickets", "git", "extends", "plan-approval"])
    def test_a_key_that_is_not_shared_is_refused_by_name(self, key: str) -> None:
        data = self.minimal()
        data["settings"] = {"rules": {}, key: False}

        with pytest.raises(SECompanyConfigInvalidSettings) as caught:
            CompanyConfig.model_validate(data)

        assert f"'{key}'" in caught.value.cause
        assert ", ".join(self.SHARED) in caught.value.action

    @pytest.mark.parametrize(
        ("key", "locked"),
        [("rules.packs", True), ("rules.packs.x", True), ("rules", False), ("rules.packsx", False)],
    )
    def test_a_locked_path_locks_itself_and_what_is_below_it(self, key: str, locked: bool) -> None:
        data = self.minimal()
        data["locked"] = ["rules.packs"]

        assert CompanyConfig.model_validate(data).is_locked(key) is locked
