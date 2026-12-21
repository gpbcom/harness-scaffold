from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.runner.settings.exception import (
    SEInvalidRunnerSettingsException,
    SERunnerSettingsInvalidCodeExtensions,
    SERunnerSettingsInvalidCredentialVariables,
    SERunnerSettingsInvalidDenyRules,
    SERunnerSettingsInvalidImage,
    SERunnerSettingsInvalidNetwork,
    SERunnerSettingsInvalidProbeTimeout,
    SERunnerSettingsInvalidRefusedHost,
    SERunnerSettingsInvalidRuntimes,
    SERunnerSettingsInvalidUser,
)
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings

EXCEPTIONS: Dict[str, Type[SEInvalidRunnerSettingsException]] = {
    "runtimes": SERunnerSettingsInvalidRuntimes,
    "image": SERunnerSettingsInvalidImage,
    "user": SERunnerSettingsInvalidUser,
    "network": SERunnerSettingsInvalidNetwork,
    "code-extensions": SERunnerSettingsInvalidCodeExtensions,
    "credential-variables": SERunnerSettingsInvalidCredentialVariables,
    "deny-rules": SERunnerSettingsInvalidDenyRules,
    "refused-host": SERunnerSettingsInvalidRefusedHost,
    "probe-timeout-s": SERunnerSettingsInvalidProbeTimeout,
}
REQUIRED = [key for key in sorted(EXCEPTIONS) if key != "probe-timeout-s"]


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "runtimes": ["podman", "docker"],
        "image": "hscaffold-qa-runner:latest",
        "user": "10001:10001",
        "network": "qa-isolated",
        "code-extensions": [".py", ".ts", ".vue"],
        "credential-variables": ["GITHUB_TOKEN", "ANTHROPIC_API_KEY"],
        "deny-rules": ["Read(./src/**)", "Bash(git:*)"],
        "refused-host": "example.com",
        "probe-timeout-s": 5.0,
    }
    data.update(changes)
    return data


class TestRunnerSettings:
    def test_defaults(self) -> None:
        data = a_data()
        del data["probe-timeout-s"]
        assert RunnerSettings.model_validate(data).probe_timeout_s == 5.0

    @pytest.mark.parametrize("key", REQUIRED)
    def test_a_missing_required_key_is_refused(self, key: str) -> None:
        data = a_data()
        del data[key]
        with pytest.raises(ValidationError):
            RunnerSettings.model_validate(data)

    def test_full_valid_construction(self) -> None:
        settings = RunnerSettings.model_validate(a_data(**{"probe-timeout-s": 2.5}))
        assert settings.runtimes == ["podman", "docker"]
        assert settings.image == "hscaffold-qa-runner:latest"
        assert settings.user == "10001:10001"
        assert settings.network == "qa-isolated"
        assert settings.code_extensions == [".py", ".ts", ".vue"]
        assert settings.credential_variables == ["GITHUB_TOKEN", "ANTHROPIC_API_KEY"]
        assert settings.deny_rules == ["Read(./src/**)", "Bash(git:*)"]
        assert settings.refused_host == "example.com"
        assert settings.probe_timeout_s == 2.5

    def test_none_becomes_the_default(self) -> None:
        assert RunnerSettings.model_validate(a_data(**{"probe-timeout-s": None})).probe_timeout_s == 5.0

    @pytest.mark.parametrize("key", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, key: str) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            RunnerSettings.model_validate(a_data(**{key: None}))

    @pytest.mark.parametrize(
        ("key", "bad"),
        [
            ("runtimes", []),
            ("runtimes", "podman"),
            ("runtimes", ["pod man"]),
            ("runtimes", [""]),
            ("runtimes", [3]),
            ("image", ""),
            ("image", 3),
            ("image", "my image"),
            ("user", ""),
            ("user", 1000),
            ("user", "0:0"),
            ("user", "0:1000"),
            ("user", "1000:0"),
            ("user", "1000"),
            ("user", "root:root"),
            ("user", "1000:1000:1"),
            ("network", ""),
            ("network", 3),
            ("network", "Qa_Net"),
            ("network", "qa net"),
            ("code-extensions", []),
            ("code-extensions", ".py"),
            ("code-extensions", ["py"]),
            ("code-extensions", [".PY"]),
            ("code-extensions", [".py", ""]),
            ("code-extensions", [3]),
            ("credential-variables", []),
            ("credential-variables", "TOKEN"),
            ("credential-variables", ["token"]),
            ("credential-variables", ["1TOKEN"]),
            ("credential-variables", ["MY TOKEN"]),
            ("credential-variables", [3]),
            ("deny-rules", []),
            ("deny-rules", "Read(*)"),
            ("deny-rules", [""]),
            ("deny-rules", ["   "]),
            ("deny-rules", [3]),
            ("refused-host", ""),
            ("refused-host", 3),
            ("refused-host", "exa mple.com"),
            ("refused-host", "https://example.com"),
            ("refused-host", "example.com/path"),
            ("probe-timeout-s", 0.0),
            ("probe-timeout-s", 0.05),
            ("probe-timeout-s", 60.5),
            ("probe-timeout-s", -1.0),
            ("probe-timeout-s", True),
            ("probe-timeout-s", "5"),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            RunnerSettings.model_validate(a_data(**{key: bad}))

    @pytest.mark.parametrize("value", [0.1, 60.0, 1, 30])
    def test_the_timeout_bounds_are_inclusive(self, value: float) -> None:
        assert RunnerSettings.model_validate(a_data(**{"probe-timeout-s": value})).probe_timeout_s == value

    def test_uid_zero_is_refused_with_its_own_message(self) -> None:
        with pytest.raises(SERunnerSettingsInvalidUser) as caught:
            RunnerSettings.model_validate(a_data(user="0:0"))
        assert caught.value.cause
        assert caught.value.action

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RunnerSettings.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            RunnerSettings.model_validate(a_data()).image = "other"

    def test_the_patterns_and_bounds_are_declared(self) -> None:
        assert RunnerSettings.USER_PATTERN == r"^[1-9][0-9]*:[1-9][0-9]*$"
        assert RunnerSettings.EXTENSION_PATTERN == r"^\.[a-z0-9]+$"
        assert RunnerSettings.VARIABLE_PATTERN == r"^[A-Z_][A-Z0-9_]*$"
        assert RunnerSettings.PROBE_TIMEOUT_S_MIN == 0.1
        assert RunnerSettings.PROBE_TIMEOUT_S_MAX == 60.0

    @pytest.mark.parametrize("exception", sorted(set(EXCEPTIONS.values()), key=str))
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidRunnerSettingsException)
        assert issubclass(SEInvalidRunnerSettingsException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        settings = RunnerSettings.model_validate(a_data())
        dumped = settings.model_dump(by_alias=True)
        assert set(dumped) == set(EXCEPTIONS)
        assert RunnerSettings.model_validate(dumped) == settings
