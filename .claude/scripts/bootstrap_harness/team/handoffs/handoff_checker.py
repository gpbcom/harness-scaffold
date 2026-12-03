from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.handoffs.handoff_fields import HandoffFields
from bootstrap_harness.team.handoffs.handoff_problems import HandoffProblems
from bootstrap_harness.team.handoffs.handoff_store import HandoffStore
from bootstrap_harness.team.handoffs.models.exceptions import SETeamHandoffError
from bootstrap_harness.team.team_record import TeamRecord


class HandoffChecker:
    """The verdict on a worker's handoff: Accepted, Refused or Blocked (BR-F25-25, BR-F25-24, BR-F25-22, UC-F25-32).

    Attributes:
        ACCEPTED (str): A sound handoff with no failed required check and no blocker.
        REFUSED (str): A handoff with a problem.
        BLOCKED (str): A sound handoff with a failed required check or a blocker.
        record (TeamRecord): The team record.
        store (HandoffStore): The handoff files.
        problems (HandoffProblems): Finds the problems of a handoff.
        fields (HandoffFields): The typed reading of a handoff.
        logger (Logger): Logger instance.

    Notes:
        **Integration takes only the handoffs this class lists as Accepted**, so nothing of a refused handoff is
        integrated.
    """

    ACCEPTED: ClassVar[str] = "Accepted"
    REFUSED: ClassVar[str] = "Refused"
    BLOCKED: ClassVar[str] = "Blocked"

    def __init__(
        self,
        record: Optional[TeamRecord] = None,
        store: Optional[HandoffStore] = None,
        problems: Optional[HandoffProblems] = None,
        fields: Optional[HandoffFields] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checker.

        Args:
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            store (Optional[HandoffStore]): The handoff files. Defaults to a new one.
            problems (Optional[HandoffProblems]): Finds the problems. Defaults to a new one.
            fields (Optional[HandoffFields]): The typed reading. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.record = record if record else TeamRecord()
        self.store = store if store else HandoffStore(self.record)
        self.problems = problems if problems else HandoffProblems(self.record)
        self.fields = fields if fields else HandoffFields()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, top: Path, ticket: str, role: str) -> JsonTypes.Object:
        """Check the latest handoff of a role, write its verdict back and return it.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.

        Returns:
            JsonTypes.Object: The ``role``, ``number``, ``state``, ``reason``, ``problems`` and ``checked_at``.

        Raises:
            SETeamHandoffError: When the role has submitted no handoff.
        """
        files = self.store.numbered(top, ticket, role)
        if not files:
            self.logger.error("The role %s has submitted no handoff.", role)
            raise SETeamHandoffError(f"The role {role} has submitted no handoff for {ticket}.")
        path = files[-1]
        handoff = self.store.read(path)
        problems = self.problems.find(top, ticket, role, handoff)
        entry = self.fields.role_entry(self.record.load_team(top, ticket), role)
        required = (self.fields.string_list(entry.get("required_checks")) or []) if entry else []
        failed = any(
            item.get("command") in required and item.get("exit_code") != 0
            for item in self.fields.listed_checks(handoff)
        )
        if problems:
            state = self.REFUSED
        elif failed or handoff["blockers"]:
            state = self.BLOCKED
        else:
            state = self.ACCEPTED
        handoff["state"] = state
        handoff["reason"] = " ".join(problems)
        handoff["problems"] = list(problems)
        handoff["checked_at"] = self.store.now()
        self.store.write(path, handoff)
        self.logger.info("The handoff of %s is %s.", role, state)
        return {
            "role": role,
            "number": handoff["number"],
            "state": state,
            "reason": handoff["reason"],
            "problems": handoff["problems"],
            "checked_at": handoff["checked_at"],
        }

    def accepted(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the latest handoff of each role of the team when it is Accepted.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The ``accepted`` list, each with its ``role``, ``number`` and ``commits``.
        """
        self.logger.debug("Return the latest handoff of each role of the team when it is Accepted.")
        roles = self.record.load_team(top, ticket).get("roles")
        listed: List[JsonTypes.Value] = []
        for role in roles if isinstance(roles, dict) else {}:
            files = self.store.numbered(top, ticket, role)
            if not files:
                continue
            handoff = self.store.read(files[-1])
            if handoff.get("state") == self.ACCEPTED:
                listed.append({"role": role, "number": handoff["number"], "commits": handoff["commits"]})
        return {"accepted": listed}
