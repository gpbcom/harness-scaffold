from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.capture.settings.exception import (
    SECaptureSettingsInvalidBaseUrl,
    SECaptureSettingsInvalidExecutable,
    SECaptureSettingsInvalidLimit,
)


class CaptureSettings(BaseModel):
    """The settings a capture driver is built with.

    Attributes:
        LIMIT_MIN (ClassVar[int]): The smallest number of captures that may run at once.
        executable (Optional[str]): The browser or engine executable, the driver's own when ``None``.
        base_url (Optional[str]): The address of a running application, whose scheme, host and port alone are reached.
        limit (int): The most captures that run at once.
    """

    LIMIT_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    executable: Optional[str] = Field(
        default=None, description="The browser or engine executable, the driver's own when None."
    )
    base_url: Optional[str] = Field(
        default=None,
        description="The address of a running application, whose scheme, host and port alone are reached.",
    )
    limit: int = Field(default=1, description="The most captures that run at once.")

    @field_validator("executable", mode="before")
    def validate_executable(cls, value: JsonValue) -> JsonValue:
        """Check that the executable is absent or a non-empty string.

        Args:
            value (JsonValue): The raw executable.

        Returns:
            JsonValue: The stripped executable, or ``None``.

        Raises:
            SECaptureSettingsInvalidExecutable: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SECaptureSettingsInvalidExecutable(
                f"Invalid executable: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("base_url", mode="before")
    def validate_base_url(cls, value: JsonValue) -> JsonValue:
        """Check that the address is absent or an ``http`` or ``https`` address with a host.

        Args:
            value (JsonValue): The raw address.

        Returns:
            JsonValue: The stripped address, or ``None``.

        Raises:
            SECaptureSettingsInvalidBaseUrl: If the value is not such an address.
        """
        if value is None:
            return None
        if isinstance(value, str):
            text = value.strip()
            try:
                parts = urlsplit(text)
                if parts.scheme in ("http", "https") and parts.hostname and parts.port != 0:
                    return text
            except ValueError as error:
                raise SECaptureSettingsInvalidBaseUrl(
                    f"Invalid base_url: {value!r}.",
                    "Must be an http or https address with a host and a valid port.",
                ) from error
        raise SECaptureSettingsInvalidBaseUrl(
            f"Invalid base_url: {value!r}.",
            "Must be an http or https address with a host and a valid port.",
        )

    @field_validator("limit", mode="before")
    def validate_limit(cls, value: JsonValue) -> JsonValue:
        """Check that the limit is a whole number of at least ``LIMIT_MIN``.

        Args:
            value (JsonValue): The raw limit.

        Returns:
            JsonValue: The limit, or 1 for ``None``.

        Raises:
            SECaptureSettingsInvalidLimit: If the value is a boolean, not an integer or below ``LIMIT_MIN``.
        """
        if value is None:
            return 1
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LIMIT_MIN:
            raise SECaptureSettingsInvalidLimit(
                f"Invalid limit: {value!r}.",
                f"Must be a whole number of at least {cls.LIMIT_MIN}.",
            )
        return value
