from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.enums import MockupOutcome
from hscaffold.model.module.spec.mockup.result.exception import (
    SEMockupResultInvalidDevice,
    SEMockupResultInvalidMessage,
    SEMockupResultInvalidOutcome,
    SEMockupResultInvalidPath,
    SEMockupResultInvalidPersona,
    SEMockupResultInvalidScreen,
    SEMockupResultInvalidState,
)


class MockupResult(BaseModel):
    """What one run did with one mock-up.

    Attributes:
        path (str): The relative path of the mock-up.
        screen (str): The screen ID.
        state (str): The name of the state.
        device (str): The device.
        persona (Optional[str]): The persona, or ``None``.
        outcome (MockupOutcome): What the run did.
        message (Optional[str]): A message about the outcome, or ``None``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The relative path of the mock-up.")
    screen: str = Field(description="The screen ID.")
    state: str = Field(description="The name of the state.")
    device: str = Field(description="The device.")
    persona: Optional[str] = Field(default=None, description="The persona.")
    outcome: MockupOutcome = Field(description="What the run did.")
    message: Optional[str] = Field(default=None, description="A message about the outcome.")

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
            SEMockupResultInvalidPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupResultInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMockupResultInvalidScreen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupResultInvalidScreen(f"Invalid screen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMockupResultInvalidState: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupResultInvalidState(f"Invalid state: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("device", mode="before")
    def validate_device(cls, value: JsonValue) -> str:
        """Check that ``device`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMockupResultInvalidDevice: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupResultInvalidDevice(f"Invalid device: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> Optional[str]:
        """Check that ``persona`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None`` when the value is ``None`` or empty.

        Raises:
            SEMockupResultInvalidPersona: If the value is not a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEMockupResultInvalidPersona(f"Invalid persona: {value!r}.", "Must be a string.")
        return value.strip() or None

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> Optional[str]:
        """Check that ``message`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None`` when the value is ``None`` or empty.

        Raises:
            SEMockupResultInvalidMessage: If the value is not a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEMockupResultInvalidMessage(f"Invalid message: {value!r}.", "Must be a string.")
        return value.strip() or None

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> MockupOutcome:
        """Check that ``outcome`` is an outcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            MockupOutcome: The outcome.

        Raises:
            SEMockupResultInvalidOutcome: If the value is neither an outcome nor the value of one.
        """
        if isinstance(value, MockupOutcome):
            return value
        if isinstance(value, str) and value.strip() in set(MockupOutcome):
            return MockupOutcome(value.strip())
        raise SEMockupResultInvalidOutcome(
            f"Invalid outcome: {value!r}.", f"Must be one of {[outcome.value for outcome in MockupOutcome]}."
        )
