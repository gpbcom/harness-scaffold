from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.capture.exception import (
    SECaptureConfigInvalidClock,
    SECaptureConfigInvalidDriver,
    SECaptureConfigInvalidLocale,
    SECaptureConfigInvalidTimeoutS,
    SECaptureConfigInvalidTimezone,
)


class CaptureConfig(HarnessSection):
    """The ``gui.capture`` section of harness.yaml, which pins what a screenshot shows.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.capture``.
        CLOCK_PATTERN (ClassVar[str]): The pattern of the frozen clock, a UTC instant.
        LOCALE_PATTERN (ClassVar[str]): The pattern of a locale code, such as ``en`` or ``fr-CA``.
        TIMEZONE_PATTERN (ClassVar[str]): The pattern of a time zone name, such as ``UTC`` or ``Europe/Paris``.
        TIMEOUT_S_MIN (ClassVar[int]): The least value of ``timeout_s``.
        DEFAULT_DRIVER (ClassVar[str]): The capture driver used when none is named.
        DRIVER_PATTERN (ClassVar[str]): The pattern of a capture driver's name.
        clock (str): The instant the page clock is frozen at.
        locale (str): The locale of the page.
        timezone (str): The time zone of the page.
        timeout_s (int): The seconds a capture may take, under ``timeout-s``.
        driver (str): The name of the capture driver, an entry point of the group ``hscaffold.captures``.
    """

    SECTION: ClassVar[str] = "gui.capture"
    CLOCK_PATTERN: ClassVar[str] = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
    LOCALE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
    TIMEZONE_PATTERN: ClassVar[str] = r"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$"
    TIMEOUT_S_MIN: ClassVar[int] = 1
    DEFAULT_DRIVER: ClassVar[str] = "playwright"
    DRIVER_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"

    clock: str = Field(default="2026-01-15T09:00:00Z", description="The instant the page clock is frozen at.")
    locale: str = Field(default="en", description="The locale of the page.")
    timezone: str = Field(default="UTC", description="The time zone of the page.")
    timeout_s: int = Field(default=30, description="The seconds a capture may take.")
    driver: str = Field(
        default="playwright",
        description="The name of the capture driver, an entry point of the group hscaffold.captures.",
    )

    @field_validator("clock", mode="before")
    def validate_clock(cls, value: JsonValue) -> JsonValue:
        """Check that the clock matches its pattern, and give ``None`` the default.

        Args:
            value (JsonValue): The raw clock.

        Returns:
            JsonValue: The stripped clock, or the default for ``None``.

        Raises:
            SECaptureConfigInvalidClock: If the value does not match ``CLOCK_PATTERN``.
        """
        if value is None:
            return cls.model_fields["clock"].default
        if isinstance(value, str) and re.match(cls.CLOCK_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SECaptureConfigInvalidClock(
            f"Invalid gui.capture.clock: {value!r}.",
            "Give a UTC instant, such as 2026-01-15T09:00:00Z.",
        )

    @field_validator("locale", mode="before")
    def validate_locale(cls, value: JsonValue) -> JsonValue:
        """Check that the locale matches its pattern, and give ``None`` the default.

        Args:
            value (JsonValue): The raw locale.

        Returns:
            JsonValue: The stripped locale, or the default for ``None``.

        Raises:
            SECaptureConfigInvalidLocale: If the value does not match ``LOCALE_PATTERN``.
        """
        if value is None:
            return cls.model_fields["locale"].default
        if isinstance(value, str) and re.match(cls.LOCALE_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SECaptureConfigInvalidLocale(
            f"Invalid gui.capture.locale: {value!r}.",
            "Give a locale code, such as en or fr-CA.",
        )

    @field_validator("timezone", mode="before")
    def validate_timezone(cls, value: JsonValue) -> JsonValue:
        """Check that the time zone matches its pattern, and give ``None`` the default.

        Args:
            value (JsonValue): The raw time zone.

        Returns:
            JsonValue: The stripped time zone, or the default for ``None``.

        Raises:
            SECaptureConfigInvalidTimezone: If the value does not match ``TIMEZONE_PATTERN``.
        """
        if value is None:
            return cls.model_fields["timezone"].default
        if isinstance(value, str) and re.match(cls.TIMEZONE_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SECaptureConfigInvalidTimezone(
            f"Invalid gui.capture.timezone: {value!r}.",
            "Give a time zone name, such as UTC or Europe/Paris.",
        )

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> JsonValue:
        """Check that the timeout is a whole number of seconds, not a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw timeout.

        Returns:
            JsonValue: The timeout, or the default for ``None``.

        Raises:
            SECaptureConfigInvalidTimeoutS: If the value is not a whole number of at least ``TIMEOUT_S_MIN``.
        """
        if value is None:
            return cls.model_fields["timeout_s"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.TIMEOUT_S_MIN:
            return value
        raise SECaptureConfigInvalidTimeoutS(
            f"Invalid gui.capture.timeout-s: {value!r}.",
            f"Give a whole number of seconds, at least {cls.TIMEOUT_S_MIN}.",
        )

    @field_validator("driver", mode="before")
    def validate_driver(cls, value: JsonValue) -> JsonValue:
        """Check that the driver is a name matching its pattern, and give ``None`` the default.

        Args:
            value (JsonValue): The raw driver name.

        Returns:
            JsonValue: The stripped name, or the default for ``None``.

        Raises:
            SECaptureConfigInvalidDriver: If the value does not match ``DRIVER_PATTERN``.
        """
        if value is None:
            return cls.model_fields["driver"].default
        if isinstance(value, str) and re.match(cls.DRIVER_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SECaptureConfigInvalidDriver(
            f"Invalid gui.capture.driver: {value!r}.",
            "Give the name of an installed capture driver, such as playwright.",
        )
