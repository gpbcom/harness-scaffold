from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.model.module.board.watch.answer.answer import GateAnswer
from hscaffold.model.module.board.watch.enums import GateDecision, RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate


class RoundApproval:
    """Asks the person at a gate of the fix rounds, in one answer for all or one by one (UC-F6-09 A1, A2, A5).

    Attributes:
        PLAN_QUESTION (ClassVar[str]): The question of the plan gate.
        PUSH_QUESTION (ClassVar[str]): The question of the code review gate.
        ALL (ClassVar[str]): The answer that approves every pull request.
        NONE (ClassVar[str]): The answer that declines every pull request.
        EACH (ClassVar[str]): The answer that asks for each pull request.
        PLAN_SOURCE (ClassVar[str]): What answers the plan gate without a terminal.
        PUSH_SOURCE (ClassVar[str]): What answers the code review gate without a terminal.
        console (TerminalConsole): The console that asks and reads.
        logger (Logger): Logger of the approval.

    Notes:
        - **It never answers for the person**: without them every pull request waits (REQ-T08-04).
    """

    PLAN_QUESTION: ClassVar[str] = "Approve the fix plan of {pulls}?"
    PUSH_QUESTION: ClassVar[str] = "Approve the push of the fix of {pulls}?"
    ALL: ClassVar[str] = "all"
    NONE: ClassVar[str] = "none"
    EACH: ClassVar[str] = "one-by-one"
    PLAN_SOURCE: ClassVar[str] = "the skill tickets-approve"
    PUSH_SOURCE: ClassVar[str] = "the push line of each ticket's plan"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the approval.

        Args:
            console (TerminalConsole): The console that asks and reads.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _attended(self) -> bool:
        """Tell whether a person can answer.

        Returns:
            bool: ``False`` without a terminal or in a process started for an agent.
        """
        by_agent = bool(self.console.probe.environment.get(PushApprovalGate.AGENT_VARIABLE))
        self.logger.debug("Started for an agent: %s.", by_agent)
        return not by_agent and self.console.probe.is_interactive()

    def _name(self, watch: PullRequestWatch) -> str:
        """Name a pull request and its fix round.

        Args:
            watch (PullRequestWatch): The watched pull request.

        Returns:
            str: ``#number``, followed by the round id when there is a round.
        """
        return f"#{watch.number} ({watch.round.id})" if watch.round else f"#{watch.number}"

    def _decide(self, question: str, source: str, watches: Sequence[PullRequestWatch]) -> List[GateDecision]:
        """Put the batched question, then one question for each pull request when asked for.

        Args:
            question (str): The question of the gate, with its ``pulls`` place.
            source (str): What answers the gate without a terminal.
            watches (Sequence[PullRequestWatch]): The watched pull requests.

        Returns:
            List[GateDecision]: One decision for each pull request, in order.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer.
        """
        names = [self._name(watch) for watch in watches]
        batched = question.format(pulls=", ".join(names))
        match ChoicePrompt(self.console, batched, source, [self.ALL, self.NONE, self.EACH]).ask():
            case self.ALL:
                self.logger.debug("Every pull request is approved in one answer.")
                return [GateDecision.APPROVED] * len(names)
            case self.NONE:
                self.logger.debug("Every pull request is declined in one answer.")
                return [GateDecision.DECLINED] * len(names)
        self.logger.debug("Asking for each of the %d pull requests.", len(names))
        return [self._confirm(question.format(pulls=name), source) for name in names]

    def _confirm(self, question: str, source: str) -> GateDecision:
        """Ask about one pull request.

        Args:
            question (str): The question naming the pull request.
            source (str): What answers the gate without a terminal.

        Returns:
            GateDecision: The decision, declined for an empty line.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer.
        """
        match ConfirmPrompt(self.console, question, source, default=False).ask():
            case ConfirmAnswer.YES:
                self.logger.debug("Approved one pull request.")
                return GateDecision.APPROVED
            case ConfirmAnswer.NO:
                self.logger.debug("Declined one pull request.")
                return GateDecision.DECLINED
            case _:
                self.logger.debug("Nobody answered for one pull request.")
                return GateDecision.WAITING

    ############################
    # Publicly Exposed Methods #
    ############################

    def ask(self, gate: RoundGate, watches: Sequence[PullRequestWatch]) -> List[GateAnswer]:
        """Ask the person to approve the plans or the pushes of the fix rounds.

        Args:
            gate (RoundGate): ``RoundGate.PLAN_APPROVAL`` or ``RoundGate.CODE_REVIEW``.
            watches (Sequence[PullRequestWatch]): The pull requests whose round waits at the gate.

        Returns:
            List[GateAnswer]: One answer for each pull request, in order, waiting when nobody answers.
        """
        if not watches:
            self.logger.debug("No pull request waits at the gate.")
            return []
        decisions = [GateDecision.WAITING] * len(watches)
        match gate:
            case RoundGate.PLAN_APPROVAL:
                question, source = self.PLAN_QUESTION, self.PLAN_SOURCE
            case RoundGate.CODE_REVIEW:
                question, source = self.PUSH_QUESTION, self.PUSH_SOURCE
            case _:
                self.logger.warning("Nothing is asked at the gate %s.", gate.value)
                question, source = "", ""
        if question and self._attended():
            try:
                decisions = self._decide(question, source, watches)
            except SETerminalNonInteractiveError:
                self.logger.warning("The input ended, so every pull request waits.")
        answers = [
            GateAnswer(number=watch.number, decision=decision)
            for watch, decision in zip(watches, decisions, strict=True)
        ]
        self.logger.info("Took %d answers at the gate %s.", len(answers), gate.value)
        return answers
