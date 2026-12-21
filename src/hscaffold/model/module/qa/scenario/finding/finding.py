from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.finding.exception import (
    SEScenarioFindingInvalidKind,
    SEScenarioFindingInvalidQuestion,
    SEScenarioFindingInvalidScenarios,
    SEScenarioFindingInvalidSpecId,
)


class ScenarioFinding(QaModel):
    """A finding the compilation records, of kind ambiguity.

    Attributes:
        kind (FindingKind): The kind of the finding.
        spec_id (str): The ID of the specification concerned.
        scenarios (List[str]): The IDs of the scenarios concerned, sorted.
        question (str): The question for the product owner.
    """

    kind: FindingKind = Field(description="The kind of the finding.")
    spec_id: str = Field(description="The ID of the specification concerned.")
    scenarios: List[str] = Field(default=[], description="The IDs of the scenarios concerned.")
    question: str = Field(description="The question for the product owner.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a member or value of FindingKind.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The member.

        Raises:
            SEScenarioFindingInvalidKind: If the value is no kind.
        """
        member = cls._member(value, FindingKind)
        if member is None:
            raise SEScenarioFindingInvalidKind(f"Invalid kind: {value!r}.", "Must be a kind of finding.")
        return member

    @field_validator("spec_id", mode="before")
    def validate_spec_id(cls, value: JsonValue) -> str:
        """Check that ``spec_id`` is a specification ID.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The ID.

        Raises:
            SEScenarioFindingInvalidSpecId: If the value is no specification ID.
        """
        checked = cls._matching(value, cls.SPEC_ID_PATTERN)
        if checked is None:
            raise SEScenarioFindingInvalidSpecId(f"Invalid spec-id: {value!r}.", "Must be a specification ID.")
        return checked

    @field_validator("scenarios", mode="before")
    def validate_scenarios(cls, value: JsonValue) -> List[str]:
        """Check that ``scenarios`` is a list of distinct names without white space, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted names, empty for ``None``.

        Raises:
            SEScenarioFindingInvalidScenarios: If the value is refused.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if texts is None or len(set(texts)) != len(texts) or any(len(t.split()) != 1 for t in texts):
            raise SEScenarioFindingInvalidScenarios(
                f"Invalid scenarios: {value!r}.", "Must be a list of distinct names without any white space."
            )
        return sorted(texts)

    @field_validator("question", mode="before")
    def validate_question(cls, value: JsonValue) -> str:
        """Check that ``question`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped question.

        Raises:
            SEScenarioFindingInvalidQuestion: If the value is no non-empty string.
        """
        text = cls._text(value)
        if text is None:
            raise SEScenarioFindingInvalidQuestion(f"Invalid question: {value!r}.", "Must be a non-empty string.")
        return text
