from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Set, Tuple, Union

# First-party imports
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.enums import PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.module.setup.interview.facilitation.agent.agent import ProposalAgent
from hscaffold.module.setup.interview.facilitation.exception import SEFacilitationAgentFailed


class InterviewPanel:
    """The panel of role agents, each reading the record alone.

    Attributes:
        ROLES (ClassVar[Tuple[PanelRole, ...]]): The five roles of the panel, in order.
        agent (ProposalAgent): The agent that answers each ask.
        logger (Logger): The logger of the panel.

    Notes:
        - No ask holds another role's proposals (UC-F11-08, steps 2 to 4).
        - **Neither the record text nor a proposal's text is ever logged.**
    """

    ROLES: ClassVar[Tuple[PanelRole, ...]] = (
        PanelRole.ANALYST,
        PanelRole.PRODUCT_MANAGER,
        PanelRole.UX_DESIGNER,
        PanelRole.ARCHITECT,
        PanelRole.PRODUCT_OWNER,
    )

    def __init__(self, agent: ProposalAgent, logger: Optional[Logger] = None) -> None:
        """Create the panel.

        Args:
            agent (ProposalAgent): The agent that answers each ask.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.agent = agent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _distinct_roles(self, roles: Optional[Sequence[PanelRole]]) -> List[PanelRole]:
        """List the roles to ask, each once, in the order given.

        Args:
            roles (Optional[Sequence[PanelRole]]): The roles chosen, or ``None`` for every role.

        Returns:
            List[PanelRole]: The roles to ask.
        """
        chosen = self.ROLES if roles is None else roles
        distinct: List[PanelRole] = []
        for role in chosen:
            if role not in distinct:
                distinct.append(role)
        self.logger.debug("The panel asks %d roles.", len(distinct))
        return distinct

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, found: Sequence[Sequence[PanelProposal]]) -> List[PanelProposal]:
        """Merge the proposals in order, dropping a question already proposed.

        Args:
            found (Sequence[Sequence[PanelProposal]]): The proposals of each author, in order.

        Returns:
            List[PanelProposal]: The proposals in order, the first author of a question kept.
        """
        seen: Set[str] = set()
        merged: List[PanelProposal] = []
        for proposals in found:
            for proposal in proposals:
                key = " ".join(proposal.question.casefold().split())
                if key in seen:
                    continue
                seen.add(key)
                merged.append(proposal)
        self.logger.debug("Merged the proposals into %d.", len(merged))
        return merged

    async def read(
        self,
        record_text: str,
        topic_id: str,
        roles: Optional[Sequence[PanelRole]] = None,
    ) -> List[PanelProposal]:
        """Ask every role to read the record alone and propose.

        Args:
            record_text (str): The text of the interview record.
            topic_id (str): The topic to propose questions on.
            roles (Optional[Sequence[PanelRole]]): The roles to ask, or ``None`` for the five roles.

        Returns:
            List[PanelProposal]: The merged proposals, in role order.

        Raises:
            SEFacilitationAgentFailed: The error of the first failing role, once every ask has ended.
        """
        asked = self._distinct_roles(roles)
        asks = [PanelAsk(role=role, topic_id=topic_id, record_text=record_text) for role in asked]
        results: List[Union[List[PanelProposal], BaseException]] = list(
            await asyncio.gather(*(self.agent.propose(ask) for ask in asks), return_exceptions=True)
        )
        found: List[Sequence[PanelProposal]] = []
        for role, result in zip(asked, results, strict=True):
            if isinstance(result, SEFacilitationAgentFailed):
                self.logger.error("The agent of role %s failed.", role.value)
                raise result
            if isinstance(result, BaseException):
                self.logger.error("The agent of role %s raised %s.", role.value, type(result).__name__)
                raise result
            found.append(result)
        merged = self.merge(found)
        self.logger.info("The panel of %d roles proposed %d questions.", len(asked), len(merged))
        return merged
