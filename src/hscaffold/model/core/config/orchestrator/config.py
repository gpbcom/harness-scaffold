from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.exception import (
    SEOrchestratorConfigInvalidMaxAgents,
    SEOrchestratorConfigInvalidMaxCpuPercent,
    SEOrchestratorConfigInvalidMaxMemoryPercent,
    SEOrchestratorConfigInvalidReportInterval,
)


class OrchestratorConfig(HarnessSection):
    """The ``orchestrator`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        AGENTS_MIN (ClassVar[int]): The smallest number of agents.
        PERCENT_MIN (ClassVar[int]): The smallest percentage.
        PERCENT_MAX (ClassVar[int]): The largest percentage.
        REPORT_INTERVAL_S_MIN (ClassVar[int]): The shortest report interval, in seconds.
        max_agents (int): The most agents that run at once.
        max_cpu_percent (int): The CPU load, in percent, above which no agent starts.
        max_memory_percent (int): The memory use, in percent, above which no agent starts.
        report_interval_s (int): The seconds between two progress reports.
    """

    SECTION: ClassVar[str] = "orchestrator"
    AGENTS_MIN: ClassVar[int] = 1
    PERCENT_MIN: ClassVar[int] = 1
    PERCENT_MAX: ClassVar[int] = 100
    REPORT_INTERVAL_S_MIN: ClassVar[int] = 1

    max_agents: int = Field(default=8, description="The most agents that run at once.")
    max_cpu_percent: int = Field(default=85, description="The CPU load, in percent, above which no agent starts.")
    max_memory_percent: int = Field(default=80, description="The memory use, in percent, above which no agent starts.")
    report_interval_s: int = Field(default=120, description="The seconds between two progress reports.")

    @field_validator("max_agents", mode="before")
    def validate_max_agents(cls, value: JsonValue) -> int:
        """Check the maximum number of agents.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEOrchestratorConfigInvalidMaxAgents: If it is not an integer in range.
        """
        if value is None:
            return 8
        if isinstance(value, int) and not isinstance(value, bool) and value >= OrchestratorConfig.AGENTS_MIN:
            return value
        raise SEOrchestratorConfigInvalidMaxAgents(
            f"Invalid orchestrator.max-agents: {value!r}.",
            "Must be an integer of at least 1.",
        )

    @field_validator("max_cpu_percent", mode="before")
    def validate_max_cpu_percent(cls, value: JsonValue) -> int:
        """Check the CPU limit.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEOrchestratorConfigInvalidMaxCpuPercent: If it is not an integer in range.
        """
        if value is None:
            return 85
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and OrchestratorConfig.PERCENT_MIN <= value <= OrchestratorConfig.PERCENT_MAX
        ):
            return value
        raise SEOrchestratorConfigInvalidMaxCpuPercent(
            f"Invalid orchestrator.max-cpu-percent: {value!r}.",
            "Must be an integer from 1 to 100.",
        )

    @field_validator("max_memory_percent", mode="before")
    def validate_max_memory_percent(cls, value: JsonValue) -> int:
        """Check the memory limit.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEOrchestratorConfigInvalidMaxMemoryPercent: If it is not an integer in range.
        """
        if value is None:
            return 80
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and OrchestratorConfig.PERCENT_MIN <= value <= OrchestratorConfig.PERCENT_MAX
        ):
            return value
        raise SEOrchestratorConfigInvalidMaxMemoryPercent(
            f"Invalid orchestrator.max-memory-percent: {value!r}.",
            "Must be an integer from 1 to 100.",
        )

    @field_validator("report_interval_s", mode="before")
    def validate_report_interval_s(cls, value: JsonValue) -> int:
        """Check the report interval.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEOrchestratorConfigInvalidReportInterval: If it is not an integer in range.
        """
        if value is None:
            return 120
        if isinstance(value, int) and not isinstance(value, bool) and value >= OrchestratorConfig.REPORT_INTERVAL_S_MIN:
            return value
        raise SEOrchestratorConfigInvalidReportInterval(
            f"Invalid orchestrator.report-interval-s: {value!r}.",
            "Must be an integer of at least 1.",
        )
