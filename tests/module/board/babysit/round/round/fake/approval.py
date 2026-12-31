from __future__ import annotations

# Standard library imports
from typing import Dict, List, Sequence, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.watch.answer.answer import GateAnswer
from hscaffold.model.module.board.watch.enums import GateDecision, RoundGate
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.approval.approval import RoundApproval


class ApprovalRecorder(RoundApproval):
    """A batched question that records each call and answers as set for its gate, ``waiting`` by default."""

    def __init__(self) -> None:
        super().__init__(TerminalConsole())
        self.calls: List[Tuple[RoundGate, List[int]]] = []
        self.decisions: Dict[RoundGate, GateDecision] = {}

    def ask(self, gate: RoundGate, watches: Sequence[PullRequestWatch]) -> List[GateAnswer]:
        self.calls.append((gate, [watch.number for watch in watches]))
        decision = self.decisions.get(gate, GateDecision.WAITING)
        return [GateAnswer(number=watch.number, decision=decision) for watch in watches]
