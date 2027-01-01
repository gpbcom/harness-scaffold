from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import (
    Field,
    JsonValue,
    ValidationError,
    ValidationInfo,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.entry.text.exception import SEInvalidTextEntryException
from hscaffold.model.core.entry.text.text import TextEntry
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
        later (List[TextEntry]): A specification ID and the later release that delivers it, dumped as a mapping.
    """

    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"

    release: str = Field(description="The name of the release.")
    build: str = Field(description="The image digest or other identifier of the build.")
    spec_checksum: str = Field(description="The SHA-256 of the specification export.")
    delivers: List[str] = Field(description="The specification IDs the build delivers.")
    later: List[TextEntry] = Field(default=[], description="A specification ID to its later release.")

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
    def validate_later(cls, value: Union[JsonValue, List[TextEntry]], info: ValidationInfo) -> List[TextEntry]:
        """Read ``later`` from specification IDs and release names, all known when a context says so.

        Args:
            value (Union[JsonValue, List[TextEntry]]): A mapping of ID to release, or a list of entries.
            info (ValidationInfo): The validation info, whose context may list the known IDs.

        Returns:
            List[TextEntry]: The entries, in their order, empty for ``None``.

        Raises:
            SEReleaseManifestInvalidLater: If the value is refused or names an ID twice.
            SEReleaseManifestUnknownSpecId: If an ID is absent from the known IDs.
        """
        if value is None:
            return []
        refusal = SEReleaseManifestInvalidLater(
            f"Invalid later: {value!r}.", "Must map specification IDs to release names without white space."
        )
        items: List[Union[JsonValue, TextEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": release} for key, release in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        later: List[TextEntry] = []
        for item in items:
            try:
                entry = TextEntry.model_validate(item)
            except (SEInvalidTextEntryException, ValidationError) as error:
                raise refusal from error
            spec_ids = cls._spec_ids([entry.key])
            name = cls._matching(entry.value, cls.NAME_PATTERN)
            if spec_ids is None or name is None:
                raise refusal
            later.append(TextEntry(key=spec_ids[0], value=name))
        keys = [entry.key for entry in later]
        if len(set(keys)) != len(keys):
            raise refusal
        unknown = cls._unknown_ids(keys, info)
        if unknown:
            raise SEReleaseManifestUnknownSpecId(
                f"Unknown specification ID in later: {', '.join(unknown)}.",
                "Must be an ID of the specifications.",
            )
        return later

    @field_serializer("later")
    def serialize_later(self, later: List[TextEntry]) -> Dict[str, str]:
        """Write ``later`` back as the mapping of specification ID to release.

        Args:
            later (List[TextEntry]): The entries of the manifest.

        Returns:
            Dict[str, str]: The release of each ID, in the list's order.
        """
        return {entry.key: entry.value for entry in later}

    @model_validator(mode="after")
    def validate_overlap(self) -> ReleaseManifest:  # noqa: N804
        """Check that no ID is both delivered and later.

        Returns:
            ReleaseManifest: This manifest.

        Raises:
            SEReleaseManifestOverlap: If an ID is in ``delivers`` and in ``later``.
        """
        later_ids = {entry.key for entry in self.later}
        both = [spec_id for spec_id in self.delivers if spec_id in later_ids]
        if both:
            raise SEReleaseManifestOverlap(
                f"Specification ID in both delivers and later: {', '.join(both)}.",
                "Must be in one of the two only.",
            )
        return self
