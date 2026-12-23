from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
    model_validator,
)

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens, StepKind
from hscaffold.model.engine.orchestrator.pack.step.exception import (
    SEWorkflowStepFieldMisplaced,
    SEWorkflowStepInvalidAgentKind,
    SEWorkflowStepInvalidCapabilities,
    SEWorkflowStepInvalidKind,
    SEWorkflowStepInvalidLenses,
    SEWorkflowStepInvalidMaxAgents,
    SEWorkflowStepInvalidMaxTurns,
    SEWorkflowStepInvalidName,
    SEWorkflowStepInvalidReasoning,
    SEWorkflowStepInvalidRounds,
    SEWorkflowStepInvalidTestsFirst,
    SEWorkflowStepInvalidTier,
    SEWorkflowStepInvalidTimeout,
    SEWorkflowStepInvalidTools,
)
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class WorkflowStep(BaseModel):
    """One step of a workflow pack, provider-neutral (D43).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes the keys in
            kebab-case (D38).
        NAME_PATTERN (ClassVar[str]): The regular expression a name matches in full.
        TURNS_MIN (ClassVar[int]): The smallest ``max_turns``.
        AGENTS_MIN (ClassVar[int]): The smallest ``max_agents``.
        ROUNDS_MIN (ClassVar[int]): The smallest number of rounds.
        TIMEOUT_S_MIN (ClassVar[int]): The smallest timeout, in seconds.
        AGENT_FIELDS (ClassVar[Tuple[str, ...]]): The fields only a step that runs an agent may set.
        name (str): The step's name, in kebab-case.
        kind (StepKind): What the step does.
        agent_kind (Optional[AgentKind]): The kind of agent it runs.
        tier (Optional[AgentTier]): The capability tier asked for.
        reasoning (Optional[ReasoningLevel]): The level of reasoning asked for.
        max_turns (Optional[int]): The turn limit of one agent run.
        max_agents (Optional[int]): The largest number of agents at once.
        rounds (Optional[int]): The number of rounds.
        timeout_s (Optional[int]): The time limit, in seconds.
        tests_first (bool): Whether the tests are written before the code.
        tools (List[AgentTool]): The tools the agent may use.
        capabilities (List[AdapterCapability]): What the AI tool must offer.
        lenses (List[ReviewLens]): The review lenses the step runs, the specifications lens alone when empty.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TURNS_MIN: ClassVar[int] = 1
    AGENTS_MIN: ClassVar[int] = 1
    ROUNDS_MIN: ClassVar[int] = 0
    TIMEOUT_S_MIN: ClassVar[int] = 1
    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = (
        "agent_kind",
        "tier",
        "reasoning",
        "max_turns",
        "max_agents",
        "tests_first",
        "tools",
        "capabilities",
    )

    name: str = Field(description="The step's name, in kebab-case.")
    kind: StepKind = Field(description="What the step does.")
    agent_kind: Optional[AgentKind] = Field(default=None, description="The kind of agent it runs.")
    tier: Optional[AgentTier] = Field(default=None, description="The capability tier asked for.")
    reasoning: Optional[ReasoningLevel] = Field(default=None, description="The level of reasoning asked for.")
    max_turns: Optional[int] = Field(default=None, description="The turn limit of one agent run.")
    max_agents: Optional[int] = Field(default=None, description="The largest number of agents at once.")
    rounds: Optional[int] = Field(default=None, description="The number of rounds.")
    timeout_s: Optional[int] = Field(default=None, description="The time limit, in seconds.")
    tests_first: bool = Field(default=False, description="Whether the tests are written before the code.")
    tools: List[AgentTool] = Field(default_factory=list, description="The tools the agent may use.")
    capabilities: List[AdapterCapability] = Field(default_factory=list, description="What the AI tool must offer.")
    lenses: List[ReviewLens] = Field(
        default_factory=list, description="The review lenses the step runs, the specifications lens alone when empty."
    )

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEWorkflowStepInvalidName: If the value is not valid.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SEWorkflowStepInvalidName(f"Invalid name: {value!r}.", "Must be a kebab-case name.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> StepKind:
        """Check that the kind is one the engine knows.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            StepKind: The kind.

        Raises:
            SEWorkflowStepInvalidKind: If the value is not valid.
        """
        if not isinstance(value, str) or value not in [item.value for item in StepKind]:
            allowed = ", ".join(item.value for item in StepKind)
            raise SEWorkflowStepInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {allowed}.")
        return StepKind(value)

    @field_validator("agent_kind", mode="before")
    def validate_agent_kind(cls, value: JsonValue) -> Optional[AgentKind]:
        """Check that the agent kind is a known one or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[AgentKind]: The member, or None.

        Raises:
            SEWorkflowStepInvalidAgentKind: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or value not in [item.value for item in AgentKind]:
            allowed = ", ".join(item.value for item in AgentKind)
            raise SEWorkflowStepInvalidAgentKind(f"Invalid agent-kind: {value!r}.", f"Must be one of {allowed}.")
        return AgentKind(value)

    @field_validator("tier", mode="before")
    def validate_tier(cls, value: JsonValue) -> Optional[AgentTier]:
        """Check that the tier is a known one or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[AgentTier]: The member, or None.

        Raises:
            SEWorkflowStepInvalidTier: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or value not in [item.value for item in AgentTier]:
            allowed = ", ".join(item.value for item in AgentTier)
            raise SEWorkflowStepInvalidTier(f"Invalid tier: {value!r}.", f"Must be one of {allowed}.")
        return AgentTier(value)

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: JsonValue) -> Optional[ReasoningLevel]:
        """Check that the reasoning level is a known one or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[ReasoningLevel]: The member, or None.

        Raises:
            SEWorkflowStepInvalidReasoning: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or value not in [item.value for item in ReasoningLevel]:
            allowed = ", ".join(item.value for item in ReasoningLevel)
            raise SEWorkflowStepInvalidReasoning(f"Invalid reasoning: {value!r}.", f"Must be one of {allowed}.")
        return ReasoningLevel(value)

    @field_validator("max_turns", mode="before")
    def validate_max_turns(cls, value: JsonValue) -> Optional[int]:
        """Check that the turn limit is an integer of at least ``TURNS_MIN`` or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or None.

        Raises:
            SEWorkflowStepInvalidMaxTurns: If the value is not valid.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TURNS_MIN:
            raise SEWorkflowStepInvalidMaxTurns(
                f"Invalid max-turns: {value!r}.", f"Must be an integer of at least {cls.TURNS_MIN}."
            )
        return value

    @field_validator("max_agents", mode="before")
    def validate_max_agents(cls, value: JsonValue) -> Optional[int]:
        """Check that the agent limit is an integer of at least ``AGENTS_MIN`` or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or None.

        Raises:
            SEWorkflowStepInvalidMaxAgents: If the value is not valid.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.AGENTS_MIN:
            raise SEWorkflowStepInvalidMaxAgents(
                f"Invalid max-agents: {value!r}.", f"Must be an integer of at least {cls.AGENTS_MIN}."
            )
        return value

    @field_validator("rounds", mode="before")
    def validate_rounds(cls, value: JsonValue) -> Optional[int]:
        """Check that the number of rounds is an integer of at least ``ROUNDS_MIN`` or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or None.

        Raises:
            SEWorkflowStepInvalidRounds: If the value is not valid.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ROUNDS_MIN:
            raise SEWorkflowStepInvalidRounds(
                f"Invalid rounds: {value!r}.", f"Must be an integer of at least {cls.ROUNDS_MIN}."
            )
        return value

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> Optional[int]:
        """Check that the timeout is an integer of at least ``TIMEOUT_S_MIN`` or None.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or None.

        Raises:
            SEWorkflowStepInvalidTimeout: If the value is not valid.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TIMEOUT_S_MIN:
            raise SEWorkflowStepInvalidTimeout(
                f"Invalid timeout-s: {value!r}.", f"Must be an integer of at least {cls.TIMEOUT_S_MIN}."
            )
        return value

    @field_validator("tests_first", mode="before")
    def validate_tests_first(cls, value: JsonValue) -> bool:
        """Check that the tests-first mark is a boolean or None.

        Args:
            value (JsonValue): The raw mark.

        Returns:
            bool: The mark, False if None.

        Raises:
            SEWorkflowStepInvalidTestsFirst: If the value is not valid.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEWorkflowStepInvalidTestsFirst(f"Invalid tests-first: {value!r}.", "Must be true or false.")
        return value

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> List[AgentTool]:
        """Check that the tools are a list of known ones, each given once.

        Args:
            value (JsonValue): The raw tools.

        Returns:
            List[AgentTool]: The members, empty if None.

        Raises:
            SEWorkflowStepInvalidTools: If the value is not valid.
        """
        if value is None:
            return []
        allowed = [item.value for item in AgentTool]
        if (
            not isinstance(value, list)
            or not all(isinstance(item, str) and item in allowed for item in value)
            or len(set(map(str, value))) != len(value)
        ):
            raise SEWorkflowStepInvalidTools(
                f"Invalid tools: {value!r}.", f"Must be a list of distinct values among {', '.join(allowed)}."
            )
        return [AgentTool(str(item)) for item in value]

    @field_validator("capabilities", mode="before")
    def validate_capabilities(cls, value: JsonValue) -> List[AdapterCapability]:
        """Check that the capabilities are a list of known ones, each given once.

        Args:
            value (JsonValue): The raw capabilities.

        Returns:
            List[AdapterCapability]: The members, empty if None.

        Raises:
            SEWorkflowStepInvalidCapabilities: If the value is not valid.
        """
        if value is None:
            return []
        allowed = [item.value for item in AdapterCapability]
        if (
            not isinstance(value, list)
            or not all(isinstance(item, str) and item in allowed for item in value)
            or len(set(map(str, value))) != len(value)
        ):
            raise SEWorkflowStepInvalidCapabilities(
                f"Invalid capabilities: {value!r}.", f"Must be a list of distinct values among {', '.join(allowed)}."
            )
        return [AdapterCapability(str(item)) for item in value]

    @field_validator("lenses", mode="before")
    def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]:
        """Check that the lenses are a list of known ones, each given once.

        Args:
            value (JsonValue): The raw lenses.

        Returns:
            List[ReviewLens]: The members in the given order, empty if None.

        Raises:
            SEWorkflowStepInvalidLenses: If the value is not valid.
        """
        if value is None:
            return []
        allowed = [item.value for item in ReviewLens]
        if (
            not isinstance(value, list)
            or not all(isinstance(item, str) and item in allowed for item in value)
            or len(set(map(str, value))) != len(value)
        ):
            raise SEWorkflowStepInvalidLenses(
                f"Invalid lenses: {value!r}.", f"Must be a list of distinct values among {', '.join(allowed)}."
            )
        return [ReviewLens(str(item)) for item in value]

    @model_validator(mode="after")
    def validate_step(self) -> WorkflowStep:  # noqa: N804
        """Check that only a step that runs an agent sets the fields of an agent, and only a reviewer sets lenses.

        Returns:
            WorkflowStep: The step.

        Raises:
            SEWorkflowStepFieldMisplaced: If a step of another kind sets one of ``AGENT_FIELDS``, or a step that
                runs no reviewer agent sets ``lenses``.

        Notes:
            - Every default of ``AGENT_FIELDS`` is falsy and no other valid value is, so a set field is a truthy one.
        """
        if self.kind is not StepKind.RUN_AGENT:
            for field in self.AGENT_FIELDS:
                if getattr(self, field):
                    key = field.replace("_", "-")
                    raise SEWorkflowStepFieldMisplaced(
                        f"Misplaced {key}: the step {self.name!r} is of kind {self.kind.value}.",
                        f"Must remove {key}, or make the kind {StepKind.RUN_AGENT.value}.",
                    )
        if self.lenses and (self.kind is not StepKind.RUN_AGENT or self.agent_kind is not AgentKind.REVIEWER):
            raise SEWorkflowStepFieldMisplaced(
                f"Misplaced lenses: the step {self.name!r} runs no reviewer agent.",
                f"Must remove lenses, or make the kind {StepKind.RUN_AGENT.value} "
                f"and the agent-kind {AgentKind.REVIEWER.value}.",
            )
        return self

    @model_serializer(mode="wrap")
    def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the step, leaving out the ``lenses`` key while it holds no lens.

        Args:
            handler (Callable): The default serialiser of the model.

        Returns:
            Dict[str, JsonValue]: The dumped step.
        """
        data: Dict[str, JsonValue] = handler(self)
        if not self.lenses:
            data.pop("lenses", None)
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def review_lenses(self) -> List[ReviewLens]:
        """Return the lenses a review of this step runs (D47).

        Returns:
            List[ReviewLens]: The step's lenses, or the specifications lens alone when it has none.
        """
        return list(self.lenses) or [ReviewLens.SPECIFICATIONS]
