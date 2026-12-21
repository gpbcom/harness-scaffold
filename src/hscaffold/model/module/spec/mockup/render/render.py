from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.render.exception import (
    SEMockupRenderInvalidBlockedRequests,
    SEMockupRenderInvalidConsoleErrors,
    SEMockupRenderInvalidFailedRequests,
    SEMockupRenderInvalidPath,
)


class MockupRender(BaseModel):
    """What the headless browser saw when it opened one mock-up file.

    Attributes:
        path (str): The path of the file that was opened.
        console_errors (List[str]): The errors the page wrote to the browser console.
        failed_requests (List[str]): The requests that failed.
        blocked_requests (List[str]): The requests that were blocked because they leave the file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The path of the file that was opened.")
    console_errors: List[str] = Field(default=[], description="The errors the page wrote to the console.")
    failed_requests: List[str] = Field(default=[], description="The requests that failed.")
    blocked_requests: List[str] = Field(default=[], description="The requests that were blocked.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEMockupRenderInvalidPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEMockupRenderInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("console_errors", mode="before")
    def validate_console_errors(cls, value: JsonValue) -> List[str]:
        """Check that ``console_errors`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts, empty when the value is ``None``.

        Raises:
            SEMockupRenderInvalidConsoleErrors: If the value is no list or holds an empty or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEMockupRenderInvalidConsoleErrors(
                f"Invalid console_errors: {value!r}.", "Must be a list of strings."
            )
        texts = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(texts):
            raise SEMockupRenderInvalidConsoleErrors(
                f"Invalid console_errors: {value!r}.", "Every item must be a non-empty string."
            )
        return texts

    @field_validator("failed_requests", mode="before")
    def validate_failed_requests(cls, value: JsonValue) -> List[str]:
        """Check that ``failed_requests`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts, empty when the value is ``None``.

        Raises:
            SEMockupRenderInvalidFailedRequests: If the value is no list or holds an empty or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEMockupRenderInvalidFailedRequests(
                f"Invalid failed_requests: {value!r}.", "Must be a list of strings."
            )
        texts = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(texts):
            raise SEMockupRenderInvalidFailedRequests(
                f"Invalid failed_requests: {value!r}.", "Every item must be a non-empty string."
            )
        return texts

    @field_validator("blocked_requests", mode="before")
    def validate_blocked_requests(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_requests`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts, empty when the value is ``None``.

        Raises:
            SEMockupRenderInvalidBlockedRequests: If the value is no list or holds an empty or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEMockupRenderInvalidBlockedRequests(
                f"Invalid blocked_requests: {value!r}.", "Must be a list of strings."
            )
        texts = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(texts):
            raise SEMockupRenderInvalidBlockedRequests(
                f"Invalid blocked_requests: {value!r}.", "Every item must be a non-empty string."
            )
        return texts

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_clean(self) -> bool:
        """Tell whether the page raised no problem.

        Returns:
            bool: ``True`` when the three lists are empty.
        """
        return not (self.console_errors or self.failed_requests or self.blocked_requests)
