from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.exception import (
    SEWorkflowPackDuplicateStep,
    SEWorkflowPackInvalidEngine,
    SEWorkflowPackInvalidName,
    SEWorkflowPackInvalidSteps,
    SEWorkflowPackInvalidVersion,
    SEWorkflowPackRemovesControl,
)
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTool
from hscaffold.model.extension.registry.source.range.exception import SEInvalidEngineRangeException
from hscaffold.model.extension.registry.source.range.range import EngineRange


class WorkflowPack(BaseModel):
    """A versioned workflow pack, data that names no provider, tool or model (D43, REQ-T06-14).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes the keys in
            kebab-case (D38).
        NAME_PATTERN (ClassVar[str]): The regular expression a name matches in full.
        VERSION_PATTERN (ClassVar[str]): The regular expression a version matches in full.
        UNGATED_KINDS (ClassVar[Tuple[AgentKind, ...]]): The agent kinds whose steps need no gate after them,
            unless they take a write tool.
        WRITE_TOOLS (ClassVar[Tuple[AgentTool, ...]]): The tools that can change the files of the project.
        READ_ONLY_CONTROLS (ClassVar[Dict[AgentKind, str]]): The agent kinds that take no write tool, each with the
            control a write tool would remove.
        name (str): The pack's name, in kebab-case.
        version (str): The pack's version, dotted numbers.
        engine (str): The range of engine versions the pack runs on.
        steps (List[WorkflowStep]): The steps, in the order they run.

    Notes:
        - No key turns a control of the person off (BR-F5-12): unknown keys are refused.
        - The order of the steps holds the controls, so that a pack may add checks but never remove one.
        - No two steps share a name.
        - **One commit per ticket:** the last step is the one and only ``commit-and-publish`` step.
        - **The person's code review:** the step before the last is ``stop-for-person``.
        - **Read-only agents:** a step of an agent in ``READ_ONLY_CONTROLS`` takes none of the ``WRITE_TOOLS``.
        - A work step is an ``integrate-handoffs`` or ``run-command`` step, or a ``run-agent`` step of any agent but
          the planner.
        - **The plan's approval:** a ``stop-for-person`` step comes after the last step of the planner and before the
          first work step.
        - **The start rule:** a ``run-gate`` step comes before the first work step.
        - **The project's checks:** a ``run-gate`` step comes between the last work step and the person's code
          review. A ``run-agent`` step of an agent in ``UNGATED_KINDS`` with no write tool needs none after it, as
          the shipped ``default`` pack reviews and explains the work after its last gate.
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
    VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"
    UNGATED_KINDS: ClassVar[Tuple[AgentKind, ...]] = (AgentKind.PLANNER, AgentKind.REVIEWER, AgentKind.EXPLAINER)
    WRITE_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)
    READ_ONLY_CONTROLS: ClassVar[Dict[AgentKind, str]] = {
        AgentKind.PLANNER: "the plan's approval",
        AgentKind.REVIEWER: "the project's checks",
    }

    name: str = Field(description="The pack's name, in kebab-case.")
    version: str = Field(description="The pack's version, dotted numbers.")
    engine: str = Field(description="The range of engine versions the pack runs on, such as >=0.4,<0.6.")
    steps: List[WorkflowStep] = Field(description="The steps, in the order they run.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEWorkflowPackInvalidName: If the value is not valid.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.NAME_PATTERN, value.strip()):
            raise SEWorkflowPackInvalidName(f"Invalid name: {value!r}.", "Must be a kebab-case name.")
        return value.strip()

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that the version is a string of dotted numbers.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The stripped version.

        Raises:
            SEWorkflowPackInvalidVersion: If the value is not valid.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.VERSION_PATTERN, value.strip()):
            raise SEWorkflowPackInvalidVersion(
                f"Invalid version: {value!r}.", "Must be a string of dotted numbers, as in 1.2."
            )
        return value.strip()

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> str:
        """Check that the engine range is one ``EngineRange`` reads.

        Args:
            value (JsonValue): The raw range.

        Returns:
            str: The normalised range.

        Raises:
            SEWorkflowPackInvalidEngine: If the value is not valid.
        """
        action = "Must be clauses joined by commas, each an operator and a dotted numeric version, as in >=0.4,<0.6."
        if not isinstance(value, str):
            raise SEWorkflowPackInvalidEngine(f"Invalid engine: {value!r}.", action)
        try:
            return EngineRange(text=value).text
        except SEInvalidEngineRangeException as error:
            raise SEWorkflowPackInvalidEngine(f"Invalid engine: {value!r}.", action) from error

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> JsonValue:
        """Check that the steps are a non-empty list.

        Args:
            value (JsonValue): The raw steps.

        Returns:
            JsonValue: The steps, each validated next as a ``WorkflowStep``.

        Raises:
            SEWorkflowPackInvalidSteps: If the value is not a non-empty list.
        """
        if not isinstance(value, list) or not value:
            raise SEWorkflowPackInvalidSteps(f"Invalid steps: {value!r}.", "Must be a non-empty list of steps.")
        return value

    @model_validator(mode="after")
    def validate_pack(self) -> WorkflowPack:  # noqa: N804
        """Check that the names are unique and that the steps keep every control.

        Returns:
            WorkflowPack: The pack.

        Raises:
            SEWorkflowPackDuplicateStep: If two steps share a name.
            SEWorkflowPackRemovesControl: If the steps would remove a control of the person.
        """
        names = [step.name for step in self.steps]
        for name in names:
            if names.count(name) > 1:
                raise SEWorkflowPackDuplicateStep(f"Duplicate step: {name!r}.", "Must give each step its own name.")
        kinds = self.kinds()
        if kinds[-1] is not StepKind.COMMIT_AND_PUBLISH or kinds.count(StepKind.COMMIT_AND_PUBLISH) != 1:
            raise SEWorkflowPackRemovesControl(
                f"The pack {self.name!r} removes one commit per ticket.",
                f"Must end with the one and only {StepKind.COMMIT_AND_PUBLISH.value} step.",
            )
        if len(kinds) < 2 or kinds[-2] is not StepKind.STOP_FOR_PERSON:
            raise SEWorkflowPackRemovesControl(
                f"The pack {self.name!r} removes the person's code review.",
                f"Must put a {StepKind.STOP_FOR_PERSON.value} step right before the last step.",
            )
        for step in self.steps:
            if step.agent_kind in self.READ_ONLY_CONTROLS and set(step.tools).intersection(self.WRITE_TOOLS):
                writes = ", ".join(tool.value for tool in self.WRITE_TOOLS)
                raise SEWorkflowPackRemovesControl(
                    f"The pack {self.name!r} removes {self.READ_ONLY_CONTROLS[step.agent_kind]}.",
                    f"Must give the step {step.name!r} none of the tools {writes}.",
                )
        work = [
            index
            for index, step in enumerate(self.steps)
            if step.kind in (StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_COMMAND)
            or (step.kind is StepKind.RUN_AGENT and step.agent_kind is not AgentKind.PLANNER)
        ]
        plans = [index for index, step in enumerate(self.steps) if step.agent_kind is AgentKind.PLANNER]
        planned = plans[-1] if plans else -1
        if work and StepKind.STOP_FOR_PERSON not in kinds[planned + 1 : work[0]]:
            raise SEWorkflowPackRemovesControl(
                f"The pack {self.name!r} removes the plan's approval.",
                f"Must put a {StepKind.STOP_FOR_PERSON.value} step between the plan and the step {names[work[0]]!r}.",
            )
        if work and StepKind.RUN_GATE not in kinds[: work[0]]:
            raise SEWorkflowPackRemovesControl(
                f"The pack {self.name!r} removes the start rule.",
                f"Must put a {StepKind.RUN_GATE.value} step before the step {names[work[0]]!r}.",
            )
        changes = [
            index
            for index in work
            if self.steps[index].agent_kind not in self.UNGATED_KINDS
            or set(self.steps[index].tools).intersection(self.WRITE_TOOLS)
        ]
        last = changes[-1] if changes else -1
        if StepKind.RUN_GATE not in kinds[last + 1 : -2]:
            raise SEWorkflowPackRemovesControl(
                f"The pack {self.name!r} removes the project's checks.",
                f"Must put a {StepKind.RUN_GATE.value} step between the last work step and the person's code review.",
            )
        return self

    def engine_range(self) -> EngineRange:
        """Read the engine range of the pack.

        Returns:
            EngineRange: The range.
        """
        return EngineRange(text=self.engine)

    def kinds(self) -> List[StepKind]:
        """Give the kind of each step.

        Returns:
            List[StepKind]: The kinds, in step order.
        """
        return [step.kind for step in self.steps]
