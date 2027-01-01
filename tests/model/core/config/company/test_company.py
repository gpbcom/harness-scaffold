from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type, Union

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
from hscaffold.model.core.entry.value.value import JsonEntry


class TestCompanyConfig:
    SOURCE: ClassVar[str] = "https://example.com/acme/company.git@v1.2.0"
    SHARED: ClassVar[List[str]] = ["board", "orchestrator", "packs", "qa", "release", "rules", "specs"]
    SECRET: ClassVar[str] = "ghp-not-a-real-token-4f9a"

    def minimal(self) -> Dict[str, JsonValue]:
        return {"source": self.SOURCE, "name": "acme"}

    def test_defaults(self) -> None:
        company = CompanyConfig.model_validate(self.minimal())

        assert company.settings == []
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
        assert company.settings == [JsonEntry(key="orchestrator", value={"max-agents": 6})]
        assert company.locked == ["orchestrator.max-agents"]
        assert company.overrides == ".hscaffold/packs/acme/overrides"

    @pytest.mark.parametrize(("field", "default"), [("settings", []), ("locked", []), ("overrides", None)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = self.minimal()
        data[field] = None

        company = CompanyConfig.model_validate(data)

        assert getattr(company, field) == default

    def test_settings_of_none_are_written_back_as_an_empty_mapping(self) -> None:
        data = self.minimal()
        data["settings"] = None

        company = CompanyConfig.model_validate(data)

        assert company.model_dump(mode="json", by_alias=True)["settings"] == {}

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
            ("settings", "rules", SECompanyConfigInvalidSettings),
            ("settings", 5, SECompanyConfigInvalidSettings),
            ("settings", [5], SECompanyConfigInvalidSettings),
            ("settings", [{"value": {}}], SECompanyConfigInvalidSettings),
            ("settings", [{"key": 5, "value": {}}], SECompanyConfigInvalidSettings),
            ("settings", [{"key": "rules", "value": {}, "colour": "red"}], SECompanyConfigInvalidSettings),
            ("settings", [{"key": "project", "value": {}}], SECompanyConfigInvalidSettings),
            ("settings", {" rules": {}}, SECompanyConfigInvalidSettings),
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

        assert company.settings == [JsonEntry(key=key, value={})]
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

    @pytest.mark.parametrize(
        "settings",
        [
            [JsonEntry(key="rules", value={"id-prefix": "TKT"}), JsonEntry(key="board", value=None)],
            [{"key": "rules", "value": {"id-prefix": "TKT"}}, {"key": "board", "value": None}],
        ],
        ids=["entries", "mappings"],
    )
    def test_a_list_of_entries_or_of_their_mappings_is_taken_in_its_order(
        self, settings: List[Union[JsonEntry, Dict[str, JsonValue]]]
    ) -> None:
        company = CompanyConfig.model_validate({**self.minimal(), "settings": settings})

        assert company.settings == [
            JsonEntry(key="rules", value={"id-prefix": "TKT"}),
            JsonEntry(key="board", value=None),
        ]
        assert list(company.model_dump(mode="json", by_alias=True)["settings"]) == ["rules", "board"]

    @pytest.mark.parametrize(
        "settings",
        [
            [JsonEntry(key="rules", value={}), JsonEntry(key="rules", value={})],
            [{"key": "rules", "value": {}}, {"key": "rules", "value": {"id-prefix": "TKT"}}],
        ],
        ids=["entries", "mappings"],
    )
    def test_a_key_given_twice_is_refused(self, settings: List[Union[JsonEntry, Dict[str, JsonValue]]]) -> None:
        with pytest.raises(SECompanyConfigInvalidSettings):
            CompanyConfig.model_validate({**self.minimal(), "settings": settings})

    @pytest.mark.parametrize("key", ["project", "tickets"])
    def test_an_entry_whose_key_is_not_shared_is_refused_by_name(self, key: str) -> None:
        data = self.minimal()
        data["settings"] = [{"key": "rules", "value": {}}, {"key": key, "value": False}]

        with pytest.raises(SECompanyConfigInvalidSettings) as caught:
            CompanyConfig.model_validate(data)

        assert f"'{key}'" in caught.value.cause
        assert ", ".join(self.SHARED) in caught.value.action

    @pytest.mark.parametrize(
        "settings",
        [
            SECRET,
            [SECRET],
            {"token": SECRET},
            [{"key": "token", "value": SECRET}],
            [{"key": "rules", "value": SECRET}, {"key": "rules", "value": SECRET}],
            [{"key": "rules", "value": {}, "token": SECRET}],
            [{"value": SECRET}],
        ],
    )
    def test_the_message_of_a_refused_value_never_quotes_it(self, settings: JsonValue) -> None:
        with pytest.raises(SECompanyConfigInvalidSettings) as caught:
            CompanyConfig.model_validate({**self.minimal(), "settings": settings})

        assert self.SECRET not in str(caught.value)

    def test_a_configuration_read_from_a_mapping_is_written_back_as_that_mapping(self) -> None:
        data = self.minimal()
        data["settings"] = {
            "specs": {"format": {"id-prefix": "REQ", "folders": ["a", "b"]}},
            "board": None,
            "rules": {"packs": {"enabled": True, "limit": 3}},
        }
        data["locked"] = ["rules.packs"]
        data["overrides"] = "packs/acme/overrides"

        dumped = CompanyConfig.model_validate(data).model_dump(mode="json", by_alias=True)

        assert dumped == data
        assert list(dumped["settings"]) == ["specs", "board", "rules"]
