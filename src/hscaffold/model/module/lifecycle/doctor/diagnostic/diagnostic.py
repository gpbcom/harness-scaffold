from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.exception import (
    SEDiagnosticInvalidChecks,
    SEDiagnosticInvalidEngineVersion,
    SEDiagnosticInvalidManifests,
    SEDiagnosticInvalidUsageError,
    SEDiagnosticInvalidUsageFix,
)


class Diagnostic(BaseModel):
    """The facts of one doctor run: the engine version, the manifests, the checks and the usage error.

    Attributes:
        engine_version (str): The version of the engine that ran the checks.
        manifests (Dict[str, str]): The manifest path shown for each scope value.
        checks (List[DoctorCheck]): The lines of the report, in the order they were made.
        usage_error (Optional[str]): Why the run is a usage error, if it is.
        usage_fix (Optional[str]): What to run for the usage error, if any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    engine_version: str = Field(description="The version of the engine that ran the checks.")
    manifests: Dict[str, str] = Field(
        default_factory=dict, description="The manifest path shown for each scope: project or global."
    )
    checks: List[DoctorCheck] = Field(default_factory=list, description="The lines of the report, in order.")
    usage_error: Optional[str] = Field(default=None, description="Why the run is a usage error, if it is.")
    usage_fix: Optional[str] = Field(default=None, description="What to run for the usage error.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("engine_version", mode="before")
    def validate_engine_version(cls, value: JsonValue) -> str:
        """Check that ``engine_version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEDiagnosticInvalidEngineVersion: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDiagnosticInvalidEngineVersion(f"Invalid engine version: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("manifests", mode="before")
    def validate_manifests(cls, value: JsonValue) -> Dict[str, str]:
        """Check that ``manifests`` maps scope values to non-empty paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, str]: The manifest paths, stripped.

        Raises:
            SEDiagnosticInvalidManifests: If the value is no dict, a key is no scope or a path is empty.
        """
        if value is None:
            return {}
        scopes = [scope.value for scope in AiToolScope]
        if not isinstance(value, dict):
            raise SEDiagnosticInvalidManifests(
                f"Invalid manifests: {value!r}.", "Must map project or global to a non-empty path."
            )
        manifests: Dict[str, str] = {}
        for key, path in value.items():
            if key not in scopes or not isinstance(path, str) or not path.strip():
                raise SEDiagnosticInvalidManifests(
                    f"Invalid manifests: {value!r}.", "Must map project or global to a non-empty path."
                )
            manifests[key] = path.strip()
        return manifests

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: JsonValue) -> List[DoctorCheck]:
        """Check that ``checks`` is a list of doctor checks and keep its order.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[DoctorCheck]: The checks.

        Raises:
            SEDiagnosticInvalidChecks: If the value is no list or tuple of checks.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEDiagnosticInvalidChecks(f"Invalid checks: {value!r}.", "Must be a list of doctor checks.")
        checks: List[DoctorCheck] = []
        for item in value:
            if isinstance(item, DoctorCheck):
                checks.append(item)
            elif isinstance(item, dict):
                checks.append(DoctorCheck.model_validate(item))
            else:
                raise SEDiagnosticInvalidChecks(f"Invalid checks: {value!r}.", "Must be a list of doctor checks.")
        return checks

    @field_validator("usage_error", mode="before")
    def validate_usage_error(cls, value: JsonValue) -> Optional[str]:
        """Check that ``usage_error`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEDiagnosticInvalidUsageError: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDiagnosticInvalidUsageError(f"Invalid usage error: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("usage_fix", mode="before")
    def validate_usage_fix(cls, value: JsonValue) -> Optional[str]:
        """Check that ``usage_fix`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEDiagnosticInvalidUsageFix: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEDiagnosticInvalidUsageFix(f"Invalid usage fix: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @property
    def problems(self) -> int:
        """Count the checks that failed.

        Returns:
            int: The number of checks with status ``FAIL``.
        """
        return sum(1 for check in self.checks if check.status is CheckStatus.FAIL)

    @property
    def warnings(self) -> int:
        """Count the checks that warn.

        Returns:
            int: The number of checks with status ``WARN``.
        """
        return sum(1 for check in self.checks if check.status is CheckStatus.WARN)

    @property
    def exit_code(self) -> ExitCode:
        """Give the exit code of the run.

        Returns:
            ExitCode: ``USAGE`` for a usage error, ``FAILURE`` for a failed check, else ``SUCCESS``.
        """
        if self.usage_error is not None:
            return ExitCode.USAGE
        return ExitCode.FAILURE if self.problems > 0 else ExitCode.SUCCESS
