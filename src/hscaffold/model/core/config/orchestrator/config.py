from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import (
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationError,
    field_serializer,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.enums import SandboxRequirement
from hscaffold.model.core.config.orchestrator.exception import (
    SEOrchestratorConfigInvalidCiRoles,
    SEOrchestratorConfigInvalidCredit,
    SEOrchestratorConfigInvalidHandBackWait,
    SEOrchestratorConfigInvalidMaxAgents,
    SEOrchestratorConfigInvalidMaxCpuPercent,
    SEOrchestratorConfigInvalidMaxMemoryPercent,
    SEOrchestratorConfigInvalidReportInterval,
    SEOrchestratorConfigInvalidRouting,
    SEOrchestratorConfigInvalidSandbox,
    SEOrchestratorConfigInvalidStallAfter,
    SEOrchestratorConfigInvalidThrottle,
    SEOrchestratorConfigInvalidWorkflow,
)
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.exception import SEOrchestratorNotifyConfigInvalidSection
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class OrchestratorConfig(HarnessSection):
    """The ``orchestrator`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        AGENTS_MIN (ClassVar[int]): The smallest number of agents.
        PERCENT_MIN (ClassVar[int]): The smallest percentage.
        PERCENT_MAX (ClassVar[int]): The largest percentage.
        REPORT_INTERVAL_S_MIN (ClassVar[int]): The shortest report interval, in seconds.
        STALL_AFTER_S_MIN (ClassVar[int]): The shortest stall delay, in seconds.
        ROLE_PATTERN (ClassVar[str]): The regular expression of a role name, in kebab-case.
        TOOL_PATTERN (ClassVar[str]): The regular expression of a tool entry, a name with an optional prefix.
        NAME_PATTERN (ClassVar[str]): The regular expression of a workflow pack or tool name, in kebab-case.
        DEFAULT_HAND_BACK_WAIT_S (ClassVar[int]): The hand-back wait when none is written, in seconds.
        HAND_BACK_WAIT_S_MIN (ClassVar[int]): The shortest hand-back wait, in seconds.
        max_agents (int): The most agents that run at once.
        max_cpu_percent (int): The CPU load, in percent, above which no agent starts.
        max_memory_percent (int): The memory use, in percent, above which no agent starts.
        report_interval_s (int): The seconds between two progress reports.
        stall_after_s (int): The seconds without a change of the journal after which a run in which no agent works is
            stalled.
        ci_roles (Optional[List[ListEntry]]): The tools of each CI agent role, keyed by role, absent unless written.
        workflow (Optional[str]): The workflow pack the project's tickets run, default when absent.
        routing (Optional[List[TextEntry]]): The AI coding tool of each agent kind, absent unless written.
        throttle (Optional[OrchestratorThrottleConfig]): The caps on the agents of the machine, absent unless written.
        hand_back_wait_s (Optional[int]): The seconds a hand-back check waits, absent unless written.
        notify (Optional[OrchestratorNotifyConfig]): The sinks the engine tells the person through, absent unless
            written.
        credit (Optional[CreditPolicy]): The budget of each provider in the credit check, absent unless written.
        sandbox (Optional[SandboxRequirement]): Whether a writing Claude Code run needs the sandbox, absent unless
            written.
    """

    SECTION: ClassVar[str] = "orchestrator"
    AGENTS_MIN: ClassVar[int] = 1
    PERCENT_MIN: ClassVar[int] = 1
    PERCENT_MAX: ClassVar[int] = 100
    REPORT_INTERVAL_S_MIN: ClassVar[int] = 1
    STALL_AFTER_S_MIN: ClassVar[int] = 1
    ROLE_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TOOL_PATTERN: ClassVar[str] = r"[A-Za-z][A-Za-z0-9_]*(\([^()\s][^()]*\))?"
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    DEFAULT_HAND_BACK_WAIT_S: ClassVar[int] = 1200
    HAND_BACK_WAIT_S_MIN: ClassVar[int] = 1

    max_agents: int = Field(default=8, description="The most agents that run at once.")
    max_cpu_percent: int = Field(default=85, description="The CPU load, in percent, above which no agent starts.")
    max_memory_percent: int = Field(default=80, description="The memory use, in percent, above which no agent starts.")
    report_interval_s: int = Field(default=120, description="The seconds between two progress reports.")
    stall_after_s: int = Field(
        default=1200,
        description="The seconds without a change of the journal after which a run in which no agent works is stalled.",
    )
    ci_roles: Optional[List[ListEntry]] = Field(
        default=None, description="The tools of each CI agent role, absent unless written."
    )
    workflow: Optional[str] = Field(
        default=None, description="The workflow pack the project's tickets run, default when absent."
    )
    routing: Optional[List[TextEntry]] = Field(
        default=None, description="The AI coding tool of each agent kind, absent unless written."
    )
    throttle: Optional[OrchestratorThrottleConfig] = Field(
        default=None, description="The caps on the agents of the machine, absent unless written."
    )
    hand_back_wait_s: Optional[int] = Field(
        default=None, description="The seconds a hand-back check waits, absent unless written."
    )
    notify: Optional[OrchestratorNotifyConfig] = Field(
        default=None, description="The sinks the engine tells the person through, absent unless written."
    )
    credit: Optional[CreditPolicy] = Field(
        default=None, description="The budget of each provider in the credit check, absent unless written."
    )
    sandbox: Optional[SandboxRequirement] = Field(
        default=None, description="Whether a writing Claude Code run needs the sandbox, absent unless written."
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

    @field_validator("stall_after_s", mode="before")
    def validate_stall_after_s(cls, value: JsonValue) -> int:
        """Check the delay after which a quiet run is stalled.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEOrchestratorConfigInvalidStallAfter: If it is not an integer in range.
        """
        if value is None:
            return 1200
        if isinstance(value, int) and not isinstance(value, bool) and value >= OrchestratorConfig.STALL_AFTER_S_MIN:
            return value
        raise SEOrchestratorConfigInvalidStallAfter(
            f"Invalid orchestrator.stall-after-s: {value!r}.",
            "Must be an integer of at least 1.",
        )

    @field_validator("ci_roles", mode="before")
    def validate_ci_roles(cls, value: Union[JsonValue, List[ListEntry]]) -> Optional[List[ListEntry]]:
        """Check the tools of each CI agent role.

        Args:
            value (Union[JsonValue, List[ListEntry]]): The raw mapping of a role to its tools, or its entries.

        Returns:
            Optional[List[ListEntry]]: ``None`` for ``None``, else one entry per role, each tool stripped.

        Raises:
            SEOrchestratorConfigInvalidCiRoles: If it is not a non-empty mapping or list of entries of kebab-case
                roles, each given once, to non-empty lists of tool names, each optionally followed by a command
                prefix in brackets.
        """
        if value is None:
            return None
        action = (
            "Give a mapping of each kebab-case role to a list of tools, such as {worker: [Read, Bash(git status)]}."
        )
        refusal = SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles: {value!r}.", action)
        if not isinstance(value, (dict, list)) or not value:
            raise refusal
        pairs: List[Tuple[JsonValue, JsonValue]] = []
        if isinstance(value, dict):
            pairs.extend(value.items())
        else:
            for item in value:
                if isinstance(item, ListEntry):
                    pairs.append((item.key, list(item.values)))
                elif isinstance(item, dict) and set(item) == {"key", "values"}:
                    pairs.append((item["key"], item["values"]))
                else:
                    raise refusal
        roles: List[ListEntry] = []
        for role, tools in pairs:
            if not isinstance(role, str) or not re.fullmatch(OrchestratorConfig.ROLE_PATTERN, role):
                raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles role: {role!r}.", action)
            if any(entry.key == role for entry in roles):
                raise refusal
            if not isinstance(tools, list) or not tools:
                raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles tools: {tools!r}.", action)
            names: List[str] = []
            for tool in tools:
                if not isinstance(tool, str) or not re.fullmatch(OrchestratorConfig.TOOL_PATTERN, tool.strip()):
                    raise SEOrchestratorConfigInvalidCiRoles(f"Invalid orchestrator.ci-roles tool: {tool!r}.", action)
                names.append(tool.strip())
            roles.append(ListEntry(key=role, values=names))
        return roles

    @field_validator("workflow", mode="before")
    def validate_workflow(cls, value: JsonValue) -> Optional[str]:
        """Check the workflow pack of the project's tickets.

        Args:
            value (JsonValue): The raw name of the pack.

        Returns:
            Optional[str]: ``None`` for ``None``, else the name stripped.

        Raises:
            SEOrchestratorConfigInvalidWorkflow: If it is not a kebab-case name.
        """
        if value is None:
            return None
        if isinstance(value, str) and re.fullmatch(OrchestratorConfig.NAME_PATTERN, value.strip()):
            return value.strip()
        raise SEOrchestratorConfigInvalidWorkflow(
            f"Invalid orchestrator.workflow: {value!r}.",
            "Must be the kebab-case name of a workflow pack, such as default.",
        )

    @field_validator("routing", mode="before")
    def validate_routing(cls, value: Union[JsonValue, List[TextEntry]]) -> Optional[List[TextEntry]]:
        """Check the AI coding tool of each agent kind.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw mapping of an agent kind to a tool, or its entries.

        Returns:
            Optional[List[TextEntry]]: ``None`` for ``None``, else one entry per agent kind, each tool name stripped.

        Raises:
            SEOrchestratorConfigInvalidRouting: If it is not a non-empty mapping or list of entries of agent kinds,
                each given once, to kebab-case tool names.

        Notes:
            - Only the shape is checked here. The behaviour of routing, and its check against ``ai-tools``, belong
              to T5.20.
        """
        if value is None:
            return None
        action = "Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}."
        refusal = SEOrchestratorConfigInvalidRouting(f"Invalid orchestrator.routing: {value!r}.", action)
        if not isinstance(value, (dict, list)) or not value:
            raise refusal
        pairs: List[Tuple[JsonValue, JsonValue]] = []
        if isinstance(value, dict):
            pairs.extend(value.items())
        else:
            for item in value:
                if isinstance(item, TextEntry):
                    pairs.append((item.key, item.value))
                elif isinstance(item, dict) and set(item) == {"key", "value"}:
                    pairs.append((item["key"], item["value"]))
                else:
                    raise refusal
        kinds: List[str] = [kind.value for kind in AgentKind]
        routes: List[TextEntry] = []
        for kind, tool in pairs:
            if not isinstance(kind, str) or kind not in kinds:
                raise SEOrchestratorConfigInvalidRouting(f"Invalid orchestrator.routing agent kind: {kind!r}.", action)
            if any(entry.key == kind for entry in routes):
                raise refusal
            if not isinstance(tool, str) or not re.fullmatch(OrchestratorConfig.NAME_PATTERN, tool.strip()):
                raise SEOrchestratorConfigInvalidRouting(f"Invalid orchestrator.routing tool: {tool!r}.", action)
            routes.append(TextEntry(key=kind, value=tool.strip()))
        return routes

    @field_validator("throttle", mode="before")
    def validate_throttle(
        cls, value: Union[JsonValue, OrchestratorThrottleConfig]
    ) -> Union[JsonValue, OrchestratorThrottleConfig]:
        """Check that the throttle is a mapping, whose keys its own model then checks.

        Args:
            value (Union[JsonValue, OrchestratorThrottleConfig]): The raw section, or its model.

        Returns:
            Union[JsonValue, OrchestratorThrottleConfig]: The value, unchanged.

        Raises:
            SEOrchestratorConfigInvalidThrottle: If it is neither a mapping nor a throttle model.
        """
        if value is None or isinstance(value, (dict, OrchestratorThrottleConfig)):
            return value
        raise SEOrchestratorConfigInvalidThrottle(
            f"Invalid orchestrator.throttle: {value!r}.",
            "Must be a mapping, such as {max-running: 10}.",
        )

    @field_validator("hand_back_wait_s", mode="before")
    def validate_hand_back_wait_s(cls, value: JsonValue) -> Optional[int]:
        """Check the hand-back wait.

        Args:
            value (JsonValue): The raw number of seconds.

        Returns:
            Optional[int]: ``None`` for ``None``, else the value.

        Raises:
            SEOrchestratorConfigInvalidHandBackWait: If it is not an integer in range.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= OrchestratorConfig.HAND_BACK_WAIT_S_MIN:
            return value
        raise SEOrchestratorConfigInvalidHandBackWait(
            f"Invalid orchestrator.hand-back-wait-s: {value!r}.",
            "Must be an integer of at least 1.",
        )

    @field_validator("notify", mode="before")
    def validate_notify(
        cls, value: Union[JsonValue, OrchestratorNotifyConfig]
    ) -> Union[JsonValue, OrchestratorNotifyConfig]:
        """Check that the notify section is a mapping, whose keys its own model then checks.

        Args:
            value (Union[JsonValue, OrchestratorNotifyConfig]): The raw section, or its model.

        Returns:
            Union[JsonValue, OrchestratorNotifyConfig]: The value, unchanged.

        Raises:
            SEOrchestratorNotifyConfigInvalidSection: If it is neither a mapping nor a notify model.

        Notes:
            - The message names only the type, since a misplaced value may be a webhook address.
        """
        if value is None or isinstance(value, (dict, OrchestratorNotifyConfig)):
            return value
        raise SEOrchestratorNotifyConfigInvalidSection(
            f"Invalid orchestrator.notify: a {type(value).__name__} where a mapping is expected.",
            "Must be a mapping with the key sinks.",
        )

    @field_validator("credit", mode="before")
    def validate_credit(cls, value: Union[JsonValue, CreditPolicy]) -> Optional[CreditPolicy]:
        """Check the budget of each provider in the credit check.

        Args:
            value (Union[JsonValue, CreditPolicy]): The raw section, or its model.

        Returns:
            Optional[CreditPolicy]: ``None`` for ``None``, else the policy.

        Raises:
            SEOrchestratorConfigInvalidCredit: If it is neither a mapping nor a policy, or the policy refuses it.
        """
        if value is None or isinstance(value, CreditPolicy):
            return value
        action = "Must be a mapping, such as {budgets: {claude: {requests-per-minute: 10}}}."
        if not isinstance(value, dict):
            raise SEOrchestratorConfigInvalidCredit(f"Invalid orchestrator.credit: {value!r}.", action)
        try:
            return CreditPolicy.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SEOrchestratorConfigInvalidCredit(f"Invalid orchestrator.credit: {value!r}.", action) from error

    @field_validator("sandbox", mode="before")
    def validate_sandbox(cls, value: JsonValue) -> Optional[SandboxRequirement]:
        """Check whether a writing Claude Code run needs the sandbox.

        Args:
            value (JsonValue): The raw requirement.

        Returns:
            Optional[SandboxRequirement]: ``None`` for ``None``, else the requirement.

        Raises:
            SEOrchestratorConfigInvalidSandbox: If it is not ``required``.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() == SandboxRequirement.REQUIRED.value:
            return SandboxRequirement.REQUIRED
        raise SEOrchestratorConfigInvalidSandbox(
            f"Invalid orchestrator.sandbox: {value!r}.",
            "Must be required, or left out.",
        )

    @field_serializer("ci_roles")
    def serialize_ci_roles(self, ci_roles: Optional[List[ListEntry]]) -> Optional[Dict[str, List[str]]]:
        """Write ``ci-roles`` back as the mapping of each role to its tools.

        Args:
            ci_roles (Optional[List[ListEntry]]): The entries of the roles.

        Returns:
            Optional[Dict[str, List[str]]]: The tools of each role in the list's order, or ``None``.
        """
        if ci_roles is None:
            return None
        return {entry.key: list(entry.values) for entry in ci_roles}

    @field_serializer("routing")
    def serialize_routing(self, routing: Optional[List[TextEntry]]) -> Optional[Dict[str, str]]:
        """Write ``routing`` back as the mapping of each agent kind to its tool.

        Args:
            routing (Optional[List[TextEntry]]): The entries of the agent kinds.

        Returns:
            Optional[Dict[str, str]]: The tool of each agent kind in the list's order, or ``None``.
        """
        if routing is None:
            return None
        return {entry.key: entry.value for entry in routing}

    @model_serializer(mode="wrap")
    def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the section, leaving out the optional keys added after ``ci-roles`` while they are ``None``.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without the unset ``workflow``, ``routing``, ``throttle``,
                ``hand-back-wait-s``, ``notify``, ``credit`` and ``sandbox`` keys.
        """
        data = handler(self)
        omitted = ("workflow", "routing", "throttle", "hand-back-wait-s", "notify", "credit", "sandbox")
        return {key: item for key, item in data.items() if item is not None or key not in omitted}

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def effective_hand_back_wait_s(self) -> int:
        """Return the hand-back wait that applies.

        Returns:
            int: ``hand_back_wait_s``, or ``DEFAULT_HAND_BACK_WAIT_S`` while it is ``None``.

        Notes:
            - Models never log, so the wait is logged by the caller.
        """
        if self.hand_back_wait_s is None:
            return OrchestratorConfig.DEFAULT_HAND_BACK_WAIT_S
        return self.hand_back_wait_s
