from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.interface.adopt.account.config import AccountConfig
from hscaffold.model.core.config.interface.adopt.account.enums import AccountKind
from hscaffold.model.core.config.interface.adopt.account.exception import (
    SEAccountConfigInvalidCredentialKey,
    SEAccountConfigInvalidKind,
    SEAccountConfigInvalidName,
    SEAccountConfigInvalidRole,
    SEInvalidAccountConfigException,
)


class TestAccountConfig:
    FULL_YAML = """
name: qa.admin-1
role: administrator
kind: test
credential-key: acme-qa-admin
"""

    MINIMAL: Dict[str, JsonValue] = {"name": "tester", "credential-key": "tester-login"}

    def test_defaults(self) -> None:
        config = AccountConfig.model_validate(self.MINIMAL)

        assert config.name == "tester"
        assert config.credential_key == "tester-login"
        assert config.role is None
        assert config.kind is None
        assert AccountConfig.SECTION == "gui.adopt.accounts"
        assert AccountConfig.NAME_PATTERN == r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"

    def test_full_valid_construction(self) -> None:
        config = AccountConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.name == "qa.admin-1"
        assert config.role == "administrator"
        assert config.kind is AccountKind.TEST
        assert config.credential_key == "acme-qa-admin"

    @pytest.mark.parametrize("key", ["role", "kind"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert AccountConfig.model_validate({**self.MINIMAL, key: None}) == AccountConfig.model_validate(self.MINIMAL)

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("name", None, SEAccountConfigInvalidName),
            ("name", "", SEAccountConfigInvalidName),
            ("name", "   ", SEAccountConfigInvalidName),
            ("name", "-admin", SEAccountConfigInvalidName),
            ("name", ".admin", SEAccountConfigInvalidName),
            ("name", "the admin", SEAccountConfigInvalidName),
            ("name", 5, SEAccountConfigInvalidName),
            ("name", True, SEAccountConfigInvalidName),
            ("role", "", SEAccountConfigInvalidRole),
            ("role", "   ", SEAccountConfigInvalidRole),
            ("role", 5, SEAccountConfigInvalidRole),
            ("role", True, SEAccountConfigInvalidRole),
            ("kind", "", SEAccountConfigInvalidKind),
            ("kind", "admin", SEAccountConfigInvalidKind),
            ("kind", "TEST", SEAccountConfigInvalidKind),
            ("kind", 5, SEAccountConfigInvalidKind),
            ("kind", True, SEAccountConfigInvalidKind),
            ("credential-key", None, SEAccountConfigInvalidCredentialKey),
            ("credential-key", "", SEAccountConfigInvalidCredentialKey),
            ("credential-key", "   ", SEAccountConfigInvalidCredentialKey),
            ("credential-key", "two words", SEAccountConfigInvalidCredentialKey),
            ("credential-key", "a\tb", SEAccountConfigInvalidCredentialKey),
            ("credential-key", 5, SEAccountConfigInvalidCredentialKey),
            ("credential-key", True, SEAccountConfigInvalidCredentialKey),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidAccountConfigException]
    ) -> None:
        with pytest.raises(error_type):
            AccountConfig.model_validate({**self.MINIMAL, key: value})

    @pytest.mark.parametrize("key", ["credential_key", "username", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            AccountConfig.model_validate({**self.MINIMAL, key: "x"})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = AccountConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"name", "role", "kind", "credential-key"}
        assert AccountConfig.model_validate(dumped) == config
        assert AccountConfig.model_validate(config) == config

    @pytest.mark.parametrize(("kind", "expected"), [("test", True), ("real", False), (None, False)])
    def test_only_an_account_marked_test_is_a_test_account(self, kind: Optional[str], expected: bool) -> None:
        assert AccountConfig.model_validate({**self.MINIMAL, "kind": kind}).is_test is expected

    def test_a_kind_member_is_accepted(self) -> None:
        config = AccountConfig.model_validate({**self.MINIMAL, "kind": AccountKind.REAL})

        assert config.kind is AccountKind.REAL

    def test_a_string_is_stripped(self) -> None:
        config = AccountConfig.model_validate({"name": " tester ", "role": " admin ", "credential-key": " login "})

        assert (config.name, config.role, config.credential_key) == ("tester", "admin", "login")

    @pytest.mark.parametrize("key", ["name", "credential-key"])
    def test_a_missing_required_key_is_refused(self, key: str) -> None:
        data = {other: value for other, value in self.MINIMAL.items() if other != key}

        with pytest.raises(SEHarnessConfigMissingKey):
            AccountConfig.model_validate(data)

    @pytest.mark.parametrize("key", ["password", "token", "secret"])
    def test_a_credential_written_in_the_file_is_refused(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigCredential):
            AccountConfig.model_validate({**self.MINIMAL, key: "x"})

    def test_an_invalid_account_config_exception_is_a_harness_config_exception(self) -> None:
        assert issubclass(SEInvalidAccountConfigException, SEInvalidHarnessConfigException)
        assert issubclass(SEInvalidAccountConfigException, SEInvalidModelException)
