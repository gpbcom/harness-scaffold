from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from pathlib import PurePosixPath, PureWindowsPath
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.report.count.count import ReportCount
from hscaffold.model.module.adoption.report.doctor.doctor import ReportDoctor
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.report.exception import (
    SEAdoptionReportHoldsSecret,
    SEAdoptionReportInvalidBackups,
    SEAdoptionReportInvalidClashes,
    SEAdoptionReportInvalidCounts,
    SEAdoptionReportInvalidDoctor,
    SEAdoptionReportInvalidFailure,
    SEAdoptionReportInvalidFinishedAt,
    SEAdoptionReportInvalidInstalled,
    SEAdoptionReportInvalidNotRead,
    SEAdoptionReportInvalidOutcome,
    SEAdoptionReportInvalidProjectRoot,
    SEAdoptionReportInvalidRules,
    SEAdoptionReportInvalidRunId,
    SEAdoptionReportInvalidScan,
    SEAdoptionReportInvalidStartedAt,
    SEAdoptionReportInvalidTeamOwned,
    SEAdoptionReportInvalidToolVersion,
    SEAdoptionReportInvalidUnenforced,
)
from hscaffold.model.module.adoption.report.scan.scan import ReportScan
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash


class AdoptionReport(BaseModel):
    """The record of one adoption run (E-F2-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        RUN_ID_PATTERN (ClassVar[str]): The pattern a run id matches in full.
        run_id (str): The id of the run, its UTC time such as ``2026-12-03T10-15-02Z``.
        started_at (datetime): When the run started, in UTC.
        finished_at (datetime): When the run finished, in UTC, never before ``started_at``.
        project_root (str): The absolute path of the adopted project, with ``/``.
        tool_version (str): The version of the engine that ran.
        outcome (ReportOutcome): How the run ended.
        scan (ReportScan): What the scan of the project found.
        rules (List[ExtractedRule]): Every extracted rule with its final status.
        counts (ReportCount): The number of rules by status and by origin.
        unenforced (List[str]): The ids of the rules with no enforcer (BR-F2-04).
        not_read (List[ScanGap]): The parts of the project that were not read.
        backups (List[ReportBackup]): The replaced files and their copies.
        installed (List[str]): The installed files, relative to the project root, with ``/``.
        doctor (Optional[ReportDoctor]): The outcome of the doctor, ``None`` when it did not run.
        failure (Optional[str]): The message of a failed run.
        clashes (List[NameClash]): Each name clash and its choice.
        team_owned (List[str]): The files listed team-owned, relative with ``/``.
    """

    RUN_ID_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}Z$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    run_id: str = Field(description="The id of the run, its UTC time.")
    started_at: datetime = Field(description="When the run started, in UTC.")
    finished_at: datetime = Field(description="When the run finished, in UTC.")
    project_root: str = Field(description="The absolute path of the adopted project, with /.")
    tool_version: str = Field(description="The version of the engine that ran.")
    outcome: ReportOutcome = Field(description="How the run ended.")
    scan: ReportScan = Field(default=ReportScan(), description="What the scan of the project found.")
    rules: List[ExtractedRule] = Field(default_factory=list, description="Every extracted rule.")
    counts: ReportCount = Field(default=ReportCount(), description="The number of rules by status and by origin.")
    unenforced: List[str] = Field(default_factory=list, description="The ids of the rules with no enforcer.")
    not_read: List[ScanGap] = Field(default_factory=list, description="The parts of the project not read.")
    backups: List[ReportBackup] = Field(default_factory=list, description="The replaced files and their copies.")
    installed: List[str] = Field(default_factory=list, description="The installed files, with /.")
    doctor: Optional[ReportDoctor] = Field(default=None, description="The outcome of the doctor, if it ran.")
    failure: Optional[str] = Field(default=None, description="The message of a failed run.")
    clashes: List[NameClash] = Field(default_factory=list, description="Each name clash and its choice.")
    team_owned: List[str] = Field(default_factory=list, description="The files listed team-owned, with /.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_empty(self) -> bool:
        """Tell whether the run kept no rule.

        Returns:
            bool: True when no rule is confirmed or edited.
        """
        kept = (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED)
        return not any(rule.status in kept for rule in self.rules)

    @field_validator("run_id", mode="before")
    def validate_run_id(cls, value: JsonValue) -> str:
        """Check that ``run_id`` matches ``RUN_ID_PATTERN`` in full.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The id.

        Raises:
            SEAdoptionReportInvalidRunId: If the value is no string or does not match the pattern.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.RUN_ID_PATTERN, value):
            raise SEAdoptionReportInvalidRunId(f"Invalid run_id: {value!r}.", f"Must match {cls.RUN_ID_PATTERN}.")
        return value

    @field_validator("started_at", mode="before")
    def validate_started_at(cls, value: JsonValue) -> datetime:
        """Check that ``started_at`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEAdoptionReportInvalidStartedAt: If the value is no timezone-aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.utcoffset() is None:
            raise SEAdoptionReportInvalidStartedAt(
                f"Invalid started_at: {value!r}.", "Must be a timezone-aware ISO 8601 time."
            )
        return moment.astimezone(UTC)

    @field_validator("finished_at", mode="before")
    def validate_finished_at(cls, value: JsonValue) -> datetime:
        """Check that ``finished_at`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEAdoptionReportInvalidFinishedAt: If the value is no timezone-aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.utcoffset() is None:
            raise SEAdoptionReportInvalidFinishedAt(
                f"Invalid finished_at: {value!r}.", "Must be a timezone-aware ISO 8601 time."
            )
        return moment.astimezone(UTC)

    @field_validator("project_root", mode="before")
    def validate_project_root(cls, value: JsonValue) -> str:
        """Check that ``project_root`` is an absolute path with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The path.

        Raises:
            SEAdoptionReportInvalidProjectRoot: If the value is no absolute path or holds a backslash.
        """
        if (
            not isinstance(value, str)
            or "\\" in value
            or not (PurePosixPath(value).is_absolute() or PureWindowsPath(value).is_absolute())
        ):
            raise SEAdoptionReportInvalidProjectRoot(
                f"Invalid project_root: {value!r}.", "Must be an absolute path with / separators."
            )
        return value

    @field_validator("tool_version", mode="before")
    def validate_tool_version(cls, value: JsonValue) -> str:
        """Check that ``tool_version`` is a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEAdoptionReportInvalidToolVersion: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAdoptionReportInvalidToolVersion(f"Invalid tool_version: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> ReportOutcome:
        """Check that ``outcome`` is a report outcome or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReportOutcome: The outcome.

        Raises:
            SEAdoptionReportInvalidOutcome: If the value is no report outcome.
        """
        if isinstance(value, ReportOutcome):
            return value
        allowed = [outcome.value for outcome in ReportOutcome]
        if isinstance(value, str) and value.strip() in allowed:
            return ReportOutcome(value.strip())
        raise SEAdoptionReportInvalidOutcome(f"Invalid outcome: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("scan", mode="before")
    def validate_scan(cls, value: JsonValue) -> Union[JsonValue, ReportScan]:
        """Check that ``scan`` is a ``ReportScan`` or a map of its keys, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, ReportScan]: The value, which the model then validates.

        Raises:
            SEAdoptionReportInvalidScan: If the value is no ``ReportScan`` and no map.
        """
        if value is None:
            return ReportScan()
        if not isinstance(value, (dict, ReportScan)):
            raise SEAdoptionReportInvalidScan(f"Invalid scan: {type(value).__name__}.", "Must be a map.")
        return value

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> Union[JsonValue, List[ExtractedRule]]:
        """Check that ``rules`` is a list of ``ExtractedRule``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, List[ExtractedRule]]: The list, whose items the model then validates.

        Raises:
            SEAdoptionReportInvalidRules: If the value is no list of maps or models.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, ExtractedRule)) for item in value):
            raise SEAdoptionReportInvalidRules(f"Invalid rules: {type(value).__name__}.", "Must be a list of maps.")
        return list(value)

    @field_validator("counts", mode="before")
    def validate_counts(cls, value: JsonValue) -> Union[JsonValue, ReportCount]:
        """Check that ``counts`` is a ``ReportCount`` or a map of its keys, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, ReportCount]: The value, which the model then validates.

        Raises:
            SEAdoptionReportInvalidCounts: If the value is no ``ReportCount`` and no map.
        """
        if value is None:
            return ReportCount()
        if not isinstance(value, (dict, ReportCount)):
            raise SEAdoptionReportInvalidCounts(f"Invalid counts: {type(value).__name__}.", "Must be a map.")
        return value

    @field_validator("unenforced", mode="before")
    def validate_unenforced(cls, value: JsonValue) -> List[str]:
        """Check that ``unenforced`` is a list of non-empty texts, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids.

        Raises:
            SEAdoptionReportInvalidUnenforced: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEAdoptionReportInvalidUnenforced(
                f"Invalid unenforced: {value!r}.", "Must be a list of non-empty strings."
            )
        return [str(item).strip() for item in value]

    @field_validator("not_read", mode="before")
    def validate_not_read(cls, value: JsonValue) -> Union[JsonValue, List[ScanGap]]:
        """Check that ``not_read`` is a list of ``ScanGap``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, List[ScanGap]]: The list, whose items the model then validates.

        Raises:
            SEAdoptionReportInvalidNotRead: If the value is no list of maps or models.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, ScanGap)) for item in value):
            raise SEAdoptionReportInvalidNotRead(
                f"Invalid not_read: {type(value).__name__}.", "Must be a list of maps."
            )
        return list(value)

    @field_validator("backups", mode="before")
    def validate_backups(cls, value: JsonValue) -> Union[JsonValue, List[ReportBackup]]:
        """Check that ``backups`` is a list of ``ReportBackup``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, List[ReportBackup]]: The list, whose items the model then validates.

        Raises:
            SEAdoptionReportInvalidBackups: If the value is no list of maps or models.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, ReportBackup)) for item in value):
            raise SEAdoptionReportInvalidBackups(f"Invalid backups: {type(value).__name__}.", "Must be a list of maps.")
        return list(value)

    @field_validator("installed", mode="before")
    def validate_installed(cls, value: JsonValue) -> List[str]:
        """Check that ``installed`` is a list of project-relative POSIX paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, an empty list for ``None``.

        Raises:
            SEAdoptionReportInvalidInstalled: If the value is not a list of relative paths of files.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and RelativePath().is_relative(item, allow_root=False) for item in value
        ):
            raise SEAdoptionReportInvalidInstalled(
                f"Invalid installed: {value!r}.", "Must be a list of relative paths with / separators and no .. part."
            )
        return [str(item).strip() for item in value]

    @field_validator("doctor", mode="before")
    def validate_doctor(cls, value: JsonValue) -> Union[JsonValue, ReportDoctor]:
        """Check that ``doctor`` is a ``ReportDoctor`` or a map of its keys, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, ReportDoctor]: The value, which the model then validates.

        Raises:
            SEAdoptionReportInvalidDoctor: If the value is no ``ReportDoctor`` and no map.
        """
        if value is None:
            return None
        if not isinstance(value, (dict, ReportDoctor)):
            raise SEAdoptionReportInvalidDoctor(f"Invalid doctor: {type(value).__name__}.", "Must be a map.")
        return value

    @field_validator("failure", mode="before")
    def validate_failure(cls, value: JsonValue) -> Optional[str]:
        """Check that ``failure`` is absent or a non-empty text, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped message.

        Raises:
            SEAdoptionReportInvalidFailure: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEAdoptionReportInvalidFailure(
                f"Invalid failure: {type(value).__name__}.", "Must be a non-empty string or None."
            )
        return value.strip()

    @field_validator("clashes", mode="before")
    def validate_clashes(cls, value: JsonValue) -> Union[JsonValue, List[NameClash]]:
        """Check that ``clashes`` is a list of ``NameClash``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[JsonValue, List[NameClash]]: The list, whose items the model then validates.

        Raises:
            SEAdoptionReportInvalidClashes: If the value is no list of maps or models.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, NameClash)) for item in value):
            raise SEAdoptionReportInvalidClashes(f"Invalid clashes: {type(value).__name__}.", "Must be a list of maps.")
        return list(value)

    @field_validator("team_owned", mode="before")
    def validate_team_owned(cls, value: JsonValue) -> List[str]:
        """Check that ``team_owned`` is a list of non-empty texts with ``/``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEAdoptionReportInvalidTeamOwned: If the value is no list of non-empty strings with no backslash.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and item.strip() and "\\" not in item for item in value
        ):
            raise SEAdoptionReportInvalidTeamOwned(
                f"Invalid team_owned: {value!r}.", "Must be a list of non-empty strings with / separators."
            )
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_report(self) -> AdoptionReport:  # noqa: N804
        """Check the times, the failure against the outcome, and that no text holds a secret.

        Returns:
            AdoptionReport: The report, unchanged.

        Raises:
            SEAdoptionReportInvalidFinishedAt: If the run finishes before it starts.
            SEAdoptionReportInvalidFailure: If a failed run has no failure, or another run has one.
            SEAdoptionReportHoldsSecret: If a text of the report holds a secret (REQ-T08-03).
        """
        if self.finished_at < self.started_at:
            raise SEAdoptionReportInvalidFinishedAt(
                "Invalid finished_at: it is before started_at.", "Must be at or after started_at."
            )
        if (self.outcome is ReportOutcome.FAILED) != (self.failure is not None):
            raise SEAdoptionReportInvalidFailure(
                "Invalid failure: only a failed run has one.", "Give a failure if and only if the outcome is failed."
            )
        texts: List[Optional[str]] = [self.failure]
        for rule in self.rules:
            texts.extend([rule.statement, rule.original_statement])
            texts.extend(source.excerpt for source in rule.sources)
        texts.extend(gap.reason for gap in self.not_read)
        texts.extend(self.doctor.failing if self.doctor else [])
        checker = SecretText()
        if any(text is not None and checker.holds_secret(text) for text in texts):
            raise SEAdoptionReportHoldsSecret(
                "Invalid report: a text holds a secret.", "Remove the secret from the text."
            )
        return self
