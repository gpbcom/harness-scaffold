from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.brief.untrusted.exception import SEUntrustedBriefsInvalidTemplates
from hscaffold.model.engine.brief.untrusted.template.template import UntrustedTemplate


class UntrustedBriefs(BaseModel):
    """The catalogue of the brief templates that take outside text, the section ``untrusted-briefs`` of ``app.yaml``.

    Attributes:
        templates (List[UntrustedTemplate]): One entry per brief template, with its path below ``conf/templates`` and
            its untrusted placeholders.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    templates: List[UntrustedTemplate] = Field(
        default_factory=list,
        description="One entry per brief template, with its path below conf/templates and its untrusted placeholders.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("templates", mode="before")
    def validate_templates(cls, value: JsonValue) -> JsonValue:
        """Check that ``templates`` is a list of entries.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The entries, empty for ``None``.

        Raises:
            SEUntrustedBriefsInvalidTemplates: If the value is not a list of mappings or entries.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (dict, UntrustedTemplate)) for item in value):
            raise SEUntrustedBriefsInvalidTemplates(f"Invalid templates: {value!r}.", "Must be a list of entries.")
        return value

    @model_validator(mode="after")
    def validate_distinct_paths(self) -> UntrustedBriefs:  # noqa: N804
        """Refuse two entries with the same path.

        Returns:
            UntrustedBriefs: The catalogue, unchanged.

        Raises:
            SEUntrustedBriefsInvalidTemplates: If two entries have the same path once stripped.
        """
        paths = [entry.path for entry in self.templates]
        repeated = sorted({path for path in paths if paths.count(path) > 1})
        if repeated:
            raise SEUntrustedBriefsInvalidTemplates(
                f"Invalid templates: {', '.join(repeated)}.", "Must list each template path once."
            )
        return self

    def fields_of(self, path: str) -> List[str]:
        """Give the untrusted placeholders of one template.

        Args:
            path (str): The path of the template below ``conf/templates``.

        Returns:
            List[str]: The names, empty when the template is not listed.
        """
        return next((list(entry.fields) for entry in self.templates if entry.path == path), [])
