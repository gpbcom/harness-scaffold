from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.scenario.compilation.exception import (
    SEScenarioCompilationFailedExceeded,
    SEScenarioCompilationInvalidAttempted,
    SEScenarioCompilationInvalidFailed,
    SEScenarioCompilationInvalidFindings,
    SEScenarioCompilationInvalidKept,
    SEScenarioCompilationInvalidNotYetDelivered,
    SEScenarioCompilationInvalidRelease,
    SEScenarioCompilationInvalidWritten,
)
from hscaffold.model.module.qa.scenario.finding.finding import ScenarioFinding


class ScenarioCompilation(QaModel):
    """The result of compiling the scenarios of one release.

    Attributes:
        release (str): The release compiled, without any white space.
        attempted (int): The number of delta items compiled.
        written (List[str]): The IDs of the scenarios written, sorted.
        kept (List[str]): The IDs of the accepted scenarios kept for regression, sorted.
        failed (List[str]): The specification IDs marked compile-failed, sorted.
        not_yet_delivered (List[str]): The specification IDs not delivered yet, sorted.
        findings (List[ScenarioFinding]): The findings the compilation records.
    """

    release: str = Field(description="The release compiled.")
    attempted: int = Field(default=0, description="The number of delta items compiled.")
    written: List[str] = Field(default=[], description="The IDs of the scenarios written.")
    kept: List[str] = Field(default=[], description="The IDs of the accepted scenarios kept for regression.")
    failed: List[str] = Field(default=[], description="The specification IDs marked compile-failed.")
    not_yet_delivered: List[str] = Field(default=[], description="The specification IDs not delivered yet.")
    findings: List[ScenarioFinding] = Field(default=[], description="The findings the compilation records.")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _names(value: JsonValue) -> Optional[List[str]]:
        """Check a list of distinct names without white space and sort it.

        Args:
            value (JsonValue): The raw input, ``None`` meaning an empty list.

        Returns:
            Optional[List[str]]: The sorted names, or ``None`` for a refused value.
        """
        if value is None:
            return []
        texts = QaModel._texts(value, 0)
        if texts is None or len(set(texts)) != len(texts) or any(len(text.split()) != 1 for text in texts):
            return None
        return sorted(texts)

    @staticmethod
    def _ids(value: JsonValue) -> Optional[List[str]]:
        """Check a list of distinct specification IDs and sort it.

        Args:
            value (JsonValue): The raw input, ``None`` meaning an empty list.

        Returns:
            Optional[List[str]]: The sorted IDs, or ``None`` for a refused value.
        """
        if value is None:
            return []
        ids = QaModel._spec_ids(value, 0)
        return None if ids is None else sorted(ids)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def failure_pct(self) -> float:
        """Give the share of the attempted items that failed, in percent.

        Returns:
            float: ``0.0`` when nothing was attempted, else ``100 * failed / attempted``.
        """
        if self.attempted == 0:
            return 0.0
        return 100.0 * len(self.failed) / self.attempted

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> str:
        """Check that ``release`` is a name without white space.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The release.

        Raises:
            SEScenarioCompilationInvalidRelease: If the value is refused.
        """
        checked = cls._matching(value, cls.NAME_PATTERN)
        if checked is None:
            raise SEScenarioCompilationInvalidRelease(
                f"Invalid release: {value!r}.", "Must be a non-empty string without any white space."
            )
        return checked

    @field_validator("attempted", mode="before")
    def validate_attempted(cls, value: JsonValue) -> int:
        """Check that ``attempted`` is an int of at least 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEScenarioCompilationInvalidAttempted: If the value is refused.
        """
        count = cls._count(0 if value is None else value)
        if count is None:
            raise SEScenarioCompilationInvalidAttempted(
                f"Invalid attempted: {value!r}.", "Must be an int of at least 0."
            )
        return count

    @field_validator("written", mode="before")
    def validate_written(cls, value: JsonValue) -> List[str]:
        """Check that ``written`` is a list of distinct names without any white space, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted list, empty for ``None``.

        Raises:
            SEScenarioCompilationInvalidWritten: If the value is refused.
        """
        checked = cls._names(value)
        if checked is None:
            raise SEScenarioCompilationInvalidWritten(
                f"Invalid written: {value!r}.", "Must be a list of distinct names without any white space."
            )
        return checked

    @field_validator("kept", mode="before")
    def validate_kept(cls, value: JsonValue) -> List[str]:
        """Check that ``kept`` is a list of distinct names without any white space, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted list, empty for ``None``.

        Raises:
            SEScenarioCompilationInvalidKept: If the value is refused.
        """
        checked = cls._names(value)
        if checked is None:
            raise SEScenarioCompilationInvalidKept(
                f"Invalid kept: {value!r}.", "Must be a list of distinct names without any white space."
            )
        return checked

    @field_validator("failed", mode="before")
    def validate_failed(cls, value: JsonValue) -> List[str]:
        """Check that ``failed`` is a list of distinct specification IDs, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted list, empty for ``None``.

        Raises:
            SEScenarioCompilationInvalidFailed: If the value is refused.
        """
        checked = cls._ids(value)
        if checked is None:
            raise SEScenarioCompilationInvalidFailed(
                f"Invalid failed: {value!r}.", "Must be a list of distinct specification IDs."
            )
        return checked

    @field_validator("not_yet_delivered", mode="before")
    def validate_not_yet_delivered(cls, value: JsonValue) -> List[str]:
        """Check that ``not_yet_delivered`` is a list of distinct specification IDs, and sort it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted list, empty for ``None``.

        Raises:
            SEScenarioCompilationInvalidNotYetDelivered: If the value is refused.
        """
        checked = cls._ids(value)
        if checked is None:
            raise SEScenarioCompilationInvalidNotYetDelivered(
                f"Invalid not-yet-delivered: {value!r}.", "Must be a list of distinct specification IDs."
            )
        return checked

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[ScenarioFinding]:
        """Check that ``findings`` is a list of mappings or findings, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[ScenarioFinding]: The findings.

        Raises:
            SEScenarioCompilationInvalidFindings: If the value is no list, or an item is no mapping or finding.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or any(not isinstance(item, (dict, ScenarioFinding)) for item in value):
            raise SEScenarioCompilationInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of mappings.")
        findings: List[ScenarioFinding] = []
        for item in value:
            try:
                findings.append(item if isinstance(item, ScenarioFinding) else ScenarioFinding.model_validate(item))
            except (ValidationError, SEInvalidModelException) as error:
                raise SEScenarioCompilationInvalidFindings(
                    f"Invalid findings: {value!r}.", "Must be a list of valid findings."
                ) from error
        return findings

    @model_validator(mode="after")
    def validate_compilation(self) -> ScenarioCompilation:  # noqa: N804
        """Check the rules across fields.

        Returns:
            ScenarioCompilation: The compilation itself.

        Raises:
            SEScenarioCompilationFailedExceeded: If more items failed than were attempted.
        """
        if len(self.failed) > self.attempted:
            raise SEScenarioCompilationFailedExceeded(
                f"Invalid failed: {len(self.failed)} items for {self.attempted} attempted.",
                "Must not exceed the number attempted.",
            )
        return self
