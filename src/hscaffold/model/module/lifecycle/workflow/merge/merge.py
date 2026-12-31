from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.module.lifecycle.workflow.merge.exception import SEExtensionMergeInvalidVersion


class ExtensionMerge(BaseModel):
    """One team extension merged three ways with a newer base (REQ-T06-26).

    Attributes:
        extension (PackExtension): The team extension as it is now.
        version (str): The base version offered.
        merge (PackMerge): The result of the three-way merge.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    extension: PackExtension = Field(description="The team extension as it is now.")
    version: str = Field(description="The base version offered.")
    merge: PackMerge = Field(description="The result of the three-way merge.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is a non-empty text and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEExtensionMergeInvalidVersion: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEExtensionMergeInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-empty string.")
        return text
