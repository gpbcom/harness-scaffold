from __future__ import annotations

from typing import Dict, List, Optional

from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.agent import ProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed


class StandInProposalAgent(ProposalAgent):
    """A proposal agent that answers from lists given by the test, keyed by author value, and keeps every ask."""

    def __init__(
        self,
        proposals: Optional[Dict[str, List[PanelProposal]]] = None,
        failures: Optional[Dict[str, SEFacilitationAgentFailed]] = None,
    ) -> None:
        self.proposals = proposals if proposals else {}
        self.failures = failures if failures else {}
        self.asks: List[PanelAsk] = []

    async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
        self.asks.append(ask)
        author = ask.role.value if ask.role is not None else ask.technique.value if ask.technique else ""
        if author in self.failures:
            raise self.failures[author]
        return list(self.proposals.get(author, []))
