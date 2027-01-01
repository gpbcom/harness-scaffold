from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.verdict.check.check import VerdictCheck
from hscaffold.model.module.ticket.verdict.record.exception import (
    SEVerdictRecordInvalidBaseCommit,
    SEVerdictRecordInvalidChecks,
    SEVerdictRecordInvalidCode,
    SEVerdictRecordInvalidFiles,
    SEVerdictRecordInvalidPassed,
    SEVerdictRecordInvalidReuse,
    SEVerdictRecordInvalidRun,
    SEVerdictRecordInvalidSuite,
    SEVerdictRecordInvalidTicket,
    SEVerdictRecordPassedMismatch,
)
from hscaffold.model.module.ticket.verdict.reuse.reuse import VerdictReuse


class VerdictRecord(BaseModel):
    """The whole verdict of one done check, the content of ``verdict.json`` (REQ-T06-12).

    Attributes:
        TICKET_PATTERN (str): The pattern of a ticket ID.
        CODE_PATTERN (str): The pattern of a code fingerprint, a SHA-256 in lowercase hexadecimal.
        COMMIT_PATTERN (str): The pattern of a commit ID, a SHA-1 or SHA-256 in lowercase hexadecimal.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ID of the ticket.
        passed (bool): Whether the done check passed.
        checks (List[VerdictCheck]): The checks, at least one.
        code (Optional[str]): The SHA-256 fingerprint of the code files the verdict judged, ``None`` when none was
            taken.
        files (List[str]): The relative POSIX paths the fingerprint covers, in the order given, a path ending in ``/``
            being a folder.
        base_commit (Optional[str]): The commit the checked tree started at, written under ``base-commit``.
        suite (Optional[str]): The SHA-256 fingerprint of the checks' own code, ``None`` when none was taken.
        run (Optional[str]): The ID of the done-check run that wrote the record.
        reuse (Optional[VerdictReuse]): Where the verdict was reused from, ``None`` when the checks ran.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    CODE_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The ID of the ticket.")
    passed: bool = Field(description="Whether the done check passed.")
    checks: List[VerdictCheck] = Field(description="The checks, at least one.")
    code: Optional[str] = Field(default=None, description="The SHA-256 fingerprint of the code files judged.")
    files: List[str] = Field(default=[], description="The relative POSIX paths the fingerprint covers.")
    base_commit: Optional[str] = Field(default=None, description="The commit the checked tree started at.")
    suite: Optional[str] = Field(default=None, description="The SHA-256 fingerprint of the checks' own code.")
    run: Optional[str] = Field(default=None, description="The ID of the done-check run that wrote the record.")
    reuse: Optional[VerdictReuse] = Field(default=None, description="Where the verdict was reused from.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket ID.

        Raises:
            SEVerdictRecordInvalidTicket: If the value is no ticket ID.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.TICKET_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidTicket(
                f"Invalid ticket: {value!r}.",
                f"Must match {cls.TICKET_PATTERN}.",
            )
        return value.strip()

    @field_validator("passed", mode="before")
    def validate_passed(cls, value: JsonValue) -> bool:
        """Check that ``passed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The value.

        Raises:
            SEVerdictRecordInvalidPassed: If the value is no boolean.
        """
        if not isinstance(value, bool):
            raise SEVerdictRecordInvalidPassed(f"Invalid passed: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: Optional[JsonValue]) -> List[VerdictCheck]:
        """Check that ``checks`` is a list of checks, at least one.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``VerdictCheck`` or a dictionary that is one.

        Returns:
            List[VerdictCheck]: The checks.

        Raises:
            SEVerdictRecordInvalidChecks: If the value is no list of checks.
        """
        if not isinstance(value, list) or not value:
            raise SEVerdictRecordInvalidChecks(
                f"Invalid checks: {value!r}.", "Must be a list of checks with at least one check."
            )
        checks: List[VerdictCheck] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, VerdictCheck):
                checks.append(item)
                continue
            if not isinstance(item, dict):
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is {item!r}.",
                    "Each check must be a dictionary of the check's keys.",
                )
            try:
                checks.append(VerdictCheck.model_validate(item))
            except ValidationError as error:
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is refused.",
                    "Fix that check's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEVerdictRecordInvalidChecks(
                    f"Invalid checks: item {position} is refused. {error.cause}",
                    "Fix that check's field.",
                ) from error
        return checks

    @field_validator("code", mode="before")
    def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``code`` is a SHA-256 fingerprint and strip it.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped fingerprint, or ``None``.

        Raises:
            SEVerdictRecordInvalidCode: If the value is no fingerprint.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.CODE_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidCode(
                f"Invalid code: {value!r}.", "Must be 64 lowercase hexadecimal characters."
            )
        return value.strip()

    @field_validator("files", mode="before")
    def validate_files(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``files`` is a list of relative POSIX paths and strip each.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The stripped paths, in the order given.

        Raises:
            SEVerdictRecordInvalidFiles: If the value is no list of paths inside the tree.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEVerdictRecordInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of relative POSIX paths.")
        files: List[str] = []
        for item in value:
            path = item.strip() if isinstance(item, str) else ""
            if not path or "\\" in path or path.startswith("/") or ".." in path.split("/"):
                raise SEVerdictRecordInvalidFiles(
                    f"Invalid files: {item!r}.",
                    "Must be a relative POSIX path with no '..' segment.",
                )
            files.append(path)
        return files

    @field_validator("base_commit", mode="before")
    def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``base_commit`` is a commit ID and strip it.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped commit ID, or ``None``.

        Raises:
            SEVerdictRecordInvalidBaseCommit: If the value is no commit ID.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.COMMIT_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidBaseCommit(
                f"Invalid base_commit: {value!r}.",
                "Must be 40 or 64 lowercase hexadecimal characters.",
            )
        return value.strip()

    @field_validator("suite", mode="before")
    def validate_suite(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``suite`` is a SHA-256 fingerprint and strip it.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped fingerprint, or ``None``.

        Raises:
            SEVerdictRecordInvalidSuite: If the value is no fingerprint.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.CODE_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidSuite(
                f"Invalid suite: {value!r}.", "Must be 64 lowercase hexadecimal characters."
            )
        return value.strip()

    @field_validator("run", mode="before")
    def validate_run(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``run`` is a run ID and strip it.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped run ID, or ``None``.

        Raises:
            SEVerdictRecordInvalidRun: If the value is no run ID.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(VerdictReuse.RUN_PATTERN, value.strip()):
            raise SEVerdictRecordInvalidRun(f"Invalid run: {value!r}.", f"Must match {VerdictReuse.RUN_PATTERN}.")
        return value.strip()

    @field_validator("reuse", mode="before")
    def validate_reuse(cls, value: Optional[Union[JsonValue, VerdictReuse]]) -> Optional[VerdictReuse]:
        """Check that ``reuse`` says where a verdict was reused from.

        Args:
            value (Optional[Union[JsonValue, VerdictReuse]]): The raw input, a ``VerdictReuse`` or a dictionary that
                is one.

        Returns:
            Optional[VerdictReuse]: The reuse, or ``None``.

        Raises:
            SEVerdictRecordInvalidReuse: If the value is no reuse.
        """
        if value is None or isinstance(value, VerdictReuse):
            return value
        if not isinstance(value, dict):
            raise SEVerdictRecordInvalidReuse(
                f"Invalid reuse: {value!r}.",
                "Must be a dictionary of the reuse's keys.",
            )
        try:
            return VerdictReuse.model_validate(value)
        except ValidationError as error:
            raise SEVerdictRecordInvalidReuse(
                f"Invalid reuse: {value!r}.",
                "Must hold the keys run and merge-commit only.",
            ) from error
        except SEInvalidModelException as error:
            raise SEVerdictRecordInvalidReuse(
                f"Invalid reuse: {value!r}. {error.cause}",
                "Fix that field of the reuse.",
            ) from error

    @model_validator(mode="after")
    def validate_passed_and_checks(self) -> VerdictRecord:  # noqa: N804
        """Check that a passed verdict holds no failing check.

        Returns:
            VerdictRecord: The model, unchanged.

        Raises:
            SEVerdictRecordPassedMismatch: If a passed verdict holds a failing check.
        """
        if self.passed and self.failing:
            raise SEVerdictRecordPassedMismatch(
                f"Invalid passed: {self.passed!r} with failing checks {[check.name for check in self.failing]!r}.",
                "A verdict with a failed or timed-out check has not passed.",
            )
        return self

    @property
    def failing(self) -> List[VerdictCheck]:
        """List the failing checks, in order.

        Returns:
            List[VerdictCheck]: The failed and timed-out checks.
        """
        return [check for check in self.checks if check.failing]
