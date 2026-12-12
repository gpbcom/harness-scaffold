from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class TicketClaim:
    """The claim on one ticket: who the tracker assigns it to and who the person is (TKT-36).

    Attributes:
        ticket (str): The ticket ID.
        issue (Optional[int]): The ticket's issue number on the tracker, None when ``.claude/github.json`` names none.
        account (Optional[str]): The login of the person's verified account, None when it cannot be verified.
        assignees (Optional[Tuple[str, ...]]): The logins assigned to the issue, in the tracker's order. ``()`` when
            nobody is assigned, None when they could not be read.
    """

    ticket: str
    issue: Optional[int]
    account: Optional[str]
    assignees: Optional[Tuple[str, ...]]

    @property
    def verified(self) -> bool:
        """Tell whether the person's account is verified.

        Returns:
            bool: True when ``account`` is a non-empty string.
        """
        return bool(self.account)

    @property
    def mine(self) -> bool:
        """Tell whether the issue is assigned to the verified account.

        Returns:
            bool: True when the account is verified and among the assignees.
        """
        return self.verified and self.assignees is not None and self.account in self.assignees

    @property
    def unassigned(self) -> bool:
        """Tell whether nobody is assigned to the issue.

        Returns:
            bool: True when ``assignees`` is empty, False when it is None.
        """
        return self.assignees == ()

    @property
    def others(self) -> Tuple[str, ...]:
        """List the assignees other than the account.

        Returns:
            Tuple[str, ...]: The other logins, in order, empty when ``assignees`` is None.
        """
        if self.assignees is None:
            return ()
        return tuple(login for login in self.assignees if login != self.account)

    @property
    def may_start(self) -> bool:
        """Tell whether the ticket may be planned or run.

        Returns:
            bool: True when the ticket has an issue and is assigned to the verified account.
        """
        return self.issue is not None and self.mine
