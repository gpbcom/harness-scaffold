from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.verification.checks.check_runner import CheckRunner
from bootstrap_harness.verification.checks.signal_finder import SignalFinder
from bootstrap_harness.verification.models.exceptions import SEVerificationError
from bootstrap_harness.verification.models.verification_role import VerificationRole
from bootstrap_harness.verification.models.verification_state import VerificationState
from bootstrap_harness.verification.records.edit_guard import EditGuard
from bootstrap_harness.verification.records.finding_builder import FindingBuilder
from bootstrap_harness.verification.records.verification_records import VerificationRecords
from bootstrap_harness.verification.storage.verification_contract import VerificationContract
from bootstrap_harness.verification.storage.verification_git import VerificationGit
from bootstrap_harness.verification.storage.verification_store import VerificationStore


class VerificationActions:
    """What each command does to the verification of one candidate commit of an agent team's run.

    Attributes:
        CYCLE_MIN (int): The lowest repair cycle.
        CYCLE_MAX (int): The highest repair cycle.
        git (VerificationGit): Asks git.
        store (VerificationStore): The verification records.
        contract (VerificationContract): The work contract.
        records (VerificationRecords): The lifecycle of a record.
        guard (EditGuard): Refuses an edit of the checkout.
        findings (FindingBuilder): Builds the findings.
        runner (CheckRunner): Runs the required checks.
        signals (SignalFinder): Finds the false-confidence signals.
        logger (Logger): Logger instance.

    Notes:
        - The verification of one candidate commit (E-F25-22, UC-F25-34, BR-F25-27, D567). The release engineer opens
          and syncs, the test engineer runs, blocks and guards, and the code reviewer gives the verdict.
        - Every change of state goes through ``VerificationRecords.move``.
        - The one rule on top of the table is BR-F25-27: any change to the code voids the verification, so ``sync``
          supersedes a record in any state but Superseded.
    """

    CYCLE_MIN: ClassVar[int] = 0
    CYCLE_MAX: ClassVar[int] = 2

    def __init__(
        self,
        git: Optional[VerificationGit] = None,
        store: Optional[VerificationStore] = None,
        contract: Optional[VerificationContract] = None,
        records: Optional[VerificationRecords] = None,
        guard: Optional[EditGuard] = None,
        findings: Optional[FindingBuilder] = None,
        runner: Optional[CheckRunner] = None,
        signals: Optional[SignalFinder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the actions.

        Args:
            git (Optional[VerificationGit]): Asks git. Defaults to a new one.
            store (Optional[VerificationStore]): The records. Defaults to a new one.
            contract (Optional[VerificationContract]): The work contract. Defaults to a new one.
            records (Optional[VerificationRecords]): The lifecycle. Defaults to a new one.
            guard (Optional[EditGuard]): Refuses an edit. Defaults to a new one.
            findings (Optional[FindingBuilder]): Builds the findings. Defaults to a new one.
            runner (Optional[CheckRunner]): Runs the checks. Defaults to a new one.
            signals (Optional[SignalFinder]): Finds the signals. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else VerificationGit()
        self.store = store if store else VerificationStore(self.git)
        self.contract = contract if contract else VerificationContract(self.git)
        self.records = records if records else VerificationRecords()
        self.guard = guard if guard else EditGuard(self.git, self.store, self.records)
        self.findings = findings if findings else FindingBuilder()
        self.runner = runner if runner else CheckRunner()
        self.signals = signals if signals else SignalFinder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, message: str) -> SEVerificationError:
        """Build a refusal, to be logged and raised.

        Args:
            message (str): The reason.

        Returns:
            SEVerificationError: The error.
        """
        return SEVerificationError(message)

    def _parse_cycle(self, text: str) -> int:
        """Return the repair cycle from 0 to 2, or refuse it (BR-F25-28).

        Args:
            text (str): The cycle as typed.

        Returns:
            int: The cycle.

        Raises:
            SEVerificationError: When the text is no number or is out of the range.
        """
        try:
            cycle = int(text)
        except ValueError as error:
            refusal = self._fail(f"The cycle {text!r} is not a number.")
            self.logger.error("%s", refusal)
            raise refusal from error
        if not self.CYCLE_MIN <= cycle <= self.CYCLE_MAX:
            refusal = self._fail(f"The cycle {cycle} is outside {self.CYCLE_MIN} to {self.CYCLE_MAX}.")
            self.logger.error("%s", refusal)
            raise refusal
        return cycle

    ############################
    # Publicly Exposed Methods #
    ############################

    def open_candidate(
        self, top: Path, ticket: str, commit_text: str, contract_path: str, cycle_text: str
    ) -> JsonTypes.Object:
        """Open the verification of a candidate commit, or reopen the Blocked one of the same commit.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.
            commit_text (str): The full candidate commit.
            contract_path (str): The work contract file.
            cycle_text (str): The repair cycle.

        Returns:
            JsonTypes.Object: The record.
        """
        commit = self.git.full_commit(top, commit_text, "candidate commit")
        cycle = max(self._parse_cycle(cycle_text), self.store.repair_cycle(top, ticket))
        self.contract.approved_contract(top, contract_path)
        latest = self.store.latest(top, ticket)
        if latest and latest["state"] == VerificationState.BLOCKED and latest["candidate_commit"] == commit:
            self.records.move(
                latest,
                VerificationState.RUNNING,
                VerificationRole.RELEASE_ENGINEER,
                "reopened",
                "The cause is removed and the same commit is checked again.",
            )
            self.store.save(top, latest)
            return latest
        number = max([int(str(item["number"])) for item in self.store.load_all(top, ticket)] + [0]) + 1
        record = self.records.new_record(ticket, number, commit, cycle)
        self.store.save(top, record)
        self.logger.info("Opened the verification %d of %s.", number, ticket)
        return record

    def check_candidate(self, top: Path, ticket: str, contract_path: str, timeout_s: int) -> JsonTypes.Object:
        """Run the required checks on the candidate commit, between two guards.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.
            contract_path (str): The work contract file.
            timeout_s (int): The longest each check may run, in seconds.

        Returns:
            JsonTypes.Object: The record.

        Raises:
            SEVerificationError: When the verification is not Running, the checkout is not on the candidate commit
                or it was edited.
        """
        record = self.store.require_latest(top, ticket)
        contract = self.contract.approved_contract(top, contract_path)
        if record["state"] != VerificationState.RUNNING:
            refusal = self._fail(f"Only a Running verification is checked, and this one is {record['state']}.")
            self.logger.error("%s", refusal)
            raise refusal
        commit = str(record["candidate_commit"])
        if self.git.head_of(top) != commit:
            refusal = self._fail(f"The checkout is not on the candidate commit {commit}.")
            self.logger.error("%s", refusal)
            raise refusal
        edit = self.guard.guard_record(top, record)
        if edit:
            refusal = self.guard.refuse_edit(top, record, edit)
            self.logger.error("%s", refusal)
            raise refusal
        evidence = self.store.store_dir(top, ticket).parent / "evidence" / str(record["number"])
        results = self.runner.run_checks(top, self.contract.checks_of(contract), evidence, timeout_s)
        edit = self.guard.guard_record(top, record)
        if edit:
            refusal = self.guard.refuse_edit(top, record, edit)
            self.logger.error("%s", refusal)
            raise refusal
        record["checks"] = results
        blocked = [result for result in results if result["status"] == "blocked"]
        role = VerificationRole.TEST_ENGINEER
        if blocked:
            record["signals"] = []
            record["findings"] = []
            self.records.move(
                record,
                VerificationState.BLOCKED,
                role,
                "checks_blocked",
                " ".join(str(item["reason"]) for item in blocked),
            )
        else:
            record["signals"] = self.signals.find(
                top, str(contract["starting_commit"]), commit, results, self.contract.criteria_of(contract)
            )
            found = self.findings.check_findings(results, 1)
            record["findings"] = found
            if found:
                self.records.move(
                    record,
                    VerificationState.CHANGES_REQUESTED,
                    role,
                    "checks_failed",
                    f"{len(found)} required checks failed.",
                )
            else:
                self.records.move(
                    record,
                    VerificationState.CHECKED,
                    role,
                    "checks_passed",
                    "Every required check passed on the commit.",
                )
        self.store.save(top, record)
        return record

    def block(self, top: Path, ticket: str, check: str, reason: str) -> JsonTypes.Object:
        """Record that a required check cannot run.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.
            check (str): The check.
            reason (str): Why it cannot run.

        Returns:
            JsonTypes.Object: The record.
        """
        record = self.store.require_latest(top, ticket)
        self.records.move(
            record,
            VerificationState.BLOCKED,
            VerificationRole.TEST_ENGINEER,
            "check_blocked",
            f"The check {check} cannot run: {reason}",
        )
        self.store.save(top, record)
        self.logger.info("Recorded that the check %s of %s cannot run.", check, ticket)
        return record

    def guard_checkout(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Refuse any edit made since the candidate commit, and say so when the checkout is clean.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: ``{"clean": True}``.

        Raises:
            SEVerificationError: When the checkout was edited.
        """
        record = self.store.require_latest(top, ticket)
        edit = self.guard.guard_record(top, record)
        if edit:
            refusal = self.guard.refuse_edit(top, record, edit)
            self.logger.error("%s", refusal)
            raise refusal
        return {"clean": True}

    def verdict(
        self,
        top: Path,
        ticket: str,
        commit_text: str,
        verdict: str,
        findings_path: Optional[str],
        findings_json: Optional[str],
    ) -> JsonTypes.Object:
        """Give the code reviewer's verdict on the Checked record of the commit it names.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.
            commit_text (str): The full commit the verdict is for.
            verdict (str): ``PASS`` or ``CHANGES_REQUESTED``.
            findings_path (Optional[str]): The findings file.
            findings_json (Optional[str]): The findings as JSON text.

        Returns:
            JsonTypes.Object: The record.

        Raises:
            SEVerificationError: When the verdict is refused.
        """
        record = self.store.require_latest(top, ticket)
        role = VerificationRole.CODE_REVIEWER
        try:
            commit = self.git.full_commit(top, commit_text, "commit")
            if commit != record["candidate_commit"]:
                refusal = self._fail(
                    f"The verdict is for {commit}, and the candidate commit is {record['candidate_commit']}."
                )
                self.logger.error("%s", refusal)
                raise refusal
            if record["state"] != VerificationState.CHECKED:
                refusal = self._fail(f"Only a Checked verification gets a verdict, and this one is {record['state']}.")
                self.logger.error("%s", refusal)
                raise refusal
        except SEVerificationError as error:
            self.records.add_event(record, role, "verdict_refused", str(error))
            self.store.save(top, record)
            self.logger.error("The verdict is refused: %s", error)
            raise
        signals = self.records.items_of(record, "signals")
        if verdict == "PASS" and not signals:
            record["verdict"] = "PASS"
            self.records.move(record, VerificationState.PASSED, role, "verdict_pass", f"PASS for the commit {commit}.")
        elif verdict == "PASS":
            record["verdict"] = "CHANGES_REQUESTED"
            record["findings"] = self.records.items_of(record, "findings") + self.findings.signal_findings(
                signals, len(self.records.items_of(record, "findings")) + 1
            )
            self.records.move(
                record,
                VerificationState.CHANGES_REQUESTED,
                role,
                "pass_refused",
                f"PASS refused, {len(signals)} signals are open.",
            )
            self.store.save(top, record)
            refusal = self._fail(f"PASS is refused while {len(signals)} false-confidence signals are open.")
            self.logger.error("%s", refusal)
            raise refusal
        else:
            try:
                found = self.findings.read_findings(findings_path, findings_json)
            except SEVerificationError as error:
                self.records.add_event(record, role, "verdict_refused", str(error))
                self.store.save(top, record)
                self.logger.error("The verdict is refused: %s", error)
                raise
            record["verdict"] = "CHANGES_REQUESTED"
            record["findings"] = found
            self.records.move(
                record,
                VerificationState.CHANGES_REQUESTED,
                role,
                "verdict_changes",
                f"{len(found)} findings for the commit.",
            )
        self.store.save(top, record)
        return record

    def sync(
        self, top: Path, ticket: str, head_text: Optional[str], branch: Optional[str], contract_path: Optional[str]
    ) -> JsonTypes.Object:
        """Supersede every record of an older commit, and open the next one when a contract is given (BR-F25-27).

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.
            head_text (Optional[str]): The full commit the code moved to.
            branch (Optional[str]): The branch the code moved to, when no commit is given.
            contract_path (Optional[str]): The work contract file, to open the next record.

        Returns:
            JsonTypes.Object: The ``head``, the ``superseded`` numbers and the number ``opened``.

        Raises:
            SEVerificationError: When the head or the branch is unknown.
        """
        if head_text:
            head = self.git.full_commit(top, head_text, "head")
        else:
            done = self.git.git(top, "rev-parse", "--verify", "--quiet", f"{branch}^{{commit}}")
            if done.returncode != 0:
                refusal = self._fail(f"The branch {branch} is not a branch of this repository.")
                self.logger.error("%s", refusal)
                raise refusal
            head = done.stdout.strip()
        if contract_path:
            self.contract.approved_contract(top, contract_path)
        existing = self.store.load_all(top, ticket)
        superseded: List[int] = []
        for record in existing:
            if record["state"] != VerificationState.SUPERSEDED and record["candidate_commit"] != head:
                self.records.move(
                    record,
                    VerificationState.SUPERSEDED,
                    VerificationRole.RELEASE_ENGINEER,
                    "superseded",
                    f"The code moved to {head}.",
                    override=True,
                )
                self.store.save(top, record)
                superseded.append(int(str(record["number"])))
        opened: Optional[int] = None
        live = [
            item
            for item in existing
            if item["state"] != VerificationState.SUPERSEDED and item["candidate_commit"] == head
        ]
        if contract_path and existing and not live:
            number = int(str(existing[-1]["number"])) + 1
            record = self.records.new_record(
                ticket, number, head, max(int(str(existing[-1]["cycle"])), self.store.repair_cycle(top, ticket))
            )
            self.store.save(top, record)
            opened = number
        self.logger.info("Synced %s to %s: %d superseded.", ticket, head, len(superseded))
        return {"head": head, "superseded": superseded, "opened": opened}

    def show(self, top: Path, ticket: str) -> JsonTypes.Object:
        """Return the latest record of the ticket.

        Args:
            top (Path): The checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The record.
        """
        return self.store.require_latest(top, ticket)
