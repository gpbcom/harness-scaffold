from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.exception import (
    SECaptureCapabilitiesInvalidEngines,
    SECaptureCapabilitiesInvalidFeatures,
    SECaptureCapabilitiesInvalidKinds,
    SECaptureCapabilitiesInvalidOrigins,
    SECaptureCapabilitiesInvalidVersionMajor,
    SECaptureCapabilitiesInvalidVersionMinor,
)
from hscaffold.model.module.spec.capture.enums import CaptureFeature, CaptureOrigin


class CaptureCapabilities(BaseModel):
    """What one capture tool says it can photograph, answering ``capabilities``.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in kebab-case.
        VERSION_MAJOR_MIN (ClassVar[int]): The least value of ``version_major``.
        VERSION_MINOR_MIN (ClassVar[int]): The least value of ``version_minor``.
        version_major (int): The major version of the capture interface the tool speaks.
        version_minor (int): The minor version of the capture interface the tool speaks.
        kinds (List[InterfaceKind]): The kinds of interface the tool photographs.
        engines (List[InterfaceEngine]): The engines the tool drives.
        origins (List[CaptureOrigin]): What the tool photographs.
        features (List[CaptureFeature]): The optional things the tool does.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        populate_by_name=True,
    )

    VERSION_MAJOR_MIN: ClassVar[int] = 1
    VERSION_MINOR_MIN: ClassVar[int] = 0

    version_major: int = Field(description="The major version of the capture interface.")
    version_minor: int = Field(description="The minor version of the capture interface.")
    kinds: List[InterfaceKind] = Field(description="The kinds of interface the tool photographs.")
    engines: List[InterfaceEngine] = Field(description="The engines the tool drives.")
    origins: List[CaptureOrigin] = Field(description="What the tool photographs.")
    features: List[CaptureFeature] = Field(default_factory=list, description="The optional things the tool does.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("version_major", mode="before")
    def validate_version_major(cls, value: JsonValue) -> int:
        """Check that ``version_major`` is a whole number of at least ``VERSION_MAJOR_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureCapabilitiesInvalidVersionMajor: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.VERSION_MAJOR_MIN:
            raise SECaptureCapabilitiesInvalidVersionMajor(
                f"Invalid version_major: {value!r}.", f"Must be a whole number of at least {cls.VERSION_MAJOR_MIN}."
            )
        return value

    @field_validator("version_minor", mode="before")
    def validate_version_minor(cls, value: JsonValue) -> int:
        """Check that ``version_minor`` is a whole number of at least ``VERSION_MINOR_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SECaptureCapabilitiesInvalidVersionMinor: If the value is no whole number, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.VERSION_MINOR_MIN:
            raise SECaptureCapabilitiesInvalidVersionMinor(
                f"Invalid version_minor: {value!r}.", f"Must be a whole number of at least {cls.VERSION_MINOR_MIN}."
            )
        return value

    @field_validator("kinds", mode="before")
    def validate_kinds(cls, value: JsonValue) -> List[InterfaceKind]:
        """Check that ``kinds`` is a list of InterfaceKind members and not empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[InterfaceKind]: The members.

        Raises:
            SECaptureCapabilitiesInvalidKinds: If the value is not valid.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SECaptureCapabilitiesInvalidKinds(
                f"Invalid kinds: {value!r}.", "Must be a non-empty list of InterfaceKind values."
            )
        members: List[InterfaceKind] = []
        for item in value:
            if isinstance(item, InterfaceKind):
                members.append(item)
            elif isinstance(item, str) and item.strip() in set(InterfaceKind):
                members.append(InterfaceKind(item.strip()))
            else:
                raise SECaptureCapabilitiesInvalidKinds(
                    f"Invalid kinds: {item!r}.", f"Must be one of {[member.value for member in InterfaceKind]}."
                )
        if len(set(members)) != len(members):
            raise SECaptureCapabilitiesInvalidKinds(f"Invalid kinds: {value!r}.", "Must hold no repeated value.")
        return members

    @field_validator("engines", mode="before")
    def validate_engines(cls, value: JsonValue) -> List[InterfaceEngine]:
        """Check that ``engines`` is a list of InterfaceEngine members and not empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[InterfaceEngine]: The members.

        Raises:
            SECaptureCapabilitiesInvalidEngines: If the value is not valid.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SECaptureCapabilitiesInvalidEngines(
                f"Invalid engines: {value!r}.", "Must be a non-empty list of InterfaceEngine values."
            )
        members: List[InterfaceEngine] = []
        for item in value:
            if isinstance(item, InterfaceEngine):
                members.append(item)
            elif isinstance(item, str) and item.strip() in set(InterfaceEngine):
                members.append(InterfaceEngine(item.strip()))
            else:
                raise SECaptureCapabilitiesInvalidEngines(
                    f"Invalid engines: {item!r}.", f"Must be one of {[member.value for member in InterfaceEngine]}."
                )
        if len(set(members)) != len(members):
            raise SECaptureCapabilitiesInvalidEngines(f"Invalid engines: {value!r}.", "Must hold no repeated value.")
        return members

    @field_validator("origins", mode="before")
    def validate_origins(cls, value: JsonValue) -> List[CaptureOrigin]:
        """Check that ``origins`` is a list of CaptureOrigin members and not empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[CaptureOrigin]: The members.

        Raises:
            SECaptureCapabilitiesInvalidOrigins: If the value is not valid.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SECaptureCapabilitiesInvalidOrigins(
                f"Invalid origins: {value!r}.", "Must be a non-empty list of CaptureOrigin values."
            )
        members: List[CaptureOrigin] = []
        for item in value:
            if isinstance(item, CaptureOrigin):
                members.append(item)
            elif isinstance(item, str) and item.strip() in set(CaptureOrigin):
                members.append(CaptureOrigin(item.strip()))
            else:
                raise SECaptureCapabilitiesInvalidOrigins(
                    f"Invalid origins: {item!r}.", f"Must be one of {[member.value for member in CaptureOrigin]}."
                )
        if len(set(members)) != len(members):
            raise SECaptureCapabilitiesInvalidOrigins(f"Invalid origins: {value!r}.", "Must hold no repeated value.")
        return members

    @field_validator("features", mode="before")
    def validate_features(cls, value: JsonValue) -> List[CaptureFeature]:
        """Check that ``features`` is a list of CaptureFeature members.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[CaptureFeature]: The members, empty if ``None``.

        Raises:
            SECaptureCapabilitiesInvalidFeatures: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SECaptureCapabilitiesInvalidFeatures(
                f"Invalid features: {value!r}.", "Must be a list of CaptureFeature values."
            )
        members: List[CaptureFeature] = []
        for item in value:
            if isinstance(item, CaptureFeature):
                members.append(item)
            elif isinstance(item, str) and item.strip() in set(CaptureFeature):
                members.append(CaptureFeature(item.strip()))
            else:
                raise SECaptureCapabilitiesInvalidFeatures(
                    f"Invalid features: {item!r}.", f"Must be one of {[member.value for member in CaptureFeature]}."
                )
        if len(set(members)) != len(members):
            raise SECaptureCapabilitiesInvalidFeatures(f"Invalid features: {value!r}.", "Must hold no repeated value.")
        return members

    def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool:
        """Tell whether the tool can photograph this kind, engine and origin.

        Args:
            kind (InterfaceKind): The kind of interface.
            engine (InterfaceEngine): The engine that drives it.
            origin (CaptureOrigin): What is photographed.

        Returns:
            bool: ``True`` when the kind, the engine and the origin are all listed.
        """
        return kind in self.kinds and engine in self.engines and origin in self.origins
