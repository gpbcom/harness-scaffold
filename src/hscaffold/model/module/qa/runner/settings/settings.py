from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.runner.settings.exception import (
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


class RunnerSettings(QaModel):
    """The ``qa-runner`` section of ``app.yaml``, which sets how the isolated runner starts a run.

    Attributes:
        USER_PATTERN (ClassVar[str]): The pattern of a non-root ``uid:gid``.
        EXTENSION_PATTERN (ClassVar[str]): The pattern of a file extension, with its dot.
        VARIABLE_PATTERN (ClassVar[str]): The pattern of an environment variable name.
        PROBE_TIMEOUT_S_MIN (ClassVar[float]): The smallest probe timeout, in seconds.
        PROBE_TIMEOUT_S_MAX (ClassVar[float]): The largest probe timeout, in seconds.
        runtimes (List[str]): The container runtimes to try, in order.
        image (str): The image of the runner.
        user (str): The non-root ``uid:gid`` the runner runs as.
        network (str): The name prefix of the internal network each run creates.
        code_extensions (List[str]): The extensions of the files that count as code.
        credential_variables (List[str]): The variables removed from the environment of the fleet.
        deny_rules (List[str]): The rules that deny the fleet access to the code.
        refused_host (str): The host the isolation probe must fail to reach.
        probe_timeout_s (float): The timeout of the probes, in seconds.
    """

    USER_PATTERN: ClassVar[str] = r"^[1-9][0-9]*:[1-9][0-9]*$"
    EXTENSION_PATTERN: ClassVar[str] = r"^\.[a-z0-9]+$"
    VARIABLE_PATTERN: ClassVar[str] = r"^[A-Z_][A-Z0-9_]*$"
    PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1
    PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0

    runtimes: List[str] = Field(description="The container runtimes to try, in order.")
    image: str = Field(description="The image of the runner.")
    user: str = Field(description="The non-root uid:gid the runner runs as.")
    network: str = Field(description="The name prefix of the internal network each run creates.")
    code_extensions: List[str] = Field(description="The extensions of the files that count as code.")
    credential_variables: List[str] = Field(description="The variables removed from the environment of the fleet.")
    deny_rules: List[str] = Field(description="The rules that deny the fleet access to the code.")
    refused_host: str = Field(description="The host the isolation probe must fail to reach.")
    probe_timeout_s: float = Field(default=5.0, description="The timeout of the probes, in seconds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("runtimes", mode="before")
    def validate_runtimes(cls, value: JsonValue) -> List[str]:
        """Check that ``runtimes`` lists runtime names without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped runtime names.

        Raises:
            SERunnerSettingsInvalidRuntimes: If the value is refused.
        """
        texts = cls._texts(value)
        if texts is None or any(re.fullmatch(cls.NAME_PATTERN, text) is None for text in texts):
            raise SERunnerSettingsInvalidRuntimes(
                f"Invalid runtimes: {value!r}.", "Must be a list of at least one runtime name without white space."
            )
        return texts

    @field_validator("image", mode="before")
    def validate_image(cls, value: JsonValue) -> str:
        """Check that ``image`` is a name without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped image.

        Raises:
            SERunnerSettingsInvalidImage: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SERunnerSettingsInvalidImage(
                f"Invalid image: {value!r}.", "Must be an image name without white space."
            )
        return result

    @field_validator("user", mode="before")
    def validate_user(cls, value: JsonValue) -> str:
        """Check that ``user`` is a non-root ``uid:gid``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped user.

        Raises:
            SERunnerSettingsInvalidUser: If the value is refused.
        """
        result = cls._matching(value, cls.USER_PATTERN)
        if result is None:
            raise SERunnerSettingsInvalidUser(
                f"Invalid user: {value!r}.", "Must be a non-root uid:gid, such as 10001:10001."
            )
        return result

    @field_validator("network", mode="before")
    def validate_network(cls, value: JsonValue) -> str:
        """Check that ``network`` is a lower-case kebab-case name.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped network.

        Raises:
            SERunnerSettingsInvalidNetwork: If the value is refused.
        """
        result = cls._matching(value, cls.SLUG_PATTERN)
        if result is None:
            raise SERunnerSettingsInvalidNetwork(
                f"Invalid network: {value!r}.", "Must be a lower-case kebab-case network name."
            )
        return result

    @field_validator("code_extensions", mode="before")
    def validate_code_extensions(cls, value: JsonValue) -> List[str]:
        """Check that ``code-extensions`` lists extensions such as ``.py``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped extensions.

        Raises:
            SERunnerSettingsInvalidCodeExtensions: If the value is refused.
        """
        texts = cls._texts(value)
        if texts is None or any(re.fullmatch(cls.EXTENSION_PATTERN, text) is None for text in texts):
            raise SERunnerSettingsInvalidCodeExtensions(
                f"Invalid code-extensions: {value!r}.", "Must be a list of at least one extension such as .py."
            )
        return texts

    @field_validator("credential_variables", mode="before")
    def validate_credential_variables(cls, value: JsonValue) -> List[str]:
        """Check that ``credential-variables`` lists upper-case variable names.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped variable names.

        Raises:
            SERunnerSettingsInvalidCredentialVariables: If the value is refused.
        """
        texts = cls._texts(value)
        if texts is None or any(re.fullmatch(cls.VARIABLE_PATTERN, text) is None for text in texts):
            raise SERunnerSettingsInvalidCredentialVariables(
                f"Invalid credential-variables: {value!r}.", "Must be a list of at least one upper-case variable name."
            )
        return texts

    @field_validator("deny_rules", mode="before")
    def validate_deny_rules(cls, value: JsonValue) -> List[str]:
        """Check that ``deny-rules`` lists non-empty rules.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped rules.

        Raises:
            SERunnerSettingsInvalidDenyRules: If the value is refused.
        """
        texts = cls._texts(value)
        if texts is None:
            raise SERunnerSettingsInvalidDenyRules(
                f"Invalid deny-rules: {value!r}.", "Must be a list of at least one non-empty rule."
            )
        return texts

    @field_validator("refused_host", mode="before")
    def validate_refused_host(cls, value: JsonValue) -> str:
        """Check that ``refused-host`` is a host name, with no scheme and no path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped host.

        Raises:
            SERunnerSettingsInvalidRefusedHost: If the value is refused.
        """
        host = cls._matching(value, cls.NAME_PATTERN)
        if host is None or "://" in host or cls.PATH_SEPARATOR in host:
            raise SERunnerSettingsInvalidRefusedHost(
                f"Invalid refused-host: {value!r}.", "Must be a host name without scheme or path."
            )
        return host

    @field_validator("probe_timeout_s", mode="before")
    def validate_probe_timeout_s(cls, value: JsonValue) -> float:
        """Check that ``probe-timeout-s`` is within its bounds, and read ``None`` as the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The timeout in seconds.

        Raises:
            SERunnerSettingsInvalidProbeTimeout: If the value is no number or is out of bounds.
        """
        if value is None:
            return cls.model_fields["probe_timeout_s"].default
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.PROBE_TIMEOUT_S_MIN <= value <= cls.PROBE_TIMEOUT_S_MAX
        ):
            raise SERunnerSettingsInvalidProbeTimeout(
                f"Invalid probe-timeout-s: {value!r}.",
                f"Must be within [{cls.PROBE_TIMEOUT_S_MIN}, {cls.PROBE_TIMEOUT_S_MAX}] seconds.",
            )
        return float(value)
