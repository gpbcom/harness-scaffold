from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.module.board.claim.exception import SEClaimAccountUnverified, SEClaimPersonUnknown
from hscaffold.module.lifecycle.identity.identity import Identity


class Claimant:
    """Tell who claims a ticket, from the verified person of the identity (D44).

    Attributes:
        team (TeamConfig): The team of the project.
        identity (Identity): The identity of the user of the machine.
        logger (Logger): Logger instance.

    Notes:
        - ``git config`` is never read, and no email is logged or quoted.
    """

    def __init__(self, team: TeamConfig, identity: Identity, logger: Optional[Logger] = None) -> None:
        """Create the claimant.

        Args:
            team (TeamConfig): The team of the project.
            identity (Identity): The identity of the user of the machine.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.team = team
        self.identity = identity
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _active_ids(self) -> List[str]:
        """List the ids of the active people.

        Returns:
            List[str]: The ids, in team order.
        """
        return [person.id for person in self.team.people if person.active]

    ############################
    # Publicly Exposed Methods #
    ############################

    def receiver(self, person_id: str) -> TeamPerson:
        """Find the active person who receives a ticket.

        Args:
            person_id (str): The id of the person.

        Returns:
            TeamPerson: The active person of that id.

        Raises:
            SEClaimPersonUnknown: If no active person has that id.
        """
        person = self.team.person(person_id)
        if person is None or not person.active:
            self.logger.error("Person %s is not an active person.", person_id)
            raise SEClaimPersonUnknown(
                f"The person {person_id!r} is not an active person of team.people.",
                f"Use one of the active ids: {', '.join(self._active_ids())}.",
            )
        self.logger.debug("The receiver is the person %s.", person.id)
        return person

    def can_take_over(self, person: TeamPerson) -> bool:
        """Tell whether a person may take a ticket over.

        Args:
            person (TeamPerson): The person.

        Returns:
            bool: ``True`` when one of the person's roles has ``take_over``.
        """
        allowed = any(role.take_over is True for role in self.team.roles if role.name in person.roles)
        self.logger.debug("The person %s can take over: %s.", person.id, allowed)
        return allowed

    async def verified(self) -> Tuple[TeamPerson, ClaimVerification]:
        """Find the person who claims and how they were verified.

        Returns:
            Tuple[TeamPerson, ClaimVerification]: The person, and ``STATED`` on a self-stated host, else
                ``HOST_CREDENTIAL``.

        Raises:
            SEClaimAccountUnverified: If nobody is stated and the host gives no account.
            SEClaimPersonUnknown: If the account is of no active person.
        """
        account, person = await self.identity.resolve()
        stated = self.identity.self_stated()
        if person is not None:
            verification = ClaimVerification.STATED if stated else ClaimVerification.HOST_CREDENTIAL
            self.logger.info("The claimant is the person %s, %s.", person.id, verification.value)
            return person, verification
        if stated or account is None:
            self.logger.error("The claimant cannot be verified.")
            raise SEClaimAccountUnverified(
                "The person who claims cannot be verified.",
                "Run `hscaffold whoami --set <id>` to state who you are.",
            )
        self.logger.error("The verified account is the account of no active person.")
        raise SEClaimPersonUnknown(
            "The verified account is the account of no active person of team.people.",
            f"Ask a lead to add it. The active ids are {', '.join(self._active_ids())}.",
        )
