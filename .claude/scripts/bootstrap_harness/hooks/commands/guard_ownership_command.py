from __future__ import annotations

# Standard library imports
import json
import sys
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.approval_guard.approval_guard import ApprovalGuard
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.ownership.ownership_guard import OwnershipGuard
from bootstrap_harness.hooks.scratch_guard.scratch_guard import ScratchGuard


class GuardOwnershipCommand(HarnessCommand):
    """The PreToolUse hook ``guard_ownership.py`` on file writes: a team worker writes only its role's files.

    Attributes:
        guard (OwnershipGuard): Judges the write.
        approvals (ApprovalGuard): Refuses a write of a plan's approval line, before the ownership guard.
        scratch (ScratchGuard): Refuses a worker's write into a Claude Code session's folder, after the approvals.
        logger (Logger): Logger instance.

    Notes:
        The PreToolUse hook of SimpleERP on file writes: a team worker writes only the files its role owns (BR-F25-22).

        In a worktree that holds a worker marker (UC-F25-31, step 4), a write outside the worker's worktree or to a file
        the role does not own is refused, and recorded as a blocker in the role's ``blockers.json`` (error flow 4e).
        Without a marker, the hook prints nothing and exits 0, whatever goes wrong: outside team mode it never blocks.

        Usage: Claude Code runs it before every file write, with the payload on stdin: ``python3
        .claude/hooks/guard_ownership.py``.

        - **It never blocks outside team mode, whatever goes wrong**: any failure lets the write through, which is
          why it catches every ``Exception`` (BR-F25-22).
        - The approval guard comes first, in every session: no write adds ``**Plan:** 🟢 Approved`` to a ``PLAN.md``
          (TKT-3, REQ-T08-04).
        - The scratch guard comes next: a worker never writes into a Claude Code session's folder outside its own
          worktree, such as the coordinator's scratchpad (TKT-5, L-192).
        - It prints the decision without a new line, and always exits 0.
    """

    def __init__(
        self,
        guard: Optional[OwnershipGuard] = None,
        approvals: Optional[ApprovalGuard] = None,
        scratch: Optional[ScratchGuard] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            guard (Optional[OwnershipGuard]): Judges the write. Defaults to a new one.
            approvals (Optional[ApprovalGuard]): Refuses a write of the approval line. Defaults to a new one.
            scratch (Optional[ScratchGuard]): Refuses a worker's write into a session's folder. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.guard = guard if guard else OwnershipGuard()
        self.approvals = approvals if approvals else ApprovalGuard()
        self.scratch = scratch if scratch else ScratchGuard()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Judge the write of the payload on stdin and print a refusal.

        Args:
            argv (List[str]): The arguments of the hook, unused.

        Returns:
            int: 0, whatever the decision.
        """
        decision: Optional[PreToolUseDecision]
        try:
            payload = json.loads(sys.stdin.read() or "{}")
            decision = (
                (self.approvals.decide(payload) or self.scratch.decide(payload) or self.guard.decide(payload))
                if isinstance(payload, dict)
                else None
            )
        except Exception as error:  # noqa: BLE001
            self.logger.info("The write is let through: the guard failed (%s).", type(error).__name__)
            decision = None
        if decision:
            sys.stdout.write(json.dumps(decision.output()))
        return 0
