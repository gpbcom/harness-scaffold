from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.repair.models.exceptions import SERepairEscalation
from bootstrap_harness.repair.repair_store import RepairStore
from bootstrap_harness.verification.models.verification_role import VerificationRole
from bootstrap_harness.verification.records.verification_records import VerificationRecords


class RepairEscalator:
    """The blockers written for the maintainer when the work cannot go on without a decision (BR-F25-28).

    Attributes:
        store (RepairStore): The repair state and its blockers.
        records (VerificationRecords): The audit events.
        logger (Logger): Logger instance.

    Notes:
        A Blocked verification, a third rejection and a finding that contradicts the contract go to the maintainer,
        never to a worker.
    """

    def __init__(
        self,
        store: Optional[RepairStore] = None,
        records: Optional[VerificationRecords] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the escalator.

        Args:
            store (Optional[RepairStore]): The repair state. Defaults to a new one.
            records (Optional[VerificationRecords]): The audit events. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.store = store if store else RepairStore()
        self.records = records if records else VerificationRecords()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_blocker(self, top: Path, ticket: str, blocker: JsonTypes.Object) -> JsonTypes.Object:
        """Append a blocker for the maintainer to ``blockers.json`` and record the escalation.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            blocker (JsonTypes.Object): The blocker.

        Returns:
            JsonTypes.Object: The blocker.
        """
        path = self.store.ticket_folder(top, ticket) / "blockers.json"
        held = self.store.load_json(path, {"ticket": ticket, "blockers": []})
        held["blockers"] = [*self.records.items_of(held, "blockers"), blocker]
        self.store.save_json(path, held)
        state = self.store.load_state(top, ticket)
        self.store.add_event(state, VerificationRole.RELEASE_ENGINEER, "escalated", str(blocker["reason"]))
        self.store.save_state(top, state)
        self.logger.info("Escalated %s to the maintainer.", ticket)
        return blocker

    def escalation_of(self, top: Path, ticket: str, reason: str, records: List[JsonTypes.Object]) -> SERepairEscalation:
        """Write the blocker carrying every verification, its findings and its evidence, and return it to raise.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            reason (str): Why the maintainer decides.
            records (List[JsonTypes.Object]): The verification records of the ticket.

        Returns:
            SERepairEscalation: The escalation.
        """
        self.logger.debug("Write the blocker carrying every verification.")
        folder = self.store.ticket_folder(top, ticket)
        findings: List[JsonTypes.Object] = []
        verifications: List[JsonTypes.Object] = []
        for record in records:
            number = record["number"]
            verifications.append(
                {
                    "number": number,
                    "candidate_commit": record["candidate_commit"],
                    "cycle": record["cycle"],
                    "state": record["state"],
                    "checks": record.get("checks", []),
                    "evidence": str(folder / "evidence" / str(number)),
                }
            )
            findings.extend(
                {"verification": number, **finding} for finding in self.records.items_of(record, "findings")
            )
        blocker: JsonTypes.Object = {
            "to": VerificationRole.MAINTAINER.value,
            "reason": reason,
            "at": self.records.now(),
            "verifications": verifications,
            "findings": findings,
        }
        return SERepairEscalation(self.write_blocker(top, ticket, blocker))
