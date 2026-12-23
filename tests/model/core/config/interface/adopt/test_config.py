from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.interface.adopt.account.config import AccountConfig
from hscaffold.model.core.config.interface.adopt.config import AdoptConfig
from hscaffold.model.core.config.interface.adopt.exception import (
    SEAdoptConfigInvalidAccounts,
    SEAdoptConfigInvalidBaseUrl,
    SEAdoptConfigInvalidMaxScreens,
    SEAdoptConfigInvalidStartCommand,
    SEAdoptConfigInvalidStartTimeoutS,
    SEInvalidAdoptConfigException,
)


class TestAdoptConfig:
    FULL_YAML = """
start-command: npm run dev
base-url: http://localhost:5173
accounts:
  - {name: admin, role: administrator, kind: test, credential-key: acme-admin}
  - {name: viewer, kind: real, credential-key: acme-viewer}
max-screens: 12
start-timeout-s: 45
"""

    @staticmethod
    def account(name: str) -> Dict[str, JsonValue]:
        return {"name": name, "credential-key": f"{name}-login"}

    def test_defaults(self) -> None:
        config = AdoptConfig.model_validate({})

        assert config.start_command is None
        assert config.base_url is None
        assert config.accounts == []
        assert config.max_screens == 50
        assert config.start_timeout_s == 120
        assert AdoptConfig.SECTION == "gui.adopt"
        assert AdoptConfig.SCREENS_MIN == 1
        assert AdoptConfig.START_TIMEOUT_S_MIN == 1

    def test_full_valid_construction(self) -> None:
        config = AdoptConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.start_command == "npm run dev"
        assert config.base_url == "http://localhost:5173"
        assert [account.name for account in config.accounts] == ["admin", "viewer"]
        assert all(isinstance(account, AccountConfig) for account in config.accounts)
        assert config.max_screens == 12
        assert config.start_timeout_s == 45

    @pytest.mark.parametrize("key", ["start-command", "base-url", "accounts", "max-screens", "start-timeout-s"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert AdoptConfig.model_validate({key: None}) == AdoptConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("start-command", "", SEAdoptConfigInvalidStartCommand),
            ("start-command", "   ", SEAdoptConfigInvalidStartCommand),
            ("start-command", 5, SEAdoptConfigInvalidStartCommand),
            ("start-command", True, SEAdoptConfigInvalidStartCommand),
            ("start-command", ["npm", "start"], SEAdoptConfigInvalidStartCommand),
            ("base-url", "", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "localhost:3000", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "ftp://localhost", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "file:///tmp/index.html", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "http://", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "https:///path", SEAdoptConfigInvalidBaseUrl),
            ("base-url", "http://:3000", SEAdoptConfigInvalidBaseUrl),
            ("base-url", 5, SEAdoptConfigInvalidBaseUrl),
            ("base-url", True, SEAdoptConfigInvalidBaseUrl),
            ("accounts", "admin", SEAdoptConfigInvalidAccounts),
            ("accounts", 5, SEAdoptConfigInvalidAccounts),
            ("accounts", {"name": "admin", "credential-key": "login"}, SEAdoptConfigInvalidAccounts),
            ("accounts", ["admin"], SEAdoptConfigInvalidAccounts),
            ("accounts", [5], SEAdoptConfigInvalidAccounts),
            ("max-screens", 0, SEAdoptConfigInvalidMaxScreens),
            ("max-screens", -1, SEAdoptConfigInvalidMaxScreens),
            ("max-screens", True, SEAdoptConfigInvalidMaxScreens),
            ("max-screens", "50", SEAdoptConfigInvalidMaxScreens),
            ("max-screens", 2.5, SEAdoptConfigInvalidMaxScreens),
            ("start-timeout-s", 0, SEAdoptConfigInvalidStartTimeoutS),
            ("start-timeout-s", -1, SEAdoptConfigInvalidStartTimeoutS),
            ("start-timeout-s", True, SEAdoptConfigInvalidStartTimeoutS),
            ("start-timeout-s", "120", SEAdoptConfigInvalidStartTimeoutS),
            ("start-timeout-s", 2.5, SEAdoptConfigInvalidStartTimeoutS),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidAdoptConfigException]
    ) -> None:
        with pytest.raises(error_type):
            AdoptConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["start_command", "max_screens", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            AdoptConfig.model_validate({key: 1})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = AdoptConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"start-command", "base-url", "accounts", "max-screens", "start-timeout-s"}
        assert set(dumped["accounts"][0]) == {"name", "role", "kind", "credential-key"}
        assert AdoptConfig.model_validate(dumped) == config
        assert AdoptConfig.model_validate(config) == config

    def test_two_accounts_with_the_same_name_are_refused_and_named(self) -> None:
        with pytest.raises(SEAdoptConfigInvalidAccounts) as caught:
            AdoptConfig.model_validate({"accounts": [self.account("admin"), self.account("admin")]})

        assert "admin" in str(caught.value)

    def test_account_models_are_accepted(self) -> None:
        account = AccountConfig.model_validate(self.account("admin"))

        assert AdoptConfig.model_validate({"accounts": [account]}).accounts == [account]

    def test_a_start_command_is_stripped(self) -> None:
        assert AdoptConfig.model_validate({"start-command": " make serve "}).start_command == "make serve"

    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("http://localhost:3000/", "http://localhost:3000"),
            (" https://app.example.test ", "https://app.example.test"),
            ("https://app.example.test/shop/", "https://app.example.test/shop"),
        ],
    )
    def test_a_base_url_loses_its_trailing_slash(self, value: str, expected: str) -> None:
        assert AdoptConfig.model_validate({"base-url": value}).base_url == expected

    @pytest.mark.parametrize("key", ["max-screens", "start-timeout-s"])
    def test_the_smallest_number_is_accepted(self, key: str) -> None:
        dumped = AdoptConfig.model_validate({key: 1}).model_dump(by_alias=True)

        assert dumped[key] == 1

    def test_an_invalid_adopt_config_exception_is_a_harness_config_exception(self) -> None:
        assert issubclass(SEInvalidAdoptConfigException, SEInvalidHarnessConfigException)
        assert issubclass(SEInvalidAdoptConfigException, SEInvalidModelException)
