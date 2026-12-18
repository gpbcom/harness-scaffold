from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.ask.exception import (
    SEPanelAskInvalidRecordText,
    SEPanelAskInvalidRole,
    SEPanelAskInvalidTechnique,
    SEPanelAskInvalidTopicId,
    SEPanelAskNoAuthor,
)
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


class PanelAsk(InterviewModel):
    """What one agent of the panel or of a technique is asked.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        role (Optional[PanelRole]): The role asked, if any.
        technique (Optional[FacilitationTechnique]): The technique asked, if any.
        topic_id (str): The id of the topic the ask is about, with no whitespace.
        record_text (str): The text of INTERVIEW.md, kept as given.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    role: Optional[PanelRole] = Field(default=None, description="The role asked, if any.")
    technique: Optional[FacilitationTechnique] = Field(default=None, description="The technique asked, if any.")
    topic_id: str = Field(description="The id of the topic the ask is about, with no whitespace.")
    record_text: str = Field(description="The text of INTERVIEW.md, kept as given.")

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> Optional[PanelRole]:
        """Check that ``role`` is a PanelRole or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[PanelRole]: The member, or ``None``.

        Raises:
            SEPanelAskInvalidRole: If the value is no PanelRole.
        """
        if value is None or isinstance(value, PanelRole):
            return value
        allowed = [member.value for member in PanelRole]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return PanelRole(text)
        raise SEPanelAskInvalidRole(f"Invalid role: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("technique", mode="before")
    def validate_technique(cls, value: JsonValue) -> Optional[FacilitationTechnique]:
        """Check that ``technique`` is a FacilitationTechnique or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[FacilitationTechnique]: The member, or ``None``.

        Raises:
            SEPanelAskInvalidTechnique: If the value is no FacilitationTechnique.
        """
        if value is None or isinstance(value, FacilitationTechnique):
            return value
        allowed = [member.value for member in FacilitationTechnique]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return FacilitationTechnique(text)
        raise SEPanelAskInvalidTechnique(f"Invalid technique: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("topic_id", mode="before")
    def validate_topic_id(cls, value: JsonValue) -> str:
        """Check that ``topic_id`` is a string with no whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPanelAskInvalidTopicId: If the value is no string, is empty or holds whitespace.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.split()) != 1:
            raise SEPanelAskInvalidTopicId(
                f"Invalid topic_id: {value!r}.", "Must be a non-empty string with no whitespace."
            )
        return text

    @field_validator("record_text", mode="before")
    def validate_record_text(cls, value: JsonValue) -> str:
        """Check that ``record_text`` is a string with some text, and keep it as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, unchanged.

        Raises:
            SEPanelAskInvalidRecordText: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPanelAskInvalidRecordText(f"Invalid record_text: {value!r}.", "Must be a non-empty string.")
        return value

    @model_validator(mode="after")
    def validate_author(self) -> PanelAsk:  # noqa: N804
        """Check that exactly one of ``role`` and ``technique`` is set.

        Returns:
            PanelAsk: The ask, unchanged.

        Raises:
            SEPanelAskNoAuthor: If neither or both are set.
        """
        if (self.role is None) == (self.technique is None):
            raise SEPanelAskNoAuthor("Invalid author: neither or both of role and technique.", "Must set exactly one.")
        return self
