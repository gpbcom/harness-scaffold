from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import List

# First-party imports
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal


class ProposalAgent(ABC):
    """An agent that reads the record and proposes questions.

    Notes:
        - **Its proposals stay proposals until the person chooses one** (BR-F11-03).
        - It is started through the AI coding tool adapter (REQ-T06-02).
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def propose(self, ask: PanelAsk) -> List[PanelProposal]:
        """Propose questions on one topic of the record.

        Args:
            ask (PanelAsk): The ask, holding its author (a role or a technique), the topic and the record text.

        Returns:
            List[PanelProposal]: The proposals of the ask's author on the ask's topic, possibly none.

        Raises:
            SEFacilitationAgentFailed: If the agent fails or gives no readable proposals.
        """
