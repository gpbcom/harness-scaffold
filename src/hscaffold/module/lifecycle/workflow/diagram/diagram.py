from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.engine.orchestrator.pack.step.step import WorkflowStep


class WorkflowDiagram:
    """Draw the steps of a workflow pack as a Mermaid flowchart.

    Attributes:
        HEADER (ClassVar[str]): The first line of the Mermaid text.
        logger (Logger): The logger of the diagram.

    Notes:
        - It is pure: it returns text, and writes and prints nothing.
    """

    HEADER: ClassVar[str] = "flowchart TD"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the diagram.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str:
        """Build the label of one step: its name, then its kind and what it sets about its agent.

        Args:
            step (WorkflowStep): The step.
            origin (Optional[str]): The name of the pack that set the step, ``None`` to name none.

        Returns:
            str: The label, such as ``review (run-agent, reviewer, strong)``.

        Notes:
            - Runs for every event: the number of steps drawn is logged by ``draw``.
        """
        parts: List[str] = [step.kind.value]
        parts.extend(value.value for value in (step.agent_kind, step.tier, step.reasoning) if value is not None)
        if step.max_turns is not None:
            parts.append(f"{step.max_turns} turns")
        if origin is not None:
            parts.append(f"set by {origin}")
        return f"{step.name} ({', '.join(parts)})"

    def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str:
        """Draw the steps of a pack, one node per step, each linked to the next one.

        Args:
            pack (WorkflowPack): The pack to draw.
            origins (Optional[Mapping[str, str]]): The name of the pack that set each step, by step name, ``None`` to
                name none.

        Returns:
            str: The Mermaid text, with LF line ends and a final one.
        """
        lines = [self.HEADER]
        for index, step in enumerate(pack.steps, start=1):
            origin = None if origins is None else origins.get(step.name)
            lines.append(f'    s{index}["{self.label(step, origin)}"]')
        lines.extend(f"    s{index} --> s{index + 1}" for index in range(1, len(pack.steps)))
        self.logger.debug("Drew %d steps.", len(pack.steps))
        return "\n".join(lines) + "\n"
