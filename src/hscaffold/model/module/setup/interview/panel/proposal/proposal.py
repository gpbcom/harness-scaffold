from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.exception import (
    SEPanelProposalInvalidOptions,
    SEPanelProposalInvalidQuestion,
    SEPanelProposalInvalidReason,
    SEPanelProposalInvalidRole,
    SEPanelProposalInvalidTechnique,
    SEPanelProposalInvalidTopicId,
    SEPanelProposalNoAuthor,
    SEPanelProposalOptionOrder,
)
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption


class PanelProposal(InterviewModel):
    """One proposal of one author, a role of the panel or a technique.

    Attributes:
        OPTIONS_MIN (ClassVar[int]): The fewest options of a proposal.
        OPTIONS_MAX (ClassVar[int]): The most options of a proposal.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        role (Optional[PanelRole]): The role that proposes, if any.
        technique (Optional[FacilitationTechnique]): The technique that proposes, if any.
        topic_id (str): The id of the topic the proposal is about, with no whitespace.
        question (str): The question proposed.
        reason (str): Why the author proposes it.
        options (List[QuestionOption]): The options, the recommended one first.
    """

    OPTIONS_MIN: ClassVar[int] = 2
    OPTIONS_MAX: ClassVar[int] = 4

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    role: Optional[PanelRole] = Field(default=None, description="The role that proposes, if any.")
    technique: Optional[FacilitationTechnique] = Field(default=None, description="The technique that proposes, if any.")
    topic_id: str = Field(description="The id of the topic the proposal is about, with no whitespace.")
    question: str = Field(description="The question proposed.")
    reason: str = Field(description="Why the author proposes it.")
    options: List[QuestionOption] = Field(description="The options, the recommended one first.")

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> Optional[PanelRole]:
        """Check that ``role`` is a PanelRole or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[PanelRole]: The member, or ``None``.

        Raises:
            SEPanelProposalInvalidRole: If the value is no PanelRole.
        """
        if value is None or isinstance(value, PanelRole):
            return value
        allowed = [member.value for member in PanelRole]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return PanelRole(text)
        raise SEPanelProposalInvalidRole(f"Invalid role: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("technique", mode="before")
    def validate_technique(cls, value: JsonValue) -> Optional[FacilitationTechnique]:
        """Check that ``technique`` is a FacilitationTechnique or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[FacilitationTechnique]: The member, or ``None``.

        Raises:
            SEPanelProposalInvalidTechnique: If the value is no FacilitationTechnique.
        """
        if value is None or isinstance(value, FacilitationTechnique):
            return value
        allowed = [member.value for member in FacilitationTechnique]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return FacilitationTechnique(text)
        raise SEPanelProposalInvalidTechnique(f"Invalid technique: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("topic_id", mode="before")
    def validate_topic_id(cls, value: JsonValue) -> str:
        """Check that ``topic_id`` is a string with no whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPanelProposalInvalidTopicId: If the value is no string, is empty or holds whitespace.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.split()) != 1:
            raise SEPanelProposalInvalidTopicId(
                f"Invalid topic_id: {value!r}.", "Must be a non-empty string with no whitespace."
            )
        return text

    @field_validator("question", mode="before")
    def validate_question(cls, value: JsonValue) -> str:
        """Check that ``question`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPanelProposalInvalidQuestion: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPanelProposalInvalidQuestion(f"Invalid question: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPanelProposalInvalidReason: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPanelProposalInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check that ``options`` is a list of two to four valid options with unique ids.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEPanelProposalInvalidOptions: If the value is no list, has too few or too many items, holds an invalid
                item or repeats an id.
        """
        if not isinstance(value, list):
            raise SEPanelProposalInvalidOptions(f"Invalid options: {value!r}.", "Must be a list of options.")
        if not cls.OPTIONS_MIN <= len(value) <= cls.OPTIONS_MAX:
            raise SEPanelProposalInvalidOptions(
                f"Invalid options: {len(value)} given.", f"Must be from {cls.OPTIONS_MIN} to {cls.OPTIONS_MAX}."
            )
        ids: List[str] = []
        for item in value:
            try:
                option = item if isinstance(item, QuestionOption) else QuestionOption.model_validate(item)
            except (ValidationError, SEInvalidModelException) as error:
                raise SEPanelProposalInvalidOptions(
                    f"Invalid options[]: {item!r}.", "Must be a valid option."
                ) from error
            ids.append(option.id)
        if len(set(ids)) != len(ids):
            raise SEPanelProposalInvalidOptions("Invalid options[].id: an id is listed twice.", "Must list each once.")
        return value

    @model_validator(mode="after")
    def validate_author(self) -> PanelProposal:  # noqa: N804
        """Check that exactly one of ``role`` and ``technique`` is set, and the options are in order.

        Returns:
            PanelProposal: The proposal, unchanged.

        Raises:
            SEPanelProposalNoAuthor: If neither or both of ``role`` and ``technique`` are set.
            SEPanelProposalOptionOrder: If several options are recommended or the recommended one is not first.
        """
        if (self.role is None) == (self.technique is None):
            raise SEPanelProposalNoAuthor(
                "Invalid author: neither or both of role and technique.", "Must set exactly one."
            )
        recommended = [index for index, option in enumerate(self.options) if option.recommended]
        if len(recommended) > 1:
            raise SEPanelProposalOptionOrder(
                "Invalid options: several are recommended.", "Must have at most one recommended."
            )
        if recommended and recommended[0] != 0:
            raise SEPanelProposalOptionOrder(
                "Invalid options: the recommended option is not first.", "Must put the recommended option first."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def made_by(self) -> str:
        """Give the name of the author.

        Returns:
            str: The value of the role, else the value of the technique.
        """
        if self.role is not None:
            return self.role.value
        return self.technique.value if self.technique is not None else ""
