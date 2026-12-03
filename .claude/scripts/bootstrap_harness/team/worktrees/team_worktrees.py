from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.contract_facts import ContractFacts
from bootstrap_harness.team.models.created_worktree import CreatedWorktree
from bootstrap_harness.team.models.exceptions import SETeamGitError, SETeamRecordError, SETeamWorktreeError
from bootstrap_harness.team.models.work_contract_facts import WorkContractFacts
from bootstrap_harness.team.models.worker_place import WorkerPlace
from bootstrap_harness.team.team_git import TeamGit
from bootstrap_harness.team.team_lfs import TeamLfs
from bootstrap_harness.team.team_record import TeamRecord


class TeamWorktrees:
    """The worktrees and branches of a ticket's team: one per working role, from the contract's starting commit.

    Give each working role of a ticket's team its own worktree and branch (BR-F25-24, UC-F25-31, FL-F25-08, D567).

    Attributes:
        facts (ContractFacts): Reads the approved work contract.
        record (TeamRecord): The team record.
        lfs (TeamLfs): The Git LFS filter of a worktree.
        git (TeamGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        - ``create`` makes one worktree and one branch per role that has tasks, all at the starting commit and never
          at the latest head, and writes the team record. A second run with the same contract keeps everything
          (TKT-23).
        - **A failed start leaves nothing behind**: the worktrees and the branches made by the run are removed
          (TKT-27).
    """

    def __init__(
        self,
        facts: Optional[ContractFacts] = None,
        record: Optional[TeamRecord] = None,
        lfs: Optional[TeamLfs] = None,
        git: Optional[TeamGit] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the worktrees manager.

        Args:
            facts (Optional[ContractFacts]): Reads the work contract. Defaults to a new one.
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            lfs (Optional[TeamLfs]): The LFS filter. Defaults to a new one.
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.facts = facts if facts else ContractFacts()
        self.record = record if record else TeamRecord()
        self.lfs = lfs if lfs else TeamLfs()
        self.git = git if git else TeamGit()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self, message: str) -> SETeamWorktreeError:
        """Log a refusal and return it, to raise.

        Args:
            message (str): The reason.

        Returns:
            SETeamWorktreeError: The error.
        """
        self.logger.error("%s", message)
        return SETeamWorktreeError(message)

    def _plan_workers(
        self, main: Path, ticket: str, tasks: Dict[str, List[str]], ownership: Dict[str, List[str]]
    ) -> List[WorkerPlace]:
        """Return the place of each role with tasks, refusing two roles that share a slug.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            tasks (Dict[str, List[str]]): The tasks of each role.
            ownership (Dict[str, List[str]]): The files of each role.

        Returns:
            List[WorkerPlace]: The places.

        Raises:
            SETeamWorktreeError: When two roles share a slug.
        """
        plan: List[WorkerPlace] = []
        seen: Dict[str, str] = {}
        for role in ownership:
            if not tasks.get(role):
                continue
            slug = self.record.role_slug(role)
            if slug in seen:
                raise self._fail(f"The roles {seen[slug]} and {role} share the slug {slug}.")
            seen[slug] = role
            plan.append(
                WorkerPlace(role, self.record.worktree_path(main, ticket, role), self.record.branch_name(ticket, role))
            )
        return plan

    def _check_free(self, main: Path, plan: List[WorkerPlace], commit: str) -> None:
        """Refuse a branch at another commit, and a worktree folder that already exists.

        Args:
            main (Path): The main checkout.
            plan (List[WorkerPlace]): The places.
            commit (str): The starting commit.

        Raises:
            SETeamWorktreeError: When a branch or a folder is taken.
        """
        for place in plan:
            if (
                self.git.branch_exists(main, place.branch)
                and self.git.git(main, "rev-parse", f"refs/heads/{place.branch}")[1] != commit
            ):
                raise self._fail(
                    f"The branch {place.branch} of {place.role} already exists at another commit than {commit}."
                )
            if place.path.exists():
                raise self._fail(f"The worktree folder {place.path} of {place.role} already exists.")

    def _remove_created(self, main: Path, created: List[CreatedWorktree]) -> None:
        """Remove the worktrees, and the branches made in this run, so that a failed start leaves nothing (TKT-27).

        Args:
            main (Path): The main checkout.
            created (List[CreatedWorktree]): What this run made.
        """
        for item in created:
            if item.path.exists():
                self.git.git(main, "worktree", "remove", "--force", str(item.path), check=False)
            if item.made_branch and self.git.branch_exists(main, item.branch):
                self.git.git(main, "branch", "-D", item.branch, check=False)
        self.git.git(main, "worktree", "prune", check=False)
        self.logger.info("Removed %d worktrees of a failed start.", len(created))

    def _create_worktrees(self, main: Path, ticket: str, plan: List[WorkerPlace], commit: str) -> List[CreatedWorktree]:
        """Create each worktree at the starting commit, with its marker and its LFS filter off, or remove them all.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.
            plan (List[WorkerPlace]): The places.
            commit (str): The starting commit.

        Returns:
            List[CreatedWorktree]: What was made.

        Raises:
            SETeamGitError: When git fails, after the worktrees made so far are removed.
            OSError: When a folder cannot be made, after the worktrees made so far are removed.
        """
        created: List[CreatedWorktree] = []
        try:
            for place in plan:
                place.path.parent.mkdir(parents=True, exist_ok=True)
                if self.git.branch_exists(main, place.branch):
                    self.git.git(main, "worktree", "add", str(place.path), place.branch)
                    created.append(CreatedWorktree(place.path, place.branch, False))
                else:
                    self.git.git(main, "worktree", "add", "-b", place.branch, str(place.path), commit)
                    created.append(CreatedWorktree(place.path, place.branch, True))
                self.record.write_marker(place.path, ticket, place.role)
                self.lfs.skip(place.path)
                self.logger.debug("Created the worktree of %s.", place.role)
        except (SETeamGitError, OSError):
            self._remove_created(main, created)
            raise
        return created

    def _build_record(
        self,
        ticket: str,
        facts: WorkContractFacts,
        commit: str,
        plan: List[WorkerPlace],
        ownership: Dict[str, List[str]],
    ) -> JsonTypes.Object:
        """Return the team record: the contract, the starting commit, every role's ownership and each worker.

        Args:
            ticket (str): The ticket ID.
            facts (WorkContractFacts): The facts of the contract.
            commit (str): The starting commit.
            plan (List[WorkerPlace]): The places.
            ownership (Dict[str, List[str]]): The files of each role.

        Returns:
            JsonTypes.Object: The record.
        """
        roles: JsonTypes.Object = {}
        for place in plan:
            roles[place.role] = {
                "slug": self.record.role_slug(place.role),
                "worktree": str(place.path),
                "branch": place.branch,
                "tasks": list(facts.tasks[place.role]),
                "required_checks": list(facts.required_checks.get(place.role, [])),
            }
        return {
            "ticket": ticket,
            "contract": {"path": facts.path, "version": facts.version},
            "starting_commit": commit,
            "ownership": {role: list(files) for role, files in ownership.items()},
            "roles": roles,
            "created_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

    def _answer_of(self, started: bool, record: JsonTypes.Object) -> JsonTypes.Object:
        """Return the JSON answer of ``create`` from a team record.

        Args:
            started (bool): Whether this run made the worktrees.
            record (JsonTypes.Object): The team record.

        Returns:
            JsonTypes.Object: The answer.

        Raises:
            SETeamWorktreeError: When the record has no roles or no ownership.
        """
        roles = record["roles"]
        ownership = record["ownership"]
        if not isinstance(roles, dict) or not isinstance(ownership, dict):
            raise self._fail("The team record has no roles or no ownership.")
        workers: List[JsonTypes.Value] = []
        for role, entry in roles.items():
            if not isinstance(entry, dict):
                raise self._fail(f"The team record entry of {role} is not an object.")
            workers.append({"role": role, "worktree": entry["worktree"], "branch": entry["branch"]})
        return {
            "started": started,
            "starting_commit": record["starting_commit"],
            "workers": workers,
            "skipped": [role for role in ownership if role not in roles],
        }

    def _keep_existing(self, main: Path, record: JsonTypes.Object) -> JsonTypes.Object:
        """Check that the recorded worktrees still exist, and answer without creating anything.

        Args:
            main (Path): The main checkout.
            record (JsonTypes.Object): The team record.

        Returns:
            JsonTypes.Object: The answer.

        Raises:
            SETeamWorktreeError: When the record has no roles or a recorded worktree is missing.
        """
        roles = record.get("roles")
        if not isinstance(roles, dict):
            raise self._fail("The team record has no roles.")
        for role, entry in roles.items():
            if not isinstance(entry, dict):
                raise self._fail(f"The team record entry of {role} is not an object.")
            if not Path(str(entry["worktree"])).is_dir() or not self.git.branch_exists(main, str(entry["branch"])):
                raise self._fail(f"The team record keeps the worktree of {role}, which is missing.")
        return self._answer_of(False, record)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self, cwd: Path, ticket: str, contract: str) -> JsonTypes.Object:
        """Create the team's worktrees from the contract's starting commit, or keep them when they already exist.

        Args:
            cwd (Path): A folder of the repository.
            ticket (str): The ticket ID.
            contract (str): The work contract file.

        Returns:
            JsonTypes.Object: The answer: ``started``, ``starting_commit``, ``workers`` and ``skipped``.

        Raises:
            SETeamWorktreeError: When the record or the worktrees conflict with the contract.
        """
        main = self.git.main_checkout(self.git.top_of(cwd))
        facts = self.facts.load_contract(contract, str(main))
        commit = facts.starting_commit
        ownership = facts.ownership
        existing: Optional[JsonTypes.Object]
        try:
            existing = self.record.load_team(main, ticket)
        except SETeamRecordError:
            existing = None
        if existing is not None:
            if existing.get("starting_commit") != commit:
                raise self._fail(
                    f"The team record of {ticket} starts at {existing.get('starting_commit')}, not at {commit}."
                )
            self.logger.info("The team of %s already exists: nothing is created.", ticket)
            return self._keep_existing(main, existing)
        plan = self._plan_workers(main, ticket, facts.tasks, ownership)
        self._check_free(main, plan, commit)
        created = self._create_worktrees(main, ticket, plan, commit)
        team = self._build_record(ticket, facts, commit, plan, ownership)
        try:
            self.record.save_team(main, ticket, team)
        except OSError:
            self._remove_created(main, created)
            raise
        self.logger.info("Created %d worktrees for %s.", len(created), ticket)
        return self._answer_of(True, team)

    def status(self, cwd: Path, ticket: str) -> JsonTypes.Object:
        """Return the team record of the ticket.

        Args:
            cwd (Path): A folder of the repository.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: The record.
        """
        return self.record.load_team(self.git.main_checkout(self.git.top_of(cwd)), ticket)
