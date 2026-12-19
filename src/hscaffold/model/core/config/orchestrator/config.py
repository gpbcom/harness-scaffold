from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.exception import (
    SEOrchestratorConfigInvalidCiRoles,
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
        ROLE_PATTERN (ClassVar[str]): The regular expression of a role name, in kebab-case.
        TOOL_PATTERN (ClassVar[str]): The regular expression of a tool entry, a name with an optional prefix.
        max_agents (int): The most agents that run at once.
        max_cpu_percent (int): The CPU load, in percent, above which no agent starts.
        max_memory_percent (int): The memory use, in percent, above which no agent starts.
        report_interval_s (int): The seconds between two progress reports.
        ci_roles (Optional[Dict[str, List[str]]]): The tools of each CI agent role, absent unless written.
    """

    SECTION: ClassVar[str] = "orchestrator"
    AGENTS_MIN: ClassVar[int] = 1
    PERCENT_MIN: ClassVar[int] = 1
    PERCENT_MAX: ClassVar[int] = 100
    REPORT_INTERVAL_S_MIN: ClassVar[int] = 1
    ROLE_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TOOL_PATTERN: ClassVar[str] = r"[A-Za-z][A-Za-z0-9_]*(\([^()\s][^()]*\))?"

    max_agents: int = Field(default=8, description="The most agents that run at once.")
    max_cpu_percent: int = Field(default=85, description="The CPU load, in percent, above which no agent starts.")
    max_memory_percent: int = Field(default=80, description="The memory use, in percent, above which no agent starts.")
    report_interval_s: int = Field(default=120, description="The seconds between two progress reports.")
    ci_roles: Optional[Dict[str, List[str]]] = Field(
        default=None, description="The tools of each CI agent role, absent unless written."
    )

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

    @field_validator("ci_roles", mode="before")
    def validate_ci_roles(cls, value: JsonValue) -> Optional[Dict[str, List[str]]]:
        """Check the tools of each CI agent role.

        Args:
            value (JsonValue): The raw mapping of a role to its tools.

        Returns:
            Optional[Dict[str, List[str]]]: ``None`` for ``None``, else the mapping with each tool stripped.

        Raises:
            SEOrchestratorConfigInvalidCiRoles: If it is not a non-empty mapping of kebab-case roles to non-empty
                lists of tool names, each optionally followed by a command prefix in brackets.
        """
        if value is None:
            return None
        action = (
            "Give a mapping of each kebab-case role to a list of tools, such as {worker: [Read, Bash(git status)]}."
        )
        if not isinstance(value, dict) or not value:
            raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles: {value!r}.", action)
        roles: Dict[str, List[str]] = {}
        for role, tools in value.items():
            if not isinstance(role, str) or not re.fullmatch(OrchestratorConfig.ROLE_PATTERN, role):
                raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles role: {role!r}.", action)
            if not isinstance(tools, list) or not tools:
                raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles tools: {tools!r}.", action)
            entries: List[str] = []
            for tool in tools:
                if not isinstance(tool, str) or not re.fullmatch(OrchestratorConfig.TOOL_PATTERN, tool.strip()):
                    raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles tool: {tool!r}.", action)
                entries.append(tool.strip())
            roles[role] = entries
        return roles
