from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.handoffs.handoff_fields import HandoffFields
from bootstrap_harness.team.team_git import TeamGit
from bootstrap_harness.team.team_record import TeamRecord


class HandoffProblems:
    """The problems of a handoff against the team record, the branch and the recorded runs (BR-F25-25).

    Attributes:
        record (TeamRecord): The team record.
        git (TeamGit): Runs git.
        fields (HandoffFields): The typed reading of a handoff.
        logger (Logger): Logger instance.

    Notes:
        The check is deterministic: it reads the team record, the branch and the recorded runs, and never a model's
        word (BR-F25-25, BR-F25-24, BR-F25-22).
    """

    def __init__(
        self,
        record: Optional[TeamRecord] = None,
        git: Optional[TeamGit] = None,
        fields: Optional[HandoffFields] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checker.

        Args:
            record (Optional[TeamRecord]): The team record. Defaults to a new one.
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            fields (Optional[HandoffFields]): The typed reading. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.record = record if record else TeamRecord(self.git)
        self.fields = fields if fields else HandoffFields()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _resolves(self, top: Path, value: str) -> bool:
        """Tell whether a value names a commit of the repository.

        Args:
            top (Path): The top of a checkout.
            value (str): The value.

        Returns:
            bool: Whether it resolves.
        """
        return self.git.git(top, "rev-parse", "--verify", f"{value}^{{commit}}", check=False)[0] == 0

    def _git_lines(self, top: Path, *args: str) -> List[str]:
        """Return the non-empty output lines of a git command.

        Args:
            top (Path): The top of a checkout.
            *args (str): The arguments of git.

        Returns:
            List[str]: The lines.
        """
        return [line for line in self.git.git(top, *args, check=False)[1].splitlines() if line]

    def _commit_problems(self, top: Path, handoff: JsonTypes.Object, start: str, branch: str) -> List[str]:
        """Return the problems of the starting commit and of the listed commits.

        Args:
            top (Path): The top of a checkout.
            handoff (JsonTypes.Object): The handoff.
            start (str): The starting commit of the record.
            branch (str): The branch of the role.

        Returns:
            List[str]: The problems.
        """
        self.logger.debug("Return the problems of the starting commit and of the listed commits.")
        problems: List[str] = []
        listed = self.fields.string_list(handoff["commits"]) or []
        given = str(handoff["starting_commit"])
        if given != start:
            problems.append(f"The starting commit {given} is not the record's {start}.")
        for sha in [given, *listed]:
            if not self._resolves(top, sha):
                problems.append(f"The sha {sha} does not resolve to a commit.")
        expected = self._git_lines(top, "rev-list", "--reverse", f"{start}..{branch}")
        problems.extend(
            f"The commit {sha} of the branch {branch} is missing from the handoff."
            for sha in expected
            if sha not in listed
        )
        problems.extend(
            f"The commit {sha} is listed but is not on the branch {branch}." for sha in listed if sha not in expected
        )
        if sorted(expected) == sorted(listed) and expected != listed:
            problems.append(f"The commits are not listed in the order of the branch {branch}.")
        return problems

    def _file_problems(
        self,
        top: Path,
        handoff: JsonTypes.Object,
        role: str,
        ownership: Dict[str, List[str]],
        start: str,
        branch: str,
    ) -> List[str]:
        """Return the problems of the changed files: the list against the branch, and the owner of each file.

        Args:
            top (Path): The top of a checkout.
            handoff (JsonTypes.Object): The handoff.
            role (str): The role.
            ownership (Dict[str, List[str]]): The files of each role.
            start (str): The starting commit of the record.
            branch (str): The branch of the role.

        Returns:
            List[str]: The problems.
        """
        self.logger.debug("Return the problems of the changed files.")
        problems: List[str] = []
        listed = self.fields.string_list(handoff["changed_files"]) or []
        changed = self._git_lines(top, "diff", "--name-only", "--no-renames", start, branch)
        problems.extend(
            f"The file {name} changed on the branch {branch} is missing from the handoff."
            for name in changed
            if name not in listed
        )
        problems.extend(
            f"The file {name} is listed but the branch {branch} does not change it."
            for name in listed
            if name not in changed
        )
        for name in changed:
            owner = self.record.owner_of(name, ownership)
            if owner is None:
                problems.append(f"The file {name} is owned by no role.")
            elif owner != role:
                problems.append(f"The file {name} is owned by {owner}, not by {role}.")
        return problems

    def _latest_run(self, runs: List[JsonTypes.Object], command: str) -> Optional[JsonTypes.Object]:
        """Return the latest recorded run of a command.

        Args:
            runs (List[JsonTypes.Object]): The recorded runs.
            command (str): The command.

        Returns:
            Optional[JsonTypes.Object]: The run, or ``None``.
        """
        self.logger.debug("Return the latest recorded run of a command.")
        found = [run for run in runs if run.get("command") == command]
        return found[-1] if found else None

    def _check_problems(
        self, top: Path, ticket: str, handoff: JsonTypes.Object, role: str, required: List[str], tip: str
    ) -> List[str]:
        """Return the problems of the required checks against the handoff and the recorded runs.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            handoff (JsonTypes.Object): The handoff.
            role (str): The role.
            required (List[str]): The required checks of the role.
            tip (str): The tip of the role's branch.

        Returns:
            List[str]: The problems.
        """
        self.logger.debug("Return the problems of the required checks against the handoff and the recorded runs.")
        problems: List[str] = []
        runs = self.record.read_entries(self.record.checks_path(top, ticket, role))
        listed = self.fields.listed_checks(handoff)
        blockers = self.fields.string_list(handoff["blockers"]) or []
        for command in required:
            entry = next((item for item in listed if item.get("command") == command), None)
            if entry is None:
                problems.append(f"The required check {command} is missing from the handoff.")
                continue
            code = entry.get("exit_code")
            if isinstance(code, bool) or not isinstance(code, int):
                problems.append(f"The required check {command} has no integer exit code.")
                continue
            run = self._latest_run(runs, command)
            if run is None:
                problems.append(f"The required check {command} has no recorded run.")
            elif run.get("commit") != tip:
                problems.append(
                    f"The latest recorded run of {command} is on {run.get('commit')}, not on the branch tip {tip}."
                )
            elif run.get("exit_code") != code:
                problems.append(
                    f"The exit code {code} of {command} differs from its recorded run, {run.get('exit_code')}."
                )
            if code != 0 and not blockers:
                problems.append(f"The required check {command} failed with exit code {code} and no blocker is named.")
        return problems

    def _refused_write_problems(self, top: Path, ticket: str, role: str, handoff: JsonTypes.Object) -> List[str]:
        """Return one problem for each refused write that no blocker of the handoff names.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.
            handoff (JsonTypes.Object): The handoff.

        Returns:
            List[str]: The problems.
        """
        self.logger.debug("Return one problem for each refused write that no blocker of the handoff names.")
        blockers = self.fields.string_list(handoff["blockers"]) or []
        problems: List[str] = []
        for write in self.record.read_entries(self.record.blockers_path(top, ticket, role)):
            name = str(write.get("file"))
            if not any(name in blocker for blocker in blockers):
                problems.append(f"The refused write of {name} (owner {write.get('owner')}) is named by no blocker.")
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, top: Path, ticket: str, role: str, handoff: JsonTypes.Object) -> List[str]:
        """Return every problem of a handoff against the team record, the branch and the recorded runs.

        Args:
            top (Path): The top of a checkout.
            ticket (str): The ticket ID.
            role (str): The role.
            handoff (JsonTypes.Object): The handoff.

        Returns:
            List[str]: The problems, empty when the handoff is sound.
        """
        record = self.record.load_team(top, ticket)
        entry = self.fields.role_entry(record, role)
        if entry is None or not entry.get("tasks"):
            return [f"The role {role} has no tasks in the team record."]
        problems: List[str] = []
        branch = str(entry.get("branch"))
        for name in ("worktree", "branch"):
            if handoff[name] != entry.get(name):
                problems.append(f"The {name} {handoff[name]} is not the record's {entry.get(name)}.")
        if handoff["contract"] != record.get("contract"):
            problems.append(
                f"The contract {json.dumps(handoff['contract'])} is not the record's "
                f"{json.dumps(record.get('contract'))}."
            )
        start = str(record.get("starting_commit"))
        if not self._resolves(top, branch):
            return [*problems, f"The branch {branch} does not resolve to a commit."]
        tip = self.git.git(top, "rev-parse", f"{branch}^{{commit}}")[1]
        ownership_raw = record.get("ownership")
        ownership: Dict[str, List[str]] = ownership_raw if isinstance(ownership_raw, dict) else {}
        required = self.fields.string_list(entry.get("required_checks")) or []
        problems.extend(self._commit_problems(top, handoff, start, branch))
        problems.extend(self._file_problems(top, handoff, role, ownership, start, branch))
        problems.extend(self._check_problems(top, ticket, handoff, role, required, tip))
        problems.extend(self._refused_write_problems(top, ticket, role, handoff))
        self.logger.debug("Found %d problems in the handoff of %s.", len(problems), role)
        return problems
