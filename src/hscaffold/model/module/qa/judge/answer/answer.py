from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.judge.answer.exception import (
    SETriageAnswerInvalidCandidate,
    SETriageAnswerInvalidImpact,
    SETriageAnswerInvalidKind,
    SETriageAnswerInvalidQuote,
    SETriageAnswerInvalidSeverity,
    SETriageAnswerInvalidSpecRefs,
    SETriageAnswerNoQuote,
    SETriageAnswerNoSeverity,
    SETriageAnswerNoSpecRefs,
    SETriageAnswerUnknownSpecRef,
)
from hscaffold.model.module.qa.model import QaModel


class TriageAnswer(QaModel):
    """The triage agent's answer for one candidate.

    Attributes:
        QUOTE_WORDS_MAX (ClassVar[int]): The most words a quotation of the specifications may hold.
        candidate (str): The name of the candidate it answers.
        kind (FindingKind): The kind of finding.
        impact (Impact): The impact on the persona.
        severity (Optional[Severity]): The severity, for a bug.
        spec_refs (List[str]): The IDs of the specification pages a bug contradicts.
        quote (Optional[str]): A quotation of at most 25 words of the specification.
    """

    QUOTE_WORDS_MAX: ClassVar[int] = 25

    candidate: str = Field(description="The name of the candidate it answers.")
    kind: FindingKind = Field(description="The kind of finding.")
    impact: Impact = Field(description="The impact on the persona.")
    severity: Optional[Severity] = Field(default=None, description="The severity, for a bug.")
    spec_refs: List[str] = Field(
        default_factory=list, description="The IDs of the specification pages a bug contradicts."
    )
    quote: Optional[str] = Field(default=None, description="A quotation of at most 25 words of the specification.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("candidate", mode="before")
    def validate_candidate(cls, value: JsonValue) -> str:
        """Check that ``candidate`` has its form and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SETriageAnswerInvalidCandidate: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SETriageAnswerInvalidCandidate(
                f"Invalid candidate: {value!r}.", "Must be a name without any white space."
            )
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The member.

        Raises:
            SETriageAnswerInvalidKind: If the value is no member.
        """
        member = cls._member(value, FindingKind)
        if member is None:
            allowed = ", ".join(item.value for item in FindingKind)
            raise SETriageAnswerInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("impact", mode="before")
    def validate_impact(cls, value: JsonValue) -> Impact:
        """Check that ``impact`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Impact: The member.

        Raises:
            SETriageAnswerInvalidImpact: If the value is no member.
        """
        member = cls._member(value, Impact)
        if member is None:
            allowed = ", ".join(item.value for item in Impact)
            raise SETriageAnswerInvalidImpact(f"Invalid impact: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> Optional[Severity]:
        """Check that ``severity`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Severity]: The member, or ``None``.

        Raises:
            SETriageAnswerInvalidSeverity: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Severity)
        if member is None:
            allowed = ", ".join(item.value for item in Severity)
            raise SETriageAnswerInvalidSeverity(f"Invalid severity: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_refs`` is a list of specification IDs, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs.

        Raises:
            SETriageAnswerInvalidSpecRefs: If the value is no list of IDs.
        """
        if value is None:
            return []
        spec_ids = cls._spec_ids(value, 0)
        if spec_ids is None:
            raise SETriageAnswerInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of specification IDs without duplicate."
            )
        return spec_ids

    @field_validator("quote", mode="before")
    def validate_quote(cls, value: JsonValue) -> Optional[str]:
        """Check that ``quote`` is a non-empty string of at most ``QUOTE_WORDS_MAX`` words.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped quotation, or ``None``.

        Raises:
            SETriageAnswerInvalidQuote: If the value is empty, no string or too long.
        """
        if value is None:
            return None
        text = cls._text(value)
        if text is None or len(text.split()) > cls.QUOTE_WORDS_MAX:
            raise SETriageAnswerInvalidQuote(
                f"Invalid quote: {value!r}.", f"Must be a non-empty string of at most {cls.QUOTE_WORDS_MAX} words."
            )
        return text

    @model_validator(mode="after")
    def check_answer(self, info: ValidationInfo) -> TriageAnswer:  # noqa: N804
        """Check the citation of a bug and that every cited ID exists.

        Args:
            info (ValidationInfo): The validation info, whose context may list the known specification IDs.

        Returns:
            TriageAnswer: The answer itself.

        Raises:
            SETriageAnswerNoSeverity: If a bug has no severity.
            SETriageAnswerNoSpecRefs: If a bug cites no specification.
            SETriageAnswerNoQuote: If a bug has no quotation.
            SETriageAnswerUnknownSpecRef: If the answer cites an ID that the context does not know.
        """
        if self.kind is FindingKind.BUG:
            if self.severity is None:
                raise SETriageAnswerNoSeverity("Invalid severity: a bug has none.", "Give the bug a severity.")
            if not self.spec_refs:
                raise SETriageAnswerNoSpecRefs(
                    "Invalid spec-refs: a bug has none.", "Cite the specification it contradicts."
                )
            if self.quote is None:
                raise SETriageAnswerNoQuote("Invalid quote: a bug has none.", "Quote the line of the specification.")
        unknown = self._unknown_ids(self.spec_refs, info)
        if unknown:
            raise SETriageAnswerUnknownSpecRef(
                f"Invalid spec-refs: {', '.join(unknown)}.", "Cite IDs of pages that exist in the specifications."
            )
        return self
