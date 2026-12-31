from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl


class PackLink(BaseModel):
    """A link a pack publishes, an http or https URL without a credential.

    Attributes:
        SCHEMES (ClassVar[Tuple[str, ...]]): The schemes a link may use.
        url (str): The URL, stripped, with a host and without whitespace, user name or password.
    """

    SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    model_config = ConfigDict(extra="forbid", frozen=True)

    url: str = Field(description="An http or https URL with a host and without a user name or a password.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that ``url`` is an http or https URL without a credential and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped URL.

        Raises:
            SEPackLinkInvalidUrl: If the value is no such URL.

        Notes:
            - **A value holding ``@`` is never quoted**, since it may hold a password.
        """
        shown = repr(value)
        if isinstance(value, str) and "@" in value:
            shown = "not shown, as it may hold a credential"
        error = SEPackLinkInvalidUrl(
            f"Invalid url: {shown}.",
            "Must be an http or https URL with a host, without whitespace, user name or password.",
        )
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            raise error
        try:
            parts = urlsplit(text)
        except ValueError:
            raise error from None
        credential = parts.username is not None or parts.password is not None
        if parts.scheme not in cls.SCHEMES or not parts.hostname or credential:
            raise error
        return text
