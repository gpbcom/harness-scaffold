from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.hooks.git_guard.git_folder_resolver import GitFolderResolver
from bootstrap_harness.hooks.git_guard.protected_branch_judge import ProtectedBranchJudge
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.models.json_types import JsonTypes


class GitGuard(PreToolUseGuard):
    """The PreToolUse guard on Bash commands: git as GitFlow and the ticket harness allow it (TKT-5, TKT-15).

    Attributes:
        TICKET_CONTEXT (re.Pattern[str]): A ticket's or a worker's branch, where no agent writes git history.
        APPROVE (re.Pattern[str]): A group approval of plans (``tickets.py approve``).
        RELEASE (re.Pattern[str]): The start of a release (``gh workflow run release.yml``).
        NO_VERIFY (re.Pattern[str]): A git command that skips the git hooks.
        PUSH_PROTECTED (re.Pattern[str]): A push to ``develop``, ``master`` or ``main``.
        REWRITE_REASON (str): Why a protected branch is never rewritten, with ``{target}`` for its name.
        NO_VERIFY_REASON (str): Why the git hooks are never skipped.
        TICKET_WRITE_REASON (str): Why no git write runs by hand on a ticket's branch, with ``{write}`` for it.
        APPROVE_REASON (str): The question asked before a group approval.
        RELEASE_REASON (str): The question asked before a release.
        PUSH_REASON (str): The question asked before a push to a protected branch, with ``{target}`` for its name.
        reader (BashCommandReader): Reads the command line.
        resolver (GitFolderResolver): Finds the folder the git write runs in.
        judge (ProtectedBranchJudge): Finds a protected branch the command rewrites.
        logger (Logger): Logger instance.

    Notes:
        - It refuses ``--no-verify`` everywhere, a rebase, reset, forced push or deletion of ``develop`` or ``master``
          (TKT-25), and the git writes of an agent on a ticket's branch or a worker's; it asks the person before a
          group approval (TKT-20), a release (TKT-26) or a push to ``develop`` or ``master`` (TKT-15).
        - **The branch judged is the one of the folder the git write runs in**, not only the session's: a harness
          branch's worktree may commit while the main checkout is on the tickets' branch, and a ``cd`` into a
          ticket's checkout is refused as if the session were there.
        - The person's own bypass of the git hooks, ``HS_GITFLOW_BYPASS=1``, is theirs to type in their terminal: an
          agent never sets it.
    """

    TICKET_CONTEXT: ClassVar[re.Pattern[str]] = re.compile(
        r"^(feature/tickets|feature/T\d+\.\d{2}|ticket/T\d+\.\d{2}|worktree-.*)$"
    )
    APPROVE: ClassVar[re.Pattern[str]] = re.compile(r"\btickets\.py\s+approve\b")
    RELEASE: ClassVar[re.Pattern[str]] = re.compile(r"\bgh\s+workflow\s+run\s+release(?:\.yml)?\b")
    NO_VERIFY: ClassVar[re.Pattern[str]] = re.compile(r"\bgit\b[^|;&\n]*\s(--no-verify|commit\s+(?:[^|;&\n]*\s)?-n\b)")
    PUSH_PROTECTED: ClassVar[re.Pattern[str]] = re.compile(
        r"\bgit\s+(?:-C\s+\S+\s+)*push\b[^|;&\n]*?(?:\s|:)(develop|master|main)\b"
    )
    REWRITE_REASON: ClassVar[str] = (
        "{target} is never rebased, reset, force-pushed or deleted (TKT-25): develop changes through pull requests, "
        "master through a release or a hotfix pull request (TKT-15). Only a live branch is rebased onto develop: "
        "`python3 .claude/scripts/tickets/tickets.py branches` says which."
    )
    NO_VERIFY_REASON: ClassVar[str] = (
        "Skipping the git hooks (--no-verify) is not allowed: they hold the GitFlow rules (TKT-15)."
    )
    TICKET_WRITE_REASON: ClassVar[str] = (
        "`{write}` is not run by hand in a ticket's or a worker's worktree (TKT-5): "
        "workers hand off with `python3 .claude/scripts/tickets/ticket_tree.py handoff`, the integrator integrates "
        "with `ticket_tree.py integrate`, and only `ticket_tree.py finish` commits, pushes and opens the pull request; "
        "`ticket_tree.py fixup` pushes a fix of it, and `ticket_tree.py refresh --push` a branch rebuilt on develop."
    )
    APPROVE_REASON: ClassVar[str] = (
        "This approves the plans of a group of tickets: the approval is the person's (TKT-3, TKT-20). Approve?"
    )
    RELEASE_REASON: ClassVar[str] = (
        "This starts a release, which ends merged into master and published (TKT-26). Release?"
    )
    PUSH_REASON: ClassVar[str] = (
        "This pushes to {target}, which changes through pull requests (TKT-15). Only the person's first "
        "push or a release tag goes there by hand. Push anyway?"
    )

    def __init__(
        self,
        reader: Optional[BashCommandReader] = None,
        resolver: Optional[GitFolderResolver] = None,
        judge: Optional[ProtectedBranchJudge] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the guard.

        Args:
            reader (Optional[BashCommandReader]): Reads the command line. Defaults to a new one.
            resolver (Optional[GitFolderResolver]): Finds the folder of the git write. Defaults to one on ``reader``.
            judge (Optional[ProtectedBranchJudge]): Finds a rewritten protected branch. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else BashCommandReader()
        self.resolver = resolver if resolver else GitFolderResolver(self.reader)
        self.judge = judge if judge else ProtectedBranchJudge()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _branch_of(self, cwd: str) -> str:
        """Return the branch checked out in a folder.

        Args:
            cwd (str): The folder.

        Returns:
            str: The branch, or an empty string outside a repository or on a detached ``HEAD``.
        """
        result = subprocess.run(
            ["git", "-C", cwd, "branch", "--show-current"], capture_output=True, text=True, check=False
        )
        branch = result.stdout.strip()
        self.logger.debug("The folder %s is on the branch %s.", cwd, branch or "(none)")
        return branch

    def _decide_command(self, command: str, cwd: str) -> Optional[PreToolUseDecision]:
        """Judge one Bash command run from a folder.

        Args:
            command (str): The command line.
            cwd (str): The session's folder.

        Returns:
            Optional[PreToolUseDecision]: The decision, or ``None`` to let it run.
        """
        folder = self.resolver.folder_of(command, cwd)
        command = self.reader.code_of(command)
        if self.NO_VERIFY.search(command):
            return PreToolUseDecision("deny", self.NO_VERIFY_REASON)
        branch = self._branch_of(folder)
        self.logger.debug("Judging a Bash command run on the branch %s.", branch or "(none)")
        protected = self.judge.rewritten(command, branch)
        if protected:
            return PreToolUseDecision("deny", self.REWRITE_REASON.format(target=protected))
        context = self.TICKET_CONTEXT.match(branch)
        write = self.resolver.WRITES.search(command) or self.resolver.PR_MERGE.search(command)
        if context and write:
            return PreToolUseDecision("deny", self.TICKET_WRITE_REASON.format(write=write.group(0)))
        if self.APPROVE.search(command):
            return PreToolUseDecision("ask", self.APPROVE_REASON)
        if self.RELEASE.search(command):
            return PreToolUseDecision("ask", self.RELEASE_REASON)
        target = self.PUSH_PROTECTED.search(command)
        if target:
            return PreToolUseDecision("ask", self.PUSH_REASON.format(target=target.group(1)))
        self.logger.debug("No rule judges the Bash command: it runs.")
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge the Bash command of a PreToolUse payload.

        Args:
            payload (JsonTypes.Object): The payload: ``tool_input.command`` and ``cwd``.

        Returns:
            Optional[PreToolUseDecision]: The decision, or ``None`` to let the command run.
        """
        tool_input = payload.get("tool_input")
        command = str(tool_input.get("command", "")) if isinstance(tool_input, dict) else ""
        found = self._decide_command(command, str(payload.get("cwd") or "."))
        if found:
            self.logger.info("Decided %s on a Bash command.", found.decision)
        return found
