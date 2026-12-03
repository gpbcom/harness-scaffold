from __future__ import annotations

# Standard library imports
import re
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.plans.paths.stale_plan_paths import StalePlanPaths


class CheckPlanPathsCommand(HarnessCommand):
    """The command ``check_plan_paths.py <ID> [--root <repo root>]``: the stale paths of an approved plan (TKT-3).

    Attributes:
        ID_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        ROOT_OPTION (str): The option that names another repository root.
        MAX_LINES (int): How many problems the command prints before it counts the rest.
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        root (Path): The root of the repository read when ``--root`` is not given.
        check (StalePlanPaths): Reads the plan against the tree.
        logger (Logger): Logger instance.

    Notes:
        Usage, from the repository root: ``python3 .claude/skills/ticket/scripts/check_plan_paths.py <ID> [--root
        <repo root>]`` reads ``docs/tickets/<ID>/PLAN.md`` against the tree and prints nothing and exits 0 when
        every path it reads as existing is there or made by one of its tasks; it prints one stale path per line,
        each prefixed with the path of the plan, and exits 1 otherwise, and exits 2 on wrong arguments.
        ``/ticket-run`` runs it at the gate, once every prerequisite is merged, and stops before any wave on a
        refusal (TKT-11). The work is ``StalePlanPaths`` of ``bootstrap_harness.plans.paths``.

        - **Never run it when the plan is approved** (``check_plan.py`` does that part): at approval the paths of the
          prerequisites legitimately do not exist yet.
        - The gate's output travels through one runner step (TKT-7): past ``MAX_LINES`` problems the command prints
          how many more there are, rather than every one.
    """

    ID_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^T\d{1,2}\.\d{2}$")
    ROOT_OPTION: ClassVar[str] = "--root"
    MAX_LINES: ClassVar[int] = 30
    USAGE: ClassVar[str] = "usage: check_plan_paths.py <ID> [--root <repo root>]"

    def __init__(
        self, root: Optional[Path] = None, check: Optional[StalePlanPaths] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the command.

        Args:
            root (Optional[Path]): The default root of the repository. Defaults to the one that holds the harness.
            check (Optional[StalePlanPaths]): Reads the plan against the tree. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.root = root if root else self.REPOSITORY
        self.check = check if check else StalePlanPaths()

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Read the plan of the ticket the arguments name against the tree and print its stale paths.

        Args:
            argv (List[str]): ``<ID> [--root <repo root>]``.

        Returns:
            int: 0 when no path is stale, 1 when one is, 2 when the arguments are wrong.

        Raises:
            ValueError: Raised on an unknown argument, caught in the method and turned into exit code 2.
        """
        args = list(argv)
        root = self.root
        ticket_id: Optional[str] = None
        try:
            while args:
                arg = args.pop(0)
                if arg == self.ROOT_OPTION:
                    root = Path(args.pop(0))
                elif ticket_id is None and not arg.startswith("--"):
                    ticket_id = arg
                else:
                    self.logger.error("Unknown argument of check_plan_paths.py.")
                    raise ValueError(arg)
        except (IndexError, ValueError) as error:
            self.logger.info("Refused the arguments of check_plan_paths.py: %s.", type(error).__name__)
            print(self.USAGE, file=sys.stderr)
            return 2
        if ticket_id is None or not self.ID_PATTERN.match(ticket_id):
            self.logger.info("Refused the ticket ID of check_plan_paths.py: %r.", ticket_id)
            print(f"{self.USAGE}\nbad ticket id: {ticket_id!r}.", file=sys.stderr)
            return 2
        relative = f"docs/tickets/{ticket_id}/PLAN.md"
        problems = self.check.check_plan(root, ticket_id)
        for problem in problems[: self.MAX_LINES]:
            print(f"{relative}: {problem}")
        if len(problems) > self.MAX_LINES:
            print(f"{relative}: and {len(problems) - self.MAX_LINES} more stale paths.")
        return 1 if problems else 0
