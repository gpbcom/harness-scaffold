from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.base.exception import SEInvalidPackBaseException
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText
from hscaffold.model.extension.registry.source.licence.licence import PackLicence
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl
from hscaffold.model.extension.registry.source.link.link import PackLink
from hscaffold.model.extension.registry.source.manifest.exception import (
    SEPackManifestInvalidEngine,
    SEPackManifestInvalidExtends,
    SEPackManifestInvalidHomepage,
    SEPackManifestInvalidKind,
    SEPackManifestInvalidLicence,
    SEPackManifestInvalidName,
)
from hscaffold.model.extension.registry.source.range.exception import SEEngineRangeInvalidText
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackManifest(BaseModel):
    """The pack's own manifest, the file at the root of its Git repository.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the manifest file.
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case.
        kind (PackKind): The kind of content the pack holds.
        name (str): The pack's name, in kebab-case.
        engine (str): The range of engine versions the pack runs on, as ``EngineRange`` normalises it.
        licence (Optional[str]): The licence the pack states, as ``PackLicence`` accepts it, if any.
        homepage (Optional[str]): The pack's homepage, an http or https URL, if any.
        extends (Optional[str]): The base ``<name>@<range>`` of a pack that extends another, if any.
    """

    FILE_NAME: ClassVar[str] = "hscaffold-pack.yaml"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: PackKind = Field(description="The kind of content the pack holds.")
    name: str = Field(description="The pack's name, in kebab-case.")
    engine: str = Field(description="The range of engine versions the pack runs on, such as >=0.4,<0.6.")
    licence: Optional[str] = Field(
        default=None,
        exclude_if=lambda value: value is None,
        description="An SPDX expression, or proprietary and a URL.",
    )
    homepage: Optional[str] = Field(
        default=None, exclude_if=lambda value: value is None, description="The pack's homepage, an http or https URL."
    )
    extends: Optional[str] = Field(
        default=None,
        exclude_if=lambda value: value is None,
        description="The base of a pack that extends another, as <name>@<range>, such as default@>=1,<2.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PackKind:
        """Check that ``kind`` is a pack kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackKind: The kind.

        Raises:
            SEPackManifestInvalidKind: If the value is no kind.
        """
        if isinstance(value, PackKind):
            return value
        allowed: List[str] = [kind.value for kind in PackKind]
        if isinstance(value, str) and value in allowed:
            return PackKind(value)
        raise SEPackManifestInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackManifestInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackManifestInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> str:
        """Check that ``engine`` is an engine range and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The range text, as ``EngineRange`` normalises it.

        Raises:
            SEPackManifestInvalidEngine: If the value is not a valid engine range.
        """
        try:
            return EngineRange.model_validate({"text": value}).text
        except SEEngineRangeInvalidText as error:
            raise SEPackManifestInvalidEngine(
                f"Invalid engine: {value!r}.", "Must be an engine range, as in >=0.4,<0.6."
            ) from error

    @field_validator("licence", mode="before")
    def validate_licence(cls, value: JsonValue) -> Optional[str]:
        """Check that ``licence`` is empty or a licence.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The licence, or ``None``.

        Raises:
            SEPackManifestInvalidLicence: If the value is neither ``None`` nor a licence ``PackLicence`` accepts.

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
            raise SEPackManifestInvalidLicence(
                f"Invalid licence: {shown}.",
                "Must be an SPDX identifier or expression, or proprietary followed by the URL of the terms.",
            ) from error

    @field_validator("homepage", mode="before")
    def validate_homepage(cls, value: JsonValue) -> Optional[str]:
        """Check that ``homepage`` is empty or an http or https URL without a credential.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped URL, or ``None``.

        Raises:
            SEPackManifestInvalidHomepage: If the value is no such URL.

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
            raise SEPackManifestInvalidHomepage(
                f"Invalid homepage: {shown}.",
                "Must be an http or https URL with a host, without whitespace, user name or password.",
            ) from error

    @field_validator("extends", mode="before")
    def validate_extends(cls, value: JsonValue) -> Optional[str]:
        """Check that ``extends`` is empty or a base ``<name>@<range>`` and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The base text, as ``PackBase`` normalises it, or ``None``.

        Raises:
            SEPackManifestInvalidExtends: If the value is no base ``PackBase`` accepts.
        """
        if value is None:
            return None
        try:
            return PackBase.model_validate(value).text
        except (SEInvalidPackBaseException, ValidationError) as error:
            raise SEPackManifestInvalidExtends(
                f"Invalid extends: {value!r}.", "Must be <name>@<range>, as in default@>=1,<2, or empty."
            ) from error

    def base(self) -> Optional[PackBase]:
        """Return the base the pack extends.

        Returns:
            Optional[PackBase]: The parsed ``extends``, or ``None`` when the pack extends nothing.
        """
        return None if self.extends is None else PackBase.model_validate(self.extends)

    def engine_range(self) -> EngineRange:
        """Return the engine range of the manifest.

        Returns:
            EngineRange: The range of ``engine``.
        """
        return EngineRange(text=self.engine)
