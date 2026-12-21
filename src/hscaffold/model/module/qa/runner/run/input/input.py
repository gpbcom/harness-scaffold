from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.runner.run.input.exception import (
    SERunInputInvalidBuild,
    SERunInputInvalidFleetVersion,
    SERunInputInvalidRelease,
    SERunInputInvalidSeed,
    SERunInputInvalidSpecChecksum,
)


class RunInput(QaModel):
    """The inputs of one run, whose hash is the run key.

    Attributes:
        CHECKSUM_PATTERN (ClassVar[str]): The pattern of a SHA-256 checksum, 64 hexadecimal characters.
        release (str): The release under test.
        build (str): The build of the product under test.
        spec_checksum (str): The checksum of the specifications the fleet reads.
        fleet_version (str): The version of the fleet.
        seed (str): The seed of the run.
    """

    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"

    release: str = Field(description="The release under test.")
    build: str = Field(description="The build of the product under test.")
    spec_checksum: str = Field(description="The checksum of the specifications the fleet reads.")
    fleet_version: str = Field(description="The version of the fleet.")
    seed: str = Field(description="The seed of the run.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> str:
        """Check that ``release`` is a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped release.

        Raises:
            SERunInputInvalidRelease: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SERunInputInvalidRelease(f"Invalid release: {value!r}.", "Must be a string without white space.")
        return result

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> str:
        """Check that ``build`` is a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped build.

        Raises:
            SERunInputInvalidBuild: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SERunInputInvalidBuild(f"Invalid build: {value!r}.", "Must be a string without white space.")
        return result

    @field_validator("fleet_version", mode="before")
    def validate_fleet_version(cls, value: JsonValue) -> str:
        """Check that ``fleet-version`` is a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped fleet-version.

        Raises:
            SERunInputInvalidFleetVersion: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SERunInputInvalidFleetVersion(
                f"Invalid fleet-version: {value!r}.", "Must be a string without white space."
            )
        return result

    @field_validator("seed", mode="before")
    def validate_seed(cls, value: JsonValue) -> str:
        """Check that ``seed`` is a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped seed.

        Raises:
            SERunInputInvalidSeed: If the value is refused.
        """
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SERunInputInvalidSeed(f"Invalid seed: {value!r}.", "Must be a string without white space.")
        return result

    @field_validator("spec_checksum", mode="before")
    def validate_spec_checksum(cls, value: JsonValue) -> str:
        """Check that ``spec-checksum`` is 64 lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped checksum.

        Raises:
            SERunInputInvalidSpecChecksum: If the value is refused.
        """
        result = cls._matching(value, cls.CHECKSUM_PATTERN)
        if result is None:
            raise SERunInputInvalidSpecChecksum(
                f"Invalid spec-checksum: {value!r}.", "Must be 64 lower-case hexadecimal characters."
            )
        return result
