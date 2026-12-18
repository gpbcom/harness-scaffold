from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.release.manifest.exception import (
    SEReleaseManifestInvalidBuild,
    SEReleaseManifestInvalidDelivers,
    SEReleaseManifestInvalidLater,
    SEReleaseManifestInvalidRelease,
    SEReleaseManifestInvalidSpecChecksum,
    SEReleaseManifestOverlap,
    SEReleaseManifestUnknownSpecId,
)


class ReleaseManifest(QaModel):
    """The list of the specification IDs a build delivers.

    Attributes:
        CHECKSUM_PATTERN (ClassVar[str]): The pattern of a SHA-256 in lower-case hexadecimal.
        release (str): The name of the release, without any white space.
        build (str): The image digest or other identifier of the build, without any white space.
        spec_checksum (str): The SHA-256 of the specification export.
        delivers (List[str]): The specification IDs the build delivers, in the order of the file.
        later (Dict[str, str]): A specification ID to the later release that delivers it.
    """

    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"

    release: str = Field(description="The name of the release.")
    build: str = Field(description="The image digest or other identifier of the build.")
    spec_checksum: str = Field(description="The SHA-256 of the specification export.")
    delivers: List[str] = Field(description="The specification IDs the build delivers.")
    later: Dict[str, str] = Field(default_factory=dict, description="A specification ID to its later release.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> str:
        """Check that ``release`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseManifestInvalidRelease: If the value is refused.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseManifestInvalidRelease(
                f"Invalid release: {value!r}.", "Must be a non-empty name without white space."
            )
        return text

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> str:
        """Check that ``build`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseManifestInvalidBuild: If the value is refused.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseManifestInvalidBuild(
                f"Invalid build: {value!r}.", "Must be a non-empty name without white space."
            )
        return text

    @field_validator("spec_checksum", mode="before")
    def validate_spec_checksum(cls, value: JsonValue) -> str:
        """Check that ``spec-checksum`` is a SHA-256 in lower-case hexadecimal and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped checksum.

        Raises:
            SEReleaseManifestInvalidSpecChecksum: If the value is refused.
        """
        text = cls._matching(value, cls.CHECKSUM_PATTERN)
        if text is None:
            raise SEReleaseManifestInvalidSpecChecksum(
                f"Invalid spec-checksum: {value!r}.", "Must be 64 lower-case hexadecimal characters."
            )
        return text

    @field_validator("delivers", mode="before")
    def validate_delivers(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that ``delivers`` lists specification IDs, with no duplicate, all known when a context says so.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            List[str]: The IDs, in the order of the file.

        Raises:
            SEReleaseManifestInvalidDelivers: If the value is refused.
            SEReleaseManifestUnknownSpecId: If an ID is absent from the known IDs.
        """
        ids = cls._spec_ids(value)
        if ids is None:
            raise SEReleaseManifestInvalidDelivers(
                f"Invalid delivers: {value!r}.", "Must be a list of at least one specification ID, with no duplicate."
            )
        unknown = cls._unknown_ids(ids, info)
        if unknown:
            raise SEReleaseManifestUnknownSpecId(
                f"Unknown specification ID in delivers: {', '.join(unknown)}.",
                "Must be an ID of the specifications.",
            )
        return ids

    @field_validator("later", mode="before")
    def validate_later(cls, value: JsonValue, info: ValidationInfo) -> Dict[str, str]:
        """Check that ``later`` maps specification IDs to release names, all known when a context says so.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            Dict[str, str]: The mapping, empty for ``None``.

        Raises:
            SEReleaseManifestInvalidLater: If the value is refused.
            SEReleaseManifestUnknownSpecId: If an ID is absent from the known IDs.
        """
        if value is None:
            return {}
        later: Dict[str, str] = {}
        if isinstance(value, dict):
            for key, release in value.items():
                spec_ids = cls._spec_ids([key])
                name = cls._matching(release, cls.NAME_PATTERN)
                if spec_ids is not None and name is not None:
                    later[spec_ids[0]] = name
        if not isinstance(value, dict) or len(later) != len(value):
            raise SEReleaseManifestInvalidLater(
                f"Invalid later: {value!r}.", "Must map specification IDs to release names without white space."
            )
        unknown = cls._unknown_ids(list(later), info)
        if unknown:
            raise SEReleaseManifestUnknownSpecId(
                f"Unknown specification ID in later: {', '.join(unknown)}.",
                "Must be an ID of the specifications.",
            )
        return later

    @model_validator(mode="after")
    def validate_overlap(self) -> ReleaseManifest:  # noqa: N804
        """Check that no ID is both delivered and later.

        Returns:
            ReleaseManifest: This manifest.

        Raises:
            SEReleaseManifestOverlap: If an ID is in ``delivers`` and in ``later``.
        """
        both = [spec_id for spec_id in self.delivers if spec_id in self.later]
        if both:
            raise SEReleaseManifestOverlap(
                f"Specification ID in both delivers and later: {', '.join(both)}.",
                "Must be in one of the two only.",
            )
        return self
