from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.integration_checker import IntegrationChecker
from bootstrap_harness.team.integration.integration_json import IntegrationJson
from bootstrap_harness.team.integration.models.exceptions import SETeamIntegrationError
from bootstrap_harness.team.team_git import TeamGit


class PickRunner:
    """The cherry-picks of an integration and the required checks run on their result (UC-F25-33, BR-F25-26).

    Attributes:
        APPLIED (str): The result of a pick that was applied.
        ABORTED (str): The result of a pick that conflicted and was aborted.
        WAITING (str): The result of a pick not tried yet.
        SENT_TO (str): The role a conflict goes back to.
        git (TeamGit): Runs git.
        values (IntegrationJson): The typed reading of JSON values.
        logger (Logger): Logger instance.

    Notes:
        **A conflict is never resolved here**: the pick is aborted and the conflict goes back to the architect.
    """

    APPLIED: ClassVar[str] = "applied"
    ABORTED: ClassVar[str] = "aborted"
    WAITING: ClassVar[str] = "waiting"
    SENT_TO: ClassVar[str] = "architect"

    def __init__(
        self,
        git: Optional[TeamGit] = None,
        values: Optional[IntegrationJson] = None,
        checker: Optional[IntegrationChecker] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the runner.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            values (Optional[IntegrationJson]): The typed reading. Defaults to a new one.
            checker (Optional[IntegrationChecker]): Resolves commits. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.values = values if values else IntegrationJson()
        self.checker = checker if checker else IntegrationChecker(self.git, self.values)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _changed_files(self, top: Path, commit: str) -> List[str]:
        """Return the files a commit changes.

        Args:
            top (Path): A checkout of the repository.
            commit (str): The commit.

        Returns:
            List[str]: The files.
        """
        self.logger.debug("Return the files a commit changes.")
        output = self.git.git(top, "diff-tree", "--no-commit-id", "--name-only", "-r", commit)[1]
        return [name for name in output.splitlines() if name]

    def _build_conflict(
        self, top: Path, files: List[str], failed: JsonTypes.Object, order: List[JsonTypes.Object]
    ) -> JsonTypes.Object:
        """Return the conflict: its files, and the roles and commits that changed them.

        Args:
            top (Path): A checkout of the repository.
            files (List[str]): The files in conflict.
            failed (JsonTypes.Object): The pick that conflicted.
            order (List[JsonTypes.Object]): The picks of the run.

        Returns:
            JsonTypes.Object: The conflict.
        """
        self.logger.debug("Return the conflict.")
        text_of = self.values.text_of
        roles: List[str] = [text_of(failed["role"])]
        commits: List[str] = [text_of(failed["source_commit"])]
        for entry in order:
            if entry.get("result") == self.APPLIED and set(
                self._changed_files(top, text_of(entry["source_commit"]))
            ) & set(files):
                roles.append(text_of(entry["role"]))
                commits.append(text_of(entry["source_commit"]))
        unique_roles = list(dict.fromkeys(roles))
        return {"files": files, "roles": list(unique_roles), "commits": commits, "sent_to": self.SENT_TO}

    ############################
    # Publicly Exposed Methods #
    ############################

    def kept_picks(
        self,
        top: Path,
        branch: str,
        picks: List[JsonTypes.Object],
        previous: Optional[JsonTypes.Object],
    ) -> List[JsonTypes.Object]:
        """Return the entries of an earlier run that this run keeps, refusing a branch that cannot be continued.

        Args:
            top (Path): A checkout of the repository.
            branch (str): The integration branch.
            picks (List[JsonTypes.Object]): The picks of this run.
            previous (Optional[JsonTypes.Object]): The record of the earlier run, or ``None``.

        Returns:
            List[JsonTypes.Object]: The entries kept.

        Raises:
            SETeamIntegrationError: When the branch cannot be continued.
        """
        text_of = self.values.text_of
        if previous is None:
            message = f"The branch {branch} exists and has no integration record: it is not continued."
            self.logger.error(message)
            raise SETeamIntegrationError(message)
        entries = [
            e
            for e in self.values.list_of(previous.get("order"))
            if isinstance(e, dict) and e.get("result") == self.APPLIED
        ]
        sources = [text_of(entry.get("source_commit")) for entry in entries]
        if sources != [text_of(pick["source_commit"]) for pick in picks[: len(sources)]]:
            message = f"The applied commits of {branch} are not the first commits of the new order."
            self.logger.error(message)
            raise SETeamIntegrationError(message)
        expected = text_of(entries[-1].get("commit")) if entries else text_of(previous.get("starting_commit"))
        if self.checker.resolve_commit(top, branch) != self.checker.resolve_commit(top, expected):
            message = f"The head of {branch} is not the last commit applied: it is not continued."
            self.logger.error(message)
            raise SETeamIntegrationError(message)
        return entries

    def pick(
        self,
        work: Path,
        picks: List[JsonTypes.Object],
        order: List[JsonTypes.Object],
        events: List[JsonTypes.Object],
    ) -> Optional[JsonTypes.Object]:
        """Cherry-pick the remaining commits in a worktree, filling ``order`` and ``events``.

        Args:
            work (Path): The integration worktree.
            picks (List[JsonTypes.Object]): The picks of this run.
            order (List[JsonTypes.Object]): The picks kept from an earlier run, completed by this one.
            events (List[JsonTypes.Object]): The events of the run.

        Returns:
            Optional[JsonTypes.Object]: The conflict, or ``None`` when every pick was applied.
        """
        for place in range(len(order) + 1, len(picks) + 1):
            order.append({"place": place, **picks[place - 1], "commit": None, "result": self.WAITING})
        for entry in order:
            if entry["result"] != self.WAITING:
                continue
            code, _ = self.git.git(work, "cherry-pick", self.values.text_of(entry["source_commit"]), check=False)
            if code == 0:
                entry["commit"] = self.git.git(work, "rev-parse", "HEAD")[1]
                entry["result"] = self.APPLIED
                events.append({"event": "commit_applied", "place": entry["place"], "role": entry["role"]})
                self.logger.debug("Applied the pick %s.", entry["place"])
                continue
            files = sorted(self.git.git(work, "diff", "--name-only", "--diff-filter=U", check=False)[1].splitlines())
            self.git.git(work, "cherry-pick", "--abort", check=False)
            entry["result"] = self.ABORTED
            conflict = self._build_conflict(work, files, entry, order)
            events.append({"event": "pick_aborted", "place": entry["place"], "conflict": conflict})
            self.logger.info("The pick %s conflicts on %d files.", entry["place"], len(files))
            return conflict
        return None

    def run_checks(self, work: Path, commands: List[str]) -> List[JsonTypes.Object]:
        """Run each required check once through the shell in a worktree.

        Args:
            work (Path): The integration worktree.
            commands (List[str]): The required checks.

        Returns:
            List[JsonTypes.Object]: The ``command`` and ``exit_code`` of each check.
        """
        self.logger.debug("Run each required check once through the shell in a worktree.")
        results: List[JsonTypes.Object] = []
        for command in commands:
            done = subprocess.run(
                command, shell=True, cwd=work, capture_output=True, text=True, encoding="utf-8", check=False
            )
            results.append({"command": command, "exit_code": done.returncode})
        return results
