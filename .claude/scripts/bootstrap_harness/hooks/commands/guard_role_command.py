from __future__ import annotations

# Standard library imports
import json
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.role_guard.role_guard import RoleGuard
from bootstrap_harness.models.json_types import JsonTypes


class GuardRoleCommand(HarnessCommand):
    """The PreToolUse hook ``guard_role.py`` of the CI mode: each agent role holds only its rights (BR-F25-05).

    Attributes:
        MODE_VARIABLE (str): The environment variable that turns the CI mode on.
        CI_MODE (str): Its value in the CI mode.
        roles_path (Path): The roles file, ``.claude/roles.json`` of the checkout the hook runs from.
        guard (Optional[RoleGuard]): Judges the call, or ``None`` until the CI mode needs one.
        logger (Logger): Logger instance.

    Notes:
        The PreToolUse hook of the CI mode: each agent role holds only its rights (BR-F25-05, D435, E-F25-20,
        UC-F25-31).

        In the CI mode (``HS_HARNESS_MODE=ci``) the role of the agent is the record of ``.claude/roles.json`` whose
        ``agents`` hold the payload's ``agent_type``, else the one named by ``HS_AGENT_ROLE`` (E-F25-20). A missing or
        unknown role, or an unreadable roles file, refuses the call. In this order, the hook then refuses:

        1. for every role, a command that merges, marks a pull request ready, moves a project card, removes the
           ``needs-maintainer-approval`` label, deploys or starts a workflow or a release (BR-F25-05, D437);
        2. a tool the role's record does not list (D435, UC-F25-31); 3. a file change by a role that does not write (the
        Code Reviewer, E-F25-20); 4. for a role with a ``bash`` list, a command that does not start with a listed
        prefix, or that redirects or tees
           its output.

        Usage: ``python3 .claude/hooks/guard_role.py``, with the payload on stdin. Without the CI mode it prints
        nothing, so the local harness is unchanged. It always exits 0, and prints either nothing or a ``deny`` decision.
        The work is ``GuardRoleCommand`` of ``bootstrap_harness.hooks``.

        **Without the CI mode it reads nothing and prints nothing**, so the local harness is unchanged (TKT-31). It
        always exits 0, and prints either nothing or a ``deny`` decision.
    """

    MODE_VARIABLE: ClassVar[str] = "HS_HARNESS_MODE"
    CI_MODE: ClassVar[str] = "ci"

    def __init__(
        self, roles_path: Optional[Path] = None, guard: Optional[RoleGuard] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the command.

        Args:
            roles_path (Optional[Path]): The roles file. Defaults to ``.claude/roles.json`` of the repository.
            guard (Optional[RoleGuard]): Judges the call. Defaults to one on ``roles_path``.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.roles_path = roles_path if roles_path else self.REPOSITORY / ".claude" / "roles.json"
        self.guard = guard

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Judge the tool call of the payload on stdin, in the CI mode, and print a refusal.

        Args:
            argv (List[str]): The arguments of the hook, unused.

        Returns:
            int: 0, whatever the decision.
        """
        if os.environ.get(self.MODE_VARIABLE) != self.CI_MODE:
            self.logger.debug("Not in the CI mode: every call runs.")
            return 0
        payload: JsonTypes.Object = json.loads(sys.stdin.read() or "{}")
        guard = self.guard if self.guard else RoleGuard(self.roles_path)
        found = guard.decide(payload)
        if found:
            print(json.dumps(found.output()))
        return 0
