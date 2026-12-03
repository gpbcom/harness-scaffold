from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import List

# First-party imports
from bootstrap_harness.checks.ticket_checks import TicketChecks


class CodeCheck(ABC):
    """One kind of check of a ticket's code: the tools of ``AGENT.md`` for a part of the repository, or a job of CI.

    Notes:
        Every kind has ``apply``, so every kind subclasses this class (``AGENT.md``, "File shape"). A kind that does
        not apply to the change records why with ``TicketChecks.skip``, so that the verdict says it.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def apply(self, checks: TicketChecks, changed: List[str]) -> None:
        """Run the checks of this kind that the change calls for, and record their results in ``checks``.

        Args:
            checks (TicketChecks): The checks of the ticket.
            changed (List[str]): The files the ticket changed.
        """
