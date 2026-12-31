from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.module.rule.budget.cap.cap import SessionCap
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.exception import (
    SEBudgetMeasureInvalidCaps,
    SEBudgetMeasureInvalidFiles,
    SEBudgetMeasureInvalidFindings,
    SEBudgetMeasureInvalidIndexPath,
    SEBudgetMeasureInvalidLimits,
)
from hscaffold.model.module.rule.finding.finding import RuleFinding


class BudgetMeasure(BaseModel):
    """The byte budget of what every session loads: the files measured, the limits and the gaps found.

    Attributes:
        files (List[BudgetFile]): The files every session loads, with their sizes.
        index_path (str): The project-relative path of the index among the files.
        limits (RuleBudgetConfig): The limits the sizes are held against.
        caps (List[SessionCap]): The documented caps of the chosen tools.
        findings (List[RuleFinding]): The gaps found, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    files: List[BudgetFile] = Field(default_factory=list, description="The files every session loads.")
    index_path: str = Field(
        default="", validate_default=True, description="The project-relative path of the index among the files."
    )
    limits: RuleBudgetConfig = Field(
        default_factory=RuleBudgetConfig, description="The limits the sizes are held against."
    )
    caps: List[SessionCap] = Field(default_factory=list, description="The documented caps of the chosen tools.")
    findings: List[RuleFinding] = Field(default_factory=list, description="The gaps found, in order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[BudgetFile]:
        """Check that ``files`` is a list of budget files, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BudgetFile]: The files.

        Raises:
            SEBudgetMeasureInvalidFiles: If the value is no list or an item is no budget file.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEBudgetMeasureInvalidFiles(f"Invalid files: {value!r}.", "Must be a list of budget files.")
        files: List[BudgetFile] = []
        for item in value:
            try:
                files.append(BudgetFile.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SEBudgetMeasureInvalidFiles(f"Invalid file: {item!r}.", "Must be a budget file.") from error
        return files

    @field_validator("index_path", mode="before")
    def validate_index_path(cls, value: JsonValue) -> str:
        """Check that ``index_path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEBudgetMeasureInvalidIndexPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBudgetMeasureInvalidIndexPath(f"Invalid index_path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("limits", mode="before")
    def validate_limits(cls, value: JsonValue) -> RuleBudgetConfig:
        """Check that ``limits`` is a budget configuration, ``None`` giving the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleBudgetConfig: The limits.

        Raises:
            SEBudgetMeasureInvalidLimits: If the value is no budget configuration.

        Notes:
            - A mapping may name its keys in snake_case or kebab-case, as harness.yaml reads kebab-case.
        """
        if value is None:
            return RuleBudgetConfig()
        if isinstance(value, dict):
            value = {key.replace("_", "-"): item for key, item in value.items()}
        try:
            return RuleBudgetConfig.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SEBudgetMeasureInvalidLimits(
                f"Invalid limits: {value!r}.", "Must be a budget configuration."
            ) from error

    @field_validator("caps", mode="before")
    def validate_caps(cls, value: JsonValue) -> List[SessionCap]:
        """Check that ``caps`` is a list of session caps, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[SessionCap]: The caps.

        Raises:
            SEBudgetMeasureInvalidCaps: If the value is no list or an item is no session cap.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEBudgetMeasureInvalidCaps(f"Invalid caps: {value!r}.", "Must be a list of session caps.")
        caps: List[SessionCap] = []
        for item in value:
            try:
                caps.append(SessionCap.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SEBudgetMeasureInvalidCaps(f"Invalid cap: {item!r}.", "Must be a session cap.") from error
        return caps

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[RuleFinding]:
        """Check that ``findings`` is a list of findings, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleFinding]: The findings.

        Raises:
            SEBudgetMeasureInvalidFindings: If the value is no list or an item is no finding.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEBudgetMeasureInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of findings.")
        findings: List[RuleFinding] = []
        for item in value:
            try:
                findings.append(RuleFinding.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SEBudgetMeasureInvalidFindings(f"Invalid finding: {item!r}.", "Must be a finding.") from error
        return findings

    @property
    def index_bytes(self) -> int:
        """Return the size of the index.

        Returns:
            int: The size of the file at ``index_path``, 0 when it is not among the files.
        """
        return sum(file.size_bytes for file in self.files if file.path == self.index_path)

    @property
    def session_bytes(self) -> int:
        """Return the size of everything every session loads.

        Returns:
            int: The sum of the sizes of the files.
        """
        return sum(file.size_bytes for file in self.files)

    @property
    def index_exceeded(self) -> bool:
        """Tell whether the index is strictly above its limit.

        Returns:
            bool: ``True`` when ``index_bytes`` is above the index limit.
        """
        return self.index_bytes > self.limits.index_bytes

    @property
    def session_limit_bytes(self) -> int:
        """Return the most bytes every session may load.

        Returns:
            int: The smallest of the session limit and the cap of every chosen tool.
        """
        return min([self.limits.session_bytes, *(cap.cap_bytes for cap in self.caps)])

    @property
    def binding_cap(self) -> Optional[SessionCap]:
        """Return the cap that lowers the session limit.

        Returns:
            Optional[SessionCap]: The smallest cap, the first in list order on a tie, when it is strictly below the
                session limit of the budget, else ``None``.
        """
        smallest = min(self.caps, key=lambda cap: cap.cap_bytes, default=None)
        if smallest is None or smallest.cap_bytes >= self.limits.session_bytes:
            return None
        return smallest

    @property
    def session_exceeded(self) -> bool:
        """Tell whether what every session loads is strictly above its limit.

        Returns:
            bool: ``True`` when ``session_bytes`` is above ``session_limit_bytes``.
        """
        return self.session_bytes > self.session_limit_bytes

    @property
    def passed(self) -> bool:
        """Tell whether the measure found no gap.

        Returns:
            bool: ``True`` when there is no finding.
        """
        return not self.findings

    def largest(self, count: int) -> List[BudgetFile]:
        """Return the largest files.

        Args:
            count (int): How many files to return.

        Returns:
            List[BudgetFile]: The first ``count`` files, by size descending then path ascending.
        """
        ordered = sorted(self.files, key=lambda file: (-file.size_bytes, file.path))
        return ordered[: max(count, 0)]
