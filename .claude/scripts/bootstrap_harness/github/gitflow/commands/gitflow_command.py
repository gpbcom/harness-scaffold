from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.gitflow.gitflow_rules import GitflowRules
from bootstrap_harness.github.gitflow.models.gitflow_refusal import GitflowRefusal


class GitflowCommand(HarnessCommand):
    """The command ``gitflow.py pre-commit|commit-msg|pre-push``: the GitFlow rules of the git hooks (TKT-15).

    Attributes:
        USAGE (str): What the command prints to stderr when it is run with no hook name.
        rules (GitflowRules): The rules the hooks apply.
        logger (Logger): Logger instance.

    Notes:
        The GitFlow rules of SimpleERP, run by the git hooks of ``.githooks/`` (TKT-15).

        Usage (by git, through ``.githooks/``; turned on per clone by ``python3 .claude/scripts/tickets/tickets.py
        setup``):
            gitflow.py pre-commit
            gitflow.py commit-msg <message file>
            gitflow.py pre-push <remote> <url>          (the refs pushed come on stdin)

        ``develop`` and ``master`` change only through pull requests, branches follow GitFlow, and a commit on a
        ticket's branch starts with its ticket ID. Each refusal prints its reason and the way out on stderr and exits 1;
        ``HS_GITFLOW_BYPASS=1`` is the person's own way out, never an agent's. Run without arguments, it prints the
        full rules.

        - **A refusal prints its reason and the way out on stderr and exits 1**: that is the hook's message to the
          person, so it is the command's own output and is also logged at ``INFO``.
        - ``HS_GITFLOW_BYPASS=1`` is the person's own way out, never an agent's.
        - The command exits 2 when no hook name or an unknown one is given.
    """

    USAGE: ClassVar[str] = """The GitFlow rules of SimpleERP, run by the git hooks of ``.githooks/`` (TKT-15).

Usage (by git, through ``.githooks/``; turned on per clone by ``python3 .claude/scripts/tickets/tickets.py setup``):
    gitflow.py pre-commit
    gitflow.py commit-msg <message file>
    gitflow.py pre-push <remote> <url>          (the refs pushed come on stdin)

- ``develop`` and ``master`` change only through pull requests: no commit on them, no push to them, and they are never
  deleted on the remote (TKT-25).
- Branches follow GitFlow: ``feature/<name>`` (a ticket is ``feature/<ID>``), ``release/<version>``,
  ``hotfix/<name>``, ``bugfix/<name>``, ``support/<name>``. The workers' ``worktree-*`` branches never commit (TKT-5).
- A role's branch ``team/<ticket ID>/<slug>`` (``team/T1.10/backend-engineer``) commits locally, one worktree per role
  (BR-F25-24), and is never pushed: it stays local until the release engineer integrates it (D567). Any other
  ``team/`` name is outside GitFlow.
- A commit on a ticket's branch, or on the tickets' shared branch ``feature/tickets``, starts with a ticket ID:
  ``T0.09: Customer records with their VAT number`` (phases P0 to P10: ``T10.03: ...`` too).

``HS_GITFLOW_BYPASS=1`` is the person's own way out, never an agent's: it lets them step outside these rules on
purpose, for the first push of ``develop`` and ``master`` to GitHub, or a release tag pushed by hand. Set it for that
one command only (``HS_GITFLOW_BYPASS=1 git push origin develop``).
Each refusal prints its reason and the way out on stderr, and exits 1.
"""  # noqa: E501

    def __init__(self, rules: Optional[GitflowRules] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            rules (Optional[GitflowRules]): The rules to apply. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.rules = rules if rules else GitflowRules(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _verdict(self, refusal: Optional[GitflowRefusal]) -> int:
        """Print a refusal on stderr and return the exit code of the hook.

        Args:
            refusal (Optional[GitflowRefusal]): The refusal of the check, or ``None`` when the action is allowed.

        Returns:
            int: The hook's exit code: 0 when allowed, 2 when refused.
        """
        if refusal is None:
            return 0
        self.logger.info("Refused by GitFlow: %s", refusal.reason)
        print(
            f"⛔ SimpleERP GitFlow (TKT-15): {refusal.reason}\n   ➜ {refusal.way_out}\n"
            f"   (a first push or a release tag by the person: {self.rules.BYPASS_ENV}=1 for that one command)",
            file=sys.stderr,
        )
        return 1

    def _commit_message(self, path: str) -> int:
        """Judge the message of the commit at ``path``.

        Args:
            path (str): The path of the file that holds the commit message.

        Returns:
            int: The hook's exit code.
        """
        if self.rules.bypassed():
            self.logger.debug("The commit message is not judged: %s is set.", self.rules.BYPASS_ENV)
            return 0
        subject = next((line for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()), "")
        return self._verdict(self.rules.message_refusal(subject, self.rules.current_branch()))

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the hook the arguments name.

        Args:
            argv (List[str]): ``pre-commit``, ``commit-msg <message file>`` or ``pre-push <remote> <url>``.

        Returns:
            int: 0 when the operation is allowed, 1 when it is refused, 2 for a missing or unknown hook.
        """
        if not argv:
            self.logger.info("Refused the arguments of gitflow.py.")
            print(self.USAGE, file=sys.stderr)
            return 2
        if argv[0] == "pre-commit":
            if self.rules.bypassed():
                return 0
            return self._verdict(self.rules.commit_refusal(self.rules.current_branch()))
        if argv[0] == "commit-msg":
            return self._commit_message(argv[1])
        if argv[0] == "pre-push":
            if self.rules.bypassed():
                return 0
            return self._verdict(self.rules.push_refusal(sys.stdin.read().splitlines()))
        self.logger.info("Unknown hook %r.", argv[0])
        print(f"Unknown hook {argv[0]!r}.", file=sys.stderr)
        return 2
