from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.models.verification_role import VerificationRole
from bootstrap_harness.verification.models.verification_state import VerificationState


class VerificationRecords:
    """The lifecycle and the audit events of a verification record (E-F25-22, BR-F25-11).

    Attributes:
        TRANSITIONS (Dict[VerificationState, Tuple[VerificationState, ...]]): The states each state may move to.
        logger (Logger): Logger instance.

    Notes:
        Every change of state goes through ``move`` and ``TRANSITIONS``, which follow the lifecycle of E-F25-22. The
        one rule that sits on top of the table is BR-F25-27: any change to the code voids the verification, so a
        record is superseded in any state but Superseded.
    """

    TRANSITIONS: ClassVar[Dict[VerificationState, Tuple[VerificationState, ...]]] = {
        VerificationState.RUNNING: (
            VerificationState.CHECKED,
            VerificationState.CHANGES_REQUESTED,
            VerificationState.BLOCKED,
        ),
        VerificationState.BLOCKED: (VerificationState.RUNNING,),
        # Checked to Running is the guard voiding the checks of a commit whose files were edited (BR-F25-27).
        VerificationState.CHECKED: (
            VerificationState.PASSED,
            VerificationState.CHANGES_REQUESTED,
            VerificationState.RUNNING,
        ),
        VerificationState.PASSED: (VerificationState.SUPERSEDED,),
        VerificationState.CHANGES_REQUESTED: (VerificationState.SUPERSEDED,),
        VerificationState.SUPERSEDED: (),
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the records helper.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def now(self) -> str:
        """Return the current time in UTC, to the second.

        Returns:
            str: The time.
        """
        return datetime.now(UTC).isoformat(timespec="seconds")

    def items_of(self, record: JsonTypes.Object, key: str) -> List[JsonTypes.Object]:
        """Return the dictionaries held by a list field of a record.

        Args:
            record (JsonTypes.Object): The record.
            key (str): The field.

        Returns:
            List[JsonTypes.Object]: The dictionaries.
        """
        value = record.get(key)
        items = [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []
        self.logger.debug("The record holds %d items under %s.", len(items), key)
        return items

    def add_event(self, record: JsonTypes.Object, role: str, event: str, detail: str) -> None:
        """Add one audit event to a record (BR-F25-11).

        Args:
            record (JsonTypes.Object): The record.
            role (str): The role that acted.
            event (str): The event.
            detail (str): What happened.
        """
        record["events"] = [
            *self.items_of(record, "events"),
            {"event": event, "role": str(role), "at": self.now(), "detail": detail},
        ]

    def move(
        self,
        record: JsonTypes.Object,
        new_state: VerificationState,
        role: str,
        event: str,
        detail: str,
        override: bool = False,
    ) -> None:
        """Move a record to a new state when the lifecycle allows it, and record the event.

        Args:
            record (JsonTypes.Object): The record.
            new_state (VerificationState): The state to move to.
            role (str): The role that acts.
            event (str): The event.
            detail (str): What happened.
            override (bool): The BR-F25-27 rule: a change to the code supersedes a record in any state but
                Superseded.

        Raises:
            SEVerificationError: When the lifecycle does not allow the move.
        """
        current = str(record["state"])
        allowed = new_state in self.TRANSITIONS.get(VerificationState(current), ())
        voided = override and new_state == VerificationState.SUPERSEDED and current != VerificationState.SUPERSEDED
        if not allowed and not voided:
            refusal = SEVerificationError(f"A verification cannot go from {current} to {new_state.value}.")
            self.logger.error("%s", refusal)
            raise refusal
        record["state"] = new_state.value
        self.add_event(record, role, event, detail)

    def new_record(self, ticket: str, number: int, commit: str, cycle: int) -> JsonTypes.Object:
        """Return a Running record for a candidate commit, with its opening event.

        Args:
            ticket (str): The ticket ID.
            number (int): The number of the record.
            commit (str): The candidate commit.
            cycle (int): The repair cycle.

        Returns:
            JsonTypes.Object: The record.
        """
        record: JsonTypes.Object = {
            "number": number,
            "ticket": ticket,
            "candidate_commit": commit,
            "cycle": cycle,
            "checks": [],
            "signals": [],
            "verdict": None,
            "findings": [],
            "started_at": self.now(),
            "state": VerificationState.RUNNING.value,
            "refused_edits": [],
            "events": [],
        }
        self.add_event(
            record,
            VerificationRole.RELEASE_ENGINEER,
            "opened",
            f"The candidate commit {commit} was named, cycle {cycle}.",
        )
        self.logger.debug("Made the record %d of %s.", number, ticket)
        return record
