from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, Impact, PersonaVerdict, ReleaseStatus, Severity
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.count.kind.exception import SEInvalidFindingCountsException
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.entry.exception import SEInvalidPersonaVerdictEntryException
from hscaffold.model.module.qa.verdict.exception import (
    SEVerdictInvalidCounts,
    SEVerdictInvalidPersonaVerdicts,
    SEVerdictInvalidReleaseStatus,
    SEVerdictInvalidRunId,
    SEVerdictStatusMismatch,
)


class VerdictModel(QaModel):
    """What the fleet concludes, the base of the verdict of a run and of the one sent to the release pipeline.

    Attributes:
        RUN_ID_PATTERN (ClassVar[str]): The pattern of ``<release>-<run-key>-a<attempt>``.
        UNRATED (ClassVar[str]): The inner key of the counts of a kind that has no rating.
        run_id (str): The ID of the run.
        persona_verdicts (List[PersonaVerdictEntry]): The verdict of each persona, dumped as a mapping by ID.
        release_status (ReleaseStatus): The status of the release.
        counts (FindingCounts): The findings by kind, then by severity, impact or ``UNRATED``.
    """

    RUN_ID_PATTERN: ClassVar[str] = r"^(?P<release>\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$"
    UNRATED: ClassVar[str] = "unrated"

    run_id: str = Field(description="The ID of the run, as <release>-<run-key>-a<attempt>.")
    persona_verdicts: List[PersonaVerdictEntry] = Field(description="The verdict of each persona, by persona ID.")
    release_status: ReleaseStatus = Field(description="The status of the release.")
    counts: FindingCounts = Field(description="The findings by kind, then by rating.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("run_id", mode="before")
    def validate_run_id(cls, value: JsonValue) -> str:
        """Check that ``run-id`` reads ``<release>-<run-key>-a<attempt>``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped run ID.

        Raises:
            SEVerdictInvalidRunId: If the value does not match ``RUN_ID_PATTERN``.
        """
        text = cls._matching(value, cls.RUN_ID_PATTERN)
        if text is None:
            raise SEVerdictInvalidRunId(
                f"Invalid run-id: {value!r}.",
                "Must read <release>-<12 hex characters>-a<attempt>.",
            )
        return text

    @field_validator("persona_verdicts", mode="before")
    def validate_persona_verdicts(cls, value: Union[JsonValue, List[PersonaVerdictEntry]]) -> List[PersonaVerdictEntry]:
        """Read ``persona-verdicts`` from persona IDs in kebab-case and persona verdicts.

        Args:
            value (Union[JsonValue, List[PersonaVerdictEntry]]): A mapping of ID to verdict, or a list of entries.

        Returns:
            List[PersonaVerdictEntry]: The entries, in their order.

        Raises:
            SEVerdictInvalidPersonaVerdicts: If the value is no such map or list, or names a persona twice.
        """
        allowed = ", ".join(member.value for member in PersonaVerdict)
        refusal = SEVerdictInvalidPersonaVerdicts(
            f"Invalid persona-verdicts: {value!r}.",
            f"Must map lower-case kebab-case persona IDs to one of {allowed}.",
        )
        items: List[Union[JsonValue, PersonaVerdictEntry]] = []
        if isinstance(value, dict):
            items.extend({"persona-id": key, "verdict": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [PersonaVerdictEntry.model_validate(item) for item in items]
        except (SEInvalidPersonaVerdictEntryException, ValidationError) as error:
            raise refusal from error
        personas = [entry.persona_id for entry in entries]
        if len(set(personas)) != len(personas) or any(
            re.fullmatch(cls.SLUG_PATTERN, persona) is None for persona in personas
        ):
            raise refusal
        return entries

    @field_validator("release_status", mode="before")
    def validate_release_status(cls, value: JsonValue) -> ReleaseStatus:
        """Check that ``release-status`` is a release status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReleaseStatus: The status.

        Raises:
            SEVerdictInvalidReleaseStatus: If the value is no release status.
        """
        status = cls._member(value, ReleaseStatus)
        if status is None:
            allowed = ", ".join(member.value for member in ReleaseStatus)
            raise SEVerdictInvalidReleaseStatus(f"Invalid release-status: {value!r}.", f"Must be one of {allowed}.")
        return status

    @field_validator("counts", mode="before")
    def validate_counts(cls, value: Union[JsonValue, FindingCounts]) -> FindingCounts:
        """Check that ``counts`` maps finding kinds to the counts of their ratings.

        Args:
            value (Union[JsonValue, FindingCounts]): A mapping of kind to counts, or the model.

        Returns:
            FindingCounts: The counts, by kind then by rating.

        Raises:
            SEVerdictInvalidCounts: If a kind, a rating or a count is invalid, or a kind is given twice.
        """
        refusal = SEVerdictInvalidCounts(
            f"Invalid counts: {value!r}.",
            "Must map each finding kind to counts of at least 0, by S1 to S4 for bug, "
            "by low, medium or high for usability-issue and by unrated for the other kinds.",
        )
        if isinstance(value, FindingCounts):
            counts = value
        elif isinstance(value, dict):
            members: Dict[str, JsonValue] = {}
            for key, ratings in value.items():
                kind = cls._member(key, FindingKind)
                if kind is None or kind.value in members or ratings is None:
                    raise refusal
                members[kind.value] = ratings
            try:
                counts = FindingCounts.model_validate(members)
            except (SEInvalidFindingCountsException, ValidationError) as error:
                raise refusal from error
        else:
            raise refusal
        for kind in FindingKind:
            match kind:
                case FindingKind.BUG:
                    allowed: List[str] = [member.value for member in Severity]
                case FindingKind.USABILITY_ISSUE:
                    allowed = [member.value for member in Impact]
                case _:
                    allowed = [cls.UNRATED]
            if any(entry.key not in allowed for entry in counts.counts_for(kind)):
                raise refusal
        return counts

    @field_serializer("persona_verdicts")
    def serialize_persona_verdicts(self, persona_verdicts: List[PersonaVerdictEntry]) -> Dict[str, PersonaVerdict]:
        """Write ``persona-verdicts`` back as the mapping of persona ID to verdict.

        Args:
            persona_verdicts (List[PersonaVerdictEntry]): The entries of the verdict.

        Returns:
            Dict[str, PersonaVerdict]: The verdict of each persona, in the list's order.
        """
        return {entry.persona_id: entry.verdict for entry in persona_verdicts}

    @model_validator(mode="after")
    def check_status(self) -> VerdictModel:  # noqa: N804
        """Check that the ``release-status`` agrees with the findings.

        Returns:
            VerdictModel: This model.

        Raises:
            SEVerdictStatusMismatch: If the status disagrees with the S1 bugs and the persona verdicts.

        Notes:
            - An S1 bug counted, or a ``not-usable`` persona, needs ``blocked`` or ``aborted``.
            - ``blocked`` needs one of the two, and ``pass`` allows no ``usable-with-workarounds`` persona.
            - ``aborted`` is accepted with any findings.
        """
        verdicts = [entry.verdict for entry in self.persona_verdicts]
        blocking = any(
            entry.key == Severity.S1.value and entry.count > 0 for entry in self.counts.counts_for(FindingKind.BUG)
        ) or (PersonaVerdict.NOT_USABLE in verdicts)
        workaround = PersonaVerdict.USABLE_WITH_WORKAROUNDS in verdicts
        match self.release_status:
            case ReleaseStatus.PASS:
                refused = blocking or workaround
                action = "Must not be pass with an S1 bug, a not-usable persona or a persona with workarounds."
            case ReleaseStatus.PASS_WITH_FINDINGS:
                refused = blocking
                action = "Must not be pass-with-findings with an S1 bug or a not-usable persona."
            case ReleaseStatus.BLOCKED:
                refused = not blocking
                action = "Must be blocked only with an S1 bug or a not-usable persona."
            case _:
                refused = False
                action = ""
        if refused:
            raise SEVerdictStatusMismatch(f"Invalid release-status: {self.release_status.value!r}.", action)
        return self
