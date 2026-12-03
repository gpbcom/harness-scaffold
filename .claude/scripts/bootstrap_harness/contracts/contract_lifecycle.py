from __future__ import annotations

# Standard library imports
import hashlib
import json
from copy import deepcopy
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.contracts.contract_checker import ContractChecker
from bootstrap_harness.contracts.models.exceptions import SEContractTransitionRefusedError


class ContractLifecycle:
    """Move a work contract through its lifecycle: propose, approve, revise, refuse, change and gate.

    Attributes:
        DIGEST_FIELDS (List[str]): The fields the digest of a contract covers.
        CONTENT_FIELDS (List[str]): The fields a change replaces.
        APPROVAL_LABEL (str): The label of a ticket that awaits the maintainer's approval.
        READY (str): The status a ticket must be in to start.
        APPROVED (str): The state of an approved contract, the only one workers start on.
        ARCHITECT (str): The only role that changes a contract.
        END_STATES (List[str]): The states a contract never leaves.
        REASON_ACTIONS (List[str]): The decisions that need a comment.
        ACTIONS (List[str]): Every decision a maintainer may take.
        checker (ContractChecker): The check run before a proposal and an approval.
        logger (Logger): Logger instance.

    Notes:
        - UC-F25-30 and BR-F25-23: an approval belongs to one version and one digest of the content, any change after
          it goes back to Draft, and an agent approving is refused and audited.
        - BR-F25-07 and D434: the approval label back on the ticket, or the ticket out of Ready, refuses the approval
          and stops the run.
    """

    DIGEST_FIELDS: ClassVar[List[str]] = [
        "ticket",
        "kind",
        "study_note",
        "starting_commit",
        "base_branch",
        "acceptance_criteria",
        "shared_contracts",
        "file_ownership",
        "tasks",
        "required_checks",
        "handoff_evidence",
        "version",
    ]
    CONTENT_FIELDS: ClassVar[List[str]] = [name for name in DIGEST_FIELDS if name != "version"]
    APPROVAL_LABEL: ClassVar[str] = "needs-maintainer-approval"
    READY: ClassVar[str] = "Ready"
    APPROVED: ClassVar[str] = "Approved"
    ARCHITECT: ClassVar[str] = "Architect"
    END_STATES: ClassVar[List[str]] = ["Refused", "Closed", "Abandoned"]
    REASON_ACTIONS: ClassVar[List[str]] = ["revise", "refuse", "accept-gap"]
    ACTIONS: ClassVar[List[str]] = ["approve", "revise", "refuse", "accept-gap"]

    def __init__(self, checker: Optional[ContractChecker] = None, logger: Optional[Logger] = None) -> None:
        """Create the lifecycle.

        Args:
            checker (Optional[ContractChecker]): The check to run. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.checker = checker if checker else ContractChecker()

    ############################
    # Internal Helpers Methods #
    ############################

    def _audited(self, contract: Dict, actor: str, action: str, result: str, reason: str, now: str) -> Dict:
        """Return a copy of the contract with one audit entry added.

        Args:
            contract (Dict): The contract.
            actor (str): Who acted.
            action (str): What they did.
            result (str): ``applied`` or ``refused``.
            reason (str): Why.
            now (str): The time of the action.

        Returns:
            Dict: The copy.
        """
        self.logger.debug("Return a copy of the contract with one audit entry added.")
        copy = deepcopy(contract)
        copy.setdefault("audit", [])
        copy["audit"].append(
            {
                "actor": actor,
                "action": action,
                "version": contract.get("version"),
                "result": result,
                "reason": reason,
                "on": now,
            }
        )
        return copy

    def _refusal(self, contract: Dict, decision: Dict, reasons: List[str], stop_run: bool, now: str) -> Dict:
        """Build the result of a refused decision: the state is unchanged and the refusal is audited.

        Args:
            contract (Dict): The contract.
            decision (Dict): The decision.
            reasons (List[str]): Why it is refused.
            stop_run (bool): Whether the run must stop.
            now (str): The time of the decision.

        Returns:
            Dict: The outcome.
        """
        action = str(decision.get("action"))
        self.logger.info("Refused the decision %s on ticket %s.", action, contract.get("ticket"))
        updated = self._audited(contract, str(decision.get("actor")), action, "refused", " ".join(reasons), now)
        return {"contract": updated, "result": "refused", "stop_run": stop_run, "reasons": reasons}

    def _applied(self, contract: Dict, decision: Dict, reason: str, now: str) -> Dict:
        """Build the result of an applied decision, audited.

        Args:
            contract (Dict): The contract.
            decision (Dict): The decision.
            reason (str): Why.
            now (str): The time of the decision.

        Returns:
            Dict: The outcome.
        """
        self.logger.debug("Build the result of an applied decision, audited.")
        updated = self._audited(
            contract, str(decision.get("actor")), str(decision.get("action")), "applied", reason, now
        )
        return {"contract": updated, "result": "applied", "stop_run": False, "reasons": []}

    def _label_reasons(self, ticket_labels: List[str], ticket_status: str) -> List[str]:
        """Return why the ticket's label or status stops an approval or a start.

        Args:
            ticket_labels (List[str]): The labels of the ticket.
            ticket_status (str): The status of the ticket.

        Returns:
            List[str]: The reasons, empty when none.
        """
        self.logger.debug("Return why the ticket's label or status stops an approval or a start.")
        reasons: List[str] = []
        if self.APPROVAL_LABEL in ticket_labels:
            reasons.append(
                f"The ticket carries the label {self.APPROVAL_LABEL}. "  # noqa: E501
                "The maintainer's approval is withdrawn."
            )
        if ticket_status != self.READY:
            reasons.append(f"The ticket is in {ticket_status!r}, not in {self.READY}.")
        return reasons

    def _approval_blockers(self, contract: Dict) -> Dict[str, List]:
        """Re-run the check and return the sentences of the overlaps, then those of the open gaps and errors.

        Args:
            contract (Dict): The contract.

        Returns:
            Dict[str, List]: The ``flags``, the ``overlaps`` and the ``open`` items.
        """
        self.logger.debug("Re-run the check.")
        checked = self.checker.check(contract)
        overlaps = [flag["message"] for flag in checked["flags"] if flag["kind"] == "overlap"]
        open_items = [flag["message"] for flag in checked["flags"] if flag["kind"] == "gap" and not flag["accepted"]]
        return {"flags": checked["flags"], "overlaps": overlaps, "open": checked["errors"] + open_items}

    def _accept_gap(self, contract: Dict, decision: Dict, now: str) -> Dict:
        """Mark the gap named by the decision's subject as accepted, or refuse when it is no gap.

        Args:
            contract (Dict): The contract.
            decision (Dict): The decision.
            now (str): The time of the decision.

        Returns:
            Dict: The outcome.
        """
        self.logger.debug("Mark the gap named by the decision's subject as accepted, or refuse when it is no gap.")
        subject = decision.get("subject")
        for flag in contract.get("flags", []):
            if flag.get("subject") != subject:
                continue
            if flag.get("kind") == "overlap":
                reasons = [f"The overlap on {subject} can never be accepted. Change the file ownership instead."]
                return self._refusal(contract, decision, reasons, False, now)
            result = self._applied(contract, decision, str(decision.get("comment")), now)
            for item in result["contract"]["flags"]:
                if item.get("subject") == subject:
                    item["accepted"] = {"by": decision.get("actor"), "reason": decision.get("comment"), "on": now}
            return result
        return self._refusal(contract, decision, [f"The contract has no gap named {subject!r}."], False, now)

    def _approve(self, contract: Dict, decision: Dict, now: str) -> Dict:
        """Approve the contract, or refuse for the first reason among the overlap and the open gaps.

        Args:
            contract (Dict): The contract.
            decision (Dict): The decision.
            now (str): The time of the decision.

        Returns:
            Dict: The outcome.
        """
        blockers = self._approval_blockers(contract)
        if blockers["overlaps"]:
            return self._refusal(contract, decision, blockers["overlaps"], False, now)
        if blockers["open"]:
            return self._refusal(contract, decision, blockers["open"], False, now)
        result = self._applied(contract, decision, str(decision.get("comment") or ""), now)
        approved = result["contract"]
        approved["flags"] = blockers["flags"]
        approved["state"] = self.APPROVED
        approved["approval"] = {
            "by": decision.get("actor"),
            "version": contract.get("version"),
            "starting_commit": contract.get("starting_commit"),
            "digest": self.digest(contract),
            "on": now,
        }
        self.logger.info(
            "Approved version %s of the contract of ticket %s.", contract.get("version"), contract.get("ticket")
        )
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    def digest(self, contract: Dict) -> str:
        """Return the SHA-256 hex digest of the content of a contract (version included).

        Args:
            contract (Dict): The contract.

        Returns:
            str: The digest.
        """
        self.logger.debug("Return the SHA-256 hex digest of the content of a contract (version included).")
        fields = {name: contract.get(name) for name in self.DIGEST_FIELDS}
        text = json.dumps(fields, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def propose(self, contract: Dict, now: str) -> Dict:
        """Move a Draft contract to Proposed, storing the flags of its check and the date.

        Args:
            contract (Dict): The contract.
            now (str): The time of the proposal.

        Returns:
            Dict: The Proposed contract.

        Raises:
            SEContractTransitionRefusedError: When the state is not Draft or the check finds errors.
        """
        if contract.get("state") != "Draft":
            self.logger.error("Refused to propose a contract that is %s.", contract.get("state"))
            raise SEContractTransitionRefusedError(
                f"Only a Draft contract can be proposed. This one is {contract.get('state')}."
            )
        checked = self.checker.check(contract)
        if checked["errors"]:
            self.logger.error("Refused to propose a contract with %d field errors.", len(checked["errors"]))
            raise SEContractTransitionRefusedError("The contract breaks field rules. " + " ".join(checked["errors"]))
        proposed = deepcopy(contract)
        proposed["flags"] = checked["flags"]
        proposed["state"] = "Proposed"
        proposed["proposed_on"] = now
        self.logger.info("Proposed the contract of ticket %s.", contract.get("ticket"))
        return proposed

    def decide(self, contract: Dict, decision: Dict, now: str) -> Dict:
        """Apply a maintainer's decision to a Proposed contract.

        Args:
            contract (Dict): The contract.
            decision (Dict): The decision.
            now (str): The time of the decision.

        Returns:
            Dict: ``contract`` (a new one), ``result`` (``applied`` or ``refused``), ``stop_run`` and ``reasons``.
        """
        action = decision.get("action")
        if decision.get("actor_is_agent") or not decision.get("actor_is_maintainer"):
            reasons = ["Only a maintainer can decide on a work contract. An agent never can."]
            return self._refusal(contract, decision, reasons, False, now)
        if action not in self.ACTIONS:
            return self._refusal(contract, decision, [f"The action {action!r} is unknown."], False, now)
        if action == "approve":
            labels = [str(label) for label in decision.get("ticket_labels") or []]
            reasons = self._label_reasons(labels, str(decision.get("ticket_status") or ""))
            if reasons:
                return self._refusal(contract, decision, reasons, True, now)
        if contract.get("state") != "Proposed":
            reasons = [f"Only a Proposed contract can be decided. This one is {contract.get('state')}."]
            return self._refusal(contract, decision, reasons, False, now)
        if decision.get("version") != contract.get("version"):
            sentence = (
                f"The decision is for version {decision.get('version')}. The contract is at {contract.get('version')}."
            )
            return self._refusal(contract, decision, [sentence], False, now)
        if action in self.REASON_ACTIONS and not str(decision.get("comment") or "").strip():
            return self._refusal(contract, decision, [f"The action {action} needs a comment."], False, now)
        if action == "accept-gap":
            return self._accept_gap(contract, decision, now)
        if action == "approve":
            return self._approve(contract, decision, now)
        result = self._applied(contract, decision, str(decision.get("comment")), now)
        result["contract"]["state"] = "Draft" if action == "revise" else "Refused"
        result["contract"]["approval"] = None
        self.logger.info("Applied the decision %s on ticket %s.", action, contract.get("ticket"))
        return result

    def change(self, contract: Dict, revised: Dict, actor_role: str, now: str) -> Dict:
        """Replace the content of a contract. A different content raises the version and returns it to Draft.

        Args:
            contract (Dict): The contract.
            revised (Dict): The contract holding the new content.
            actor_role (str): The role of who changes it.
            now (str): The time of the change.

        Returns:
            Dict: The changed contract, or a copy of the contract when the content is the same.

        Raises:
            SEContractTransitionRefusedError: When the role is not the Architect or the contract is in an end state.
        """
        if actor_role != self.ARCHITECT:
            self.logger.error("Refused a change by the role %s.", actor_role)
            raise SEContractTransitionRefusedError(
                f"Only the {self.ARCHITECT} can change a work contract, not {actor_role!r}."
            )
        if contract.get("state") in self.END_STATES:
            self.logger.error("Refused to change a contract that is %s.", contract.get("state"))
            raise SEContractTransitionRefusedError(
                f"A contract in the state {contract.get('state')} cannot be changed."
            )
        candidate = deepcopy(contract)
        for name in self.CONTENT_FIELDS:
            candidate[name] = deepcopy(revised.get(name))
        if self.digest(candidate) == self.digest(contract):
            self.logger.debug("The content of the contract did not change.")
            return deepcopy(contract)
        new_version = int(contract.get("version") or 0) + 1
        candidate["version"] = new_version
        candidate["state"] = "Draft"
        candidate["approval"] = None
        candidate["flags"] = []
        candidate["proposed_on"] = None
        previous = {name: deepcopy(contract.get(name)) for name in self.DIGEST_FIELDS}
        entry = {"version": contract.get("version"), "digest": self.digest(contract), "content": previous, "on": now}
        candidate["history"] = [*list(contract.get("history") or []), entry]
        updated = self._audited(candidate, actor_role, "change", "applied", "The content changed.", now)
        updated["audit"][-1]["version"] = new_version
        self.logger.info("Changed the contract of ticket %s to version %d.", contract.get("ticket"), new_version)
        return updated

    def gate(self, contract: Dict, ticket_labels: List[str], ticket_status: str) -> Dict:
        """Tell whether a worker may start: an approved, unedited contract of a ticket in Ready, no approval label.

        Args:
            contract (Dict): The contract.
            ticket_labels (List[str]): The labels of the ticket.
            ticket_status (str): The status of the ticket.

        Returns:
            Dict: ``may_start`` and the ``reasons`` it may not.
        """
        reasons: List[str] = []
        approval: Optional[Dict] = contract.get("approval") if isinstance(contract.get("approval"), dict) else None
        if contract.get("state") != self.APPROVED:
            reasons.append(f"The contract is {contract.get('state')}, not {self.APPROVED}.")
        if approval is None:
            reasons.append("The contract has no approval record.")
        else:
            if approval.get("version") != contract.get("version"):
                reasons.append("The approval is for another version of the contract.")
            if approval.get("digest") != self.digest(contract):
                reasons.append("The contract changed after its approval.")
        reasons.extend(self._label_reasons(list(ticket_labels), ticket_status))
        if reasons:
            self.logger.info(
                "The contract of ticket %s may not start: %d reasons.", contract.get("ticket"), len(reasons)
            )
        return {"may_start": not reasons, "reasons": reasons}

    def abandon(self, contract: Dict, reason: str, now: str) -> Dict:
        """End a contract that is not worked any more.

        Args:
            contract (Dict): The contract.
            reason (str): Why it is abandoned.
            now (str): The time.

        Returns:
            Dict: The Abandoned contract.

        Raises:
            SEContractTransitionRefusedError: When the contract is already in an end state.
        """
        if contract.get("state") in self.END_STATES:
            self.logger.error("Refused to abandon a contract that is %s.", contract.get("state"))
            raise SEContractTransitionRefusedError(
                f"A contract in the state {contract.get('state')} cannot be abandoned."
            )
        updated = self._audited(contract, "system", "abandon", "applied", reason, now)
        updated["state"] = "Abandoned"
        self.logger.info("Abandoned the contract of ticket %s.", contract.get("ticket"))
        return updated
