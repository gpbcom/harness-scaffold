from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.base.exception import SEInvalidPackBaseException
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.exception import (
    SEPackExtensionDuplicateChange,
    SEPackExtensionInvalidBase,
    SEPackExtensionInvalidChanges,
    SEPackExtensionInvalidEngine,
    SEPackExtensionInvalidExtends,
    SEPackExtensionInvalidName,
    SEPackExtensionInvalidVersion,
)
from hscaffold.model.extension.registry.source.range.exception import SEEngineRangeInvalidText
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackExtension(BaseModel):
    """A pack that extends another and holds only its changes (REQ-T06-26).

    Attributes:
        KEY (ClassVar[str]): The key that marks a pack file as an extension.
        NAME_PATTERN (ClassVar[str]): The pattern of a whole pack name, kebab-case.
        VERSION_PATTERN (ClassVar[str]): The pattern of a whole dotted numeric version.
        name (str): The pack's name, in kebab-case.
        version (str): The pack's version, in dotted numbers.
        engine (str): The range of engine versions the pack runs on, as ``EngineRange`` normalises it.
        extends (PackBase): The base the pack extends.
        base (Optional[str]): The exact version of the base it was last merged with, if any.
        changes (List[LayerChange]): The changes to the base, one at most for each key.
    """

    KEY: ClassVar[str] = "extends"
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: str = Field(description="The pack's name, in kebab-case.")
    version: str = Field(description="The pack's version, in dotted numbers, such as 1.2.0.")
    engine: str = Field(description="The range of engine versions the pack runs on, such as >=0.4,<0.6.")
    extends: PackBase = Field(description="The base the pack extends, written <name>@<range>.")
    base: Optional[str] = Field(default=None, description="The exact version of the base it was last merged with.")
    changes: List[LayerChange] = Field(default_factory=list, description="The changes to the base.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy(self, base: Optional[str], changes: List[LayerChange]) -> PackExtension:
        """Build a validated copy with another base version and other changes.

        Args:
            base (Optional[str]): The version of the base of the copy.
            changes (List[LayerChange]): The changes of the copy.

        Returns:
            PackExtension: The copy.

        Raises:
            SEPackExtensionInvalidBase: If ``base`` is no dotted numeric version.
        """
        return PackExtension(
            name=self.name,
            version=self.version,
            engine=self.engine,
            extends=self.extends,
            base=base,
            changes=changes,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackExtensionInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.NAME_PATTERN, text):
            raise SEPackExtensionInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is dotted numbers and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEPackExtensionInvalidVersion: If the value is no string of dotted numbers.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.VERSION_PATTERN, text):
            raise SEPackExtensionInvalidVersion(f"Invalid version: {value!r}.", "Must be dotted numbers, as in 1.2.0.")
        return text

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> str:
        """Check that ``engine`` is an engine range and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The range text, as ``EngineRange`` normalises it.

        Raises:
            SEPackExtensionInvalidEngine: If the value is not a valid engine range.
        """
        try:
            return EngineRange.model_validate({"text": value}).text
        except SEEngineRangeInvalidText as error:
            raise SEPackExtensionInvalidEngine(
                f"Invalid engine: {value!r}.", "Must be an engine range, as in >=0.4,<0.6."
            ) from error

    @field_validator("extends", mode="before")
    def validate_extends(cls, value: Union[JsonValue, PackBase]) -> PackBase:
        """Check that ``extends`` is a base, as a text or a mapping.

        Args:
            value (Union[JsonValue, PackBase]): The raw input.

        Returns:
            PackBase: The base.

        Raises:
            SEPackExtensionInvalidExtends: If the value is no valid base.
        """
        try:
            return PackBase.model_validate(value)
        except (SEInvalidPackBaseException, ValidationError) as error:
            raise SEPackExtensionInvalidExtends(
                f"Invalid extends: {value!r}.", "Must be <name>@<range>, as in default@>=1,<2."
            ) from error

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> Optional[str]:
        """Check that ``base`` is empty or dotted numbers.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped version, or ``None``.

        Raises:
            SEPackExtensionInvalidBase: If the value is neither ``None`` nor a string of dotted numbers.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.VERSION_PATTERN, text):
            raise SEPackExtensionInvalidBase(f"Invalid base: {value!r}.", "Must be dotted numbers, as in 1.4.0.")
        return text

    @field_validator("changes", mode="before")
    def validate_changes(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``changes`` is a list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The list, empty for ``None``.

        Raises:
            SEPackExtensionInvalidChanges: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEPackExtensionInvalidChanges(f"Invalid changes: {value!r}.", "Must be a list of changes.")
        return value

    @model_validator(mode="after")
    def validate_unique_keys(self) -> PackExtension:  # noqa: N804
        """Check that no two changes have one key.

        Returns:
            PackExtension: The extension.

        Raises:
            SEPackExtensionDuplicateChange: If two changes have one key.
        """
        seen: Dict[str, LayerChange] = {}
        for change in self.changes:
            if change.key in seen:
                raise SEPackExtensionDuplicateChange(
                    f"Invalid changes: two changes have the key {change.key!r}.", "Must hold one change for each key."
                )
            seen[change.key] = change
        return self

    @field_serializer("extends")
    def serialise_extends(self, value: PackBase) -> str:
        """Write the base as its text.

        Args:
            value (PackBase): The base.

        Returns:
            str: ``<name>@<range>``.
        """
        return value.text

    def with_base(self, version: str) -> PackExtension:
        """Return a copy merged with one version of the base.

        Args:
            version (str): The exact version of the base.

        Returns:
            PackExtension: The copy, whose ``base`` is the version.

        Raises:
            SEPackExtensionInvalidBase: If the version is no dotted numeric version.
        """
        return self._copy(version, list(self.changes))

    def without(self, key: str, setting: Optional[str] = None) -> PackExtension:
        """Return a copy without the change of a key, or without one of its fields.

        Args:
            key (str): The key of the change.
            setting (Optional[str]): The field to drop from a ``change`` or an ``append``.

        Returns:
            PackExtension: The copy, equal to the extension when no change has the key.

        Notes:
            - A change of another operation is dropped whole, as is a change with no field left.
        """
        kept: List[LayerChange] = []
        for change in self.changes:
            if change.key != key:
                kept.append(change)
                continue
            if setting is None or change.operation not in (LayerOperation.CHANGE, LayerOperation.APPEND):
                continue
            fields = {name: value for name, value in change.fields.items() if name != setting}
            if fields:
                kept.append(LayerChange(operation=change.operation, key=change.key, fields=fields))
        return self._copy(self.base, kept)
