from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.github.gitflow.models.gitflow_refusal import GitflowRefusal


class GitflowRules:
    """The GitFlow rules of SimpleERP that the git hooks of ``.githooks/`` apply (TKT-15, TKT-25).

    Attributes:
        BYPASS_ENV (str): The variable that is the person's own way out, never an agent's.
        PROTECTED (Tuple[str, ...]): The branches that change only through pull requests.
        GITFLOW (re.Pattern[str]): A GitFlow branch name.
        WORKER (re.Pattern[str]): A worker's branch, which never commits (TKT-5).
        TEAM (re.Pattern[str]): A role's branch ``team/<ticket ID>/<slug>``, which commits locally and is never
            pushed (BR-F25-24, D567).
        LEGACY (re.Pattern[str]): A ticket's branch from before the tickets shared one branch.
        TICKET_BRANCH (re.Pattern[str]): A ticket's own branch ``feature/<ID>``.
        SHARED_BRANCH (str): The branch the running tickets share (TKT-16).
        ANY_TICKET (re.Pattern[str]): The start of a ticket's commit message.
        ZERO (str): The object name git gives a ref that does not exist, in a push that deletes it.
        logger (Logger): Logger instance.

    Notes:
        - **``develop`` and ``master`` change only through pull requests**: no commit on them, no push to them, and
          they are never deleted on the remote (TKT-25).
        - Each ``*_refusal`` method returns the refusal, or ``None`` when the operation is allowed. The command prints
          it: this class never prints.
    """

    BYPASS_ENV: ClassVar[str] = "HS_GITFLOW_BYPASS"
    PROTECTED: ClassVar[Tuple[str, ...]] = ("develop", "master", "main")
    GITFLOW: ClassVar[re.Pattern[str]] = re.compile(
        r"^(feature|bugfix|hotfix|support)/[A-Za-z0-9._-]+$|^release/v?\d+\.\d+(\.\d+)?$"
    )
    WORKER: ClassVar[re.Pattern[str]] = re.compile(r"^worktree-")
    TEAM: ClassVar[re.Pattern[str]] = re.compile(r"^team/T\d+\.\d{2}/[a-z0-9]+(?:-[a-z0-9]+)*$")
    LEGACY: ClassVar[re.Pattern[str]] = re.compile(r"^ticket/T\d+\.\d{2}$")
    TICKET_BRANCH: ClassVar[re.Pattern[str]] = re.compile(r"^feature/(T\d+\.\d{2})$")
    SHARED_BRANCH: ClassVar[str] = "feature/tickets"
    ANY_TICKET: ClassVar[re.Pattern[str]] = re.compile(r"^T\d+\.\d{2}[: ]")
    ZERO: ClassVar[str] = "0" * 40

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the rules.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def current_branch(self) -> str:
        """Return the branch checked out in the current folder.

        Returns:
            str: Its name, empty on a detached head.
        """
        result = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, check=False)
        branch = result.stdout.strip()
        self.logger.debug("The current branch is %r.", branch)
        return branch

    def bypassed(self) -> bool:
        """Tell whether the person stepped outside the rules for this command.

        Returns:
            bool: ``True`` when ``HS_GITFLOW_BYPASS`` is ``1``.
        """
        return os.environ.get(self.BYPASS_ENV) == "1"

    def name_problem(self, name: str) -> Optional[str]:
        """Return why a branch name breaks GitFlow.

        Args:
            name (str): The branch name.

        Returns:
            Optional[str]: The reason, ``None`` when the name is allowed.
        """
        if (
            name in self.PROTECTED
            or self.GITFLOW.match(name)
            or self.LEGACY.match(name)
            or self.WORKER.match(name)
            or self.TEAM.match(name)
            or not name
        ):
            self.logger.debug("The branch %r is allowed.", name)
            return None
        self.logger.debug("The branch %r is not a GitFlow branch.", name)
        return f"the branch {name!r} is not a GitFlow branch."

    def commit_refusal(self, current: str) -> Optional[GitflowRefusal]:
        """Return the refusal of a commit on a branch.

        Args:
            current (str): The branch the commit is made on.

        Returns:
            Optional[GitflowRefusal]: The refusal, ``None`` when the commit is allowed.
        """
        self.logger.debug("Checking a commit on %s.", current)
        if current in self.PROTECTED:
            return GitflowRefusal(
                f"no commit on {current}: it changes through pull requests.",
                "git switch -c feature/<name>, commit there, push it and open a pull request "
                "(a ticket: /ticket-run <ID> does all of it).",
            )
        if self.WORKER.match(current):
            return GitflowRefusal(
                "a worker never commits (TKT-5): its work is handed off uncommitted.",
                "python3 .claude/scripts/tickets/ticket_tree.py handoff --ticket <ID> --task <K..>",
            )
        problem = self.name_problem(current)
        if problem:
            return GitflowRefusal(
                problem, "use feature/<name>, release/<version>, hotfix/<name>, bugfix/<name> or support/<name>."
            )
        return None

    def message_refusal(self, subject: str, current: str) -> Optional[GitflowRefusal]:
        """Return the refusal of a commit message on a branch.

        Args:
            subject (str): The first non-empty line of the message.
            current (str): The branch the commit is made on.

        Returns:
            Optional[GitflowRefusal]: The refusal, ``None`` when the message is allowed.
        """
        self.logger.debug("Checking the message of a commit on %s.", current)
        if subject.startswith(("Merge ", "Revert ", "fixup! ", "squash! ")):
            return None
        if current == self.SHARED_BRANCH and not self.ANY_TICKET.match(subject):
            return GitflowRefusal(
                f"a commit on {self.SHARED_BRANCH} is one ticket's commit and starts with its ID.",
                '"T0.10: <title of TICKET.md>" (python3 .claude/scripts/tickets/ticket_tree.py finish writes it).',
            )
        ticket = self.TICKET_BRANCH.match(current)
        if ticket and not re.match(rf"^{re.escape(ticket.group(1))}[: ]", subject):
            return GitflowRefusal(
                f"a commit of ticket {ticket.group(1)} starts with its ID.",
                f'"{ticket.group(1)}: <title of TICKET.md>"',
            )
        return None

    def push_refusal(self, lines: List[str]) -> Optional[GitflowRefusal]:
        """Return the refusal of a push.

        Args:
            lines (List[str]): The refs pushed, one per line as git hands them to ``pre-push``:
                ``<local ref> <local object> <remote ref> <remote object>``.

        Returns:
            Optional[GitflowRefusal]: The first refusal, ``None`` when the push is allowed.
        """
        self.logger.debug("Checking a push of %d refs.", len(lines))
        for line in lines:
            parts = line.split()
            if len(parts) != 4:
                continue
            target = parts[2].removeprefix("refs/heads/")
            if parts[1] == self.ZERO:
                if target in self.PROTECTED:
                    return GitflowRefusal(
                        f"{target} is never deleted (TKT-25).",
                        "delete only branches whose work develop holds: "
                        "python3 .claude/scripts/tickets/tickets.py prune.",
                    )
                continue
            if target in self.PROTECTED:
                return GitflowRefusal(
                    f"no push to {target}: it changes through pull requests.",
                    f"push a feature/, release/ or hotfix/ branch and open a pull request to {target}.",
                )
            if self.TEAM.match(target):
                return GitflowRefusal(
                    "team branches stay local until the release engineer integrates them (D567).",
                    "do not push a team/ branch: the release engineer integrates it.",
                )
            problem = self.name_problem(target)
            if problem or self.WORKER.match(target):
                return GitflowRefusal(problem or "worker branches stay local (TKT-5).", "push only GitFlow branches.")
        return None
