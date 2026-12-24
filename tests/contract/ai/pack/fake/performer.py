from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from hscaffold.engine.orchestrator.pack.kind.performer import StepPerformer
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class StandInStepPerformer(StepPerformer):
    """Perform an agent step through an adapter, and mark every other step done.

    Attributes:
        PROMPT (ClassVar[str]): The prompt of every agent run.
        TIMEOUT_S (ClassVar[int]): The time an agent run may take, in seconds.
        adapter (AiToolAdapter): The adapter that runs the agents.
        worktree (Path): The folder the agents work in.
        results (List[Tuple[str, str]]): The name and status of each step performed, in order.
    """

    PROMPT: ClassVar[str] = "Do the work of the step."
    TIMEOUT_S: ClassVar[int] = 60

    def __init__(self, adapter: AiToolAdapter, worktree: Path) -> None:
        self.adapter = adapter
        self.worktree = worktree
        self.results: List[Tuple[str, str]] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self, step: WorkflowStep) -> None:
        if step.kind is not StepKind.RUN_AGENT:
            self.results.append((step.name, AgentStatus.DONE.value))
            return
        request = AgentRequest(
            task_id=step.name,
            tier=step.tier if step.tier is not None else AgentTier.MID,
            prompt=self.PROMPT,
            tools=list(step.tools),
            worktree=str(self.worktree),
            timeout_s=self.TIMEOUT_S,
            reasoning=step.reasoning,
            max_turns=step.max_turns,
        )
        run = AgentRunFactory(self.adapter, request).create()
        await run.execute()
        assert run.result is not None
        self.results.append((step.name, run.result.status.value))
