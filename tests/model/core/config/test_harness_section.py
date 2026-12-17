from __future__ import annotations

# Standard library imports
import logging
from typing import List

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidAiTools,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.harness_section import HarnessSection
from tests.model.core.config.keyring_section import KeyringSection

SECRET = "s3cr3t-value"
EXCEPTIONS = [
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidAiTools,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
]


class TestHarnessSection:
    @pytest.mark.parametrize("value", ["keyring", ["name"], None])
    def test_a_value_that_is_not_a_mapping_is_refused(self, value: str) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            KeyringSection.model_validate(value)

    def test_an_unknown_key_is_refused_and_the_error_lists_the_allowed_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            KeyringSection.model_validate({"name": "a", "colour": SECRET})
        error = raised.value
        assert "keyring.colour" in error.cause
        assert "name, token-key, password-key" in error.action
        assert SECRET not in str(error)

    def test_a_missing_required_key_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as raised:
            KeyringSection.model_validate({"token-key": "entry"})
        assert "keyring.name" in str(raised.value)

    @pytest.mark.parametrize("key", ["token", "password", "api-token", "client-secret", "key"])
    def test_a_credential_key_is_refused_and_its_value_never_printed(
        self, key: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential) as raised:
            KeyringSection.model_validate({"name": "a", key: SECRET})
        assert f"keyring.{key}" in raised.value.cause
        assert SECRET not in str(raised.value)
        assert SECRET not in caplog.text

    def test_keys_ending_in_key_are_accepted_and_kept(self) -> None:
        section = KeyringSection.model_validate({"name": "a", "token-key": "t-entry", "password-key": "p-entry"})
        assert section.token_key == "t-entry"
        assert section.password_key == "p-entry"

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("token", True),
            ("api-token", True),
            ("password", True),
            ("client-secret", True),
            ("key", True),
            ("site", False),
            ("project", False),
            ("host", False),
            ("token-key", False),
            ("password-key", False),
            ("api-key", False),
        ],
    )
    def test_is_credential_tells_a_credential_from_a_keyring_entry(self, key: str, expected: bool) -> None:
        assert HarnessSection.is_credential(key) is expected

    def test_an_instance_passes_through_model_validate_unchanged(self) -> None:
        section = KeyringSection(name="a")
        assert KeyringSection.model_validate(section) is section

    def test_the_model_is_frozen(self) -> None:
        section = KeyringSection(name="a")
        with pytest.raises(ValidationError):
            section.name = "b"

    @pytest.mark.parametrize("exception", EXCEPTIONS)
    def test_each_harness_config_exception_is_a_usage_error(self, exception: type) -> None:
        bases: List[type] = [SEInvalidHarnessConfigException, SEInvalidModelException]
        assert all(issubclass(exception, base) for base in bases)
        assert exception("Cause.", "Action.").exit_code is ExitCode.USAGE
