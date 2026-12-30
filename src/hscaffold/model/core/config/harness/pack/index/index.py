from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness.pack.index.exception import (
    SEPackIndexConfigInvalidTag,
    SEPackIndexConfigInvalidUrl,
)
from hscaffold.model.core.config.harness_section import HarnessSection


class PackIndexConfig(HarnessSection):
    """One entry of ``packs.index`` of harness.yaml, an index of packs pinned to a tag.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the entry, ``packs.index``.
        CREDENTIAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes on which a user name is a credential.
        url (str): The Git URL or path of the index repository.
        tag (str): The pinned tag.
    """

    SECTION: ClassVar[str] = "packs.index"
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    url: str = Field(description="The Git URL or path of the index repository.")
    tag: str = Field(description="The pinned tag.")

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that ``url`` is a location without whitespace or credential and strip it.

        Args:
            value (JsonValue): The raw URL or path.

        Returns:
            str: The stripped URL or path.

        Raises:
            SEPackIndexConfigInvalidUrl: If the value is no string, is empty, cannot be read as a URL, or holds
                whitespace or a credential.

        Notes:
            - **A value holding ``@`` is never quoted in the message**, since it may hold a password.
        """
        action = "Must be a Git URL or path, non-empty and without whitespace."
        quoted = "the value is not quoted" if "@" in str(value) else repr(value)
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            raise SEPackIndexConfigInvalidUrl(f"Invalid packs.index.url: {quoted}.", action)
        try:
            parts = urlsplit(text)
        except ValueError as error:
            raise SEPackIndexConfigInvalidUrl(f"Invalid packs.index.url: {quoted}.", action) from error
        if parts.password is not None or (parts.username is not None and parts.scheme in cls.CREDENTIAL_SCHEMES):
            raise SEPackIndexConfigInvalidUrl(
                "Invalid packs.index.url: it holds a credential.",
                "Must be a URL without a user name or a password, the credential staying in Git's own credential helper.",  # noqa: E501
            )
        return text

    @field_validator("tag", mode="before")
    def validate_tag(cls, value: JsonValue) -> str:
        """Check that ``tag`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw tag.

        Returns:
            str: The stripped tag.

        Raises:
            SEPackIndexConfigInvalidTag: If the value is no string, is empty or holds whitespace.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            raise SEPackIndexConfigInvalidTag(
                f"Invalid packs.index.tag: {value!r}.", "Must be a Git tag, non-empty and without whitespace."
            )
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def reference(self) -> str:
        """Name the index at its pinned tag.

        Returns:
            str: The URL, ``@`` and the tag.
        """
        return f"{self.url}@{self.tag}"
