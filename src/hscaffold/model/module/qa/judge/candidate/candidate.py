from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import Severity
from hscaffold.model.module.qa.judge.candidate.exception import (
    SETriageCandidateInvalidEvidence,
    SETriageCandidateInvalidId,
    SETriageCandidateInvalidIntermittent,
    SETriageCandidateInvalidPersona,
    SETriageCandidateInvalidReproduced,
    SETriageCandidateInvalidScenario,
    SETriageCandidateInvalidSeverity,
    SETriageCandidateInvalidSource,
    SETriageCandidateInvalidSpecRefs,
    SETriageCandidateNoScenario,
    SETriageCandidateNotReproduced,
)
from hscaffold.model.module.qa.judge.enums import FindingSource
from hscaffold.model.module.qa.model import QaModel


class TriageCandidate(QaModel):
    """One script failure or agent finding sent to triage.

    Attributes:
        EVERY_PERSONA (ClassVar[str]): The persona value of a finding that concerns every persona.
        id (str): The name of the candidate, without any white space.
        source (FindingSource): Where the candidate comes from.
        persona (str): The slug of the persona it concerns, or ``*`` for every persona.
        scenario (Optional[str]): The name of the scenario whose script reproduces it.
        spec_refs (List[str]): The IDs of the specification pages it relates to.
        severity (Optional[Severity]): The severity-if-failed of the scenario.
        reproduced (bool): Whether the script of the scenario reproduced it.
        intermittent (bool): Whether it happens only some of the time.
        evidence (List[str]): The relative paths, with ``/``, of the evidence.
    """

    EVERY_PERSONA: ClassVar[str] = "*"

    id: str = Field(description="The name of the candidate, without any white space.")
    source: FindingSource = Field(description="Where the candidate comes from.")
    persona: str = Field(description="The slug of the persona it concerns, or ``*`` for every persona.")
    scenario: Optional[str] = Field(default=None, description="The name of the scenario whose script reproduces it.")
    spec_refs: List[str] = Field(default_factory=list, description="The IDs of the specification pages it relates to.")
    severity: Optional[Severity] = Field(default=None, description="The severity-if-failed of the scenario.")
    reproduced: bool = Field(default=False, description="Whether the script of the scenario reproduced it.")
    intermittent: bool = Field(default=False, description="Whether it happens only some of the time.")
    evidence: List[str] = Field(default_factory=list, description="The relative paths, with ``/``, of the evidence.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` has its form and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SETriageCandidateInvalidId: If the value is no string or has not its form.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SETriageCandidateInvalidId(f"Invalid id: {value!r}.", "Must be a name without any white space.")
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> FindingSource:
        """Check that ``source`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingSource: The member.

        Raises:
            SETriageCandidateInvalidSource: If the value is no member.
        """
        member = cls._member(value, FindingSource)
        if member is None:
            allowed = ", ".join(item.value for item in FindingSource)
            raise SETriageCandidateInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("persona", mode="before")
    def validate_persona(cls, value: JsonValue) -> str:
        """Check that ``persona`` is a slug or ``*`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped persona.

        Raises:
            SETriageCandidateInvalidPersona: If the value is neither.
        """
        text = cls._text(value)
        if text == cls.EVERY_PERSONA:
            return text
        slug = cls._matching(value, cls.SLUG_PATTERN)
        if slug is None:
            raise SETriageCandidateInvalidPersona(
                f"Invalid persona: {value!r}.", f"Must be a lower-case kebab-case slug or {cls.EVERY_PERSONA!r}."
            )
        return slug

    @field_validator("scenario", mode="before")
    def validate_scenario(cls, value: JsonValue) -> Optional[str]:
        """Check that ``scenario`` has its form, and read ``None`` as no value and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text.

        Raises:
            SETriageCandidateInvalidScenario: If the value is no string or has not its form.
        """
        if value is None:
            return None
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SETriageCandidateInvalidScenario(
                f"Invalid scenario: {value!r}.", "Must be a name without any white space."
            )
        return text

    @field_validator("spec_refs", mode="before")
    def validate_spec_refs(cls, value: JsonValue) -> List[str]:
        """Check that ``spec_refs`` is a list of specification IDs, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The IDs.

        Raises:
            SETriageCandidateInvalidSpecRefs: If the value is no list of IDs.
        """
        if value is None:
            return []
        spec_ids = cls._spec_ids(value, 0)
        if spec_ids is None:
            raise SETriageCandidateInvalidSpecRefs(
                f"Invalid spec-refs: {value!r}.", "Must be a list of specification IDs without duplicate."
            )
        return spec_ids

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> Optional[Severity]:
        """Check that ``severity`` is a member or its value, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Severity]: The member, or ``None``.

        Raises:
            SETriageCandidateInvalidSeverity: If the value is no member.
        """
        if value is None:
            return None
        member = cls._member(value, Severity)
        if member is None:
            allowed = ", ".join(item.value for item in Severity)
            raise SETriageCandidateInvalidSeverity(f"Invalid severity: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("reproduced", mode="before")
    def validate_reproduced(cls, value: JsonValue) -> bool:
        """Check that ``reproduced`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SETriageCandidateInvalidReproduced: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SETriageCandidateInvalidReproduced(f"Invalid reproduced: {value!r}.", "Must be true or false.")
        return value

    @field_validator("intermittent", mode="before")
    def validate_intermittent(cls, value: JsonValue) -> bool:
        """Check that ``intermittent`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SETriageCandidateInvalidIntermittent: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SETriageCandidateInvalidIntermittent(f"Invalid intermittent: {value!r}.", "Must be true or false.")
        return value

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> List[str]:
        """Check that ``evidence`` is a list of relative paths, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SETriageCandidateInvalidEvidence: If the value is no list or one item is no relative path with ``/``.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SETriageCandidateInvalidEvidence(f"Invalid evidence: {value!r}.", "Must be a list of relative paths.")
        paths: List[str] = []
        for item in value:
            path = cls._path(item)
            if path is None or cls.PATH_SEPARATOR not in path:
                raise SETriageCandidateInvalidEvidence(
                    f"Invalid evidence: {item!r}.", "Must be a relative path with forward slashes."
                )
            paths.append(path)
        return paths

    @model_validator(mode="after")
    def check_candidate(self) -> TriageCandidate:  # noqa: N804
        """Check that a reproduced candidate has a scenario and an intermittent one is reproduced.

        Returns:
            TriageCandidate: The candidate itself.

        Raises:
            SETriageCandidateNoScenario: If the candidate is reproduced and has no scenario.
            SETriageCandidateNotReproduced: If the candidate is intermittent and not reproduced.
        """
        if self.reproduced and self.scenario is None:
            raise SETriageCandidateNoScenario(
                "Invalid scenario: a reproduced candidate has none.", "Give the scenario."
            )
        if self.intermittent and not self.reproduced:
            raise SETriageCandidateNotReproduced(
                "Invalid intermittent: the candidate is not reproduced.",
                "Only a reproduced candidate may be intermittent.",
            )
        return self
