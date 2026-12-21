from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.release.delta.exception import (
    SEReleaseDeltaInvalidAdded,
    SEReleaseDeltaInvalidChanged,
    SEReleaseDeltaInvalidNotYetDelivered,
    SEReleaseDeltaInvalidPrevious,
    SEReleaseDeltaInvalidRelease,
    SEReleaseDeltaInvalidUnchanged,
    SEReleaseDeltaOverlap,
)


class ReleaseDelta(QaModel):
    """The delta of one release against the previous one.

    Attributes:
        release (str): The name of the release, without any white space.
        previous (Optional[str]): The previous release, ``None`` for the first release.
        added (List[str]): The specification IDs delivered now and not before, sorted.
        changed (List[str]): The IDs delivered before and now whose text changed, sorted.
        unchanged (List[str]): The IDs delivered before and now with the same text, sorted.
        not_yet_delivered (List[str]): The IDs the manifest lists for a later release, sorted.
    """

    release: str = Field(description="The name of the release.")
    previous: Optional[str] = Field(default=None, description="The previous release, none for the first.")
    added: List[str] = Field(default_factory=list, description="The IDs delivered now and not before.")
    changed: List[str] = Field(default_factory=list, description="The IDs delivered before and now, changed.")
    unchanged: List[str] = Field(default_factory=list, description="The IDs delivered before and now, unchanged.")
    not_yet_delivered: List[str] = Field(default_factory=list, description="The IDs listed for a later release.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def to_compile(self) -> List[str]:
        """Return the IDs whose scenarios are compiled again.

        Returns:
            List[str]: The added and changed IDs, sorted.
        """
        return sorted(self.added + self.changed)

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> str:
        """Check that ``release`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseDeltaInvalidRelease: If the value is refused.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseDeltaInvalidRelease(
                f"Invalid release: {value!r}.", "Must be a non-empty name without white space."
            )
        return text

    @field_validator("previous", mode="before")
    def validate_previous(cls, value: JsonValue) -> Optional[str]:
        """Check that ``previous`` is a name without white space, or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SEReleaseDeltaInvalidPrevious: If the value is refused.
        """
        if value is None:
            return None
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEReleaseDeltaInvalidPrevious(
                f"Invalid previous: {value!r}.", "Must be a non-empty name without white space."
            )
        return text

    @field_validator("added", mode="before")
    def validate_added(cls, value: JsonValue) -> List[str]:
        """Check that ``added`` lists distinct specification IDs and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs, sorted, empty for ``None``.

        Raises:
            SEReleaseDeltaInvalidAdded: If the value is refused.
        """
        if value is None:
            return []
        ids = cls._spec_ids(value, 0)
        if ids is None:
            raise SEReleaseDeltaInvalidAdded(
                f"Invalid added: {value!r}.", "Must be a list of distinct specification IDs, possibly empty."
            )
        return sorted(ids)

    @field_validator("changed", mode="before")
    def validate_changed(cls, value: JsonValue) -> List[str]:
        """Check that ``changed`` lists distinct specification IDs and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs, sorted, empty for ``None``.

        Raises:
            SEReleaseDeltaInvalidChanged: If the value is refused.
        """
        if value is None:
            return []
        ids = cls._spec_ids(value, 0)
        if ids is None:
            raise SEReleaseDeltaInvalidChanged(
                f"Invalid changed: {value!r}.", "Must be a list of distinct specification IDs, possibly empty."
            )
        return sorted(ids)

    @field_validator("unchanged", mode="before")
    def validate_unchanged(cls, value: JsonValue) -> List[str]:
        """Check that ``unchanged`` lists distinct specification IDs and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs, sorted, empty for ``None``.

        Raises:
            SEReleaseDeltaInvalidUnchanged: If the value is refused.
        """
        if value is None:
            return []
        ids = cls._spec_ids(value, 0)
        if ids is None:
            raise SEReleaseDeltaInvalidUnchanged(
                f"Invalid unchanged: {value!r}.", "Must be a list of distinct specification IDs, possibly empty."
            )
        return sorted(ids)

    @field_validator("not_yet_delivered", mode="before")
    def validate_not_yet_delivered(cls, value: JsonValue) -> List[str]:
        """Check that ``not-yet-delivered`` lists distinct specification IDs and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs, sorted, empty for ``None``.

        Raises:
            SEReleaseDeltaInvalidNotYetDelivered: If the value is refused.
        """
        if value is None:
            return []
        ids = cls._spec_ids(value, 0)
        if ids is None:
            raise SEReleaseDeltaInvalidNotYetDelivered(
                f"Invalid not-yet-delivered: {value!r}.",
                "Must be a list of distinct specification IDs, possibly empty.",
            )
        return sorted(ids)

    @model_validator(mode="after")
    def validate_delta(self) -> ReleaseDelta:  # noqa: N804
        """Check that no ID is in two of the four lists.

        Returns:
            ReleaseDelta: This delta.

        Raises:
            SEReleaseDeltaOverlap: If an ID is in two lists.
        """
        seen: List[str] = []
        both: List[str] = []
        for spec_id in self.added + self.changed + self.unchanged + self.not_yet_delivered:
            if spec_id in seen and spec_id not in both:
                both.append(spec_id)
            seen.append(spec_id)
        if both:
            raise SEReleaseDeltaOverlap(
                f"Specification ID in two lists: {', '.join(both)}.", "Must be in one of the four lists only."
            )
        return self
