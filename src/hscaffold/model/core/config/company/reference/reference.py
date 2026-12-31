from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.company.reference.exception import (
    SECompanyReferenceInvalidText,
    SECompanyReferenceInvalidUrl,
    SECompanyReferenceInvalidVersion,
)
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class CompanyReference(BaseModel):
    """The company configuration a project extends, a Git URL at an exact version.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        SEPARATOR (ClassVar[str]): What parts the URL from the version in the text form.
        LATEST (ClassVar[str]): The word that is no version, in any case.
        RANGE_MARKS (ClassVar[Tuple[str, ...]]): The marks of a version range, ``x`` only as a whole dotted part.
        CREDENTIAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes on which a user name is a credential.
        url (str): The Git URL of the company repository.
        version (str): The exact tag of the company configuration.

    Notes:
        - **A value holding ``@`` is never quoted in a message about the URL or the text**, since it may hold a
          password.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    SEPARATOR: ClassVar[str] = "@"
    LATEST: ClassVar[str] = "latest"
    RANGE_MARKS: ClassVar[Tuple[str, ...]] = ("^", "~", ">", "<", "=", "*", "x", " ", ",")
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    url: str = Field(description="The Git URL of the company repository.")
    version: str = Field(description="The exact tag of the company configuration.")

    @model_validator(mode="before")
    def validate_text(cls, value: JsonValue) -> JsonValue:
        """Split the ``<url>@<version>`` text at its last ``@``.

        Args:
            value (JsonValue): The raw reference, a text, a mapping or an instance of the model.

        Returns:
            JsonValue: The ``url`` and ``version`` mapping of a text, else the value.

        Raises:
            SECompanyReferenceInvalidText: If a text has no ``@`` or an empty side, or the value is neither a text
                nor a mapping.
        """
        if isinstance(value, dict) or (isinstance(cls, type) and isinstance(value, cls)):
            return value
        if isinstance(value, str):
            url, separator, version = value.rpartition(cls.SEPARATOR)
            if separator and url.strip() and version.strip():
                return {"url": url, "version": version}
        shown = "the value is not quoted" if cls.SEPARATOR in str(value) else repr(value)
        raise SECompanyReferenceInvalidText(
            f"Invalid company reference: {shown}.", "Must be <git-url>@<exact version>."
        )

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that ``url`` is a location without whitespace or credential and strip it.

        Args:
            value (JsonValue): The raw URL or path.

        Returns:
            str: The stripped URL or path.

        Raises:
            SECompanyReferenceInvalidUrl: If the value is no string, is empty, cannot be read as a URL, or holds
                whitespace or a credential.
        """
        action = "Must be a Git URL or path, non-empty and without whitespace."
        shown = "the value is not quoted" if cls.SEPARATOR in str(value) else repr(value)
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            raise SECompanyReferenceInvalidUrl(f"Invalid url: {shown}.", action)
        try:
            parts = urlsplit(text)
        except ValueError as error:
            raise SECompanyReferenceInvalidUrl(f"Invalid url: {shown}.", action) from error
        if parts.password is not None or (parts.username is not None and parts.scheme in cls.CREDENTIAL_SCHEMES):
            raise SECompanyReferenceInvalidUrl(
                "Invalid url: it holds a credential.",
                "Must be a URL without a user name or a password, the credential staying in Git's own credential helper.",  # noqa: E501
            )
        return text

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is an exact version and strip it.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The stripped version.

        Raises:
            SECompanyReferenceInvalidVersion: If the value is no string, is ``latest``, a range or no exact version.
        """
        text = value.strip() if isinstance(value, str) else ""
        parts = text.split(".")
        ranged = any(mark in parts if mark == "x" else mark in text for mark in cls.RANGE_MARKS)
        if text.lower() == cls.LATEST or ranged or not re.fullmatch(PackPin.VERSION_PATTERN, text):
            raise SECompanyReferenceInvalidVersion(
                f"Invalid version: {value!r}.", "Must be an exact version, such as 1.2.0, never latest or a range."
            )
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def text(self) -> str:
        """Write the reference as ``harness.yaml`` holds it.

        Returns:
            str: The URL, ``@`` and the version.
        """
        return f"{self.url}{self.SEPARATOR}{self.version}"
