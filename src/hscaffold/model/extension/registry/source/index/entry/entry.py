from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.index.entry.exception import (
    SEPackIndexEntryInvalidHomepage,
    SEPackIndexEntryInvalidKind,
    SEPackIndexEntryInvalidLicence,
    SEPackIndexEntryInvalidName,
    SEPackIndexEntryInvalidOwner,
    SEPackIndexEntryInvalidSource,
    SEPackIndexEntryInvalidWithdrawn,
)
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText
from hscaffold.model.extension.registry.source.licence.licence import PackLicence
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl
from hscaffold.model.extension.registry.source.link.link import PackLink


class PackIndexEntry(BaseModel):
    """One pack listed by a pack index.

    Attributes:
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case.
        CREDENTIAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes whose user name is a credential.
        name (str): The pack's name, in kebab-case.
        kind (PackKind): The kind of content the pack holds.
        source (str): The Git source of the pack, without a credential.
        owner (str): Who owns the pack.
        licence (Optional[str]): The licence the pack states, if any, as ``PackLicence`` accepts it.
        homepage (Optional[str]): The home page of the pack, if any, as ``PackLink`` accepts it.
        withdrawn (Optional[str]): The reason the entry was withdrawn, or ``None``.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The pack's name, in kebab-case.")
    kind: PackKind = Field(description="The kind of content the pack holds.")
    source: str = Field(description="The Git source of the pack, without a credential.")
    owner: str = Field(description="Who owns the pack.")
    licence: Optional[str] = Field(
        default=None, description="An SPDX identifier or expression, or proprietary followed by the URL of the terms."
    )
    homepage: Optional[str] = Field(default=None, description="The http or https URL of the pack's home page.")
    withdrawn: Optional[str] = Field(default=None, description="The reason the entry was withdrawn, if it was.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_withdrawn(self) -> bool:
        """Tell whether the entry was withdrawn.

        Returns:
            bool: ``True`` when a reason is given.
        """
        return self.withdrawn is not None

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackIndexEntryInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackIndexEntryInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PackKind:
        """Check that ``kind`` is a pack kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackKind: The kind.

        Raises:
            SEPackIndexEntryInvalidKind: If the value is no kind.
        """
        if isinstance(value, PackKind):
            return value
        allowed = [kind.value for kind in PackKind]
        if isinstance(value, str) and value in allowed:
            return PackKind(value)
        raise SEPackIndexEntryInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a location without whitespace or credential and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SEPackIndexEntryInvalidSource: If the value is no string, is empty, holds whitespace or a credential.

        Notes:
            - **A value holding ``@`` is never quoted**, since it may hold a password.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            shown = repr(value)
            if isinstance(value, str) and "@" in value:
                shown = "not shown, as it may hold a credential"
            raise SEPackIndexEntryInvalidSource(
                f"Invalid source: {shown}.", "Must be a Git URL or path, non-empty and without whitespace."
            )
        try:
            parts = urlsplit(text)
            credential = parts.password is not None or (
                parts.username is not None and parts.scheme in cls.CREDENTIAL_SCHEMES
            )
        except ValueError:
            credential = False
        if credential:
            raise SEPackIndexEntryInvalidSource(
                "Invalid source: it holds a credential.",
                "Must be a URL without a user name or a password, the credential staying in Git's own credential helper.",  # noqa: E501
            )
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped owner.

        Raises:
            SEPackIndexEntryInvalidOwner: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackIndexEntryInvalidOwner(f"Invalid owner: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("licence", mode="before")
    def validate_licence(cls, value: JsonValue) -> Optional[str]:
        """Check that ``licence`` is empty or a licence ``PackLicence`` accepts.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped licence, or ``None``.

        Raises:
            SEPackIndexEntryInvalidLicence: If ``PackLicence`` refuses the value.

        Notes:
            - **A value holding ``@`` is never quoted**, since its URL may hold a password.
        """
        if value is None:
            return None
        try:
            return PackLicence.model_validate({"text": value}).text
        except SEPackLicenceInvalidText as error:
            shown = repr(value)
            if isinstance(value, str) and "@" in value:
                shown = "not shown, as it may hold a credential"
            raise SEPackIndexEntryInvalidLicence(
                f"Invalid licence: {shown}.",
                "Must be an SPDX identifier or expression, or proprietary followed by the URL of the terms.",
            ) from error

    @field_validator("homepage", mode="before")
    def validate_homepage(cls, value: JsonValue) -> Optional[str]:
        """Check that ``homepage`` is empty or a link ``PackLink`` accepts.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped URL, or ``None``.

        Raises:
            SEPackIndexEntryInvalidHomepage: If ``PackLink`` refuses the value.

        Notes:
            - **A value holding ``@`` is never quoted**, since it may hold a password.
        """
        if value is None:
            return None
        try:
            return PackLink.model_validate({"url": value}).url
        except SEPackLinkInvalidUrl as error:
            shown = repr(value)
            if isinstance(value, str) and "@" in value:
                shown = "not shown, as it may hold a credential"
            raise SEPackIndexEntryInvalidHomepage(
                f"Invalid homepage: {shown}.",
                "Must be an http or https URL with a host, without whitespace, user name or password.",
            ) from error

    @field_validator("withdrawn", mode="before")
    def validate_withdrawn(cls, value: JsonValue) -> Optional[str]:
        """Check that ``withdrawn`` is empty or a reason and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEPackIndexEntryInvalidWithdrawn: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPackIndexEntryInvalidWithdrawn(
                f"Invalid withdrawn: {value!r}.", "Must be the reason as a non-empty string, or empty."
            )
        return text
