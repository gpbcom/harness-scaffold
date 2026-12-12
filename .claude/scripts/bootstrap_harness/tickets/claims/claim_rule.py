from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.tickets.claims.claim_tracker import ClaimTracker
from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim


class ClaimRule:
    """The claim rule (TKT-36, BR-F5-11, D44): who a ticket is assigned to, and the one line the person sees.

    Attributes:
        SKILL (str): The skill the person calls to confirm a claim.
        tracker (ClaimTracker): Reads and writes the assignees through ``gh``.
        logger (Logger): Logger instance.

    Notes:
        - **A ticket assigned to someone else is never taken over, none is assigned without the person's
          confirmation, and none without a verified account** (D47: ask first, stop only when nobody can be asked).
        - No method raises: a failure is logged and shown in the message.
    """

    SKILL: ClassVar[str] = "tickets-claim"

    def __init__(self, tracker: Optional[ClaimTracker] = None, logger: Optional[Logger] = None) -> None:
        """Create the claim rule.

        Args:
            tracker (Optional[ClaimTracker]): Reads and writes the tracker. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.tracker = tracker if tracker else ClaimTracker()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, main: Path, ticket: str) -> TicketClaim:
        """Read the claim on a ticket, and write nothing.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            TicketClaim: The claim.
        """
        self.logger.debug("Reading the claim on %s.", ticket)
        issue = self.tracker.issue_of(main, ticket)
        repo = self.tracker.repository(main)
        account = self.tracker.verified_account(main)
        assignees: Optional[Tuple[str, ...]] = None
        if repo is not None and issue is not None:
            assignees = self.tracker.assignees(main, repo, issue)
        else:
            self.logger.debug("No issue or repository for %s: assignees not read.", ticket)
        return TicketClaim(ticket=ticket, issue=issue, account=account, assignees=assignees)

    def claim(self, main: Path, ticket: str, confirmed: bool) -> TicketClaim:
        """Assign the ticket to the person's verified account when they confirm and nobody holds it.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            confirmed (bool): Whether the person confirmed.

        Returns:
            TicketClaim: The claim, read again after an assignment.
        """
        claim = self.read(main, ticket)
        repo = self.tracker.repository(main)
        if not confirmed:
            self.logger.debug("Claim of %s not confirmed: nothing written.", ticket)
            return claim
        if claim.issue is None or repo is None or claim.account is None or not claim.verified:
            self.logger.warning("Claim of %s refused: no issue, repository or verified account.", ticket)
            return claim
        if not claim.unassigned:
            self.logger.warning("Claim of %s refused: not unassigned.", ticket)
            return claim
        if not self.tracker.assign(main, repo, claim.issue, claim.account):
            self.logger.warning("Claim of %s failed: the write was refused.", ticket)
            return claim
        self.logger.info("Assigned %s to @%s.", ticket, claim.account)
        return self.read(main, ticket)

    def message(self, claim: TicketClaim, confirmed: bool) -> str:
        """Word the one line the person sees about a claim.

        Args:
            claim (TicketClaim): The claim.
            confirmed (bool): Whether the person confirmed.

        Returns:
            str: The message.
        """
        self.logger.debug("Wording the claim on %s.", claim.ticket)
        t = claim.ticket
        n = claim.issue
        a = claim.account
        if n is None:
            return f"❌ {t} has no issue on the tracker (.claude/github.json): nothing starts until it has one."
        if a is None:
            return (
                "❌ Your account cannot be verified (gh api user failed): "  # noqa: E501
                f"log in with gh auth login, then claim {t} again. "
                "Nothing starts, and the assignee is never read from git config."
            )
        if claim.assignees is None:
            return f"❌ The assignees of {t} (issue #{n}) cannot be read from the tracker: nothing starts."
        if claim.mine:
            return f"✅ {t} is assigned to you (@{a}) on the tracker: it may start."
        if not claim.unassigned:
            others = ", ".join("@" + other for other in claim.others)
            return (
                f"✋ {t} is assigned to {others}. "  # noqa: E501
                "Leave it to them (recommended): it is not taken over, and nothing starts. "
                "Only the assignee or the team lead reassigns it."
            )
        if not confirmed:
            return (
                f"❓ {t} will be assigned to you (@{a}). "  # noqa: E501
                f"Nothing starts until you confirm: call the {self.SKILL} skill with --ticket {t} --yes."
            )
        return f"❌ {t} could not be assigned to you (@{a}) on the tracker: nothing starts."
