from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Type, Union, cast

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.explanation.answer.answer import ExplanationAnswer
from hscaffold.module.ticket.agent.agent import AnswerT, TicketAgent
from hscaffold.module.ticket.exception import SETicketAgentAnswerInvalid


class StandInExplainer(TicketAgent):
    """An explainer that answers the scripted answers in turn and keeps what it was asked.

    Attributes:
        answers (List[Union[ExplanationAnswer, SETicketAgentAnswerInvalid]]): What is left to give.
        calls (List[Tuple[AgentKind, Path, Dict[str, str]]]): The kind, template and values of each call, in order.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        root: Path,
        answers: Sequence[Union[ExplanationAnswer, SETicketAgentAnswerInvalid]],
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(root)
        self.logger = logger if logger else getLogger(__name__)
        self.answers = list(answers)
        self.calls: List[Tuple[AgentKind, Path, Dict[str, str]]] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def ask(
        self,
        config: HarnessConfig,
        kind: AgentKind,
        ticket_id: str,
        template: Path,
        values: Dict[str, str],
        answer: Type[AnswerT],
    ) -> AnswerT:
        self.calls.append((kind, template, dict(values)))
        given = self.answers.pop(0)
        if isinstance(given, SETicketAgentAnswerInvalid):
            raise given
        self.logger.debug("Answered call %d of %s.", len(self.calls), ticket_id)
        return cast(AnswerT, given)
