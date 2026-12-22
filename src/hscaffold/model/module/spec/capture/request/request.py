from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEException
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.exception import (
    SECaptureRequestInvalidClock,
    SECaptureRequestInvalidDevice,
    SECaptureRequestInvalidEngine,
    SECaptureRequestInvalidInterface,
    SECaptureRequestInvalidKind,
    SECaptureRequestInvalidLocale,
    SECaptureRequestInvalidOrigin,
    SECaptureRequestInvalidOutput,
    SECaptureRequestInvalidScreen,
    SECaptureRequestInvalidState,
    SECaptureRequestInvalidTarget,
    SECaptureRequestInvalidTheme,
    SECaptureRequestInvalidTimeoutS,
    SECaptureRequestInvalidTimezone,
)


class CaptureRequest(BaseModel):
    """One capture a tool is asked to make, answering ``capture``.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        TIMEOUT_S_MIN (ClassVar[int]): The least value of ``timeout_s``.
        interface (str): The name of the interface.
        kind (InterfaceKind): The kind of the interface.
        engine (InterfaceEngine): The engine that drives it.
        origin (CaptureOrigin): What is photographed.
        target (str): The mock-up file to open.
        screen (str): The screen ID.
        state (str): The name of the state.
        device (DeviceConfig): The device to photograph on.
        theme (str): The theme.
        locale (str): The locale.
        timezone (str): The time zone.
        clock (str): The frozen clock.
        output (str): The PNG file to write.
        timeout_s (int): The time allowed to the capture, in seconds.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    TIMEOUT_S_MIN: ClassVar[int] = 1

    interface: str = Field(description="The name of the interface.")
    kind: InterfaceKind = Field(description="The kind of the interface.")
    engine: InterfaceEngine = Field(description="The engine that drives the interface.")
    origin: CaptureOrigin = Field(description="What is photographed.")
    target: str = Field(description="The mock-up file to open.")
    screen: str = Field(description="The screen ID.")
    state: str = Field(description="The name of the state.")
    device: DeviceConfig = Field(description="The device to photograph on.")
    theme: str = Field(description="The theme.")
    locale: str = Field(description="The locale.")
    timezone: str = Field(description="The time zone.")
    clock: str = Field(description="The frozen clock.")
    output: str = Field(description="The PNG file to write.")
    timeout_s: int = Field(description="The time allowed to the capture, in seconds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidInterface: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> InterfaceKind:
        """Check that ``kind`` is a InterfaceKind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InterfaceKind: The member.

        Raises:
            SECaptureRequestInvalidKind: If the value is neither a member nor the value of one.
        """
        if isinstance(value, InterfaceKind):
            return value
        if isinstance(value, str) and value.strip() in set(InterfaceKind):
            return InterfaceKind(value.strip())
        raise SECaptureRequestInvalidKind(
            f"Invalid kind: {value!r}.", f"Must be one of {[member.value for member in InterfaceKind]}."
        )

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> InterfaceEngine:
        """Check that ``engine`` is a InterfaceEngine or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            InterfaceEngine: The member.

        Raises:
            SECaptureRequestInvalidEngine: If the value is neither a member nor the value of one.
        """
        if isinstance(value, InterfaceEngine):
            return value
        if isinstance(value, str) and value.strip() in set(InterfaceEngine):
            return InterfaceEngine(value.strip())
        raise SECaptureRequestInvalidEngine(
            f"Invalid engine: {value!r}.", f"Must be one of {[member.value for member in InterfaceEngine]}."
        )

    @field_validator("origin", mode="before")
    def validate_origin(cls, value: JsonValue) -> CaptureOrigin:
        """Check that ``origin`` is a CaptureOrigin or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CaptureOrigin: The member.

        Raises:
            SECaptureRequestInvalidOrigin: If the value is neither a member nor the value of one.
        """
        if isinstance(value, CaptureOrigin):
            return value
        if isinstance(value, str) and value.strip() in set(CaptureOrigin):
            return CaptureOrigin(value.strip())
        raise SECaptureRequestInvalidOrigin(
            f"Invalid origin: {value!r}.", f"Must be one of {[member.value for member in CaptureOrigin]}."
        )

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> str:
        """Check that ``target`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidTarget: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidTarget(f"Invalid target: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidScreen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidState: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> DeviceConfig:
        """Check that ``device`` is a device or a mapping that makes one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            DeviceConfig: The device.

        Raises:
            SECaptureRequestInvalidDevice: If the value is neither a device nor a valid mapping.
        """
        if isinstance(value, DeviceConfig):
            return value
        if not isinstance(value, dict):
            raise SECaptureRequestInvalidDevice(f"Invalid device: {value!r}.", "Must be a device or a mapping.")
        try:
            return DeviceConfig.model_validate(value)
        except (SEException, ValidationError) as error:
            raise SECaptureRequestInvalidDevice(f"Invalid device: {value!r}.", "Must be a valid device.") from error

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidTheme: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("locale", mode="before")
    def validate_locale(cls, value: JsonValue) -> str:
        """Check that ``locale`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidLocale: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidLocale(f"Invalid locale: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("timezone", mode="before")
    def validate_timezone(cls, value: JsonValue) -> str:
        """Check that ``timezone`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidTimezone: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidTimezone(f"Invalid timezone: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("clock", mode="before")
    def validate_clock(cls, value: JsonValue) -> str:
        """Check that ``clock`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidClock: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidClock(f"Invalid clock: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("output", mode="before")
    def validate_output(cls, value: JsonValue) -> str:
        """Check that ``output`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECaptureRequestInvalidOutput: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECaptureRequestInvalidOutput(f"Invalid output: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> int:
        """Check that ``timeout_s`` is a whole number of at least ``TIMEOUT_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureRequestInvalidTimeoutS: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TIMEOUT_S_MIN:
            raise SECaptureRequestInvalidTimeoutS(
                f"Invalid timeout_s: {value!r}.", f"Must be a whole number of at least {cls.TIMEOUT_S_MIN}."
            )
        return value
