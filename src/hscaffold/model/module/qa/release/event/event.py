from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.release.event.exception import (
    SEReleaseEventInvalidBuild,
    SEReleaseEventInvalidManifest,
    SEReleaseEventInvalidRelease,
    SEReleaseEventInvalidTarget,
)


class ReleaseEvent(QaModel):
    """The event that announces a build to the fleet.

    Attributes:
        release (str): The name of the release, without any white space.
        build (str): The image digest or other identifier of the build, without any white space.
        manifest (str): The relative path, with ``/``, of the release manifest.
        target (Optional[str]): The public address of the test environment, without user information.
    """

    release: str = Field(description="The name of the release.")
    build: str = Field(description="The image digest or other identifier of the build.")
    manifest: str = Field(description="The relative path of the release manifest.")
    target: Optional[str] = Field(default=None, description="The public address of the test environment.")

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
            SEReleaseEventInvalidRelease: If the value is refused.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseEventInvalidRelease(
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
            SEReleaseEventInvalidBuild: If the value is refused.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseEventInvalidBuild(
                f"Invalid build: {value!r}.", "Must be a non-empty name without white space."
            )
        return text

    @field_validator("manifest", mode="before")
    def validate_manifest(cls, value: JsonValue) -> str:
        """Check that ``manifest`` is a relative path with forward slashes and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEReleaseEventInvalidManifest: If the value is refused.
        """
        text = cls._path(value)
        if text is None:
            raise SEReleaseEventInvalidManifest(
                f"Invalid manifest: {value!r}.",
                "Must be a relative path with forward slashes that stays inside its folder.",
            )
        return text

    @field_validator("target", mode="before")
    def validate_target(cls, value: JsonValue) -> Optional[str]:
        """Check that ``target`` is an HTTP or HTTPS address without user information.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped address, or ``None`` when there is none.

        Raises:
            SEReleaseEventInvalidTarget: If the value is refused, without quoting it.
        """
        if value is None:
            return None
        text = cls._matching(value, cls.URL_PATTERN)
        if text is None:
            raise SEReleaseEventInvalidTarget(
                "Invalid target: the value is not quoted, as it may hold a password.",
                "Must be an http or https address without user information.",
            )
        return text
