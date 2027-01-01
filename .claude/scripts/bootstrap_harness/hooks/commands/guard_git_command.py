from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.approval_guard.approval_guard import ApprovalGuard
from bootstrap_harness.hooks.checks_guard.checks_guard import ChecksGuard
from bootstrap_harness.hooks.git_guard.git_guard import GitGuard
from bootstrap_harness.hooks.scratch_guard.scratch_guard import ScratchGuard
from bootstrap_harness.hooks.stdin_guard.stdin_guard import StdinGuard
from bootstrap_harness.hooks.temp_redirect.temp_redirect import TempRedirect
from bootstrap_harness.models.json_types import JsonTypes


class GuardGitCommand(HarnessCommand):
    """The PreToolUse hook ``guard_git.py`` on Bash commands: git as GitFlow and the ticket harness allow it.

    Attributes:
        guard (GitGuard): Judges the command.
        approvals (ApprovalGuard): Refuses an agent's approval of a plan, before the git guard.
        checks (ChecksGuard): Refuses a full run of ``checks.py`` by a document agent, before the git guard.
        scratch (ScratchGuard): Refuses a worker's command that writes into a Claude Code session's folder.
        stdin (StdinGuard): Refuses a ``cat`` that would wait on the Bash tool's standard input.
        temp (TempRedirect): Gives a command run in a worker worktree its temporary folder beside the main checkout.
        logger (Logger): Logger instance.

    Notes:
        The PreToolUse hook of SimpleERP on Bash commands: git as GitFlow and the ticket harness allow it (TKT-5,
        TKT-15).

        It refuses ``--no-verify`` everywhere, a rebase, reset, forced push or deletion of ``develop`` or ``master``
        (TKT-25), and the git writes of an agent on a ticket's branch or a worker's; it asks the person before a group
        approval (TKT-20), a release (TKT-26) or a push to ``develop`` or ``master`` (TKT-15). The person's own bypass
        of the git hooks, ``HS_GITFLOW_BYPASS=1`` (the first push of ``develop`` and ``master``, a release tag), is
        theirs to type in their terminal: an agent never sets it.

        Usage: Claude Code runs it before every Bash command, with the payload on stdin: ``python3
        .claude/hooks/guard_git.py``. It prints a ``deny`` or ``ask`` decision, or nothing, and exits 0.

        The approval guard comes first: a subagent never runs ``tickets.py approve`` (TKT-3, TKT-20, REQ-T08-04). The
        main session's call still gets the git guard's ``ask``. The checks guard comes next: a scribe, doc-writer,
        explainer or ticket-writer never runs ``checks.py`` without ``--render-plan`` or ``--page`` (TKT-7). The
        scratch guard follows: a worker's command never writes into a Claude Code session's folder outside its own
        worktree, such as the coordinator's scratchpad (TKT-5, L-192). The stdin guard comes last before the git guard:
        no command runs a ``cat`` with no file, no ``<`` input and no pipe, which would wait on the Bash tool's
        standard input until its timeout (TKT-5, L-220).

        It reads the payload on stdin, prints a ``deny`` or ``ask`` decision on stdout when it does not let the
        command run, and always exits 0 (TKT-5, TKT-15, TKT-25).

        **A command it lets run in a worker worktree gets its temporary folder**: it prints the command's
        ``updatedInput``, which exports ``TMPDIR``, ``TMP`` and ``TEMP`` first, with no permission decision
        (``TempRedirect``, TKT-27, L-206). A refusal or a question wins over it.
    """

    def __init__(
        self,
        guard: Optional[GitGuard] = None,
        approvals: Optional[ApprovalGuard] = None,
        checks: Optional[ChecksGuard] = None,
        scratch: Optional[ScratchGuard] = None,
        stdin: Optional[StdinGuard] = None,
        temp: Optional[TempRedirect] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            guard (Optional[GitGuard]): Judges the command. Defaults to a new one.
            approvals (Optional[ApprovalGuard]): Refuses an agent's approval of a plan. Defaults to a new one.
            checks (Optional[ChecksGuard]): Refuses a full run of ``checks.py`` by a document agent. Defaults to a
                new one.
            scratch (Optional[ScratchGuard]): Refuses a worker's write into a session's folder. Defaults to a new one.
            stdin (Optional[StdinGuard]): Refuses a ``cat`` that waits on standard input. Defaults to a new one.
            temp (Optional[TempRedirect]): Gives a worker's command its temporary folder. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.guard = guard if guard else GitGuard()
        self.approvals = approvals if approvals else ApprovalGuard()
        self.checks = checks if checks else ChecksGuard()
        self.scratch = scratch if scratch else ScratchGuard()
        self.stdin = stdin if stdin else StdinGuard()
        self.temp = temp if temp else TempRedirect()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Judge the Bash command of the payload on stdin and print the decision, or the command's new input.

        Args:
            argv (List[str]): The arguments of the hook, unused.

        Returns:
            int: 0, whatever the decision.
        """
        payload: JsonTypes.Object = json.loads(sys.stdin.read() or "{}")
        found = (
            self.approvals.decide(payload)
            or self.checks.decide(payload)
            or self.scratch.decide(payload)
            or self.stdin.decide(payload)
            or self.guard.decide(payload)
        )
        if found:
            self.logger.info("The git guard printed a decision.")
            print(json.dumps(found.output()))
            return 0
        rewritten = self.temp.rewrite(payload) if isinstance(payload, dict) else None
        if rewritten is not None:
            self.logger.info("The git guard printed the command with its temporary folder.")
            print(json.dumps(rewritten.output()))
        else:
            self.logger.debug("The git guard has no decision to print.")
        return 0
