from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.repair.models.exceptions import SERepairError
from bootstrap_harness.repair.models.finding_status import FindingStatus
from bootstrap_harness.repair.repair_cycles import RepairCycles
from bootstrap_harness.repair.repair_escalator import RepairEscalator
from bootstrap_harness.repair.repair_ownership import RepairOwnership
from bootstrap_harness.repair.repair_store import RepairStore
from bootstrap_harness.verification.checks.weakening_finder import WeakeningFinder
from bootstrap_harness.verification.models.verification_role import VerificationRole
from bootstrap_harness.verification.models.verification_state import VerificationState
from bootstrap_harness.verification.records.verification_records import VerificationRecords
from bootstrap_harness.verification.storage.verification_contract import VerificationContract
from bootstrap_harness.verification.storage.verification_git import VerificationGit
from bootstrap_harness.verification.storage.verification_store import VerificationStore


class RepairActions:
    """What each command does to the repair of a rejected candidate commit, in at most two cycles (BR-F25-28).

    Attributes:
        MAX_REPAIR_CYCLES (int): The most repair cycles of one ticket.
        git (VerificationGit): Asks git.
        verification (VerificationStore): The verification records, only read.
        contract (VerificationContract): The work contract.
        records (VerificationRecords): The lists and the clock of a record.
        store (RepairStore): The repair state.
        ownership (RepairOwnership): Finds the roles of a file.
        cycles (RepairCycles): What the roles must do in a cycle.
        escalator (RepairEscalator): Writes the blockers for the maintainer.
        weakening (WeakeningFinder): Finds the tests a hand-off weakens.
        logger (Logger): Logger instance.

    Notes:
        The repair of a rejected candidate commit of an agent team's run (UC-F25-35, BR-F25-28, BR-F25-23, D567). A
        rejected verification opens at most ``MAX_REPAIR_CYCLES`` repair cycles. Each finding goes to the role that owns
        its file in the work contract, and a finding that no role owns asks for a new contract version.

        **A Blocked verification, a third rejection and a finding that contradicts the contract go to the
        maintainer**, by raising ``SERepairEscalation``, never to a worker.
    """

    MAX_REPAIR_CYCLES: ClassVar[int] = 2

    def __init__(
        self,
        git: Optional[VerificationGit] = None,
        verification: Optional[VerificationStore] = None,
        contract: Optional[VerificationContract] = None,
        records: Optional[VerificationRecords] = None,
        store: Optional[RepairStore] = None,
        ownership: Optional[RepairOwnership] = None,
        cycles: Optional[RepairCycles] = None,
        escalator: Optional[RepairEscalator] = None,
        weakening: Optional[WeakeningFinder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the actions.

        Args:
            git (Optional[VerificationGit]): Asks git. Defaults to a new one.
            verification (Optional[VerificationStore]): The verification records. Defaults to a new one.
            contract (Optional[VerificationContract]): The work contract. Defaults to a new one.
            records (Optional[VerificationRecords]): The lists and the clock. Defaults to a new one.
            store (Optional[RepairStore]): The repair state. Defaults to a new one.
            ownership (Optional[RepairOwnership]): Finds the roles of a file. Defaults to a new one.
            cycles (Optional[RepairCycles]): The cycle reader. Defaults to a new one.
            escalator (Optional[RepairEscalator]): Writes the blockers. Defaults to a new one.
            weakening (Optional[WeakeningFinder]): Finds weakened tests. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else VerificationGit()
        self.verification = verification if verification else VerificationStore(self.git)
        self.contract = contract if contract else VerificationContract(self.git)
        self.records = records if records else VerificationRecords()
        self.store = store if store else RepairStore(self.verification, self.records)
        self.ownership = ownership if ownership else RepairOwnership()
        self.cycles = cycles if cycles else RepairCycles(self.records, self.ownership)
        self.escalator = escalator if escalator else RepairEscalator(self.store, self.records)
        self.weakening = weakening if weakening else WeakeningFinder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def open_cycle(self, top: Path, ticket: str, contract_path: str) -> JsonTypes.Object:
        """Open the next repair cycle of the rejected candidate, or escalate to the maintainer (BR-F25-28).

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            contract_path (str): The work contract file.

        Returns:
            JsonTypes.Object: What the roles must do in the cycle.

        Raises:
            SERepairEscalation: When the verification is Blocked or the cycles are used.
            SERepairError: When the candidate is not rejected or the contract is not Approved.
        """
        latest = self.verification.latest(top, ticket)
        if latest is None:
            message = f"The ticket {ticket} has no verification."
            self.logger.error("%s", message)
            raise SERepairError(message)
        records = self.verification.load_all(top, ticket)
        if latest["state"] == VerificationState.BLOCKED:
            reason = "The verification is Blocked, so the maintainer decides. No repair cycle is used."
            self.logger.error("Escalated the repair of %s to the maintainer.", ticket)
            raise self.escalator.escalation_of(top, ticket, reason, records)
        if latest["state"] != VerificationState.CHANGES_REQUESTED:
            message = f"Only a rejected candidate is repaired, and this verification is {latest['state']}."
            self.logger.error("%s", message)
            raise SERepairError(message)
        state = self.store.load_state(top, ticket)
        cycles = self.records.items_of(state, "cycles")
        if cycles and cycles[-1]["verification"] == latest["number"]:
            return self.cycles.summary(cycles[-1])
        number = max(len(cycles), int(str(state.get("cycle", 0)))) + 1
        if number > self.MAX_REPAIR_CYCLES:
            reason = (
                f"The candidate was rejected after {self.MAX_REPAIR_CYCLES} repair cycles, so the maintainer decides."
            )
            self.logger.error("Escalated the repair of %s to the maintainer.", ticket)
            raise self.escalator.escalation_of(top, ticket, reason, records)
        contract = self.contract.load_contract(Path(contract_path))
        if contract["state"] != VerificationContract.APPROVED:
            message = f"The contract is {contract['state']}, and only an Approved contract assigns findings."
            self.logger.error("%s", message)
            raise SERepairError(message)
        state["cycle"] = number
        state["contract_version"] = contract["version"]
        state["file_ownership"] = contract["file_ownership"]
        cycle = self.cycles.new_cycle(number, latest, self.ownership.ownership_of(state))
        state["cycles"] = [*cycles, cycle]
        role = VerificationRole.RELEASE_ENGINEER
        self.store.add_event(
            state, role, "cycle_opened", f"Repair cycle {number} opened for {len(self.cycles.live(cycle))} findings."
        )
        for assigned, ids in self.cycles.assignments_of(cycle).items():
            self.store.add_event(state, role, "finding_assigned", f"{', '.join(ids)} assigned to {assigned}.")
        self.store.save_state(top, state)
        self.logger.info("Opened the repair cycle %d of %s.", number, ticket)
        return self.cycles.summary(cycle)

    def assign(self, top: Path, ticket: str, finding_id: str, files: List[str]) -> JsonTypes.Object:
        """Give a finding the files it is about, so that it goes to the role of each of them.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            finding_id (str): The finding.
            files (List[str]): The files it is about.

        Returns:
            JsonTypes.Object: What the roles must do in the cycle.

        Raises:
            SERepairError: When the finding is unknown or escalated.
        """
        state = self.store.load_state(top, ticket)
        cycle = self.store.current_cycle(state)
        finding = self.cycles.find_finding(cycle, finding_id)
        if finding["status"] == FindingStatus.ESCALATED:
            message = f"The finding {finding_id} is escalated to the maintainer."
            self.logger.error("%s", message)
            raise SERepairError(message)
        finding["files"] = list(dict.fromkeys(files))
        self.ownership.assign_roles(finding, self.ownership.ownership_of(state))
        roles = ", ".join(self.ownership.string_list(finding["roles"])) or "no role"
        self.store.add_event(
            state, VerificationRole.CODE_REVIEWER, "finding_assigned", f"{finding_id} assigned to {roles}."
        )
        self.store.save_state(top, state)
        return self.cycles.summary(cycle)

    def escalate(self, top: Path, ticket: str, finding_id: str, reason: str) -> JsonTypes.Object:
        """Send a finding that contradicts the contract to the maintainer, not to a worker.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            finding_id (str): The finding.
            reason (str): Why it goes to the maintainer.

        Returns:
            JsonTypes.Object: The ``escalated`` finding, the maintainer it goes ``to`` and the ``reason``.
        """
        self.logger.debug("Send a finding that contradicts the contract to the maintainer, not to a worker.")
        state = self.store.load_state(top, ticket)
        cycle = self.store.current_cycle(state)
        finding = self.cycles.find_finding(cycle, finding_id)
        finding["status"] = FindingStatus.ESCALATED.value
        finding["reason"] = reason
        self.store.add_event(state, VerificationRole.CODE_REVIEWER, "finding_escalated", f"{finding_id}: {reason}")
        self.store.save_state(top, state)
        folder = self.store.ticket_folder(top, ticket)
        number = cycle["verification"]
        blocker = self.escalator.write_blocker(
            top,
            ticket,
            {
                "to": VerificationRole.MAINTAINER.value,
                "reason": f"The finding {finding_id} goes to the maintainer: {reason}",
                "at": self.records.now(),
                "verifications": [{"number": number, "evidence": str(folder / "evidence" / str(number))}],
                "findings": [{"verification": number, **finding}],
            },
        )
        return {"escalated": finding_id, "to": blocker["to"], "reason": reason}

    def start_cycle(self, top: Path, ticket: str, contract_path: str) -> JsonTypes.Object:
        """Start the open cycle once every finding has a role, asking for a higher contract when a file is unowned.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            contract_path (str): The work contract file.

        Returns:
            JsonTypes.Object: The ``cycle`` and what each role must ``start`` with.

        Raises:
            SERepairError: When a finding waits for ``assign`` or a file has no owner.
        """
        state = self.store.load_state(top, ticket)
        cycle = self.store.current_cycle(state)
        waiting = self.cycles.waiting_of(cycle)
        if waiting:
            message = f"The findings {', '.join(waiting)} have no file, so they wait for assign."
            self.logger.error("%s", message)
            raise SERepairError(message)
        unowned = self.cycles.unowned_of(cycle)
        if unowned:
            contract = self.contract.load_contract(Path(contract_path))
            version = contract["version"]
            known = state.get("contract_version")
            higher = isinstance(version, int) and isinstance(known, int) and version > known
            if contract["state"] != VerificationContract.APPROVED or not higher:
                message = (
                    f"No role owns {', '.join(unowned)}. "  # noqa: E501
                    "An Approved contract of a higher version must own it (BR-F25-23)."
                )
                self.logger.error("%s", message)
                raise SERepairError(message)
            state["file_ownership"] = contract["file_ownership"]
            for finding in self.cycles.live(cycle):
                self.ownership.assign_roles(finding, self.ownership.ownership_of(state))
            unowned = self.cycles.unowned_of(cycle)
            if unowned:
                message = f"The contract version {version} still has no owner for {', '.join(unowned)}."
                self.logger.error("%s", message)
                raise SERepairError(message)
            state["contract_version"] = version
        if not cycle["started"]:
            cycle["started"] = True
            self.store.add_event(
                state, VerificationRole.RELEASE_ENGINEER, "cycle_started", f"Repair cycle {cycle['cycle']} started."
            )
        self.store.save_state(top, state)
        return {"cycle": cycle["cycle"], "start": self.cycles.assignments_of(cycle)}

    def handoff(self, top: Path, ticket: str, role: str, base_text: str, head_text: str) -> JsonTypes.Object:
        """Accept a role's repair, or refuse it when it weakens a test and keep its findings open.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.
            role (str): The role that repaired.
            base_text (str): The full commit the repair starts from.
            head_text (str): The full commit of the repair.

        Returns:
            JsonTypes.Object: The ``role``, its ``findings`` and the ``head``.

        Raises:
            SERepairError: When the cycle is not started, the role has no open finding or the hand-off weakens a
                test.
        """
        state = self.store.load_state(top, ticket)
        cycle = self.store.current_cycle(state)
        if not cycle["started"]:
            message = f"The repair cycle {cycle['cycle']} is not started."
            self.logger.error("%s", message)
            raise SERepairError(message)
        ids = self.cycles.assignments_of(cycle).get(role, [])
        if not ids:
            message = f"The role {role} has no open finding in the cycle {cycle['cycle']}."
            self.logger.error("%s", message)
            raise SERepairError(message)
        mine = [finding for finding in self.cycles.live(cycle) if finding["id"] in ids]
        base = self.git.full_commit(top, base_text, "base")
        head = self.git.full_commit(top, head_text, "head")
        weakenings = self.weakening.find(top, base, head)
        if weakenings:
            for finding in mine:
                finding["refusals"] = [
                    *self.records.items_of(finding, "refusals"),
                    {"role": role, "head": head, "weakenings": weakenings, "at": self.records.now()},
                ]
            self.store.add_event(state, role, "handoff_refused", f"The hand-off of {', '.join(ids)} weakens a test.")
            self.store.save_state(top, state)
            kinds = sorted({str(item.get("kind")) for item in weakenings})
            message = f"The hand-off of {role} weakens a test ({', '.join(kinds)}). {json.dumps(weakenings)}"
            self.logger.error("%s", message)
            raise SERepairError(message)
        for finding in mine:
            done = [*self.ownership.string_list(finding.get("done_roles")), role]
            finding["done_roles"] = done
            if all(owner in done for owner in self.ownership.string_list(finding.get("roles"))):
                finding["status"] = FindingStatus.REPAIRED.value
        self.store.add_event(
            state, role, "handoff_accepted", f"The hand-off of {', '.join(ids)} was accepted at {head}."
        )
        self.store.save_state(top, state)
        return {"role": role, "findings": ids, "head": head}

    def status(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the cycle, its findings and the number of escalations.

        Args:
            top (Path): A checkout of the repository.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The ``ticket``, ``cycle``, ``max_cycles``, ``findings`` and ``escalations``.
        """
        self.logger.debug("Return the cycle, its findings and the number of escalations.")
        state = self.store.load_state(top, ticket)
        cycles = self.records.items_of(state, "cycles")
        findings = [
            {"id": item["id"], "file": item["file"], "roles": item.get("roles", []), "status": item["status"]}
            for item in (self.records.items_of(cycles[-1], "findings") if cycles else [])
        ]
        blockers = self.records.items_of(
            self.store.load_json(self.store.ticket_folder(top, ticket) / "blockers.json", {}), "blockers"
        )
        return {
            "ticket": ticket,
            "cycle": state["cycle"] if cycles else 0,
            "max_cycles": self.MAX_REPAIR_CYCLES,
            "findings": findings,
            "escalations": len(blockers),
        }
