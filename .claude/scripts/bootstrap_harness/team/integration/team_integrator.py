from __future__ import annotations

# Standard library imports
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.integration_checker import IntegrationChecker
from bootstrap_harness.team.integration.integration_json import IntegrationJson
from bootstrap_harness.team.integration.pick_runner import PickRunner
from bootstrap_harness.team.integration.role_orderer import RoleOrderer
from bootstrap_harness.team.team_git import TeamGit


class TeamIntegrator:
    """The integration of the workers' commits of a team ticket, in dependency order (UC-F25-33, FL-F25-08).

    Attributes:
        APPROVED (str): The state of an approved contract.
        DRAFT (str): The state a conflict sends the contract back to.
        INTEGRATED (str): The state of an integrated handoff.
        BRANCH_FORMAT (str): The integration branch of a ticket.
        STATE_FOLDER (str): The folder of the harness state in the git common directory.
        TEAM_FOLDER (str): The folder of the team under the ticket's folder.
        RECORD_FILE (str): The integration record.
        CONFLICT_FILE (str): The conflict of an integration.
        WORKTREE_FOLDER_FORMAT (str): The folder of the temporary worktree, beside the main checkout.
        RESULT_CANDIDATE (str): The result of a clean run whose checks pass.
        RESULT_REJECTED (str): The result of a clean run whose checks fail.
        RESULT_CONFLICT (str): The result of a run that conflicted.
        git (TeamGit): Runs git.
        values (IntegrationJson): The JSON files and the typed reading of their values.
        orderer (RoleOrderer): Orders the roles.
        checker (IntegrationChecker): Refuses a contract or a handoff.
        picks (PickRunner): Cherry-picks and runs the checks.
        logger (Logger): Logger instance.

    Notes:
        The release engineer's integration is deterministic: it reads the approved work contract and the accepted
        handoffs, orders the roles by their task dependencies, cherry-picks each role's commits onto
        ``feature/team-<ID>-integration`` from the contract's starting commit, and runs the contract's required checks
        on the result.

        - **It never merges, never pushes, never moves another branch and never resolves a conflict**: a conflict
          aborts the pick and sends the contract back to Draft for the architect (BR-F25-05, BR-F25-26).
        - ``ticket_tree.py integrate-team`` calls it. It does not import the ticket tree's helpers, which are the
          ticket tree's own.
    """

    APPROVED: ClassVar[str] = "Approved"
    DRAFT: ClassVar[str] = "Draft"
    INTEGRATED: ClassVar[str] = "Integrated"
    BRANCH_FORMAT: ClassVar[str] = "feature/team-{ticket}-integration"
    STATE_FOLDER: ClassVar[str] = "erp"
    TEAM_FOLDER: ClassVar[str] = "team"
    RECORD_FILE: ClassVar[str] = "integration.json"
    CONFLICT_FILE: ClassVar[str] = "conflict.json"
    WORKTREE_FOLDER_FORMAT: ClassVar[str] = ".{repository}-erp-team"
    RESULT_CANDIDATE: ClassVar[str] = "candidate"
    RESULT_REJECTED: ClassVar[str] = "rejected"
    RESULT_CONFLICT: ClassVar[str] = "conflict"

    def __init__(
        self,
        git: Optional[TeamGit] = None,
        values: Optional[IntegrationJson] = None,
        orderer: Optional[RoleOrderer] = None,
        checker: Optional[IntegrationChecker] = None,
        picks: Optional[PickRunner] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the integrator.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            values (Optional[IntegrationJson]): The JSON reader. Defaults to a new one.
            orderer (Optional[RoleOrderer]): Orders the roles. Defaults to a new one.
            checker (Optional[IntegrationChecker]): Refuses a contract or a handoff. Defaults to a new one.
            picks (Optional[PickRunner]): Cherry-picks. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.values = values if values else IntegrationJson()
        self.orderer = orderer if orderer else RoleOrderer(self.values)
        self.checker = checker if checker else IntegrationChecker(self.git, self.values)
        self.picks = picks if picks else PickRunner(self.git, self.values, self.checker)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _team_dir(self, common: Path, ticket: str) -> Path:
        """Return the folder of the ticket's integration records in the shared git directory.

        Args:
            common (Path): The git common directory.
            ticket (str): The ticket ID.

        Returns:
            Path: The folder.
        """
        return common / self.STATE_FOLDER / ticket / self.TEAM_FOLDER

    def _mark_integrated(self, handoffs: List[Path]) -> None:
        """Set the state of each handoff file to Integrated (E-F25-21 lifecycle).

        Args:
            handoffs (List[Path]): The handoff files.
        """
        for path in handoffs:
            handoff = self.values.read(path, "handoff")
            handoff["state"] = self.INTEGRATED
            self.values.write(path, handoff)

    def _back_to_draft(self, path: Path) -> None:
        """Set the contract file's state to Draft and drop its approval, keeping the rest and the version (E-F25-19).

        Args:
            path (Path): The contract file.
        """
        self.logger.debug("Set the contract file's state to Draft.")
        contract = self.values.read(path, "contract")
        contract["state"] = self.DRAFT
        contract["approval"] = None
        self.values.write(path, contract)

    ############################
    # Publicly Exposed Methods #
    ############################

    def integrate(self, top: Path, ticket: str, contract: Path, handoffs: List[Path]) -> Tuple[JsonTypes.Object, int]:
        """Integrate the accepted handoffs of a team ticket.

        Args:
            top (Path): A checkout or worktree of the repository.
            ticket (str): The ticket ID.
            contract (Path): The work contract file.
            handoffs (List[Path]): The handoff files, one per role with tasks.

        Returns:
            Tuple[JsonTypes.Object, int]: The integration record, and 0 for a candidate, 1 otherwise.

        Raises:
            SETeamIntegrationError: When the integration is refused, before anything is created.
        """
        contract_data = self.values.read(contract, "contract")
        start = self.checker.check_contract(top, contract_data, ticket)
        roles = self.orderer.order(contract_data)
        by_role = self.checker.check_handoffs(top, contract_data, start, handoffs, roles)
        picks = self.checker.picks_of(top, roles, by_role)
        common = Path(self.git.git(top, "rev-parse", "--path-format=absolute", "--git-common-dir")[1])
        main = Path(self.git.git(top, "worktree", "list", "--porcelain")[1].splitlines()[0].removeprefix("worktree "))
        branch = self.BRANCH_FORMAT.format(ticket=ticket)
        record_path = self._team_dir(common, ticket) / self.RECORD_FILE
        exists = self.git.branch_exists(top, branch)
        order: List[JsonTypes.Object] = []
        events: List[JsonTypes.Object] = []
        if exists:
            previous = self.values.read(record_path, "integration record") if record_path.is_file() else None
            order = [dict(entry) for entry in self.picks.kept_picks(top, branch, picks, previous)]
        folder = main.parent / self.WORKTREE_FOLDER_FORMAT.format(repository=main.name)
        work = folder / f"{ticket}-{os.getpid()}"
        conflict: Optional[JsonTypes.Object] = None
        checks: List[JsonTypes.Object] = []
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if exists:
                self.git.git(top, "worktree", "add", str(work), branch)
            else:
                self.git.git(top, "worktree", "add", "-b", branch, str(work), start)
                events.append({"event": "branch_created", "branch": branch, "starting_commit": start})
            conflict = self.picks.pick(work, picks, order, events)
            if conflict is None:
                commands = [
                    self.values.text_of(command)
                    for command in self.values.list_of(contract_data.get("required_checks"))
                ]
                checks = self.picks.run_checks(work, commands)
                events.append({"event": "checks_run", "exit_codes": [check["exit_code"] for check in checks]})
            head = self.git.git(work, "rev-parse", "HEAD")[1]
        finally:
            shutil.rmtree(work, ignore_errors=True)
            self.git.git(top, "worktree", "prune", check=False)
            try:
                folder.rmdir()
            except OSError:
                self.logger.debug("The folder %s is not empty: it is kept.", folder)
        record: JsonTypes.Object = {
            "result": self.RESULT_CONFLICT,
            "ticket": ticket,
            "contract_version": contract_data.get("version"),
            "branch": branch,
            "starting_commit": start,
            "order": list(order),
            "checks": list(checks),
            "candidate": None,
            "rejected_candidate": None,
            "conflict": conflict,
            "contract_state": self.DRAFT if conflict else self.APPROVED,
            "events": events,
        }
        code = 1
        if conflict:
            self.values.write(self._team_dir(common, ticket) / self.CONFLICT_FILE, conflict)
            self._back_to_draft(contract)
            events.append({"event": "contract_back_to_draft", "version": contract_data.get("version")})
            self.logger.info("The integration of %s conflicts: the contract is back to Draft.", ticket)
        else:
            self._mark_integrated(handoffs)
            if all(check["exit_code"] == 0 for check in checks):
                record["result"], record["candidate"], code = self.RESULT_CANDIDATE, head, 0
                events.append({"event": "candidate_recorded", "commit": head})
            else:
                record["result"], record["rejected_candidate"] = self.RESULT_REJECTED, head
                events.append({"event": "candidate_rejected", "commit": head})
            self.logger.info("The integration of %s is %s.", ticket, record["result"])
        self.values.write(self._team_dir(common, ticket) / self.RECORD_FILE, record)
        return record, code
