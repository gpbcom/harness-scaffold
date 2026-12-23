from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.result.exception import (
    SEApplicationShotResultInvalidAccount,
    SEApplicationShotResultInvalidCause,
    SEApplicationShotResultInvalidDevice,
    SEApplicationShotResultInvalidOutcome,
    SEApplicationShotResultInvalidPath,
    SEApplicationShotResultInvalidRoute,
    SEApplicationShotResultInvalidScreen,
    SEApplicationShotResultInvalidState,
    SEApplicationShotResultInvalidTheme,
)


class ApplicationShotResult(BaseModel):
    """What a run did with one shot.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        path (str): The relative path of the PNG file.
        screen (str): The name of the screen in the inventory.
        route (str): The route that leads to the screen.
        state (str): The name of the state.
        account (Optional[str]): The name of the test account to sign in with, or ``None``.
        device (str): The device.
        theme (str): The theme.
        outcome (ApplicationShotOutcome): What the run did with the shot.
        cause (Optional[str]): Why there is no new PNG, or ``None``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    path: str = Field(description="The relative path of the PNG file.")
    screen: str = Field(description="The name of the screen in the inventory.")
    route: str = Field(description="The route that leads to the screen.")
    state: str = Field(description="The name of the state.")
    account: Optional[str] = Field(default=None, description="The name of the test account to sign in with.")
    device: str = Field(description="The device.")
    theme: str = Field(description="The theme.")
    outcome: ApplicationShotOutcome = Field(description="What the run did with the shot.")
    cause: Optional[str] = Field(default=None, description="Why there is no new PNG.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidPath: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidScreen: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` is a route that starts with / and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidRoute: If the value is not a route that starts with /.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text.startswith("/"):
            raise SEApplicationShotResultInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidState: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> Optional[str]:
        """Check that ``account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEApplicationShotResultInvalidAccount: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidDevice: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("theme", mode="before")
    def validate_theme(cls, value: JsonValue) -> str:
        """Check that ``theme`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEApplicationShotResultInvalidTheme: If the value is not a non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidTheme(f"Invalid theme: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> ApplicationShotOutcome:
        """Check that ``outcome`` is an ApplicationShotOutcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ApplicationShotOutcome: The member.

        Raises:
            SEApplicationShotResultInvalidOutcome: If the value is neither a member nor the value of one.
        """
        if isinstance(value, ApplicationShotOutcome):
            return value
        if isinstance(value, str) and value.strip() in set(ApplicationShotOutcome):
            return ApplicationShotOutcome(value.strip())
        raise SEApplicationShotResultInvalidOutcome(
            f"Invalid outcome: {value!r}.", f"Must be one of {[member.value for member in ApplicationShotOutcome]}."
        )

    @field_validator("cause", mode="before")
    def validate_cause(cls, value: JsonValue) -> Optional[str]:
        """Check that ``cause`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEApplicationShotResultInvalidCause: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEApplicationShotResultInvalidCause(f"Invalid cause: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_cause_given(self) -> ApplicationShotResult:  # noqa: N804
        """Check that an outcome without a PNG says why.

        Returns:
            ApplicationShotResult: The model itself.

        Raises:
            SEApplicationShotResultInvalidCause: If ``cause`` is missing for an outcome other than taken or unchanged.
        """
        shot = self.outcome in (ApplicationShotOutcome.TAKEN, ApplicationShotOutcome.UNCHANGED)
        if not shot and self.cause is None:
            raise SEApplicationShotResultInvalidCause(
                f"Invalid cause: {self.cause!r}.", "Must be given when the outcome is neither taken nor unchanged."
            )
        return self
