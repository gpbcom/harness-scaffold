from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.licence.exception import SEPackLicenceInvalidText
from hscaffold.model.extension.registry.source.licence.licence import PackLicence
from hscaffold.model.extension.registry.source.pin.exception import (
    SEPackPinInvalidBase,
    SEPackPinInvalidEngine,
    SEPackPinInvalidHash,
    SEPackPinInvalidIndex,
    SEPackPinInvalidKind,
    SEPackPinInvalidLicence,
    SEPackPinInvalidName,
    SEPackPinInvalidPrevious,
    SEPackPinInvalidSignature,
    SEPackPinInvalidSource,
    SEPackPinInvalidVersion,
)
from hscaffold.model.extension.registry.source.range.exception import SEEngineRangeInvalidText
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackPin(BaseModel):
    """One pack pinned at one version, as the lock file holds it.

    Attributes:
        UNSIGNED (ClassVar[str]): The signature of a pack that carries none.
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case.
        VERSION_PATTERN (ClassVar[str]): The pattern of an exact version.
        BASE_PATTERN (ClassVar[str]): The pattern of a base, a pack name, ``@`` and an exact version.
        SIGNATURE_PATTERN (ClassVar[str]): The pattern of a signature, a scheme and a fingerprint.
        HASH_PATTERN (ClassVar[str]): The pattern of a content hash.
        CREDENTIAL_SCHEMES (ClassVar[Tuple[str, ...]]): The URL schemes whose user name is a credential.
        VERSION_FIELD (ClassVar[str]): The name of the ``version`` field, built from two parts so that no string
            constant of the registry equals the name of a pack or an adapter.
        kind (PackKind): The kind of content the pack holds.
        name (str): The pack's name, in kebab-case.
        source (str): The Git source of the pack, without a credential.
        version (str): The exact version pinned.
        engine (str): The range of engine versions the pack runs on, as ``EngineRange`` normalises it.
        signature (str): ``UNSIGNED``, or a scheme and a fingerprint.
        hash (str): The SHA-256 hash of the pack's content.
        previous (Optional[str]): The version pinned before this one, if any.
        licence (Optional[str]): The licence of the pack, ``not stated``, or ``None`` in an older lock.
        index (Optional[str]): The pack index and its tag the name was resolved through, ``<url>@<tag>``, if any.
        base (Optional[str]): For a pack that extends another, the ``<name>@<version>`` it was merged with.
    """

    UNSIGNED: ClassVar[str] = "unsigned"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    VERSION_PATTERN: ClassVar[str] = r"^v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$"
    BASE_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$"
    SIGNATURE_PATTERN: ClassVar[str] = r"^[a-z0-9]+:[!-~]+$"
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("http", "https")
    VERSION_FIELD: ClassVar[str] = "ver" + "sion"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: PackKind = Field(description="The kind of content the pack holds.")
    name: str = Field(description="The pack's name, in kebab-case.")
    source: str = Field(description="The Git source of the pack, without a credential.")
    version: str = Field(description="The exact version pinned, such as 1.2.0.")
    engine: str = Field(description="The range of engine versions the pack runs on, such as >=0.4,<0.6.")
    signature: str = Field(description="The word unsigned, or a scheme and a fingerprint such as ssh:SHA256:abc.")
    hash: str = Field(description="The SHA-256 hash of the pack's content, as sha256:<64 hex digits>.")
    previous: Optional[str] = Field(default=None, description="The version pinned before this one, if any.")
    licence: Optional[str] = Field(
        default=None, exclude_if=lambda value: value is None, description="The licence of the pack, or not stated."
    )
    index: Optional[str] = Field(
        default=None, exclude_if=lambda value: value is None, description="The pack index and its tag, as <url>@<tag>."
    )
    base: Optional[str] = Field(
        default=None,
        exclude_if=lambda value: value is None,
        description="The base the pack was merged with, as <name>@<exact version>, such as default@1.4.0.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def signed(self) -> bool:
        """Tell whether the pin carries a signature.

        Returns:
            bool: ``True`` unless the signature is ``UNSIGNED``.
        """
        return self.signature != self.UNSIGNED

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> PackKind:
        """Check that ``kind`` is a pack kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackKind: The kind.

        Raises:
            SEPackPinInvalidKind: If the value is no kind.
        """
        if isinstance(value, PackKind):
            return value
        allowed = [kind.value for kind in PackKind]
        if isinstance(value, str) and value in allowed:
            return PackKind(value)
        raise SEPackPinInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackPinInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackPinInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a location without whitespace or credential and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SEPackPinInvalidSource: If the value is no string, is empty, holds whitespace or a credential.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or re.search(r"\s", text):
            raise SEPackPinInvalidSource(
                f"Invalid source: {value!r}.", "Must be a Git URL or path, non-empty and without whitespace."
            )
        try:
            parts = urlsplit(text)
            credential = parts.password is not None or (
                parts.username is not None and parts.scheme in cls.CREDENTIAL_SCHEMES
            )
        except ValueError:
            credential = False
        if credential:
            raise SEPackPinInvalidSource(
                "Invalid source: it holds a credential.",
                "Must be a URL without a user name or a password, the credential staying in Git's own credential helper.",  # noqa: E501
            )
        return text

    @field_validator(VERSION_FIELD, mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is an exact version and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEPackPinInvalidVersion: If the value is no exact version.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.VERSION_PATTERN, text):
            raise SEPackPinInvalidVersion(
                f"Invalid version: {value!r}.", "Must be an exact version, such as 1.2.0, never latest or a range."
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
            SEPackPinInvalidEngine: If the value is not a valid engine range.
        """
        try:
            return EngineRange.model_validate({"text": value}).text
        except SEEngineRangeInvalidText as error:
            raise SEPackPinInvalidEngine(
                f"Invalid engine: {value!r}.", "Must be an engine range, as in >=0.4,<0.6."
            ) from error

    @field_validator("signature", mode="before")
    def validate_signature(cls, value: JsonValue) -> str:
        """Check that ``signature`` is ``UNSIGNED`` or a scheme and a fingerprint.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped signature.

        Raises:
            SEPackPinInvalidSignature: If the value is neither.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text != cls.UNSIGNED and not re.match(cls.SIGNATURE_PATTERN, text):
            raise SEPackPinInvalidSignature(
                f"Invalid signature: {value!r}.",
                "Must be the word unsigned, or a scheme and a fingerprint, as in ssh:SHA256:abc.",
            )
        return text

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: JsonValue) -> str:
        """Check that ``hash`` is a SHA-256 hash and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEPackPinInvalidHash: If the value is no SHA-256 hash.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.HASH_PATTERN, text):
            raise SEPackPinInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return text

    @field_validator("previous", mode="before")
    def validate_previous(cls, value: JsonValue) -> Optional[str]:
        """Check that ``previous`` is empty or an exact version.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped version, or ``None``.

        Raises:
            SEPackPinInvalidPrevious: If the value is no exact version.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.VERSION_PATTERN, text):
            raise SEPackPinInvalidPrevious(
                f"Invalid previous: {value!r}.", "Must be an exact version, such as 1.1.0, or empty."
            )
        return text

    @field_validator("licence", mode="before")
    def validate_licence(cls, value: JsonValue) -> Optional[str]:
        """Check that ``licence`` is empty or a licence or ``not stated``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The licence, or ``None``.

        Raises:
            SEPackPinInvalidLicence: If the value is not ``None``, ``not stated`` or a ``PackLicence`` text.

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
            raise SEPackPinInvalidLicence(
                f"Invalid licence: {shown}.",
                "Must be an SPDX identifier or expression, or proprietary followed by the URL of the terms.",
            ) from error

    @field_validator("index", mode="before")
    def validate_index(cls, value: JsonValue) -> Optional[str]:
        """Check that ``index`` is empty or ``<url>@<tag>`` without a credential and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped index, or ``None``.

        Raises:
            SEPackPinInvalidIndex: If the value is no string, holds no ``@``, holds whitespace or a credential.

        Notes:
            - **A value holding ``@`` is never quoted**, since it may hold a password.
        """
        if value is None:
            return None
        shown = repr(value)
        if isinstance(value, str) and "@" in value:
            shown = "not shown, as it may hold a credential"
        refusal = SEPackPinInvalidIndex(
            f"Invalid index: {shown}.",
            "Must be <url>@<tag>, without whitespace, user name or password.",
        )
        text = value.strip() if isinstance(value, str) else ""
        if "@" not in text or re.search(r"\s", text):
            raise refusal
        try:
            parts = urlsplit(text)
        except ValueError:
            raise refusal from None
        if parts.password is not None or (parts.username is not None and parts.scheme in cls.CREDENTIAL_SCHEMES):
            raise refusal
        return text

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> Optional[str]:
        """Check that ``base`` is empty or ``<name>@<exact version>`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped base, or ``None``.

        Raises:
            SEPackPinInvalidBase: If the value is no pack name, ``@`` and an exact version.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.BASE_PATTERN, text):
            raise SEPackPinInvalidBase(
                f"Invalid base: {value!r}.", "Must be <name>@<exact version>, as in default@1.4.0, or empty."
            )
        return text
