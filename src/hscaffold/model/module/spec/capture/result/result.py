from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.capture.result.exception import (
    SECaptureResultInvalidBlockedRequests,
    SECaptureResultInvalidBrowser,
    SECaptureResultInvalidDigest,
    SECaptureResultInvalidDurationMs,
    SECaptureResultInvalidHeightPx,
    SECaptureResultInvalidOutput,
    SECaptureResultInvalidSystem,
    SECaptureResultInvalidWarnings,
    SECaptureResultInvalidWidthPx,
)


class CaptureResult(BaseModel):
    """What one capture made, answering ``capture``.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        WIDTH_PX_MIN (ClassVar[int]): The least value of ``width_px``.
        HEIGHT_PX_MIN (ClassVar[int]): The least value of ``height_px``.
        DURATION_MS_MIN (ClassVar[int]): The least value of ``duration_ms``.
        DIGEST_PATTERN (ClassVar[str]): The pattern of ``digest``.
        output (str): The PNG file written.
        width_px (int): The width of the image in pixels.
        height_px (int): The height of the image in pixels.
        digest (str): The SHA-256 digest of the image, as ``sha256:`` and 64 hexadecimal digits.
        browser (str): The name and version of the browser.
        system (str): The operating system, such as ``linux``.
        duration_ms (int): The time the capture took, in milliseconds.
        blocked_requests (List[str]): The network requests the capture refused.
        warnings (List[str]): The warnings the capture raised.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    WIDTH_PX_MIN: ClassVar[int] = 1
    HEIGHT_PX_MIN: ClassVar[int] = 1
    DURATION_MS_MIN: ClassVar[int] = 0
    DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"

    output: str = Field(description="The PNG file written.")
    width_px: int = Field(description="The width of the image in pixels.")
    height_px: int = Field(description="The height of the image in pixels.")
    digest: str = Field(description="The SHA-256 digest of the image.")
    browser: str = Field(description="The name and version of the browser.")
    system: str = Field(description="The operating system, such as linux.")
    duration_ms: int = Field(description="The time the capture took, in milliseconds.")
    blocked_requests: List[str] = Field(default_factory=list, description="The network requests the capture refused.")
    warnings: List[str] = Field(default_factory=list, description="The warnings the capture raised.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("output", mode="before")
    def validate_output(cls, value: JsonValue) -> str:
        """Check that ``output`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureResultInvalidOutput: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureResultInvalidOutput(f"Invalid output: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("width_px", mode="before")
    def validate_width_px(cls, value: JsonValue) -> int:
        """Check that ``width_px`` is a whole number of at least ``WIDTH_PX_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureResultInvalidWidthPx: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WIDTH_PX_MIN:
            raise SECaptureResultInvalidWidthPx(
                f"Invalid width_px: {value!r}.", f"Must be a whole number of at least {cls.WIDTH_PX_MIN}."
            )
        return value

    @field_validator("height_px", mode="before")
    def validate_height_px(cls, value: JsonValue) -> int:
        """Check that ``height_px`` is a whole number of at least ``HEIGHT_PX_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureResultInvalidHeightPx: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.HEIGHT_PX_MIN:
            raise SECaptureResultInvalidHeightPx(
                f"Invalid height_px: {value!r}.", f"Must be a whole number of at least {cls.HEIGHT_PX_MIN}."
            )
        return value

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` is ``sha256:`` and 64 lower-case hexadecimal digits.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SECaptureResultInvalidDigest: If the value does not match ``DIGEST_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.DIGEST_PATTERN, text):
            raise SECaptureResultInvalidDigest(f"Invalid digest: {value!r}.", f"Must match {cls.DIGEST_PATTERN}.")
        return text

    @field_validator("browser", mode="before")
    def validate_browser(cls, value: JsonValue) -> str:
        """Check that ``browser`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureResultInvalidBrowser: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureResultInvalidBrowser(f"Invalid browser: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("system", mode="before")
    def validate_system(cls, value: JsonValue) -> str:
        """Check that ``system`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureResultInvalidSystem: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureResultInvalidSystem(f"Invalid system: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("duration_ms", mode="before")
    def validate_duration_ms(cls, value: JsonValue) -> int:
        """Check that ``duration_ms`` is a whole number of at least ``DURATION_MS_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureResultInvalidDurationMs: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.DURATION_MS_MIN:
            raise SECaptureResultInvalidDurationMs(
                f"Invalid duration_ms: {value!r}.", f"Must be a whole number of at least {cls.DURATION_MS_MIN}."
            )
        return value

    @field_validator("blocked_requests", mode="before")
    def validate_blocked_requests(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_requests`` is a list of non-empty strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items, empty if ``None``.

        Raises:
            SECaptureResultInvalidBlockedRequests: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECaptureResultInvalidBlockedRequests(
                f"Invalid blocked_requests: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> List[str]:
        """Check that ``warnings`` is a list of non-empty strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items, empty if ``None``.

        Raises:
            SECaptureResultInvalidWarnings: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SECaptureResultInvalidWarnings(
                f"Invalid warnings: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]
