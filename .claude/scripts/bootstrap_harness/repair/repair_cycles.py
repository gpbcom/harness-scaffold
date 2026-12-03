from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.repair.models.exceptions import SERepairError
from bootstrap_harness.repair.models.finding_status import FindingStatus
from bootstrap_harness.repair.repair_ownership import RepairOwnership
from bootstrap_harness.verification.records.verification_records import VerificationRecords


class RepairCycles:
    """What the roles must do in a repair cycle: its findings, their roles and what waits (BR-F25-28).

    Attributes:
        records (VerificationRecords): Reads the lists of a record.
        ownership (RepairOwnership): Finds the roles of a file.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        records: Optional[VerificationRecords] = None,
        ownership: Optional[RepairOwnership] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            records (Optional[VerificationRecords]): Reads the lists of a record. Defaults to a new one.
            ownership (Optional[RepairOwnership]): Finds the roles of a file. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.records = records if records else VerificationRecords()
        self.ownership = ownership if ownership else RepairOwnership()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def live(self, cycle: JsonTypes.Object) -> List[JsonTypes.Object]:
        """Return the findings of a cycle that are not escalated.

        Args:
            cycle (JsonTypes.Object): The cycle.

        Returns:
            List[JsonTypes.Object]: The findings.
        """
        return [
            finding
            for finding in self.records.items_of(cycle, "findings")
            if finding["status"] != FindingStatus.ESCALATED
        ]

    def assignments_of(self, cycle: JsonTypes.Object) -> Dict[str, List[str]]:
        """Return, for each role, the findings of the cycle it still has to repair.

        Args:
            cycle (JsonTypes.Object): The cycle.

        Returns:
            Dict[str, List[str]]: The finding IDs of each role.
        """
        self.logger.debug("Return, for each role, the findings of the cycle it still has to repair.")
        assignments: Dict[str, List[str]] = {}
        for finding in self.live(cycle):
            for role in self.ownership.string_list(finding.get("roles")):
                done = self.ownership.string_list(finding.get("done_roles"))
                if finding["status"] == FindingStatus.OPEN and role not in done:
                    assignments.setdefault(role, []).append(str(finding["id"]))
        return assignments

    def unowned_of(self, cycle: JsonTypes.Object) -> List[str]:
        """Return the files of the cycle's findings that no role owns.

        Args:
            cycle (JsonTypes.Object): The cycle.

        Returns:
            List[str]: The files.
        """
        self.logger.debug("Return the files of the cycle's findings that no role owns.")
        found: List[str] = []
        for finding in self.live(cycle):
            found.extend(file for file in self.ownership.string_list(finding.get("unowned")) if file not in found)
        return found

    def waiting_of(self, cycle: JsonTypes.Object) -> List[str]:
        """Return the findings that have no file and wait for ``assign``.

        Args:
            cycle (JsonTypes.Object): The cycle.

        Returns:
            List[str]: The finding IDs.
        """
        return [str(finding["id"]) for finding in self.live(cycle) if not self.ownership.files_of(finding)]

    def summary(self, cycle: JsonTypes.Object) -> JsonTypes.Object:
        """Return what the roles must do in a cycle.

        Args:
            cycle (JsonTypes.Object): The cycle.

        Returns:
            JsonTypes.Object: The ``cycle``, ``assignments``, ``unowned``, ``waiting`` and
                ``contract_change_requested``.
        """
        self.logger.debug("Return what the roles must do in a cycle.")
        unowned = self.unowned_of(cycle)
        return {
            "cycle": cycle["cycle"],
            "assignments": self.assignments_of(cycle),
            "unowned": unowned,
            "waiting": self.waiting_of(cycle),
            "contract_change_requested": bool(unowned),
        }

    def find_finding(self, cycle: JsonTypes.Object, identifier: str) -> JsonTypes.Object:
        """Return a finding of the cycle by its identifier, or refuse it.

        Args:
            cycle (JsonTypes.Object): The cycle.
            identifier (str): The finding ID.

        Returns:
            JsonTypes.Object: The finding.

        Raises:
            SERepairError: When the cycle has no such finding.
        """
        for finding in self.records.items_of(cycle, "findings"):
            if finding["id"] == identifier:
                return finding
        message = f"The finding {identifier} is not a finding of the cycle {cycle['cycle']}."
        self.logger.error(message)
        raise SERepairError(message)

    def new_cycle(self, number: int, record: JsonTypes.Object, ownership: Dict[str, List[str]]) -> JsonTypes.Object:
        """Return a cycle for a rejected record, each finding assigned to the roles that own its file.

        Args:
            number (int): The number of the cycle.
            record (JsonTypes.Object): The rejected verification record.
            ownership (Dict[str, List[str]]): The files of each role.

        Returns:
            JsonTypes.Object: The cycle.
        """
        self.logger.debug("Return a cycle for a rejected record, each finding assigned to the roles that own its file.")
        findings: List[JsonTypes.Object] = []
        for item in self.records.items_of(record, "findings"):
            finding: JsonTypes.Object = {
                "id": item["id"],
                "file": item.get("file"),
                "line": item.get("line"),
                "source": item.get("source"),
                "consequence": item.get("consequence"),
                "correction": item.get("correction"),
                "status": FindingStatus.OPEN.value,
                "done_roles": [],
                "refusals": [],
            }
            self.ownership.assign_roles(finding, ownership)
            findings.append(finding)
        return {"cycle": number, "verification": record["number"], "started": False, "findings": findings}
