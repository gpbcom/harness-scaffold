from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind, Impact, PersonaVerdict, ReleaseStatus, Severity
from hscaffold.model.module.qa.model import QaModel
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
        persona_verdicts (Dict[str, PersonaVerdict]): The verdict of each persona, by persona ID.
        release_status (ReleaseStatus): The status of the release.
        counts (Dict[FindingKind, Dict[str, int]]): The findings by kind, then by severity, impact or ``UNRATED``.
    """

    RUN_ID_PATTERN: ClassVar[str] = r"^(?P<release>\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$"
    UNRATED: ClassVar[str] = "unrated"

    run_id: str = Field(description="The ID of the run, as <release>-<run-key>-a<attempt>.")
    persona_verdicts: Dict[str, PersonaVerdict] = Field(description="The verdict of each persona, by persona ID.")
    release_status: ReleaseStatus = Field(description="The status of the release.")
    counts: Dict[FindingKind, Dict[str, int]] = Field(description="The findings by kind, then by rating.")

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
    def validate_persona_verdicts(cls, value: JsonValue) -> Dict[str, PersonaVerdict]:
        """Check that ``persona-verdicts`` maps persona IDs in kebab-case to persona verdicts.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, PersonaVerdict]: The verdicts, by persona ID.

        Raises:
            SEVerdictInvalidPersonaVerdicts: If the value is no such map.
        """
        verdicts: Dict[str, PersonaVerdict] = {}
        if isinstance(value, dict):
            for key, item in value.items():
                persona = cls._matching(key, cls.SLUG_PATTERN)
                verdict = cls._member(item, PersonaVerdict)
                if persona is not None and verdict is not None:
                    verdicts[persona] = verdict
        if not isinstance(value, dict) or len(verdicts) != len(value):
            allowed = ", ".join(member.value for member in PersonaVerdict)
            raise SEVerdictInvalidPersonaVerdicts(
                f"Invalid persona-verdicts: {value!r}.",
                f"Must map lower-case kebab-case persona IDs to one of {allowed}.",
            )
        return verdicts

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
    def validate_counts(cls, value: JsonValue) -> Dict[FindingKind, Dict[str, int]]:
        """Check that ``counts`` maps finding kinds to the counts of their ratings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[FindingKind, Dict[str, int]]: The counts, by kind then by rating.

        Raises:
            SEVerdictInvalidCounts: If a kind, a rating or a count is invalid.
        """
        counts: Dict[FindingKind, Dict[str, int]] = {}
        valid = isinstance(value, dict)
        for key, ratings in value.items() if isinstance(value, dict) else []:
            kind = cls._member(key, FindingKind)
            if kind is None or not isinstance(ratings, dict):
                valid = False
                continue
            match kind:
                case FindingKind.BUG:
                    allowed: List[str] = [member.value for member in Severity]
                case FindingKind.USABILITY_ISSUE:
                    allowed = [member.value for member in Impact]
                case _:
                    allowed = [cls.UNRATED]
            inner: Dict[str, int] = {}
            for rating, number in ratings.items():
                count = cls._count(number)
                if rating not in allowed or count is None:
                    valid = False
                    continue
                inner[rating] = count
            counts[kind] = inner
        if not valid:
            raise SEVerdictInvalidCounts(
                f"Invalid counts: {value!r}.",
                "Must map each finding kind to counts of at least 0, by S1 to S4 for bug, "
                "by low, medium or high for usability-issue and by unrated for the other kinds.",
            )
        return counts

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
        verdicts = list(self.persona_verdicts.values())
        blocking = self.counts.get(FindingKind.BUG, {}).get(Severity.S1.value, 0) > 0 or (
            PersonaVerdict.NOT_USABLE in verdicts
        )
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
