from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence, Set

# First-party imports
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.release.definition.step.step import ReleaseSteps


class ReleaseStateReader:
    """The state of each release, computed from merged work and tags, never stored (E-F6-05, BR-F6-10).

    Attributes:
        steps (ReleaseSteps): The tickets of the step of each release.
        tags (Sequence[str]): The local tag names, such as ``v1.0.0``.
        merged (Set[str]): The ticket IDs merged on the development branch.
        closed (Set[str]): The ticket IDs whose issue is closed.
        logger (Logger): The logger of the reader.
    """

    def __init__(
        self,
        steps: ReleaseSteps,
        tags: Sequence[str],
        merged: Set[str],
        closed: Set[str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the states of the releases.

        Args:
            steps (ReleaseSteps): The tickets of the step of each release.
            tags (Sequence[str]): The local tag names, such as ``v1.0.0``.
            merged (Set[str]): The ticket IDs merged on the development branch.
            closed (Set[str]): The ticket IDs whose issue is closed.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.steps = steps
        self.tags = tags
        self.merged = merged
        self.closed = closed
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _status(self, definition: ReleaseDefinition) -> ReleaseStatus:
        """Compute the state of one release.

        Args:
            definition (ReleaseDefinition): The release.

        Returns:
            ReleaseStatus: Released when its tag exists, reached when no ticket of its step holds it, else pending.

        Notes:
            - A step that holds no ticket is never reached.
        """
        if definition.tag in self.tags:
            self.logger.debug("Release %s is released: its tag exists.", definition.version)
            return ReleaseStatus(definition=definition, state=ReleaseDefinitionState.RELEASED)
        tickets = self.steps.tickets(definition.step_kind, definition.step)
        holding = [ticket for ticket in tickets if ticket not in self.merged and ticket not in self.closed]
        if tickets and not holding:
            self.logger.debug("Release %s is reached: no ticket holds its step.", definition.version)
            return ReleaseStatus(definition=definition, state=ReleaseDefinitionState.REACHED)
        self.logger.debug("Release %s is pending: %d tickets hold its step.", definition.version, len(holding))
        return ReleaseStatus(definition=definition, state=ReleaseDefinitionState.PENDING, left=holding)

    ############################
    # Publicly Exposed Methods #
    ############################

    def states(self, definitions: Sequence[ReleaseDefinition]) -> List[ReleaseStatus]:
        """Compute the state of each release.

        Args:
            definitions (Sequence[ReleaseDefinition]): The releases.

        Returns:
            List[ReleaseStatus]: One status per release, in the order given.
        """
        statuses = [self._status(definition) for definition in definitions]
        self.logger.info("Computed the state of %d releases.", len(statuses))
        return statuses
