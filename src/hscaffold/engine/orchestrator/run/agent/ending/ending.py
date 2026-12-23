from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentOutputUnreadable, SEAgentRunError
from hscaffold.model.engine.orchestrator.run.agent.enums import AgentEndCause
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class AgentEnding:
    """Tells whether an agent run ended without its result, and why.

    Attributes:
        TURN_MARKERS (ClassVar[Tuple[str, ...]]): The lower-case words of a text that says the turn limit was reached.
        CONTEXT_MARKERS (ClassVar[Tuple[str, ...]]): The lower-case words of a text that says the context ran out.
        logger (Logger): The logger of the class.

    Notes:
        - The text of an agent is never logged, and nothing is raised.
    """

    TURN_MARKERS: ClassVar[Tuple[str, ...]] = ("max turns", "max_turns", "maximum number of turns", "turn limit")
    CONTEXT_MARKERS: ClassVar[Tuple[str, ...]] = (
        "context window",
        "context length",
        "prompt is too long",
        "out of context",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the ending reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def cause_of(self, text: str) -> Optional[AgentEndCause]:
        """Read the cause of an ending in a text.

        Args:
            text (str): The text of the agent or of an error.

        Returns:
            Optional[AgentEndCause]: ``TURN_LIMIT`` for a turn marker, else ``OUT_OF_CONTEXT`` for a context
                marker, else ``None``.
        """
        lowered = text.lower()
        self.logger.debug("Reading an ending in a text of %d characters.", len(lowered))
        if any(marker in lowered for marker in self.TURN_MARKERS):
            return AgentEndCause.TURN_LIMIT
        if any(marker in lowered for marker in self.CONTEXT_MARKERS):
            return AgentEndCause.OUT_OF_CONTEXT
        return None

    def ending(self, result: Optional[AgentResult], error: Optional[SEAgentRunError] = None) -> Optional[AgentEndCause]:
        """Tell whether a run ended without its result, and why.

        Args:
            result (Optional[AgentResult]): The result of the run, ``None`` when it gave none.
            error (Optional[SEAgentRunError]): The error the run raised, if any.

        Returns:
            Optional[AgentEndCause]: The cause, or ``None`` when the run is not one to retry.

        Notes:
            - A timeout or an unavailable tool is no ending to retry.
        """
        if error is not None:
            if isinstance(error, SEAgentOutputUnreadable):
                return self.cause_of(error.cause) or AgentEndCause.NO_ANSWER
            self.logger.debug("An error of type %s is not an ending to retry.", type(error).__name__)
            return None
        if result is None:
            return AgentEndCause.NO_ANSWER
        if result.output.result is None:
            return self.cause_of(result.output.text)
        return None
