from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.exception import (
    SECommitVerdictInvalidBuild,
    SECommitVerdictInvalidCommit,
    SECommitVerdictInvalidNewFingerprints,
    SECommitVerdictInvalidPassed,
    SECommitVerdictInvalidReason,
    SECommitVerdictInvalidReleaseStatus,
    SECommitVerdictInvalidRunId,
    SECommitVerdictMismatch,
)
from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.verdict.model import VerdictModel


class CommitVerdict(QaModel):
    """The verdict of the QA fleet for the fix of one commit.

    Attributes:
        COMMIT_PATTERN (ClassVar[str]): The pattern of a commit, 7 to 40 lower-case hexadecimal characters.
        FINGERPRINT_PATTERN (ClassVar[str]): The pattern of the fingerprint of a finding.
        commit (str): The commit.
        passed (bool): Whether the fix may go on to the push question.
        reason (CommitVerdictReason): Why it may, or may not.
        release_status (Optional[ReleaseStatus]): The release status of the run, ``None`` when no verdict was read.
        run_id (Optional[str]): The ID of the run.
        build (Optional[str]): The build identifier.
        new_fingerprints (List[str]): The fingerprints the baseline run did not have, sorted.
    """

    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{7,40}$"
    FINGERPRINT_PATTERN: ClassVar[str] = r"^(bug|ux|amb|td)-[0-9a-f]{16}$"

    commit: str = Field(description="The commit.")
    passed: bool = Field(description="Whether the fix may go on to the push question.")
    reason: CommitVerdictReason = Field(description="Why the fix may go on, or not.")
    release_status: Optional[ReleaseStatus] = Field(default=None, description="The release status of the run.")
    run_id: Optional[str] = Field(default=None, description="The ID of the run.")
    build: Optional[str] = Field(default=None, description="The build identifier.")
    new_fingerprints: List[str] = Field(
        default_factory=list, description="The fingerprints the baseline run did not have."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _statuses(self) -> Tuple[Optional[ReleaseStatus], ...]:
        """List the release statuses the reason allows.

        Returns:
            Tuple[Optional[ReleaseStatus], ...]: The allowed statuses, ``None`` standing for no verdict read.
        """
        match self.reason:
            case CommitVerdictReason.PASS:
                return (ReleaseStatus.PASS,)
            case CommitVerdictReason.KNOWN_FINDINGS | CommitVerdictReason.NEW_FINDING | CommitVerdictReason.DEGRADED:
                return (ReleaseStatus.PASS_WITH_FINDINGS,)
            case CommitVerdictReason.BLOCKED:
                return (ReleaseStatus.BLOCKED,)
            case CommitVerdictReason.ABORTED:
                return (None, ReleaseStatus.ABORTED)
            case CommitVerdictReason.NOT_SET_UP:
                return (None,)

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("commit", mode="before")
    def validate_commit(cls, value: JsonValue) -> str:
        """Check that ``commit`` is 7 to 40 lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped commit.

        Raises:
            SECommitVerdictInvalidCommit: If the value is refused.
        """
        result = cls._matching(value, cls.COMMIT_PATTERN)
        if result is None:
            raise SECommitVerdictInvalidCommit(
                f"Invalid commit: {value!r}.", "Must be 7 to 40 lower-case hexadecimal characters."
            )
        return result

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> bool:
        """Check that ``passed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SECommitVerdictInvalidPassed: If the value is not a bool.
        """
        if not isinstance(value, bool):
            raise SECommitVerdictInvalidPassed(f"Invalid passed: {value!r}.", "Must be true or false.")
        return value

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> CommitVerdictReason:
        """Check that ``reason`` is a reason of a commit verdict.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CommitVerdictReason: The reason.

        Raises:
            SECommitVerdictInvalidReason: If the value is refused.
        """
        result = cls._member(value, CommitVerdictReason)
        if result is None:
            raise SECommitVerdictInvalidReason(f"Invalid reason: {value!r}.", "Must be a reason of a commit verdict.")
        return result

    @field_validator("release_status", mode="before")
    def validate_release_status(cls, value: JsonValue) -> Optional[ReleaseStatus]:
        """Check that ``release-status`` is ``None`` or a release status.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ReleaseStatus]: The status, or ``None``.

        Raises:
            SECommitVerdictInvalidReleaseStatus: If the value is refused.
        """
        if value is None:
            return None
        result = cls._member(value, ReleaseStatus)
        if result is None:
            raise SECommitVerdictInvalidReleaseStatus(
                f"Invalid release-status: {value!r}.", "Must be a release status."
            )
        return result

    @field_validator("run_id", mode="before")
    def validate_run_id(cls, value: JsonValue) -> Optional[str]:
        """Check that ``run-id`` is ``None`` or reads ``<release>-<run-key>-a<attempt>``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped run ID, or ``None``.

        Raises:
            SECommitVerdictInvalidRunId: If the value is refused.
        """
        if value is None:
            return None
        result = cls._matching(value, VerdictModel.RUN_ID_PATTERN)
        if result is None:
            raise SECommitVerdictInvalidRunId(
                f"Invalid run-id: {value!r}.", "Must read <release>-<12 hex characters>-a<attempt>."
            )
        return result

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> Optional[str]:
        """Check that ``build`` is ``None`` or a string without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped build identifier, or ``None``.

        Raises:
            SECommitVerdictInvalidBuild: If the value is refused.
        """
        if value is None:
            return None
        result = cls._matching(value, cls.NAME_PATTERN)
        if result is None:
            raise SECommitVerdictInvalidBuild(f"Invalid build: {value!r}.", "Must be a string without white space.")
        return result

    @field_validator("new_fingerprints", mode="before")
    def validate_new_fingerprints(cls, value: JsonValue) -> List[str]:
        """Check that ``new-fingerprints`` lists fingerprints without duplicate, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The fingerprints, sorted.

        Raises:
            SECommitVerdictInvalidNewFingerprints: If the value is refused.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if (
            texts is None
            or len(set(texts)) != len(texts)
            or any(cls._matching(text, cls.FINGERPRINT_PATTERN) is None for text in texts)
        ):
            raise SECommitVerdictInvalidNewFingerprints(
                f"Invalid new-fingerprints: {value!r}.", "Must be a list of fingerprints without duplicate."
            )
        return sorted(texts)

    @model_validator(mode="after")
    def check_verdict(self) -> CommitVerdict:  # noqa: N804
        """Check that the flag, the run and the new fingerprints agree with the reason.

        Returns:
            CommitVerdict: This model.

        Raises:
            SECommitVerdictMismatch: If a field contradicts the reason.
        """
        if self.passed is not (self.reason in (CommitVerdictReason.PASS, CommitVerdictReason.KNOWN_FINDINGS)):
            raise SECommitVerdictMismatch(
                f"Invalid passed: {self.passed!r}.", "Must be true only for pass and known-findings."
            )
        if self.reason is CommitVerdictReason.NOT_SET_UP and (self.run_id is not None or self.build is not None):
            raise SECommitVerdictMismatch(
                f"Invalid reason: {self.reason.value!r}.", "Must come with no run-id and no build."
            )
        if bool(self.new_fingerprints) is not (self.reason is CommitVerdictReason.NEW_FINDING):
            raise SECommitVerdictMismatch(
                f"Invalid new-fingerprints: {self.new_fingerprints!r}.",
                "Must be filled for new-finding and empty otherwise.",
            )
        if self.release_status not in self._statuses():
            raise SECommitVerdictMismatch(
                f"Invalid release-status: {self.release_status and self.release_status.value!r}.",
                "Must be a status the reason allows.",
            )
        return self
