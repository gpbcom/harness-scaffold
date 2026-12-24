from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.screen.draft.record.entry.exception import (
    SEDraftEntryInvalidDigest,
    SEDraftEntryInvalidInterface,
    SEDraftEntryInvalidPage,
    SEDraftEntryInvalidRoute,
    SEDraftEntryInvalidSkeleton,
)


class DraftEntry(BaseModel):
    """What the drawing remembers about one screen specification it wrote.

    Attributes:
        DIGEST_PATTERN (str): The shape of a digest.
        interface (str): The name of the interface the screen belongs to.
        route (str): The route of the screen, starting with ``/``.
        page (str): The root-relative POSIX path of the Markdown page.
        digest (str): The SHA-256 digest of the page as written.
        skeleton (bool): Whether only a skeleton was written.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"

    interface: str = Field(description="The name of the interface the screen belongs to.")
    route: str = Field(description="The route of the screen, starting with /.")
    page: str = Field(description="The root-relative POSIX path of the Markdown page.")
    digest: str = Field(description="The SHA-256 digest of the page as written.")
    skeleton: bool = Field(description="Whether only a skeleton was written.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("interface", mode="before")
    def validate_interface(cls, value: JsonValue) -> str:
        """Check that ``interface`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEDraftEntryInvalidInterface: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDraftEntryInvalidInterface(f"Invalid interface: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("route", mode="before")
    def validate_route(cls, value: JsonValue) -> str:
        """Check that ``route`` starts with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped route.

        Raises:
            SEDraftEntryInvalidRoute: If the value is not a string starting with ``/``.
        """
        if not isinstance(value, str) or not value.strip().startswith("/"):
            raise SEDraftEntryInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.")
        return value.strip()

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a root-relative POSIX path of a Markdown file.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEDraftEntryInvalidPage: If the value is not such a path.
        """
        if (
            not isinstance(value, str)
            or not value.strip().endswith(".md")
            or not RelativePath().is_relative(value, allow_root=False)
        ):
            raise SEDraftEntryInvalidPage(
                f"Invalid page: {value!r}.",
                "Must be a relative .md path with / separators, no drive and no .. segment.",
            )
        return value.strip()

    @field_validator("digest", mode="before")
    def validate_digest(cls, value: JsonValue) -> str:
        """Check that ``digest`` matches ``DIGEST_PATTERN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped digest.

        Raises:
            SEDraftEntryInvalidDigest: If the value does not match the pattern.
        """
        if not isinstance(value, str) or not fullmatch(cls.DIGEST_PATTERN, value.strip()):
            raise SEDraftEntryInvalidDigest(f"Invalid digest: {value!r}.", "Must be sha256: and 64 hexadecimal digits.")
        return value.strip()

    @field_validator("skeleton", mode="before")
    def validate_skeleton(cls, value: JsonValue) -> bool:
        """Check that ``skeleton`` is a bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The value.

        Raises:
            SEDraftEntryInvalidSkeleton: If the value is not a bool.
        """
        if not isinstance(value, bool):
            raise SEDraftEntryInvalidSkeleton(f"Invalid skeleton: {value!r}.", "Must be a boolean.")
        return value
