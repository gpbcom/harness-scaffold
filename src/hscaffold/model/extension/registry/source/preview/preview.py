from __future__ import annotations

# Standard library imports
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText
from hscaffold.model.extension.registry.source.licence.licence import PackLicence
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl
from hscaffold.model.extension.registry.source.link.link import PackLink
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.exception import (
    SEPackPreviewInvalidCheckout,
    SEPackPreviewInvalidFiles,
    SEPackPreviewInvalidHomepage,
    SEPackPreviewInvalidLicenceChanged,
    SEPackPreviewInvalidPin,
    SEPackPreviewInvalidPreviousLicence,
)


class PackPreview(BaseModel):
    """What a fetched pack would install, shown before the person confirms.

    Attributes:
        NOT_STATED (ClassVar[str]): The words shown for a licence that is not stated.
        pin (PackPin): The pin the pack would be locked at.
        files (List[str]): The POSIX paths, relative to the pack root, the pack would install, sorted and unique.
        checkout (Path): The temporary folder holding the fetched pack.
        homepage (Optional[str]): The pack's homepage, if any.
        previous_licence (Optional[str]): The licence of the pin in force, set when the licence changed.
        licence_changed (bool): Whether the licence differs from the one of the pin in force.
    """

    NOT_STATED: ClassVar[str] = PackLicence.NOT_STATED

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    pin: PackPin = Field(description="The pin the pack would be locked at.")
    files: List[str] = Field(description="The files the pack would install, relative to the pack root.")
    checkout: Path = Field(description="The temporary folder holding the fetched pack.")
    homepage: Optional[str] = Field(
        default=None, exclude_if=lambda value: value is None, description="The pack's homepage, an http or https URL."
    )
    previous_licence: Optional[str] = Field(
        default=None, exclude_if=lambda value: value is None, description="The licence of the pin in force."
    )
    licence_changed: bool = Field(
        default=False, exclude_if=lambda value: value is False, description="Whether the licence changed."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("pin", mode="before")
    def validate_pin(cls, value: JsonValue) -> PackPin:
        """Check that ``pin`` is a pin or a mapping that validates as one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackPin: The pin.

        Raises:
            SEPackPreviewInvalidPin: If the value is neither.
        """
        if isinstance(value, PackPin):
            return value
        if isinstance(value, dict):
            return PackPin.model_validate(value)
        raise SEPackPreviewInvalidPin(f"Invalid pin: {value!r}.", "Must be a pinned pack.")

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` holds relative POSIX paths, then sort them and drop the duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted, unique paths.

        Raises:
            SEPackPreviewInvalidFiles: If the value is no non-empty list of relative paths.
        """
        error = SEPackPreviewInvalidFiles(
            f"Invalid files: {value!r}.",
            "Must be a non-empty list of paths relative to the pack root, with no .. part.",
        )
        if not isinstance(value, (list, tuple)) or not value:
            raise error
        for item in value:
            if not isinstance(item, str) or not item.strip() or item.startswith("/"):
                raise error
            if ".." in PurePosixPath(item).parts:
                raise error
        return sorted({str(item) for item in value})

    @field_validator("checkout", mode="before")
    def validate_checkout(cls, value: JsonValue) -> Path:
        """Check that ``checkout`` is a non-empty path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Path: The folder.

        Raises:
            SEPackPreviewInvalidCheckout: If the value is neither a non-empty string nor a path.
        """
        if isinstance(value, Path):
            return value
        if isinstance(value, str) and value.strip():
            return Path(value.strip())
        raise SEPackPreviewInvalidCheckout(f"Invalid checkout: {value!r}.", "Must be a non-empty folder path.")

    @field_validator("homepage", mode="before")
    def validate_homepage(cls, value: JsonValue) -> Optional[str]:
        """Check that ``homepage`` is empty or an http or https URL without a credential.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped URL, or ``None``.

        Raises:
            SEPackPreviewInvalidHomepage: If the value is no such URL.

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
            raise SEPackPreviewInvalidHomepage(
                f"Invalid homepage: {shown}.",
                "Must be an http or https URL with a host, without whitespace, user name or password.",
            ) from error

    @field_validator("previous_licence", mode="before")
    def validate_previous_licence(cls, value: JsonValue) -> Optional[str]:
        """Check that ``previous_licence`` is empty or a licence or ``not stated``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The licence, or ``None``.

        Raises:
            SEPackPreviewInvalidPreviousLicence: If the value is not ``None``, ``not stated`` or a ``PackLicence`` text.

        Notes:
            - **A value holding ``@`` is never quoted**, since its URL may hold a password.
        """
        if value is None:
            return None
        if value == PackLicence.NOT_STATED:
            return PackLicence.NOT_STATED
        try:
            return PackLicence.model_validate({"text": value}).text
        except SEPackLicenceInvalidText as error:
            shown = repr(value)
            if isinstance(value, str) and "@" in value:
                shown = "not shown, as it may hold a credential"
            raise SEPackPreviewInvalidPreviousLicence(
                f"Invalid previous_licence: {shown}.",
                "Must be an SPDX identifier or expression, or proprietary followed by the URL of the terms.",
            ) from error

    @field_validator("licence_changed", mode="before")
    def validate_licence_changed(cls, value: JsonValue) -> bool:
        """Check that ``licence_changed`` is a boolean, ``None`` meaning ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEPackPreviewInvalidLicenceChanged: If the value is neither a boolean nor ``None``.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEPackPreviewInvalidLicenceChanged(f"Invalid licence_changed: {value!r}.", "Must be true or false.")

    def terms(self) -> List[str]:
        """Return the lines naming the source, licence and homepage of the pack, shown before the person confirms.

        Returns:
            List[str]: The source, the index if any, the licence, the homepage if any, then the licence change if any.
        """
        licence = self.pin.licence or self.NOT_STATED
        lines = [f"source: {self.pin.source}"]
        if self.pin.index:
            lines.append(f"index: {self.pin.index}")
        lines.append(f"licence: {licence}")
        if self.homepage:
            lines.append(f"homepage: {self.homepage}")
        if self.licence_changed:
            lines.append(f"licence changed: {self.previous_licence or self.NOT_STATED} -> {licence}")
        return lines
