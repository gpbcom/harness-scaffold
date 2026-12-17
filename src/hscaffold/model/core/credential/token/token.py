from __future__ import annotations

# Standard library imports
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, SecretStr, field_validator

# First-party imports
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource
from hscaffold.model.core.credential.token.exception import (
    SECredentialTokenInvalidName,
    SECredentialTokenInvalidSource,
    SECredentialTokenInvalidValue,
)


class CredentialToken(BaseModel):
    """One credential token, its name, where it was read from and its secret value.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        VARIABLE_PREFIX (ClassVar[str]): The start of the name of an environment variable that holds a token.
        VARIABLE_SUFFIX (ClassVar[str]): The end of the name of an environment variable that holds a token.
        MASK (ClassVar[str]): What is shown in place of a token.
        name (CredentialName): The credential.
        source (CredentialSource): Where the token was read from.
        value (SecretStr): The token, never shown by ``str`` or ``repr``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"
    VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"
    MASK: ClassVar[str] = "********"

    name: CredentialName = Field(default=None, description="The credential the token is for.")  # type: ignore[assignment]
    source: CredentialSource = Field(default=None, description="Where the token was read from.")  # type: ignore[assignment]
    value: SecretStr = Field(default=None, description="The token, a secret that is never shown.")  # type: ignore[assignment]

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is one of the listed credentials.

        Args:
            value (JsonValue): The raw name, or a ``CredentialName``.

        Returns:
            JsonValue: The name as a ``CredentialName``.

        Raises:
            SECredentialTokenInvalidName: If the value is not a listed credential.
        """
        if isinstance(value, CredentialName):
            return value
        if isinstance(value, str):
            try:
                return CredentialName(value.strip())
            except ValueError:
                pass
        raise SECredentialTokenInvalidName(
            f"Invalid name: {value!r}.",
            f"Use one of: {', '.join(name.value for name in CredentialName)}.",
        )

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> JsonValue:
        """Check that the source is one of the listed sources.

        Args:
            value (JsonValue): The raw source, or a ``CredentialSource``.

        Returns:
            JsonValue: The source as a ``CredentialSource``.

        Raises:
            SECredentialTokenInvalidSource: If the value is not a listed source.
        """
        if isinstance(value, CredentialSource):
            return value
        if isinstance(value, str):
            try:
                return CredentialSource(value.strip())
            except ValueError:
                pass
        raise SECredentialTokenInvalidSource(
            f"Invalid source: {value!r}.",
            "Use one of: environment, keyring.",
        )

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> Union[JsonValue, SecretStr]:
        """Check that the token is a non-empty string of printable ASCII characters, and strip it.

        Args:
            value (JsonValue): The raw token, a string or a ``SecretStr``.

        Returns:
            Union[JsonValue, SecretStr]: The stripped token as a ``SecretStr``.

        Raises:
            SECredentialTokenInvalidValue: If the value is not a string, is empty, or holds a line break, a control
                character or a character outside ASCII.

        Notes:
            - **A token with a line break is refused here, as the HTTP library quotes such a header in its error.**
        """
        if isinstance(value, SecretStr):
            text = value.get_secret_value().strip()
        elif isinstance(value, str):
            text = value.strip()
        else:
            raise SECredentialTokenInvalidValue(
                f"Invalid value: a {type(value).__name__} where a token is expected.",
                "Give the token as a string.",
            )
        if not text:
            raise SECredentialTokenInvalidValue(
                "Invalid value: an empty token.",
                "Give a token that holds at least one character.",
            )
        if not (text.isascii() and text.isprintable()):
            raise SECredentialTokenInvalidValue(
                "Invalid value: a token with a line break, a control character or a character outside ASCII.",
                "Give the token on one line, exactly as it was created.",
            )
        return SecretStr(text)

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def variable_of(name: CredentialName) -> str:
        """Return the name of the environment variable that holds the token of a credential.

        Args:
            name (CredentialName): The credential.

        Returns:
            str: The prefix, the upper-case name and the suffix, such as ``HSCAFFOLD_GITHUB_TOKEN``.
        """
        return CredentialToken.VARIABLE_PREFIX + name.value.upper().replace("-", "_") + CredentialToken.VARIABLE_SUFFIX

    @property
    def variable(self) -> str:
        """Return the name of the environment variable of this token.

        Returns:
            str: The variable of its name.
        """
        return CredentialToken.variable_of(self.name)

    @property
    def masked(self) -> str:
        """Return the token as it may be shown.

        Returns:
            str: Always ``MASK``, with no character of the token.
        """
        return CredentialToken.MASK

    def secret(self) -> str:
        """Return the token in clear, for an adapter only.

        Returns:
            str: The token.
        """
        return self.value.get_secret_value()
