from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, Impact, Severity
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.model.module.qa.judge.outcome.exception import (
    SETriageOutcomeBugUncited,
    SETriageOutcomeInvalidCandidate,
    SETriageOutcomeInvalidImpact,
    SETriageOutcomeInvalidIntermittent,
    SETriageOutcomeInvalidKind,
    SETriageOutcomeInvalidPersona,
    SETriageOutcomeInvalidQuote,
    SETriageOutcomeInvalidSeverity,
    SETriageOutcomeInvalidSpecRefs,
    SETriageOutcomeInvalidStatus,
    SETriageOutcomeKindMismatch,
    SETriageOutcomeNoImpact,
    SETriageOutcomeNoSeverity,
)
from hscaffold.model.module.qa.model import QaModel


class TriageOutcome(QaModel):
    """One classified or unclassified finding of the triage.

    Attributes:
        QUOTE_WORDS_MAX (ClassVar[int]): The most words a quotation of the specifications may hold.
        EVERY_PERSONA (ClassVar[str]): The persona value of a finding that concerns every persona.
        candidate (str): The name of the candidate it settles.
        status (TriageStatus): How the triage ended.
        kind (Optional[FindingKind]): The kind of finding, set only when it was classified.
        persona (str): The slug of the persona it concerns, or ``*`` for every persona.
        severity (Optional[Severity]): The severity, for a bug.
        impact (Optional[Impact]): The impact on the persona, for a usability issue.
        spec_refs (List[str]): The IDs of the specification pages a bug contradicts.
        quote (Optional[str]): A quotation of at most 25 words of the specification.
        intermittent (bool): Whether the bug happens only some of the time.
    """

    QUOTE_WORDS_MAX: ClassVar[int] = 25
    EVERY_PERSONA: ClassVar[str] = "*"

    candidate: str = Field(description="The name of the candidate it settles.")
    status: TriageStatus = Field(description="How the triage ended.")
    kind: Optional[FindingKind] = Field(default=None, description="The kind of finding, set only when classified.")
    persona: str = Field(description="The slug of the persona it concerns, or ``*`` for every persona.")
    severity: Optional[Severity] = Field(default=None, description="The severity, for a bug.")
    impact: Optional[Impact] = Field(default=None, description="The impact on the persona, for a usability issue.")
    spec_refs: List[str] = Field(
        default_factory=list, description="The IDs of the specification pages a bug contradicts."
    )
    quote: Optional[str] = Field(default=None, description="A quotation of at most 25 words of the specification.")
    intermittent: bool = Field(default=False, description="Whether the bug happens only some of the time.")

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
            SETriageOutcomeInvalidCandidate: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SETriageOutcomeInvalidCandidate(
                f"Invalid candidate: {value!r}.", "Must be a name without any white space."
            )
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> TriageStatus:
        """Check that ``status`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            TriageStatus: The member.

        Raises:
            SETriageOutcomeInvalidStatus: If the value is no member.
        """
        member = cls._member(value, TriageStatus)
        if member is None:
            allowed = ", ".join(item.value for item in TriageStatus)
            raise SETriageOutcomeInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> Optional[FindingKind]:
        """Check that ``kind`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[FindingKind]: The member, or ``None``.

        Raises:
            SETriageOutcomeInvalidKind: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, FindingKind)
        if member is None:
            allowed = ", ".join(item.value for item in FindingKind)
            raise SETriageOutcomeInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> str:
        """Check that ``persona`` is a slug or ``*`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped persona.

        Raises:
            SETriageOutcomeInvalidPersona: If the value is neither.
        """
        text = cls._text(value)
        if text == cls.EVERY_PERSONA:
            return text
        slug = cls._matching(value, cls.SLUG_PATTERN)
        if slug is None:
            raise SETriageOutcomeInvalidPersona(
                f"Invalid persona: {value!r}.", f"Must be a lower-case kebab-case slug or {cls.EVERY_PERSONA!r}."
            )
        return slug

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> Optional[Severity]:
        """Check that ``severity`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Severity]: The member, or ``None``.

        Raises:
            SETriageOutcomeInvalidSeverity: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Severity)
        if member is None:
            allowed = ", ".join(item.value for item in Severity)
            raise SETriageOutcomeInvalidSeverity(f"Invalid severity: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("impact", mode="before")
    def validate_impact(cls, value: JsonValue) -> Optional[Impact]:
        """Check that ``impact`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Impact]: The member, or ``None``.

        Raises:
            SETriageOutcomeInvalidImpact: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Impact)
        if member is None:
            allowed = ", ".join(item.value for item in Impact)
            raise SETriageOutcomeInvalidImpact(f"Invalid impact: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_refs`` is a list of specification IDs, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs.

        Raises:
            SETriageOutcomeInvalidSpecRefs: If the value is no list of IDs.
        """
        if value is None:
            return []
        spec_ids = cls._spec_ids(value, 0)
        if spec_ids is None:
            raise SETriageOutcomeInvalidSpecRefs(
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
            SETriageOutcomeInvalidQuote: If the value is empty, no string or too long.
        """
        if value is None:
            return None
        text = cls._text(value)
        if text is None or len(text.split()) > cls.QUOTE_WORDS_MAX:
            raise SETriageOutcomeInvalidQuote(
                f"Invalid quote: {value!r}.", f"Must be a non-empty string of at most {cls.QUOTE_WORDS_MAX} words."
            )
        return text

    @field_validator("intermittent", mode="before")
    def validate_intermittent(cls, value: JsonValue) -> bool:
        """Check that ``intermittent`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SETriageOutcomeInvalidIntermittent: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SETriageOutcomeInvalidIntermittent(f"Invalid intermittent: {value!r}.", "Must be true or false.")
        return value

    @model_validator(mode="after")
    def check_outcome(self) -> TriageOutcome:  # noqa: N804
        """Check that the kind agrees with the status and that each kind has what it needs.

        Returns:
            TriageOutcome: The outcome itself.

        Raises:
            SETriageOutcomeKindMismatch: If a classified outcome has no kind or a failed one has a kind.
            SETriageOutcomeNoSeverity: If a bug has no severity.
            SETriageOutcomeBugUncited: If a bug cites no specification or has no quotation.
            SETriageOutcomeNoImpact: If a usability issue has no impact.
            SETriageOutcomeInvalidIntermittent: If an intermittent outcome is not a bug.
        """
        classified = self.status is TriageStatus.CLASSIFIED
        if classified == (self.kind is None):
            raise SETriageOutcomeKindMismatch(
                f"Invalid kind: {self.kind!r}.", "Must be set for a classified outcome and absent for a failed one."
            )
        if self.kind is FindingKind.BUG:
            if self.severity is None:
                raise SETriageOutcomeNoSeverity("Invalid severity: a bug has none.", "Give the bug a severity.")
            if not self.spec_refs or self.quote is None:
                raise SETriageOutcomeBugUncited(
                    "Invalid spec-refs: a bug cites no specification or quotes none.",
                    "Cite the specification it contradicts and quote it.",
                )
        if self.kind is FindingKind.USABILITY_ISSUE and self.impact is None:
            raise SETriageOutcomeNoImpact("Invalid impact: a usability issue has none.", "Give the issue an impact.")
        if self.intermittent and self.kind is not FindingKind.BUG:
            raise SETriageOutcomeInvalidIntermittent(
                f"Invalid intermittent: {self.intermittent!r}.", "Only a bug may be intermittent."
            )
        return self
